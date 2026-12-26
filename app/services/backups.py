"""Private online snapshots, sanitized exports and transactional restore."""

import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .. import backup, db
from ..errors import DomainError
from ..integrations.common import log_failure
from ..version import VERSION

DAILY_NAME = re.compile(r"samen-(\d{4}-\d{2}-\d{2})-v[\w.+-]+\.db$")
SAFETY_NAME = re.compile(r"voor-import-(\d{8})-\d{6}-\d{6}-v[\w.+-]+\.db$")
ENTITY_FIELDS = {
    "members": ("name", "color", "role"),
    "groceries": ("name", "quantity", "note", "done"),
    "rewards": ("title", "description", "icon", "price", "archived"),
    "tasks": (
        "title",
        "icon",
        "description",
        "date",
        "members",
        "weekdays",
        "archived",
        "points",
        "repeat",
        "mode",
    ),
    "routines": (
        "title",
        "icon",
        "description",
        "date",
        "members",
        "weekdays",
        "archived",
        "points",
        "steps",
        "start_time",
        "end_time",
    ),
}


def private_directory(path):
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.is_symlink():
        raise ValueError("Onveilige opslagmap")
    path.chmod(0o700)
    return path


def snapshot(destination, source):
    temporary = destination.with_suffix(".partial")
    try:
        backup.create_backup(temporary, source)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def daily(runtime, now=None):
    directory = private_directory(runtime.database.data_dir / "backups")
    with runtime.database.connect() as connection:
        zone = ZoneInfo(db.settings(connection)["timezone"])
    now = now or datetime.now(zone)
    today = now.date()
    existing = list(directory.glob(f"samen-{today}-v*.db"))
    if not existing and (now.hour >= 3 or not any(directory.glob("samen-*.db"))):
        snapshot(
            directory / f"samen-{today}-v{VERSION}.db", runtime.database.data_dir / "family.db"
        )
    cutoff = today - timedelta(days=13)
    for path in directory.iterdir():
        match = DAILY_NAME.fullmatch(path.name)
        safety = SAFETY_NAME.fullmatch(path.name)
        expired = (match and match[1] < cutoff.isoformat()) or (
            safety and safety[1] < cutoff.strftime("%Y%m%d")
        )
        if expired and path.is_file() and not path.is_symlink():
            path.unlink()


def status(runtime):
    directory = runtime.database.data_dir / "backups"
    files = sorted(
        (
            p.name
            for p in directory.glob("*.db")
            if DAILY_NAME.fullmatch(p.name) or SAFETY_NAME.fullmatch(p.name)
        ),
        reverse=True,
    )
    return {
        "files": files,
        "latest_daily": next((name for name in files if DAILY_NAME.fullmatch(name)), None),
        "error": runtime.backup_error,
        "integrations_paused": (runtime.database.data_dir / "integrations-paused").exists(),
    }


def filtered_entity(kind, value):
    result = {key: value[key] for key in ENTITY_FIELDS[kind] if key in value}
    if "steps" in result:
        result["steps"] = [{k: s[k] for k in ("text", "icon") if k in s} for s in result["steps"]]
    return result


def sanitize(source, destination, agenda, profile_photos):
    db.init(destination.parent)
    with (
        closing(sqlite3.connect(source)) as incoming,
        closing(sqlite3.connect(destination)) as output,
    ):
        incoming.row_factory = sqlite3.Row
        output.row_factory = sqlite3.Row
        # All business tables have a fixed schema. Integration and response caches are rebuilt.
        for table in (
            "runs",
            "schedule_cursor",
            "point_transactions",
            "savings_goals",
            "reward_requests",
            "game_settings",
        ):
            for row in incoming.execute(f"SELECT * FROM {table}"):
                values = list(row)
                if table == "runs":
                    values[5] = json.dumps(filtered_entity(row["kind"], json.loads(row["body"])))
                output.execute(
                    f"INSERT INTO {table} VALUES ({','.join('?' for _ in values)})", values
                )
        for row in incoming.execute("SELECT * FROM entities"):
            if row["kind"] in ENTITY_FIELDS:
                body = json.loads(row["body"])
                entity = filtered_entity(row["kind"], body)
                if profile_photos and row["kind"] == "members" and body.get("avatar"):
                    entity["avatar"] = body["avatar"]
                output.execute(
                    "INSERT INTO entities VALUES (?,?,?,?)",
                    (
                        row["kind"],
                        row["id"],
                        row["version"],
                        json.dumps(entity),
                    ),
                )
        for row in incoming.execute("SELECT * FROM history"):
            value = json.loads(row["body"])
            if row["kind"] in ENTITY_FIELDS:
                value = {
                    key: filtered_entity(row["kind"], value[key]) if value.get(key) else None
                    for key in ("before", "after")
                }
            elif row["kind"] == "runs":
                value = {key: value[key] for key in ("before", "after") if key in value}
            else:
                continue
            output.execute(
                "INSERT INTO history VALUES (?,?,?,?,?)", (*list(row)[:4], json.dumps(value))
            )
        if agenda:
            for index, row in enumerate(incoming.execute("SELECT body FROM calendars")):
                events = [
                    {
                        k: e[k]
                        for k in (
                            "id",
                            "title",
                            "start",
                            "end",
                            "all_day",
                            "location",
                            "member",
                            "calendar",
                        )
                        if k in e
                    }
                    for e in json.loads(row[0])
                ]
                output.execute(
                    "INSERT INTO calendars VALUES (?,?)", (f"offline:{index}", json.dumps(events))
                )
        stored = db.settings(incoming, include_paused=True)
        config = db.settings(output)
        for key in ("timezone", "brand_title", "brand_subtitle", "slide_seconds"):
            config[key] = stored[key]
        output.execute("UPDATE settings SET body=?", (json.dumps(config),))
        output.commit()
    destination.chmod(0o600)


def export(runtime, kind, agenda=False, profile_photos=False):
    if kind not in ("full", "test"):
        raise DomainError(422, "Kies een volledig bestand of testkopie.")
    directory = private_directory(runtime.database.data_dir / "transfers")
    with tempfile.TemporaryDirectory(dir=directory) as work:
        work = Path(work)
        backup.create_backup(work / "source.db", runtime.database.data_dir / "family.db")
        payload = work / "source.db"
        if kind == "test":
            target = work / "clean"
            target.mkdir(mode=0o700)
            payload = target / "family.db"
            sanitize(work / "source.db", payload, agenda, profile_photos)
        else:
            # Reclaim free SQLite pages in the export while retaining all live rows.
            with closing(sqlite3.connect(payload)) as copy:
                copy.execute("VACUUM")
        return payload.read_bytes()


def validate(path, work):
    reference = work / "reference"
    db.init(reference)
    with (
        closing(sqlite3.connect(reference / "family.db")) as expected,
        closing(sqlite3.connect(path)) as incoming,
    ):
        incoming.row_factory = sqlite3.Row
        incoming.execute("PRAGMA trusted_schema=OFF")
        version = incoming.execute("PRAGMA user_version").fetchone()[0]
        if version not in (3, 4):
            raise ValueError("Niet-ondersteund databaseschema")

        def schema(connection):
            return {
                name: re.sub(r"\s+", "", sql).lower()
                for name, sql in connection.execute(
                    "SELECT name,sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                )
            }

        expected_schema = schema(expected)
        if version == 3:
            for table in ("birthday_contacts", "birthday_dismissals"):
                expected_schema.pop(table)
        if schema(incoming) != expected_schema:
            raise ValueError("Onbekende database-indeling")
        if incoming.execute(
            "SELECT count(*) FROM sqlite_master WHERE type IN ('trigger','view')"
        ).fetchone()[0]:
            raise ValueError("Onbekende database-objecten")
        known_indexes = {
            r[0]
            for r in expected.execute(
                "SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
            )
        }
        if any(
            r[0] not in known_indexes
            for r in incoming.execute(
                "SELECT sql FROM sqlite_master WHERE type='index' AND sql IS NOT NULL"
            )
        ):
            raise ValueError("Onbekende index")
        if incoming.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Beschadigde database")
        if incoming.execute("SELECT count(*) FROM settings WHERE id=1").fetchone()[0] != 1:
            raise ValueError("Instellingen ontbreken")
        cfg = db.settings(incoming, include_paused=True)
        ZoneInfo(cfg["timezone"])
        if not isinstance(cfg["caldav"], list) or not isinstance(cfg["albums"], list):
            raise ValueError("Ongeldige instellingen")
        for table in (
            "entities",
            "runs",
            "settings",
            "calendars",
            "status",
            "history",
            "game_sessions",
        ) + (("birthday_contacts",) if version == 4 else ()):
            for row in incoming.execute(f"SELECT body FROM {table}"):
                json.loads(row[0])
        return {
            "schema": version,
            "members": incoming.execute(
                "SELECT count(*) FROM entities WHERE kind='members'"
            ).fetchone()[0],
            "tasks": incoming.execute(
                "SELECT count(*) FROM entities WHERE kind='tasks'"
            ).fetchone()[0],
            "integrations": bool(
                cfg["caldav"]
                or cfg["contact_accounts"]
                or cfg["immich_key"]
                or cfg["ha_url"]
                or cfg["weather_enabled"]
            ),
        }


@contextmanager
def upload_workspace(runtime):
    try:
        directory = private_directory(runtime.database.data_dir / "transfers")
        with tempfile.TemporaryDirectory(dir=directory) as work:
            yield Path(work)
    except OSError as error:
        log_failure("Database import storage", error)
        raise DomainError(
            503, "Import mislukt. Controleer vrije ruimte en schrijfrechten."
        ) from error


def inspect_or_restore(runtime, source, confirm=False):
    try:
        summary = validate(source, source.parent)
        if not confirm:
            return summary
        # The caller holds the exclusive maintenance gate. SQLite's backup API
        # commits the replacement atomically, including existing WAL state.
        safety = (
            private_directory(runtime.database.data_dir / "backups")
            / f"voor-import-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}-v{VERSION}.db"
        )
        snapshot(safety, runtime.database.data_dir / "family.db")
        marker = runtime.database.data_dir / "integrations-paused"
        was_paused = marker.exists()
        marker.touch(mode=0o600)
        try:
            runtime.photos.invalidate()
            runtime.weather.data = None
            with (
                closing(sqlite3.connect(source)) as incoming,
                closing(sqlite3.connect(runtime.database.data_dir / "family.db")) as target,
            ):
                # Migrate the validated upload before touching the active database.
                if summary["schema"] == 3:
                    db.migrate_birthdays(incoming)
                # SQLite cannot change the page size of a WAL destination.
                # Repack only the uploaded copy, leaving the active database in WAL mode.
                target_page_size = target.execute("PRAGMA page_size").fetchone()[0]
                if incoming.execute("PRAGMA page_size").fetchone()[0] != target_page_size:
                    incoming.execute("PRAGMA journal_mode=DELETE")
                    incoming.execute(f"PRAGMA page_size={target_page_size}")
                    incoming.execute("VACUUM")
                incoming.backup(target)
            runtime.contacts.last_sync = None
        except BaseException:
            if not was_paused:
                marker.unlink(missing_ok=True)
            raise
        runtime.auth.sessions.clear()
        return {"ok": True}
    except (ValueError, KeyError, TypeError, sqlite3.Error) as error:
        raise DomainError(
            422, "Ongeldige of niet-ondersteunde database. Gebruik een export van schema 3 of 4."
        ) from error
