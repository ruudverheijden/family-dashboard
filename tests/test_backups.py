import asyncio
import base64
import json
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import httpx
import pytest
from fastapi.testclient import TestClient

from app import db, routes
from app.application import create_app
from app.config import AppConfig
from app.services import backups


@pytest.fixture
def client(tmp_path):
    with TestClient(
        create_app(
            AppConfig(
                tmp_path / "data", tmp_path / "cache", "test-password", background_enabled=False
            )
        ),
        headers={"X-Family-Request": "1"},
    ) as client:
        authorize(client)
        yield client


def authorize(client):
    client.app.state.runtime.auth.sessions["test"] = 10**12
    client.cookies.set("family_admin", "test")


def seed(client, *, member_id="member", avatar="secret-photo-marker"):
    with client.app.state.runtime.database.connect() as connection:
        config = db.settings(connection)
        config.update(
            immich_url="http://photos.invalid",
            immich_key="secret-marker",
            ha_url="http://home.invalid",
        )
        connection.execute("UPDATE settings SET body=?", (json.dumps(config),))
        connection.execute(
            "INSERT INTO entities VALUES (?,?,?,?)",
            (
                "members",
                member_id,
                1,
                json.dumps(
                    {
                        "name": "Alex",
                        "color": "#aabbcc",
                        "role": "child",
                        "avatar": avatar,
                    }
                ),
            ),
        )
        connection.execute(
            "INSERT INTO calendars VALUES (?,?)",
            (
                "private-server-url",
                json.dumps(
                    [
                        {
                            "title": "Afspraak",
                            "start": "2026-12-08",
                            "end": "2026-12-09",
                            "all_day": True,
                        }
                    ]
                ),
            ),
        )


@pytest.mark.parametrize(
    "kind,profile_photos,expect_photo",
    [("full", None, True), ("test", None, False), ("test", True, True)],
)
def test_export_import_roundtrip(client, kind, profile_photos, expect_photo):
    photo = b"\xff\xd8\xffsynthetic-photo"
    encoded = base64.b64encode(photo).decode()
    seed(
        client,
        member_id="7a78a6d9-45f2-4c0c-8d94-fb872ab883e9",
        avatar=f"data:image/jpeg;base64,{encoded}",
    )
    params = {"kind": kind}
    if profile_photos is not None:
        params["profile_photos"] = profile_photos
    payload = client.get("/api/admin/backups/export", params=params).content
    assert payload.startswith(b"SQLite format 3")
    assert (b"secret-marker" in payload) == (kind == "full")
    assert (encoded.encode() in payload) == expect_photo
    assert client.post("/api/admin/backups/inspect", content=payload).status_code == 200
    with client.app.state.runtime.database.connect() as connection:
        connection.execute("DELETE FROM entities")
    result = client.post("/api/admin/backups/import", content=payload)
    assert result.status_code == 200, result.text
    assert client.get("/api/admin/backups").status_code == 401
    member = client.get("/api/state").json()["members"][0]
    assert member["name"] == "Alex"
    if expect_photo:
        image = client.get(member["avatar_url"])
        assert image.status_code == 200
        assert image.content == photo
    else:
        assert "avatar_url" not in member
    assert client.get("/api/state").json()["config"]["ha_url"] == ""
    authorize(client)
    assert client.get("/api/admin/backups").json()["integrations_paused"]
    files = client.get("/api/admin/backups").json()["files"]
    assert any(name.startswith("voor-import-") for name in files)
    assert client.post("/api/admin/backups/resume").status_code == 200
    with client.app.state.runtime.database.connect() as connection:
        assert db.settings(connection)["immich_key"] == ("secret-marker" if kind == "full" else "")


def test_restore_backup_with_different_sqlite_page_size(client, tmp_path):
    seed(client)
    path = tmp_path / "different-page-size.db"
    path.write_bytes(client.get("/api/admin/backups/export?kind=full").content)
    with client.app.state.runtime.database.connect() as connection:
        target_page_size = connection.execute("PRAGMA page_size").fetchone()[0]
        connection.execute("DELETE FROM entities")
    source_page_size = 8192 if target_page_size != 8192 else 4096
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA journal_mode=DELETE")
        connection.execute(f"PRAGMA page_size={source_page_size}")
        connection.execute("VACUUM")
        assert connection.execute("PRAGMA page_size").fetchone()[0] == source_page_size
        connection.execute("PRAGMA journal_mode=WAL")

    payload = path.read_bytes()
    assert client.post("/api/admin/backups/inspect", content=payload).status_code == 200
    result = client.post("/api/admin/backups/import", content=payload)
    assert result.status_code == 200, result.text
    with client.app.state.runtime.database.connect() as connection:
        assert connection.execute("PRAGMA page_size").fetchone()[0] == target_page_size
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert db.entities(connection, "members")[0]["name"] == "Alex"


def test_optional_agenda_and_private_permissions(client, tmp_path):
    seed(client)
    for agenda, count in [("false", 0), ("true", 1)]:
        payload = client.get(f"/api/admin/backups/export?kind=test&agenda={agenda}").content
        path = tmp_path / "inspect.db"
        path.write_bytes(payload)
        with sqlite3.connect(path) as connection:
            assert connection.execute("SELECT count(*) FROM calendars").fetchone()[0] == count
        assert b"private-server-url" not in payload
    assert list((client.app.state.runtime.database.data_dir / "transfers").iterdir()) == []


def test_full_export_reclaims_free_pages_and_omits_external_photo_cache(client):
    seed(client)
    runtime = client.app.state.runtime
    runtime.photos.cache.mkdir(exist_ok=True)
    (runtime.photos.cache / "photo.jpg").write_bytes(b"synthetic-photo-cache")
    with runtime.database.connect() as connection:
        connection.execute("INSERT INTO requests VALUES ('keep','fingerprint','cached-response')")
        connection.execute("INSERT INTO requests VALUES ('delete','fingerprint',?)", ("x" * 2**21,))
        connection.execute("DELETE FROM requests WHERE id='delete'")
        assert connection.execute("PRAGMA freelist_count").fetchone()[0] > 0
        page_count = connection.execute("PRAGMA page_count").fetchone()[0]
        page_size = connection.execute("PRAGMA page_size").fetchone()[0]

    payload = client.get("/api/admin/backups/export?kind=full").content
    assert len(payload) < page_count * page_size // 2
    assert b"synthetic-photo-cache" not in payload
    assert client.post("/api/admin/backups/import", content=payload).status_code == 200
    with runtime.database.connect() as connection:
        assert db.settings(connection, include_paused=True)["immich_key"] == "secret-marker"
        assert (
            connection.execute("SELECT response FROM requests").fetchone()[0] == "cached-response"
        )
        assert connection.execute("SELECT count(*) FROM calendars").fetchone()[0] == 1


@pytest.mark.parametrize("operation", ["inspect", "import"])
def test_backup_accepts_more_than_1024_chunks(client, operation):
    seed(client)
    with client.app.state.runtime.database.connect() as connection:
        connection.execute(
            "INSERT INTO history (kind, body) VALUES ('groceries', ?)",
            (json.dumps({"after": {"name": "x" * (2 * 1024 * 1024)}}),),
        )
    payload = client.get("/api/admin/backups/export?kind=full").content
    assert len(payload) > 2 * 1024 * 1024

    async def upload():
        async def chunks():
            for offset in range(0, len(payload), 2048):
                yield payload[offset : offset + 2048]

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=client.app),
            base_url="http://testserver",
            cookies=client.cookies,
            headers={"X-Family-Request": "1"},
        ) as sender:
            return await sender.post(f"/api/admin/backups/{operation}", content=chunks())

    response = asyncio.run(upload())
    assert response.status_code == 200, response.text
    assert list((client.app.state.runtime.database.data_dir / "transfers").iterdir()) == []


@pytest.mark.parametrize("operation", ["inspect", "import"])
@pytest.mark.parametrize("declared_length", [True, False])
def test_backup_rejects_oversize_upload(client, monkeypatch, operation, declared_length):
    monkeypatch.setattr(routes, "MAX_BACKUP_UPLOAD_BYTES", 4)
    seed(client)
    body = b"12345" if declared_length else iter([b"123", b"45"])
    result = client.post(f"/api/admin/backups/{operation}", content=body)
    assert result.status_code == 413
    assert result.json()["detail"] == routes.BACKUP_TOO_LARGE
    assert client.get("/api/state").json()["members"][0]["name"] == "Alex"
    assert not client.get("/api/admin/backups").json()["files"]
    assert list((client.app.state.runtime.database.data_dir / "transfers").iterdir()) == []


def test_invalid_import_and_authentication(client):
    seed(client)
    assert client.post("/api/admin/backups/import", content=b"invalid").status_code == 422
    assert client.get("/api/state").json()["members"][0]["name"] == "Alex"
    client.cookies.clear()
    assert client.get("/api/admin/backups/export?kind=full").status_code == 401
    assert client.post("/api/admin/backups/import", content=b"invalid").status_code == 401


def test_daily_retention_restart_and_version(client):
    runtime = client.app.state.runtime
    zone = ZoneInfo("Europe/Amsterdam")
    for day in range(1, 21):
        backups.daily(runtime, datetime(2026, 11, day, 3, tzinfo=zone))
    files = backups.status(runtime)["files"]
    assert len(files) == 14
    assert any("2026-11-07" in name for name in files)
    directory = runtime.database.data_dir / "backups"
    newest = directory / files[0]
    content = newest.read_bytes()
    backups.daily(runtime, datetime(2026, 11, 20, 4, tzinfo=zone))
    assert newest.read_bytes() == content
    assert len(backups.status(runtime)["files"]) == 14
    assert newest.stat().st_mode & 0o777 == 0o600
    assert client.get("/api/admin/backups/download", params={"name": files[0]}).content == content
    assert client.get("/api/admin/backups/download?name=../family.db").status_code == 404


def test_import_rejects_trigger_and_newer_schema(client, tmp_path):
    payload = client.get("/api/admin/backups/export?kind=full").content
    path = tmp_path / "bad.db"
    path.write_bytes(payload)
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA journal_mode=DELETE")
        connection.execute(
            "CREATE TRIGGER unexpected AFTER INSERT ON entities BEGIN DELETE FROM entities; END"
        )
    assert client.post("/api/admin/backups/inspect", content=path.read_bytes()).status_code == 422
    path.write_bytes(payload)
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA journal_mode=DELETE")
        connection.execute("PRAGMA user_version=999")
    assert client.post("/api/admin/backups/inspect", content=path.read_bytes()).status_code == 422


def test_restore_waits_for_in_flight_work():
    import asyncio

    from app.maintenance import Maintenance

    async def scenario():
        gate = Maintenance()
        started = asyncio.Event()
        release = asyncio.Event()
        order = []

        async def background():
            async with gate.operation():
                started.set()
                await release.wait()
                order.append("sync finished")

        async def restore():
            await started.wait()
            async with gate.operation(exclusive=True):
                order.append("restored")

        async def reader():
            async with gate.operation():
                order.append("read replacement")

        job = asyncio.create_task(background())
        await started.wait()
        importing = asyncio.create_task(restore())
        await asyncio.sleep(0)
        reading = asyncio.create_task(reader())
        await asyncio.sleep(0)
        assert order == []
        release.set()
        await asyncio.gather(job, importing, reading)
        assert order == ["sync finished", "restored", "read replacement"]

    asyncio.run(scenario())


def test_failed_safety_copy_leaves_current_database(client, monkeypatch):
    seed(client)
    payload = client.get("/api/admin/backups/export?kind=full").content

    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(backups, "snapshot", fail)
    assert client.post("/api/admin/backups/import", content=payload).status_code == 503
    assert client.get("/api/state").json()["members"][0]["name"] == "Alex"
    assert not client.get("/api/admin/backups").json()["integrations_paused"]


def test_testcopy_preserves_progress_and_points(client):
    seed(client)
    runtime = client.app.state.runtime
    with runtime.database.connect() as connection:
        connection.execute(
            "INSERT INTO point_transactions (id,member_id,amount,reason,source_key,related_id) VALUES ('payment','member',12,'manual-adjustment','payment','member')"
        )
        body = {
            "title": "Bedtijd",
            "steps": [{"text": "Tanden poetsen", "icon": "🦷"}, {"text": "Lezen", "icon": "📖"}],
            "points": 5,
        }
        connection.execute(
            "INSERT INTO runs VALUES ('run','routines','template','2026-12-08','member',?,'[0]',7)",
            (json.dumps(body),),
        )
    payload = client.get("/api/admin/backups/export?kind=test").content
    assert client.post("/api/admin/backups/import", content=payload).status_code == 200
    with runtime.database.connect() as connection:
        run = connection.execute("SELECT * FROM runs WHERE id='run'").fetchone()
        assert run["done"] == "[0]"
        assert run["version"] == 7
        assert json.loads(run["body"])["steps"] == body["steps"]
        assert (
            connection.execute(
                "SELECT sum(amount) FROM point_transactions WHERE member_id='member'"
            ).fetchone()[0]
            == 12
        )
