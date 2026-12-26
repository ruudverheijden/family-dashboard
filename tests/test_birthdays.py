import json
import sqlite3
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
import pytest
from fastapi.testclient import TestClient

from app.application import create_app
from app.config import AppConfig
from app.db import settings
from app.integrations import contacts
from app.services import birthdays

ZONE = ZoneInfo("Europe/Amsterdam")
HEAD = {"X-Family-Request": "1"}


@pytest.fixture
def client(tmp_path):
    cfg = AppConfig(
        tmp_path / "data", tmp_path / "cache", "test-password", background_enabled=False
    )
    with TestClient(create_app(cfg), headers=HEAD) as client:
        assert client.post("/api/login", json={"password": "test-password"}).status_code == 200
        yield client


def configure(client, **changes):
    old = client.get("/api/admin/settings").json()
    response = client.post("/api/admin/settings", json={"version": old["version"], **changes})
    assert response.status_code == 200, response.text


def account(provider):
    if provider == "carddav":
        return {
            "id": str(uuid.uuid4()),
            "provider": provider,
            "url": "https://contacts.example.test",
            "username": "fake",
            "password": "fake-password",
        }
    return {
        "id": str(uuid.uuid4()),
        "provider": provider,
        "client_id": "fictional-client",
        "client_secret": "fake-secret",
        "refresh_token": "fake-refresh",
    }


@pytest.mark.parametrize(
    "value,year", [("1985-02-28", 1985), ("19850228", 1985), ("--0228", None), ("--02-28", None)]
)
def test_vcard_birthdays(value, year):
    item = contacts.vcard_birthday(
        f"BEGIN:VCARD\r\nVERSION:4.0\r\nFN:Jan van\r\n Dijk\\, Jr.\r\nitem1.BDAY:{value}\r\nEND:VCARD"
    )
    assert item["name"] == "Jan vanDijk, Jr."
    assert item["year"] == year
    assert (item["month"], item["day"]) == (2, 28)
    assert contacts.vcard_birthday("FN:Geen datum") is None
    assert contacts.vcard_birthday("FN:Ongeldig\nBDAY:2023-02-29") is None


def test_carddav_discovery_multiple_books_and_no_cross_origin_credentials(monkeypatch):
    received = []

    def xml(href, props):
        return f"<d:response><d:href>{href}</d:href><d:propstat><d:prop>{props}</d:prop><d:status>HTTP/1.1 200 OK</d:status></d:propstat></d:response>"

    def handler(request):
        received.append((request.method, request.url.path))
        assert request.headers["Authorization"].startswith("Basic ")
        if request.url.path == "/":
            body = xml(
                "/",
                "<d:current-user-principal><d:href>/principal/</d:href></d:current-user-principal>",
            )
        elif request.url.path == "/principal/":
            body = xml(
                "/principal/",
                "<c:addressbook-home-set><d:href>/books/</d:href></c:addressbook-home-set>",
            )
        elif request.url.path == "/books/":
            body = "".join(
                xml(
                    f"/books/{book}/",
                    "<d:resourcetype><d:collection/><c:addressbook/></d:resourcetype>",
                )
                for book in ("a", "b")
            )
        else:
            assert request.method == "REPORT"
            body = xml(
                request.url.path + "1.vcf",
                f"<c:address-data>FN:{request.url.path[-2]}\nBDAY:--0229</c:address-data>",
            )
        return httpx.Response(
            207,
            text=f'<d:multistatus xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:carddav">{body}</d:multistatus>',
        )

    real_client = httpx.Client
    monkeypatch.setattr(
        contacts.httpx,
        "Client",
        lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs),
    )
    items = contacts.fetch_carddav(account("carddav"))
    assert [item["name"] for item in items] == ["a", "b"]
    assert received[-2:] == [("REPORT", "/books/a/"), ("REPORT", "/books/b/")]
    with pytest.raises(ValueError):
        contacts.dav_url("https://contacts.example.test", "https://unexpected.example.test/books")


def test_google_only_read_contacts_with_pagination(monkeypatch):
    seen = []

    def handler(request):
        seen.append(request)
        if str(request.url) == contacts.TOKEN_URL:
            assert b"grant_type=refresh_token" in request.content
            return httpx.Response(200, json={"access_token": "fake-access"})
        assert request.headers["Authorization"] == "Bearer fake-access"
        assert request.url.params["personFields"] == "names,birthdays"
        assert request.url.params["sources"] == "READ_SOURCE_TYPE_CONTACT"
        second = request.url.params.get("pageToken") == "next"
        person = {
            "names": [{"displayName": "Piet" if second else "Jan"}],
            "birthdays": [{"date": {"month": 2, "day": 29, "year": 2000 if second else 0}}],
        }
        return httpx.Response(
            200,
            json={
                "connections": [person, {"names": [{"displayName": "Geen"}]}],
                **({} if second else {"nextPageToken": "next"}),
            },
        )

    real_client = httpx.Client
    monkeypatch.setattr(
        contacts.httpx,
        "Client",
        lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs),
    )
    items = contacts.fetch_google(account("google"))
    assert [(item["name"], item["year"]) for item in items] == [("Jan", None), ("Piet", 2000)]
    assert len(seen) == 3


def test_shared_birthdays_duplicate_reminder_dismissal_and_remove(client, monkeypatch):
    today = datetime.now(ZONE).date()
    # Use dates from the isolated app's actual timezone, including leap day.
    a, b = account("carddav"), account("google")
    configure(client, contact_accounts=[a, b], birthday_notification_time="00:00")
    person = contacts.birthday("Test persoon", today.month, today.day, 2000)
    duplicate = contacts.birthday("test persoon", today.month, today.day)
    another = contacts.birthday("Iemand anders", today.month, today.day)
    monkeypatch.setattr(
        contacts,
        "fetch",
        lambda acc: [person] if acc["provider"] == "carddav" else [duplicate, another],
    )
    assert client.post("/api/admin/sync?service=contacts").status_code == 200
    cfg = client.get("/api/admin/settings").json()
    assert len(cfg["birthday_contacts"]) == 2
    assert "fake-password" not in json.dumps(cfg)
    assert "fake-refresh" not in json.dumps(cfg)
    state = client.get("/api/state").json()
    assert len([e for e in state["events"] if e.get("birthday")]) == 2
    assert len(state["birthday_notifications"]) == 2
    assert state["birthday_notifications"][0]["today"]
    assert "fake-secret" not in json.dumps(state)
    url = f"/api/birthdays/{person['id']}/{today.isoformat()}/dismiss"
    # Anyone using the family dashboard can acknowledge the same birthday.
    client.cookies.clear()
    assert client.get("/api/admin/settings").status_code == 401
    assert client.post(url).status_code == 200
    assert client.post(url).status_code == 200
    future = today + timedelta(days=1)
    assert client.post(f"/api/birthdays/{another['id']}/{future}/dismiss").status_code == 404
    state = client.get("/api/state").json()
    assert len(state["birthday_notifications"]) == 1
    assert len(state["events"]) == 2
    rt = client.app.state.runtime
    with rt.database.connect() as db:
        cfg = settings(db)
        later = today + timedelta(days=1)
        _, pending = birthdays.events_and_notifications(
            db, cfg, later, later, datetime.combine(later, datetime.min.time(), ZONE)
        )
        assert [p["name"] for p in pending] == ["Iemand anders"]
        assert not pending[0]["today"]
        next_year = birthdays.occurrence(person, today.year + 1)
        _, pending = birthdays.events_and_notifications(
            db, cfg, next_year, next_year, datetime.combine(next_year, datetime.min.time(), ZONE)
        )
        assert any(p["id"] == person["id"] and p["today"] for p in pending)
    assert client.post("/api/login", json={"password": "test-password"}).status_code == 200
    configure(client, birthday_excluded=[another["id"]])
    assert len(client.get("/api/state").json()["events"]) == 1
    configure(client, contact_accounts=[cfg["contact_accounts"][1]])
    assert len(client.get("/api/state").json()["events"]) == 1
    configure(client, contact_accounts=[])
    assert not client.get("/api/state").json()["events"]


def test_sync_failure_keeps_data_and_changed_configuration_discards_stale_results(
    client, monkeypatch
):
    a = account("carddav")
    configure(client, contact_accounts=[a])
    rt = client.app.state.runtime
    item = contacts.birthday("Test", 3, 5)
    monkeypatch.setattr(contacts, "fetch", lambda _: [item])
    rt.contacts.sync()

    def fail(_):
        raise RuntimeError("private secret")

    monkeypatch.setattr(contacts, "fetch", fail)
    rt.contacts.sync(force=True)
    state = client.get("/api/admin/settings").json()
    assert len(state["birthday_contacts"]) == 1
    assert not client.get("/api/state").json()["status"]["contacts:" + a["id"]]["ok"]

    started, release = threading.Event(), threading.Event()

    def delayed(_):
        started.set()
        assert release.wait(5)
        return [item]

    monkeypatch.setattr(contacts, "fetch", delayed)
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(rt.contacts.sync, True)
        assert started.wait(5)
        try:
            configure(client, contact_accounts=[])
        finally:
            release.set()
        running.result(timeout=5)
    assert client.get("/api/admin/settings").json()["birthday_contacts"] == []


def test_leap_day_and_notification_time(client):
    a = account("carddav")
    configure(client, contact_accounts=[a])
    rt = client.app.state.runtime
    item = contacts.birthday("Leap", 2, 29, 2000)
    with rt.database.connect() as db:
        db.execute(
            "INSERT INTO birthday_contacts VALUES (?,?,?,?)",
            (a["id"], item["id"], "2025-01-01", json.dumps(item)),
        )
        cfg = settings(db)
        day = date(2025, 2, 28)
        events, pending = birthdays.events_and_notifications(
            db, cfg, day, day, datetime(2025, 2, 28, 6, 59, tzinfo=ZONE)
        )
        assert events[0]["title"] == "Leap (25)"
        assert not pending
        _, pending = birthdays.events_and_notifications(
            db, cfg, day, day, datetime(2025, 2, 28, 7, tzinfo=ZONE)
        )
        assert pending[0]["age"] == 25
        assert birthdays.occurrence(item, 2028) == date(2028, 2, 29)


def test_schema_three_backup_still_valid_and_importable(client, tmp_path):
    rt = client.app.state.runtime
    old = tmp_path / "old.db"
    with sqlite3.connect(old) as connection, rt.database.connect() as source:
        source.backup(connection)
        connection.execute("DROP TABLE birthday_contacts")
        connection.execute("DROP TABLE birthday_dismissals")
        connection.execute("PRAGMA user_version=3")
    result = client.post("/api/admin/backups/import", content=old.read_bytes())
    assert result.status_code == 200, result.text
    with rt.database.connect() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 4
        assert connection.execute("SELECT COUNT(*) FROM birthday_contacts").fetchone()[0] == 0


def test_full_backup_contains_dismissal_but_test_backup_omits_private_contacts(
    client, monkeypatch, tmp_path
):
    a = account("carddav")
    today = datetime.now(ZONE).date()
    item = contacts.birthday("Private contact", today.month, today.day)
    configure(client, contact_accounts=[a], birthday_notification_time="00:00")
    monkeypatch.setattr(contacts, "fetch", lambda _: [item])
    rt = client.app.state.runtime
    rt.contacts.sync()
    assert client.post(f"/api/birthdays/{item['id']}/{today}/dismiss").status_code == 200
    # Recreate the application using the existing database without background network work.
    config = AppConfig(
        rt.database.data_dir, tmp_path / "restart-cache", "test-password", background_enabled=False
    )
    with TestClient(create_app(config), headers=HEAD) as restarted:
        state = restarted.get("/api/state").json()
        assert state["events"][0]["birthday"]
        assert not state["birthday_notifications"]
    for kind in ("full", "test"):
        response = client.get(f"/api/admin/backups/export?kind={kind}&agenda=true")
        assert response.status_code == 200
        path = tmp_path / f"{kind}.db"
        path.write_bytes(response.content)
        with sqlite3.connect(path) as db:
            count = 1 if kind == "full" else 0
            assert db.execute("SELECT COUNT(*) FROM birthday_contacts").fetchone()[0] == count
            assert db.execute("SELECT COUNT(*) FROM birthday_dismissals").fetchone()[0] == count
            stored = json.loads(db.execute("SELECT body FROM settings").fetchone()[0])
            assert ("fake-password" in json.dumps(stored)) == bool(count)


def test_secrets_not_reused_for_another_account_identity(client):
    a = account("carddav")
    configure(client, contact_accounts=[a])
    cfg = client.get("/api/admin/settings").json()
    saved = cfg["contact_accounts"][0]
    saved["username"] = "different-user"
    response = client.post(
        "/api/admin/settings", json={"version": cfg["version"], "contact_accounts": [saved]}
    )
    assert response.status_code == 422
    saved["username"] = a["username"]
    saved["url"] = "https://different.example.test"
    response = client.post(
        "/api/admin/settings", json={"version": cfg["version"], "contact_accounts": [saved]}
    )
    assert response.status_code == 422
    saved["url"] = a["url"]
    configure(client, contact_accounts=cfg["contact_accounts"])
