"""Family-wide calendar events and durable acknowledgment of birthdays."""

import json
import re
import uuid
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from ..db import settings
from ..errors import DomainError
from ..integrations.common import valid_url
from ..validation import _uuid


def configure(body, old):
    accounts = body.get("contact_accounts", old["contact_accounts"])
    if not isinstance(accounts, list) or len(accounts) > 30:
        raise ValueError("Invalid contact accounts")
    previous = {a["id"]: a for a in old["contact_accounts"]}
    result = []
    seen = set()
    for account in accounts:
        if not isinstance(account, dict):
            raise ValueError("Invalid contact account")
        aid = account.get("id") or str(uuid.uuid4())
        provider = account["provider"]
        if not _uuid(aid) or aid in seen or provider not in ("carddav", "google"):
            raise ValueError("Invalid contact account")
        seen.add(aid)
        saved = previous.get(aid, {})
        item = {"id": aid, "provider": provider}

        def field(name, limit=2000):
            value = account.get(name, "")
            if not isinstance(value, str) or len(value) > limit:
                raise ValueError("Invalid contact account value")
            return value.strip()

        item["name"] = field("name", 80) or (
            "Google Contacts" if provider == "google" else "CardDAV"
        )
        if provider == "carddav":
            item.update(url=valid_url(field("url")), username=field("username"))
            identity = ("provider", "url", "username")
            secrets = ("password",)
            if not item["username"]:
                raise ValueError("Missing username")
        else:
            item["client_id"] = field("client_id")
            identity = ("provider", "client_id")
            secrets = ("client_secret", "refresh_token")
            if not item["client_id"]:
                raise ValueError("Missing Google client ID")
        same = all(item[k] == saved.get(k) for k in identity)
        for secret in secrets:
            item[secret] = field(secret) or (saved.get(secret, "") if same else "")
            if not item[secret]:
                raise DomainError(422, "Vul de inloggegevens van het contactaccount in.")
        result.append(item)

    cfg = {"contact_accounts": result}
    for key in ("birthdays_in_calendar", "birthday_notifications", "birthday_show_age"):
        value = body.get(key, old[key])
        if type(value) is not bool:
            raise ValueError("Invalid birthday option")
        cfg[key] = value
    value = body.get("birthday_notification_time", old["birthday_notification_time"])
    if not isinstance(value, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError("Invalid birthday time")
    cfg["birthday_notification_time"] = value
    excluded = body.get("birthday_excluded", old["birthday_excluded"])
    if not isinstance(excluded, list) or any(
        not isinstance(x, str) or not re.fullmatch("[a-f0-9]{64}", x) for x in excluded
    ):
        raise ValueError("Invalid excluded contacts")
    cfg["birthday_excluded"] = sorted(set(excluded))
    return cfg


def invalidate(db, old, cfg):
    accounts = {
        a["id"]: {k: v for k, v in a.items() if k != "name"} for a in cfg["contact_accounts"]
    }
    for account in old["contact_accounts"]:
        aid = account["id"]
        if accounts.get(aid) != {k: v for k, v in account.items() if k != "name"}:
            db.execute("DELETE FROM birthday_contacts WHERE account_id=?", (aid,))
            db.execute("DELETE FROM status WHERE id=?", ("contacts:" + aid,))


def contacts(db, cfg):
    accounts = {a["id"] for a in cfg["contact_accounts"]}
    if not accounts:
        return []
    merged = {}
    for row in db.execute("SELECT * FROM birthday_contacts ORDER BY account_id,contact_id"):
        if row["account_id"] not in accounts:
            continue
        item = json.loads(row["body"])
        prior = merged.get(item["id"])
        item["since"] = min(prior["since"], row["since"]) if prior else row["since"]
        if prior and prior["year"] and not item["year"]:
            item["year"] = prior["year"]
            item["name"] = prior["name"]
        merged[item["id"]] = item
    return sorted(merged.values(), key=lambda c: (c["name"].casefold(), c["id"]))


def occurrence(item, year):
    try:
        return date(year, item["month"], item["day"])
    except ValueError:
        # Celebrate leap-day birthdays on February 28 in non-leap years.
        return date(year, 2, 28)


def age(item, day, cfg):
    return day.year - item["year"] if cfg["birthday_show_age"] and item["year"] else None


def occurrences(item, start, end):
    for year in range(start.year, end.year + 1):
        day = occurrence(item, year)
        if start <= day <= end and (not item["year"] or year >= item["year"]):
            yield day


def events_and_notifications(db, cfg, start, end, now):
    events, pending = [], []
    if not cfg["contact_accounts"]:
        return events, pending
    excluded = set(cfg["birthday_excluded"])
    dismissed = {
        (r["contact_id"], r["day"]) for r in db.execute("SELECT * FROM birthday_dismissals")
    }
    today = now.date()
    due_through = (
        today
        if now.strftime("%H:%M") >= cfg["birthday_notification_time"]
        else today - timedelta(days=1)
    )
    for item in contacts(db, cfg):
        if item["id"] in excluded:
            continue
        if cfg["birthdays_in_calendar"]:
            for day in occurrences(item, start, end):
                years = age(item, day, cfg)
                title = item["name"] + (f" ({years})" if years is not None else "")
                events.append(
                    {
                        "id": f"birthday:{item['id']}:{day.isoformat()}",
                        "title": title,
                        "start": day.isoformat(),
                        "end": (day + timedelta(days=1)).isoformat(),
                        "all_day": True,
                        "member": "",
                        "calendar": "Verjaardag",
                        "location": "",
                        "birthday": True,
                    }
                )
        if cfg["birthday_notifications"]:
            for day in occurrences(item, date.fromisoformat(item["since"]), due_through):
                if (item["id"], day.isoformat()) not in dismissed:
                    pending.append(
                        {
                            "id": item["id"],
                            "name": item["name"],
                            "date": day.isoformat(),
                            "age": age(item, day, cfg),
                            "today": day == today,
                        }
                    )
    return events, sorted(pending, key=lambda x: (not x["today"], x["date"], x["name"]))


def dismiss(database, contact_id, day):
    if not re.fullmatch("[a-f0-9]{64}", contact_id):
        raise DomainError(422, "Ongeldige verjaardag.")
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute(
            "SELECT 1 FROM birthday_dismissals WHERE contact_id=? AND day=?",
            (contact_id, day.isoformat()),
        ).fetchone():
            return {"ok": True}
        cfg = settings(db)
        now = datetime.now(ZoneInfo(cfg["timezone"]))
        _, pending = events_and_notifications(db, cfg, now.date(), now.date(), now)
        if not any(
            item["id"] == contact_id and item["date"] == day.isoformat() for item in pending
        ):
            raise DomainError(404, "Deze verjaardagsmelding is niet meer beschikbaar.")
        db.execute("INSERT INTO birthday_dismissals VALUES (?,?)", (contact_id, day.isoformat()))
    return {"ok": True}
