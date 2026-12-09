import json
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app import db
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


def seed(client):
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
                "member",
                1,
                json.dumps(
                    {
                        "name": "Alex",
                        "color": "#aabbcc",
                        "role": "child",
                        "avatar": "secret-photo-marker",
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


@pytest.mark.parametrize("kind", ["full", "test"])
def test_export_import_roundtrip(client, kind):
    seed(client)
    payload = client.get("/api/admin/backups/export", params={"kind": kind}).content
    assert payload.startswith(b"SQLite format 3")
    assert (b"secret-marker" in payload) == (kind == "full")
    assert (b"secret-photo-marker" in payload) == (kind == "full")
    assert client.post("/api/admin/backups/inspect", content=payload).status_code == 200
    with client.app.state.runtime.database.connect() as connection:
        connection.execute("DELETE FROM entities")
    result = client.post("/api/admin/backups/import", content=payload)
    assert result.status_code == 200, result.text
    assert client.get("/api/admin/backups").status_code == 401
    assert client.get("/api/state").json()["members"][0]["name"] == "Alex"
    assert client.get("/api/state").json()["config"]["ha_url"] == ""
    authorize(client)
    assert client.get("/api/admin/backups").json()["integrations_paused"]
    files = client.get("/api/admin/backups").json()["files"]
    assert any(name.startswith("voor-import-") for name in files)
    assert client.post("/api/admin/backups/resume").status_code == 200
    with client.app.state.runtime.database.connect() as connection:
        assert db.settings(connection)["immich_key"] == ("secret-marker" if kind == "full" else "")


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
