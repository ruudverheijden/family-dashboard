"""Persist actual user actions in an empty app through public HTTP APIs."""

from uuid import uuid4

from gameplay import finish_maze, finish_orchestra, finish_splits
from playwright.sync_api import expect


def post(api, path, body):
    response = api.post(path, json={"request_id": str(uuid4()), **body})
    assert response.is_success, f"Action failed at {path}: HTTP {response.status_code}"
    return response.json()


def entity(api, kind, body, *, identity=None, version=0):
    identity = identity or str(uuid4())
    post(api, "/api/entities/" + kind, {"id": identity, "version": version, "body": body})
    return identity


def test_local_features_without_replaced_data(live_page, live_app):
    """Tasks, routines, ledger, rewards, savings, games and groceries use real storage."""
    api, _, _ = live_app
    member = entity(api, "members", {"name": "Acceptatie", "color": "#aa7755"})
    today = api.get("/api/state").json()["day"]
    planning = {"date": today, "members": [member], "points": 5}
    entity(
        api, "tasks", planning | {"title": "Tafel dekken", "repeat": "daily", "mode": "individual"}
    )
    entity(api, "routines", planning | {"title": "Avond", "steps": [{"text": "Tanden poetsen"}]})
    state = api.get("/api/state").json()
    assert len(state["runs"]) == 2
    for run in state["runs"]:
        entity(api, "runs", {"done": [0]}, identity=run["id"], version=run["version"])
    state = api.get("/api/state").json()
    assert state["balances"][member]["available"] == 10
    reward = entity(api, "rewards", {"title": "Samen lezen", "price": 2})
    requested = post(api, "/api/reward-requests", {"member_id": member, "reward_id": reward})
    post(api, f"/api/admin/reward-requests/{requested['id']}/decision", {"action": "approve"})
    post(
        api, "/api/admin/savings-goals", {"version": 0, "title": "Uitje", "icon": "⭐", "target": 1}
    )
    goal = api.get("/api/admin/savings-goals").json()["goal"]
    post(api, f"/api/savings-goals/{goal['id']}/contributions", {"member_id": member, "amount": 1})
    goal = api.get("/api/admin/savings-goals").json()["goal"]
    post(
        api,
        f"/api/admin/savings-goals/{goal['id']}/decision",
        {"version": goal["version"], "action": "complete"},
    )
    for game in api.get("/api/state").json()["games"]:
        if game["id"] == "memory":
            continue  # Memory is exercised with real Immich photos in test_integrations.py.
        post(api, "/api/admin/points/adjustments", {"member_id": member, "amount": 10})
        session = post(
            api,
            f"/api/games/{game['id']}/sessions",
            {
                "member_id": member,
                "price": game["price"],
                "version": game["version"],
                **({"total": 20} if game["id"] == "splits" else {}),
                **({"difference_count": 5} if game["id"] == "differences" else {}),
                **({"word_level": 4} if game["id"] == "words" else {}),
            },
        )
        if game["id"] == "maze":
            finish_maze(api, session)
        elif game["id"] == "splits":
            finish_splits(api, session)
        elif game["id"] == "differences":
            for detail in session["board"]["details"]:
                session = post(
                    api,
                    f"/api/game-sessions/{session['id']}/actions",
                    {
                        "version": session["version"],
                        "action": "move",
                        "value": f"{round(detail['x'] * 10)}:{round(detail['y'] * 10)}",
                    },
                )
            assert session["status"] == "completed"
        elif game["id"] == "words":
            from app.games.word_catalog import SPELLING

            while session["status"] == "active":
                q = session["board"]["question"]
                answer = SPELLING[q["picture"]["word"]][q["active_slot"]]
                session = post(
                    api,
                    f"/api/game-sessions/{session['id']}/actions",
                    {
                        "version": session["version"],
                        "action": "move",
                        "value": q["options"].index(answer),
                    },
                )
            assert session["status"] == "completed"
        else:
            finish_orchestra(api, session)
    grocery = entity(api, "groceries", {"name": "Melk"})
    entity(api, "groceries", {"name": "Melk", "done": True}, identity=grocery, version=1)
    assert api.get("/api/history").json()
    page = live_page
    page.get_by_role("button", name="Sluiten", exact=True).click()
    page.reload()
    page.get_by_role("navigation", name="Hoofdnavigatie").get_by_role(
        "button", name="Boodschappen", exact=True
    ).click()
    expect(page.get_by_text("Melk", exact=True)).to_be_visible()
