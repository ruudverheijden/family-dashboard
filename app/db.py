import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATA = Path(os.getenv("DATA_DIR", "./data"))


@contextmanager
def connect(data_dir=None):
    data_dir = Path(data_dir) if data_dir is not None else DATA
    data_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(data_dir / "family.db", timeout=15)
    (data_dir / "family.db").chmod(0o600)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def init(data_dir=None):
    with connect(data_dir) as db:
        db.execute("PRAGMA journal_mode=WAL")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 4:
            raise RuntimeError("Database is nieuwer dan deze applicatie")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS entities (kind TEXT, id TEXT, version INTEGER NOT NULL, body TEXT NOT NULL, PRIMARY KEY(kind,id));
        CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, kind TEXT, template_id TEXT, day TEXT, member TEXT, body TEXT, done TEXT NOT NULL DEFAULT '[]', version INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS schedule_cursor (id TEXT PRIMARY KEY, day TEXT);
        CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP, kind TEXT, entity_id TEXT, body TEXT);
        CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, fingerprint TEXT, response TEXT);
        CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), version INTEGER NOT NULL, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS calendars (id TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE IF NOT EXISTS status (id TEXT PRIMARY KEY, body TEXT);
        CREATE TABLE IF NOT EXISTS login_limiter (
            id INTEGER PRIMARY KEY CHECK(id=1),
            tokens REAL NOT NULL,
            updated_at REAL NOT NULL
        );
        INSERT OR IGNORE INTO login_limiter VALUES (1,5,0);
        CREATE TABLE IF NOT EXISTS point_transactions (
            id TEXT PRIMARY KEY,
            member_id TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK(amount != 0),
            reason TEXT NOT NULL,
            source_key TEXT NOT NULL UNIQUE,
            related_id TEXT NOT NULL,
            reverses_id TEXT UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS savings_goals (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            icon TEXT NOT NULL,
            target INTEGER NOT NULL CHECK(target > 0),
            status TEXT NOT NULL CHECK(status IN ('active','completed','cancelled')),
            version INTEGER NOT NULL,
            closed_at TEXT
        );
        CREATE UNIQUE INDEX IF NOT EXISTS savings_goals_active
            ON savings_goals(status) WHERE status='active';
        CREATE TABLE IF NOT EXISTS reward_requests (
            id TEXT PRIMARY KEY,
            member_id TEXT NOT NULL,
            member_name TEXT NOT NULL,
            reward_id TEXT NOT NULL,
            reward_name TEXT NOT NULL,
            cost INTEGER NOT NULL CHECK(cost > 0),
            status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            resolved_at TEXT
        );
        CREATE INDEX IF NOT EXISTS reward_requests_status ON reward_requests(status, created_at);
        CREATE TABLE IF NOT EXISTS game_settings (
            id TEXT PRIMARY KEY, price INTEGER NOT NULL CHECK(price > 0), version INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS game_sessions (
            id TEXT PRIMARY KEY, game_id TEXT NOT NULL, member_id TEXT NOT NULL,
            cost INTEGER NOT NULL, expires_at REAL NOT NULL, status TEXT NOT NULL,
            version INTEGER NOT NULL, body TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS game_sessions_active ON game_sessions(status, expires_at);
        CREATE INDEX IF NOT EXISTS history_entity ON history(kind, entity_id);
        CREATE INDEX IF NOT EXISTS point_transactions_related ON point_transactions(related_id);
        """)
        migrate_birthdays(db)
        db.execute(
            "INSERT OR IGNORE INTO settings VALUES (1,1,?)",
            (
                json.dumps(
                    {
                        "timezone": "Europe/Amsterdam",
                        "caldav": [],
                        "ha_url": "",
                        "ha_dashboard": "/lovelace/0",
                        "immich_url": "",
                        "immich_key": "",
                        "albums": [],
                        "slide_seconds": 15,
                        "brand_title": "samen",
                        "brand_subtitle": "een plek voor ons allemaal",
                        "brand_image": "",
                    }
                ),
            ),
        )
        row = db.execute("SELECT body FROM settings WHERE id=1").fetchone()
        stored = json.loads(row["body"])
        legacy_token = stored.pop("ha_token", None)
        legacy_entities = stored.pop("ha_entities", None)
        if legacy_token is not None or legacy_entities is not None:
            db.execute("UPDATE settings SET body=? WHERE id=1", (json.dumps(stored),))


def migrate_birthdays(db):
    """Add the schema-4 tables, including on an isolated uploaded schema-3 backup."""
    db.executescript("""
        BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS birthday_contacts (
            account_id TEXT NOT NULL, contact_id TEXT NOT NULL, since TEXT NOT NULL, body TEXT NOT NULL,
            PRIMARY KEY(account_id,contact_id)
        );
        CREATE TABLE IF NOT EXISTS birthday_dismissals (
            contact_id TEXT NOT NULL, day TEXT NOT NULL, PRIMARY KEY(contact_id,day)
        );
        PRAGMA user_version=4;
        COMMIT;
    """)


def settings(db, include_paused=False):
    row = db.execute("SELECT * FROM settings WHERE id=1").fetchone()
    stored = json.loads(row["body"])
    stored.pop("ha_token", None)
    stored.pop("ha_entities", None)
    if not include_paused:
        location = db.execute("PRAGMA database_list").fetchone()[2]
        if location and (Path(location).parent / "integrations-paused").exists():
            stored.update(
                caldav=[],
                contact_accounts=[],
                immich_url="",
                immich_key="",
                albums=[],
                ha_url="",
                weather_enabled=False,
            )
    return {
        "contact_accounts": [],
        "birthdays_in_calendar": True,
        "birthday_notifications": True,
        "birthday_show_age": True,
        "birthday_notification_time": "07:00",
        "birthday_excluded": [],
        "ha_dashboard": "/lovelace/0",
        "brand_title": "samen",
        "brand_subtitle": "een plek voor ons allemaal",
        "brand_image": "",
        "weather_enabled": False,
        "weather_location": {"name": "Amsterdam", "latitude": 52.37, "longitude": 4.89},
        **stored,
        "version": row["version"],
    }


def entities(db, kind):
    return [
        {**json.loads(r["body"]), "id": r["id"], "version": r["version"]}
        for r in db.execute("SELECT * FROM entities WHERE kind=? ORDER BY rowid", (kind,))
    ]


class Database:
    """A database location owned by one application or test instance."""

    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)

    def connect(self):
        return connect(self.data_dir)

    def init(self):
        init(self.data_dir)
