"""One shared goal, funded and refunded through the personal points ledger."""

import hashlib
import json
import uuid
from functools import partial

from ..db import entities
from ..errors import DomainError
from ..validation import text_field
from .points import point_balances


def _active(db):
    return db.execute("SELECT * FROM savings_goals WHERE status='active'").fetchone()


def _contributions(db, goal_id):
    return db.execute(
        """SELECT payment.id, payment.member_id, -payment.amount AS amount,
                  payment.created_at, refund.id IS NOT NULL AS refunded
           FROM point_transactions payment
           LEFT JOIN point_transactions refund ON refund.reverses_id=payment.id
           WHERE payment.related_id=? AND payment.reason='savings-contribution'
           ORDER BY payment.rowid DESC""",
        (goal_id,),
    ).fetchall()


def _summary(goal, contributions):
    by_member = {}
    for payment in contributions:
        if not payment["refunded"]:
            member = payment["member_id"]
            by_member[member] = by_member.get(member, 0) + payment["amount"]
    total = sum(by_member.values())
    status = goal["status"]
    if status == "active":
        status = "reached" if total == goal["target"] else "saving"
    return dict(goal) | {"status": status, "total": total, "by_member": by_member}


def snapshot(db):
    goal = _active(db)
    return _summary(goal, _contributions(db, goal["id"])) if goal else None


def admin_view(database):
    with database.connect() as db:
        db.execute("BEGIN")
        goal = _active(db)
        payments = _contributions(db, goal["id"]) if goal else []
        history = db.execute(
            """SELECT * FROM savings_goals WHERE status != 'active'
               ORDER BY closed_at DESC, rowid DESC LIMIT 20"""
        ).fetchall()
        return {
            "goal": _summary(goal, payments) if goal else None,
            "contributions": [dict(row) for row in payments],
            "history": [_summary(row, _contributions(db, row["id"])) for row in history],
        }


def _write(database, body, goal_id, action, operation):
    payload = {"kind": "savings", "goal_id": goal_id, "action": action, **body.model_dump()}
    fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute("SELECT * FROM requests WHERE id=?", (body.request_id,)).fetchone()
        if previous:
            if previous["fingerprint"] != fingerprint:
                raise DomainError(409, "Verzoeknummer is al gebruikt.")
            return json.loads(previous["response"])
        goal = _active(db)
        if goal_id is not None and (not goal or goal["id"] != goal_id):
            raise DomainError(409, "Dit spaardoel is niet meer actief.")
        result = operation(db, goal)
        db.execute(
            "INSERT INTO requests VALUES (?,?,?)",
            (body.request_id, fingerprint, json.dumps(result)),
        )
        return result


def _save(body, db, goal):
    if (goal["version"] if goal else 0) != body.version:
        raise DomainError(409, "Het spaardoel is intussen gewijzigd.")
    title = text_field(body.model_dump(), "title", 80, required=True)
    icon = text_field(body.model_dump(), "icon", 12, required=True)
    if goal:
        goal_id = goal["id"]
        if body.target != goal["target"] and _contributions(db, goal_id):
            raise DomainError(409, "Na de eerste bijdrage staat het doelbedrag vast.")
        db.execute(
            "UPDATE savings_goals SET title=?, icon=?, target=?, version=version+1 WHERE id=?",
            (title, icon, body.target, goal_id),
        )
    else:
        goal_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO savings_goals VALUES (?,?,?,?, 'active', 1, NULL)",
            (goal_id, title, icon, body.target),
        )
    return {"id": goal_id}


def save(database, body, goal_id=None):
    return _write(database, body, goal_id, "save", partial(_save, body))


def _contribute(body, db, goal):
    member = next(
        (member for member in entities(db, "members") if member["id"] == body.member_id), None
    )
    if not member or member.get("role", "child") != "child":
        raise DomainError(422, "Kies een kinderprofiel.")
    remaining = goal["target"] - _summary(goal, _contributions(db, goal["id"]))["total"]
    if body.amount > remaining:
        raise DomainError(409, f"Er zijn nog {remaining} sterren nodig voor dit spaardoel.")
    if body.amount > point_balances(db)[body.member_id]["available"]:
        raise DomainError(409, "Je hebt niet genoeg beschikbare sterren.")
    payment_id = str(uuid.uuid4())
    db.execute(
        """INSERT INTO point_transactions (id,member_id,amount,reason,source_key,related_id)
           VALUES (?,?,?,'savings-contribution',?,?)""",
        (payment_id, body.member_id, -body.amount, f"savings:{body.request_id}", goal["id"]),
    )
    db.execute("UPDATE savings_goals SET version=version+1 WHERE id=?", (goal["id"],))
    return {"id": payment_id, "reached": body.amount == remaining}


def contribute(database, body, goal_id):
    return _write(database, body, goal_id, "contribute", partial(_contribute, body))


def _refund(db, goal_id, payment):
    db.execute(
        """INSERT INTO point_transactions
           (id,member_id,amount,reason,source_key,related_id,reverses_id)
           VALUES (?,?,?,'savings-refund',?,?,?)""",
        (
            str(uuid.uuid4()),
            payment["member_id"],
            payment["amount"],
            f"savings-refund:{payment['id']}",
            goal_id,
            payment["id"],
        ),
    )


def _decide(body, db, goal):
    if goal["version"] != body.version:
        raise DomainError(409, "Het spaardoel is intussen gewijzigd.")
    payments = _contributions(db, goal["id"])
    active_payments = [payment for payment in payments if not payment["refunded"]]
    if body.action == "refund":
        payment = next((p for p in active_payments if p["id"] == body.contribution_id), None)
        if not payment:
            raise DomainError(409, "Deze bijdrage is niet meer beschikbaar om terug te boeken.")
        _refund(db, goal["id"], payment)
        db.execute("UPDATE savings_goals SET version=version+1 WHERE id=?", (goal["id"],))
        return {"ok": True}

    summary = _summary(goal, payments)
    if body.action == "complete" and summary["status"] != "reached":
        raise DomainError(409, "Het spaardoel is nog niet bereikt.")
    status = "completed" if body.action == "complete" else "cancelled"
    if status == "cancelled":
        for payment in active_payments:
            _refund(db, goal["id"], payment)
    db.execute(
        """UPDATE savings_goals SET status=?, closed_at=CURRENT_TIMESTAMP,
           version=version+1 WHERE id=?""",
        (status, goal["id"]),
    )
    db.execute(
        "INSERT INTO history(kind,entity_id,body) VALUES ('savings-goals',?,?)",
        (goal["id"], json.dumps(summary | {"status": status})),
    )
    return {"ok": True}


def decide(database, body, goal_id):
    return _write(database, body, goal_id, "decide", partial(_decide, body))
