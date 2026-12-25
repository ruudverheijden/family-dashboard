"""Atomic game purchases, versioned actions and persistent, expiring sessions."""

import hashlib
import json
import time
import uuid

from ..db import entities
from ..errors import DomainError
from ..games import GAMES, SESSION_SECONDS, memory, words
from .points import point_balances


def catalog(db):
    saved = {r["id"]: dict(r) for r in db.execute("SELECT * FROM game_settings")}
    return [
        dict(
            id=key,
            title=engine.TITLE,
            description=engine.DESCRIPTION,
            icon=engine.ICON,
            price=saved.get(key, {}).get("price", 5),
            version=saved.get(key, {}).get("version", 0),
        )
        for key, engine in GAMES.items()
    ]


def configure(game_id, body, database):
    if game_id not in GAMES:
        raise DomainError(404, "Spel niet gevonden.")
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        current = next(g for g in catalog(db) if g["id"] == game_id)
        if body.version != current["version"]:
            raise DomainError(409, "De spelprijs is inmiddels gewijzigd. Open Beheer opnieuw.")
        db.execute(
            "INSERT OR REPLACE INTO game_settings VALUES (?,?,?)",
            (game_id, body.price, body.version + 1),
        )
    return {"ok": True}


def public(row):
    result = {k: row[k] for k in ("id", "game_id", "member_id", "cost", "expires_at", "version")}
    # An untimed game uses 0 in the existing NOT NULL column and null in the API.
    if row["game_id"] == "words" and row["expires_at"] == 0:
        result["expires_at"] = None
    result["status"] = (
        "expired"
        if row["status"] == "active"
        and result["expires_at"] is not None
        and result["expires_at"] <= time.time()
        else row["status"]
    )
    result["board"] = GAMES[row["game_id"]].view(json.loads(row["body"]))
    return result


def active_sessions(db):
    return [
        public(r)
        for r in db.execute(
            "SELECT * FROM game_sessions WHERE status='active' "
            "AND (expires_at>? OR (game_id='words' AND expires_at=0))",
            (time.time(),),
        )
    ]


def previous_request(db, request_id, payload):
    fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    previous = db.execute("SELECT * FROM requests WHERE id=?", (request_id,)).fetchone()
    if previous and previous["fingerprint"] != fingerprint:
        raise DomainError(409, "Verzoeknummer is al gebruikt.")
    return fingerprint, json.loads(previous["response"]) if previous else None


def record(db, request_id, fingerprint, result):
    db.execute("INSERT INTO requests VALUES (?,?,?)", (request_id, fingerprint, json.dumps(result)))
    return result


def previous_memory_cards(db, member_id):
    previous = db.execute(
        "SELECT body FROM game_sessions WHERE member_id=? AND game_id='memory' "
        "ORDER BY rowid DESC LIMIT 1",
        (member_id,),
    ).fetchone()
    return json.loads(previous["body"])["cards"] if previous else []


def memory_options(pairs, available_photos):
    if pairs not in memory.PAIR_COUNTS:
        raise DomainError(422, "Kies 6, 8 of 10 fotoparen.")
    if len(available_photos) < pairs:
        raise DomainError(409, f"Selecteer eerst een Immich-album met minstens {pairs} foto’s.")


def prepare_memory(member_id, pairs, database, photos):
    available_photos = photos.snapshot()
    memory_options(pairs, available_photos)
    with database.connect() as db:
        if not any(m["id"] == member_id for m in entities(db, "members")):
            raise DomainError(404, "Gezinslid niet gevonden.")
        return {
            "photo_ids": memory.select_photos(
                available_photos, pairs, previous_memory_cards(db, member_id)
            )
        }


def purchase(game_id, body, database, photos):
    if game_id not in GAMES:
        raise DomainError(404, "Spel niet gevonden.")
    if game_id == "splits" and body.total is None:
        raise DomainError(422, "Herlaad het dashboard en open Splitspalen opnieuw.")
    if game_id != "splits" and body.total is not None:
        raise DomainError(422, "Een splitsgetal is alleen voor Splitspalen.")
    if game_id == "differences" and body.difference_count not in (5, 7, 10):
        raise DomainError(422, "Kies 5, 7 of 10 verschillen.")
    if game_id != "differences" and body.difference_count is not None:
        raise DomainError(422, "Dit aantal verschillen is alleen voor Zoek de verschillen.")
    if game_id == "words" and body.word_level not in words.LEVELS:
        raise DomainError(422, "Kies een niveau van Woordenpret.")
    if game_id != "words" and body.word_level is not None:
        raise DomainError(422, "Dit niveau is alleen voor Woordenpret.")
    if game_id != "memory" and (body.memory_pairs is not None or body.memory_photo_ids is not None):
        raise DomainError(422, "Deze fotokeuze is alleen voor Foto-memory.")
    pairs = body.memory_pairs if body.memory_pairs is not None else 6
    if game_id == "memory" and pairs not in memory.PAIR_COUNTS:
        raise DomainError(422, "Kies 6, 8 of 10 fotoparen.")
    # Snapshot before the transaction: preserve photo-lock/database lock order.
    available_photos = photos.snapshot() if game_id == "memory" else []
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        fingerprint, previous = previous_request(
            db,
            body.request_id,
            {"kind": "game-purchase", "game": game_id, **body.model_dump(exclude_none=True)},
        )
        if previous:
            # Re-read current state: retrying a purchase never resets its board or timer.
            return public(
                db.execute("SELECT * FROM game_sessions WHERE id=?", (previous["id"],)).fetchone()
            )
        if not any(m["id"] == body.member_id for m in entities(db, "members")):
            raise DomainError(404, "Gezinslid niet gevonden.")
        if any(s["member_id"] == body.member_id for s in active_sessions(db)):
            raise DomainError(409, "Rond eerst je lopende spelsessie af.")
        game = next(g for g in catalog(db) if g["id"] == game_id)
        if body.price != game["price"] or body.version != game["version"]:
            raise DomainError(409, "De spelprijs is gewijzigd. Kies het spel opnieuw.")
        if game_id == "memory":
            memory_options(pairs, available_photos)
        if point_balances(db)[body.member_id]["available"] < game["price"]:
            raise DomainError(409, "Je hebt nog niet genoeg beschikbare punten.")
        if game_id == "memory":
            try:
                board = memory.create(
                    available_photos,
                    pairs=pairs,
                    previous_cards=previous_memory_cards(db, body.member_id),
                    photo_ids=body.memory_photo_ids,
                )
            except ValueError:
                raise DomainError(409, "De fotoselectie is gewijzigd. Kies het spel opnieuw.")
        elif game_id == "differences":
            previous_scene = db.execute(
                "SELECT body FROM game_sessions WHERE member_id=? AND game_id=? "
                "ORDER BY rowid DESC LIMIT 1",
                (body.member_id, game_id),
            ).fetchone()
            board = GAMES[game_id].create(
                available_photos,
                count=body.difference_count,
                previous_scene=json.loads(previous_scene["body"])["scene"]
                if previous_scene
                else None,
            )
        elif game_id == "words":
            previous_board = db.execute(
                "SELECT body FROM game_sessions WHERE member_id=? AND game_id=? "
                "ORDER BY rowid DESC LIMIT 1",
                (body.member_id, game_id),
            ).fetchone()
            previous_words = (
                [q["word"] for q in json.loads(previous_board["body"])["questions"]]
                if previous_board
                else []
            )
            board = words.create([], level=body.word_level, previous_words=previous_words)
        elif body.total is not None:
            board = GAMES[game_id].create(available_photos, total=body.total)
        else:
            board = GAMES[game_id].create(available_photos)
        session_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO game_sessions VALUES (?,?,?,?,?,?,?,?)",
            (
                session_id,
                game_id,
                body.member_id,
                game["price"],
                0 if game_id == "words" else time.time() + SESSION_SECONDS,
                "active",
                1,
                json.dumps(board),
            ),
        )
        db.execute(
            "INSERT INTO point_transactions (id,member_id,amount,reason,source_key,related_id) VALUES (?,?,?,?,?,?)",
            (
                str(uuid.uuid4()),
                body.member_id,
                -game["price"],
                "game-purchase",
                f"game:{session_id}",
                session_id,
            ),
        )
        db.execute(
            "INSERT INTO history(kind,entity_id,body) VALUES (?,?,?)",
            (
                "games",
                session_id,
                json.dumps(
                    {"game_id": game_id, "member_id": body.member_id, "cost": game["price"]}
                ),
            ),
        )
        result = public(
            db.execute("SELECT * FROM game_sessions WHERE id=?", (session_id,)).fetchone()
        )
        return record(db, body.request_id, fingerprint, result)


def get_session(session_id, database):
    with database.connect() as db:
        row = db.execute("SELECT * FROM game_sessions WHERE id=?", (session_id,)).fetchone()
        if not row:
            raise DomainError(404, "Spelsessie niet gevonden.")
        return public(row)


def play(session_id, body, database):
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        fingerprint, previous = previous_request(
            db, body.request_id, {"kind": "game-action", "session": session_id, **body.model_dump()}
        )
        if previous:
            return public(
                db.execute("SELECT * FROM game_sessions WHERE id=?", (session_id,)).fetchone()
            )
        row = db.execute("SELECT * FROM game_sessions WHERE id=?", (session_id,)).fetchone()
        if not row:
            raise DomainError(404, "Spelsessie niet gevonden.")
        if public(row)["status"] != "active":
            raise DomainError(409, "Deze spelsessie is afgelopen.")
        if body.version != row["version"]:
            raise DomainError(409, "De spelsessie is op een ander scherm gewijzigd.")
        board = json.loads(row["body"])
        status = "stopped" if body.action == "stop" else "active"
        if body.action != "stop":
            if body.action != "move":
                raise DomainError(422, "Ongeldige spelactie.")
            try:
                if GAMES[row["game_id"]].play(board, body.value):
                    status = "completed"
            except ValueError:
                raise DomainError(422, "Deze zet is niet mogelijk.")
        db.execute(
            "UPDATE game_sessions SET body=?,status=?,version=version+1 WHERE id=?",
            (json.dumps(board), status, session_id),
        )
        result = public(
            db.execute("SELECT * FROM game_sessions WHERE id=?", (session_id,)).fetchone()
        )
        return record(db, body.request_id, fingerprint, result)
