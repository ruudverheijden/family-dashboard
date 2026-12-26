"""Read-only address book adapters with independent, atomic synchronization."""

import hashlib
import json
import re
import threading
import time
import unicodedata
from datetime import date, datetime
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

import httpx
from lxml import etree

from ..db import settings
from .common import log_failure, set_status

CONTACT_SYNC_INTERVAL = 6 * 60 * 60
DAV = "{DAV:}"
CARD = "{urn:ietf:params:xml:ns:carddav}"
TOKEN_URL = "https://oauth2.googleapis.com/token"
PEOPLE_URL = "https://people.googleapis.com/v1/people/me/connections"


def birthday(name, month, day, year=None):
    """Normalize birthdays, including vCards without a year."""
    try:
        name = " ".join(name.split())[:200]
        month, day = int(month), int(day)
        year = int(year) if year else None
        date(year or 2000, month, day)
    except (ValueError, TypeError, AttributeError):
        return None
    if not name:
        return None
    identity = f"{unicodedata.normalize('NFKC', name).casefold()}|{month:02d}-{day:02d}"
    return {
        "id": hashlib.sha256(identity.encode()).hexdigest(),
        "name": name,
        "month": month,
        "day": day,
        "year": year,
    }


def vcard_birthday(raw):
    # vCard 3/4 property groups, folded lines, escaped text and reduced dates.
    fields = {}
    for line in re.sub(r"\r?\n[ \t]", "", raw).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            prop = key.split(";")[0].split(".")[-1].upper()
            fields.setdefault(prop, (key.upper(), value))
    if "BDAY" not in fields:
        return None
    params, value = fields["BDAY"]
    match = re.fullmatch(r"(?:(\d{4})-?|--)(\d{2})-?(\d{2})", value.strip())
    if not match:
        return None
    name = fields.get("FN", ("", ""))[1]
    if not name:
        parts = fields.get("N", ("", ""))[1].split(";")
        if len(parts) >= 2:
            name = " ".join([parts[1], parts[0]])
    name = re.sub(r"\\([nN,;\\])", lambda m: " " if m[1].lower() == "n" else m[1], name)
    year, month, day = match.groups()
    if "X-APPLE-OMIT-YEAR" in params or year == "0000":
        year = None
    return birthday(name, month, day, year)


def origin(url):
    p = urlsplit(url)
    return p.scheme, p.hostname, p.port or (443 if p.scheme == "https" else 80)


def dav_url(base, href):
    url = urljoin(base, href)
    parsed = urlsplit(url)
    if origin(url) != origin(base) or parsed.username or parsed.password or parsed.fragment:
        raise ValueError("Unexpected address book endpoint")
    return url


def multistatus(client, method, url, body, depth):
    # Only follow same-origin redirects. Never forward a password to another server.
    for _ in range(5):
        response = client.request(
            method,
            url,
            headers={"Depth": str(depth), "Content-Type": "application/xml; charset=utf-8"},
            content=body,
        )
        if response.is_redirect:
            url = dav_url(url, response.headers["location"])
            continue
        response.raise_for_status()
        if response.status_code != 207:
            raise ValueError("Expected DAV multistatus")
        root = etree.fromstring(
            response.content, parser=etree.XMLParser(resolve_entities=False, no_network=True)
        )
        if root.getroottree().docinfo.doctype or root.tag != DAV + "multistatus":
            raise ValueError("Invalid DAV response")
        results = []
        for row in root.findall(DAV + "response"):
            href = row.findtext(DAV + "href")
            if not href:
                raise ValueError("Missing DAV href")
            status = row.findtext(DAV + "status")
            if status and " 200 " not in status:
                raise ValueError("Incomplete DAV response")
            properties = {}
            for propstat in row.findall(DAV + "propstat"):
                if " 200 " in (propstat.findtext(DAV + "status") or ""):
                    prop = propstat.find(DAV + "prop")
                    if prop is not None:
                        properties.update({item.tag: item for item in prop})
            results.append((dav_url(url, href), properties))
        return results
    raise ValueError("Too many DAV redirects")


def propfind(client, url, properties, depth=0):
    return multistatus(
        client,
        "PROPFIND",
        url,
        f'<d:propfind xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:carddav">'
        f"<d:prop>{properties}</d:prop></d:propfind>",
        depth,
    )


def address_books(client, url):
    try:
        return discover_books(client, url)
    except httpx.HTTPStatusError as error:
        if error.response.status_code not in (404, 405):
            raise
    except ValueError:
        # Some providers expose DAV discovery only at the well-known URL.
        if urlsplit(url).path not in ("", "/"):
            raise
    if urlsplit(url).path not in ("", "/"):
        raise ValueError("Address book URL not found")
    return discover_books(client, urljoin(url, "/.well-known/carddav"))


def discover_books(client, url):
    root_props = "<d:current-user-principal/><c:addressbook-home-set/><d:resourcetype/>"
    rows = propfind(client, url, root_props)
    if not rows:
        raise ValueError("No DAV principal")
    direct = [
        href
        for href, props in rows
        if props.get(DAV + "resourcetype") is not None
        and props[DAV + "resourcetype"].find(CARD + "addressbook") is not None
    ]
    if direct:
        return direct
    base, props = rows[0]
    principal = props.get(DAV + "current-user-principal")
    homes = props.get(CARD + "addressbook-home-set")
    if homes is None and principal is not None:
        principal_href = principal.findtext(DAV + "href")
        if principal_href:
            principal_rows = propfind(client, dav_url(base, principal_href), root_props)
            if not principal_rows:
                raise ValueError("No DAV principal")
            base, props = principal_rows[0]
            homes = props.get(CARD + "addressbook-home-set")
    if homes is None:
        raise ValueError("No address book home")
    books = set()
    for home in homes.findall(DAV + "href"):
        for href, props in propfind(client, dav_url(base, home.text), "<d:resourcetype/>", 1):
            resource = props.get(DAV + "resourcetype")
            if resource is not None and resource.find(CARD + "addressbook") is not None:
                books.add(href)
    return sorted(books)


def fetch_carddav(account):
    result = []
    with httpx.Client(auth=(account["username"], account["password"]), timeout=25) as client:
        for book in address_books(client, account["url"]):
            rows = multistatus(
                client,
                "REPORT",
                book,
                '<c:addressbook-query xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:carddav">'
                "<d:prop><c:address-data/></d:prop><c:filter/></c:addressbook-query>",
                1,
            )
            for _, props in rows:
                data = props.get(CARD + "address-data")
                if data is None or not data.text:
                    raise ValueError("Incomplete address book response")
                if item := vcard_birthday(data.text):
                    result.append(item)
    return result


def fetch_google(account):
    result = []
    with httpx.Client(timeout=25) as client:
        response = client.post(
            TOKEN_URL,
            data={
                "client_id": account["client_id"],
                "client_secret": account["client_secret"],
                "refresh_token": account["refresh_token"],
                "grant_type": "refresh_token",
            },
        )
        response.raise_for_status()
        token = response.json()["access_token"]
        params = {
            "personFields": "names,birthdays",
            "sources": "READ_SOURCE_TYPE_CONTACT",
            "pageSize": 1000,
        }
        seen = set()
        while True:
            response = client.get(
                PEOPLE_URL, params=params, headers={"Authorization": f"Bearer {token}"}
            )
            response.raise_for_status()
            payload = response.json()
            for person in payload.get("connections", []):
                names = person.get("names", [])
                dates = person.get("birthdays", [])
                if not names or not dates:
                    continue
                name = next((x for x in names if x.get("metadata", {}).get("primary")), names[0])
                # Prefer the primary birthday; ignore text-only birthday fields.
                for entry in sorted(
                    dates, key=lambda x: not x.get("metadata", {}).get("primary", False)
                ):
                    value = entry.get("date", {})
                    if item := birthday(
                        name.get("displayName", ""),
                        value.get("month"),
                        value.get("day"),
                        value.get("year"),
                    ):
                        result.append(item)
                        break
            page = payload.get("nextPageToken")
            if not page:
                return result
            if page in seen:
                raise ValueError("Repeated Google contacts page")
            seen.add(page)
            params["pageToken"] = page


def fetch(account):
    return fetch_google(account) if account["provider"] == "google" else fetch_carddav(account)


class ContactSync:
    def __init__(self, database):
        self.database = database
        self.guard = threading.Lock()
        self.last_sync = None

    def sync(self, force=False):
        with self.guard:
            with self.database.connect() as db:
                cfg = settings(db)
            if not cfg["contact_accounts"]:
                self.last_sync = None
                return
            now = time.monotonic()
            key = (cfg["version"], now)
            if (
                not force
                and self.last_sync
                and self.last_sync[0] == key[0]
                and now - self.last_sync[1] < CONTACT_SYNC_INTERVAL
            ):
                return
            self.last_sync = key
            today = datetime.now(ZoneInfo(cfg["timezone"])).date().isoformat()
            for account in cfg["contact_accounts"]:
                aid = account["id"]
                try:
                    records = fetch(account)
                    with self.database.connect() as db:
                        db.execute("BEGIN IMMEDIATE")
                        current = settings(db)
                        if current["version"] != cfg["version"] or not current["contact_accounts"]:
                            return
                        previous = {
                            r["contact_id"]: r["since"]
                            for r in db.execute(
                                "SELECT contact_id,MIN(since) AS since FROM birthday_contacts GROUP BY contact_id"
                            )
                        }
                        # Preserve the first-seen date even when another address book adds a duplicate.
                        merged = {}
                        for item in records:
                            if item["id"] not in merged or item["year"]:
                                merged[item["id"]] = item
                        db.execute("DELETE FROM birthday_contacts WHERE account_id=?", (aid,))
                        for item in merged.values():
                            db.execute(
                                "INSERT INTO birthday_contacts VALUES (?,?,?,?)",
                                (
                                    aid,
                                    item["id"],
                                    previous.get(item["id"], today),
                                    json.dumps(item),
                                ),
                            )
                        set_status(
                            db, "contacts:" + aid, True, f"Bijgewerkt · {len(merged)} verjaardagen"
                        )
                except Exception as error:
                    log_failure("Contact synchronization", error)
                    with self.database.connect() as db:
                        db.execute("BEGIN IMMEDIATE")
                        current = settings(db)
                        if current["version"] == cfg["version"] and current["contact_accounts"]:
                            set_status(
                                db,
                                "contacts:" + aid,
                                False,
                                "Synchronisatie mislukt. Controleer de verbinding en inloggegevens. Laatste gegevens blijven bewaard.",
                            )
