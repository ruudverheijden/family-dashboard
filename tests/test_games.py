"""Isolated HTTP contracts for purchases, reservations and durable game sessions."""

import io
import json
import time
import uuid
import wave
from concurrent.futures import ThreadPoolExecutor
from struct import iter_unpack

import pytest
from test_app import client as isolated_client
from test_app import create

from app.games import orchestra
from app.games.difference_scenes import SCENES

client = isolated_client


def funded_member(client, points=30):
    member_id, response = create(client, "members", {"name": "Alex", "color": "#aa7755"})
    assert response.status_code == 200
    assert (
        client.post(
            "/api/admin/points/adjustments",
            json={
                "request_id": str(uuid.uuid4()),
                "member_id": member_id,
                "amount": points,
                "reason": "Test",
            },
        ).status_code
        == 200
    )
    return member_id


def buy(client, member_id, game="maze", **overrides):
    body = {
        "request_id": str(uuid.uuid4()),
        "member_id": member_id,
        "price": 5,
        "version": 0,
        **overrides,
    }
    return client.post(f"/api/games/{game}/sessions", json=body), body


def move(client, session, value=None, action="move", **overrides):
    return client.post(
        f"/api/game-sessions/{session['id']}/actions",
        json={
            "request_id": str(uuid.uuid4()),
            "version": session["version"],
            "action": action,
            "value": value,
            **overrides,
        },
    )


def test_atomic_purchase_retry_and_resume(client):
    member = funded_member(client)
    response, body = buy(client, member)
    assert response.status_code == 200
    session = response.json()
    assert client.get("/api/state").json()["balances"][member]["available"] == 25
    assert client.get("/api/state").json()["game_sessions"] == [session]
    assert buy(client, member)[0].status_code == 409
    updated = move(client, session, action="stop").json()
    repeated = client.post("/api/games/maze/sessions", json=body).json()
    assert repeated == updated
    assert repeated["status"] == "stopped"
    assert client.get("/api/state").json()["balances"][member]["available"] == 25
    assert client.post("/api/games/orchestra/sessions", json=body).status_code == 409
    assert move(client, updated, "left").status_code == 409


def test_simultaneous_purchases_charge_once(client):
    member = funded_member(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: buy(client, member)[0], range(2)))
    assert sorted(r.status_code for r in responses) == [200, 409]
    assert client.get("/api/state").json()["balances"][member]["available"] == 25


def test_reservations_and_insufficient_balance_are_protected(client):
    member = funded_member(client, 6)
    reward, _ = create(client, "rewards", {"title": "Film", "icon": "🎥", "price": 4})
    assert (
        client.post(
            "/api/reward-requests",
            json={"request_id": str(uuid.uuid4()), "member_id": member, "reward_id": reward},
        ).status_code
        == 200
    )
    assert buy(client, member)[0].status_code == 409
    assert client.get("/api/state").json()["balances"][member]["balance"] == 6
    assert buy(client, str(uuid.uuid4()))[0].status_code == 404


def test_price_auth_validation_conflict_and_purchase_snapshot(client):
    member = funded_member(client)
    client.cookies.clear()
    assert client.post("/api/admin/games/maze", json={"price": 9, "version": 0}).status_code == 401
    client.cookies.set("family_admin", "test-admin")
    for price in [0, -1, 1.5, True, 100001]:
        assert (
            client.post("/api/admin/games/maze", json={"price": price, "version": 0}).status_code
            == 422
        )
    assert client.post("/api/admin/games/maze", json={"price": 9, "version": 0}).status_code == 200
    assert client.post("/api/admin/games/maze", json={"price": 9, "version": 0}).status_code == 409
    assert buy(client, member)[0].status_code == 409
    response, _ = buy(client, member, price=9, version=1)
    assert response.status_code == 200
    assert response.json()["cost"] == 9
    assert client.get("/api/state").json()["balances"][member]["available"] == 21


def test_expiry_is_server_enforced_and_retry_does_not_restart(client):
    member = funded_member(client)
    response, body = buy(client, member)
    session = response.json()
    with client.app.state.runtime.database.connect() as db:
        db.execute("UPDATE game_sessions SET expires_at=?", (time.time() - 1,))
    assert move(client, session, "right").status_code == 409
    assert client.get(f"/api/game-sessions/{session['id']}").json()["status"] == "expired"
    assert client.get("/api/state").json()["game_sessions"] == []
    assert client.post("/api/games/maze/sessions", json=body).json()["status"] == "expired"
    assert buy(client, member)[0].status_code == 200


def test_action_deduplication_stale_versions_and_orchestra_completion(client):
    member = funded_member(client)
    response, body = buy(client, member, "orchestra")
    session = response.json()
    initial = session.copy()
    selected = session["board"]["animals"]
    assert len(set(selected)) == 4
    assert client.post("/api/games/orchestra/sessions", json=body).json() == session
    request_id = str(uuid.uuid4())
    session = move(client, session, session["board"]["sequence"][0], request_id=request_id).json()
    assert session["board"]["round"] == 2
    assert (
        move(client, initial, initial["board"]["sequence"][0], request_id=request_id).json()
        == session
    )
    assert move(client, initial, 0).status_code == 409
    assert move(client, session, True).status_code == 422
    assert move(client, session, 99).status_code == 422
    session = move(client, session, (session["board"]["sequence"][0] + 1) % 4).json()
    assert session["board"]["round"] == 2 and session["board"]["mistakes"] == 1
    assert session["board"]["feedback"] == "mistake"
    while session["status"] == "active":
        sequence = session["board"]["sequence"][:]
        for value in sequence:
            session = move(client, session, value).json()
            assert session["board"]["feedback"] == ""
            assert session["board"]["animals"] == selected
        assert client.get(f"/api/game-sessions/{session['id']}").json() == session
    assert session["status"] == "completed"
    assert buy(client, member, "orchestra")[0].status_code == 200


def test_orchestra_all_local_sounds_are_served_as_short_pcm_wav_files(client):
    for animal in (*orchestra.ANIMALS, "error"):
        response = client.get(f"/static/audio/orchestra/{animal}.wav")
        assert response.status_code == 200
        with wave.open(io.BytesIO(response.content)) as clip:
            assert (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) == (1, 2, 22050)
            assert 0.25 < clip.getnframes() / clip.getframerate() < 0.8
            samples = clip.readframes(clip.getnframes())
            peak = max(abs(sample) for (sample,) in iter_unpack("<h", samples)) / 32768
            assert 0.05 < peak < 0.7


def test_memory_requires_photos_hides_cards_and_completes_one_board(client):
    member = funded_member(client)
    assert buy(client, member, "memory")[0].status_code == 409
    photos = client.app.state.runtime.photos
    with photos.lock:
        photos.assets = {str(i): {"id": str(i), "album": "Fictieve foto’s"} for i in range(6)}
    response, _ = buy(client, member, "memory")
    session = response.json()
    assert session["board"]["cards"] == [None] * 12
    with client.app.state.runtime.database.connect() as db:
        cards = json.loads(
            db.execute("SELECT body FROM game_sessions WHERE id=?", (session["id"],)).fetchone()[0]
        )["cards"]
    pairs = [[i for i, card in enumerate(cards) if card == photo] for photo in set(cards)]
    for a, b in pairs:
        session = move(client, session, a).json()
        assert session["board"]["cards"][a] == cards[a]
        session = move(client, session, b).json()
    assert session["status"] == "completed"
    assert len(session["board"]["matched"]) == 12
    assert move(client, session, 0).status_code == 409
    assert client.get("/api/state").json()["balances"][member]["available"] == 25


@pytest.mark.parametrize("pairs", (6, 8, 10))
def test_memory_preflight_selection_purchase_and_new_photos(client, pairs):
    member = funded_member(client)
    photos = client.app.state.runtime.photos
    with photos.lock:
        photos.assets = {str(i): {"id": str(i)} for i in range(25)}

    def prepare(count):
        return client.get("/api/games/memory/photos", params={"member_id": member, "pairs": count})

    assert prepare(7).status_code == 422
    for invalid in (7, 9, 12, True, "8"):
        assert buy(client, member, "memory", memory_pairs=invalid)[0].status_code == 422
    assert buy(client, member, "maze", memory_pairs=pairs)[0].status_code == 422
    selected = prepare(pairs).json()["photo_ids"]
    assert len(set(selected)) == pairs
    for invalid_ids in ([selected[0]] * pairs, [*selected[:-1], "not-allowed"]):
        assert (
            buy(client, member, "memory", memory_pairs=pairs, memory_photo_ids=invalid_ids)[
                0
            ].status_code
            == 409
        )
    with photos.lock:
        removed = photos.assets.pop(selected[0])
    assert (
        buy(client, member, "memory", memory_pairs=pairs, memory_photo_ids=selected)[0].status_code
        == 409
    )
    assert client.get("/api/state").json()["balances"][member]["available"] == 30
    with photos.lock:
        photos.assets[removed["id"]] = removed
    response, body = buy(client, member, "memory", memory_pairs=pairs, memory_photo_ids=selected)
    assert response.status_code == 200
    session = response.json()
    assert session["board"]["cards"] == [None] * (2 * pairs)
    assert move(client, session, 2 * pairs).status_code == 422
    session = move(client, session, 2 * pairs - 1).json()
    assert session["board"]["cards"][-1] in selected
    assert client.get(f"/api/game-sessions/{session['id']}").json() == session
    assert client.post("/api/games/memory/sessions", json=body).json() == session
    with client.app.state.runtime.database.connect() as db:
        cards = json.loads(
            db.execute("SELECT body FROM game_sessions WHERE id=?", (session["id"],)).fetchone()[0]
        )["cards"]
    assert sorted(cards) == sorted(selected * 2)
    assert move(client, session, action="stop").json()["status"] == "stopped"
    # A stale preflight from another screen must not cause the same photos to repeat.
    assert (
        buy(client, member, "memory", memory_pairs=pairs, memory_photo_ids=selected)[0].status_code
        == 409
    )
    next_selection = prepare(pairs).json()["photo_ids"]
    assert not set(selected) & set(next_selection)
    response, _ = buy(client, member, "memory", memory_pairs=pairs, memory_photo_ids=next_selection)
    assert response.status_code == 200
    assert client.get("/api/state").json()["balances"][member]["available"] == 20


def test_memory_disallows_levels_without_enough_photos(client):
    member = funded_member(client)
    photos = client.app.state.runtime.photos
    with photos.lock:
        photos.assets = {str(i): {"id": str(i)} for i in range(6)}
    for pairs in (8, 10):
        assert (
            client.get(
                "/api/games/memory/photos", params={"member_id": member, "pairs": pairs}
            ).status_code
            == 409
        )
        assert buy(client, member, "memory", memory_pairs=pairs)[0].status_code == 409
    assert client.get("/api/state").json()["balances"][member]["available"] == 30


def test_maze_is_solvable_and_completion_ends_session(client):
    member = funded_member(client)
    session = buy(client, member)[0].json()
    grid = session["board"]["grid"]
    queue = [((1, 1), [])]
    visited = {(1, 1)}
    while queue:
        (x, y), path = queue.pop(0)
        if (x, y) == (7, 7):
            break
        for direction, (dx, dy) in {
            "up": (0, -1),
            "down": (0, 1),
            "left": (-1, 0),
            "right": (1, 0),
        }.items():
            target = x + dx, y + dy
            if target not in visited and not grid[target[1]][target[0]]:
                visited.add(target)
                queue.append((target, path + [direction]))
    else:
        pytest.fail("Maze has no route")
    for direction in path:
        session = move(client, session, direction).json()
    assert session["status"] == "completed"
    assert session["board"]["position"] == [7, 7]


def test_splits_purchase_without_total_prompts_dashboard_reload(client):
    member = funded_member(client)
    response, _ = buy(client, member, "splits")
    assert response.status_code == 422
    assert "Herlaad het dashboard" in response.json()["detail"]
    snapshot = client.get("/api/state").json()
    assert snapshot["balances"][member]["available"] == 30
    assert snapshot["game_sessions"] == []


def test_splits_purchase_validation_retry_and_completion(client):
    member = funded_member(client)
    for total in (None, 0, 21, True, 1.5, "10"):
        assert buy(client, member, "splits", total=total)[0].status_code == 422
    assert buy(client, member, "maze", total=10)[0].status_code == 422
    assert client.get("/api/state").json()["balances"][member]["available"] == 30
    response, body = buy(client, member, "splits", total=1)
    assert response.status_code == 200
    session = response.json()
    initial = session
    assert session["board"]["total"] == 1
    assert len(session["board"]["numbers"]) == 2
    assert client.post("/api/games/splits/sessions", json=body).json() == session
    assert client.post("/api/games/splits/sessions", json={**body, "total": 2}).status_code == 409
    row = session["board"]["numbers"].index(1)
    wrong = move(client, session, f"{row}:1").json()
    assert wrong["board"]["feedback"] == "mistake"
    assert wrong["board"]["answers"] == [None, None]
    request_id = str(uuid.uuid4())
    session = move(client, wrong, f"{row}:0", request_id=request_id).json()
    assert session["board"]["answers"][row] == 0
    assert move(client, wrong, f"{row}:0", request_id=request_id).json() == session
    assert move(client, wrong, f"{row}:0").status_code == 409
    assert move(client, session, f"{row}:0").status_code == 422
    assert client.get(f"/api/game-sessions/{session['id']}").json() == session
    assert session["expires_at"] == initial["expires_at"]
    session = move(client, session, f"{1 - row}:1").json()
    assert session["status"] == "completed"
    assert client.post("/api/games/splits/sessions", json=body).json() == session
    assert client.get("/api/state").json()["balances"][member]["available"] == 25


def test_differences_validated_purchase_hint_resume_and_next_scene(client):
    member = funded_member(client)
    for count in (None, 4, 6, 8, 11, True, "5"):
        assert buy(client, member, "differences", difference_count=count)[0].status_code == 422
    assert buy(client, member, "maze", difference_count=5)[0].status_code == 422
    assert client.get("/api/state").json()["balances"][member]["available"] == 30
    response, body = buy(client, member, "differences", difference_count=7)
    assert response.status_code == 200
    initial = response.json()
    assert len(initial["board"]["details"]) == 7
    for scene in SCENES:
        asset = client.get(f"/static/images/differences/{scene}.jpg")
        assert asset.status_code == 200
        assert asset.headers["content-type"] == "image/jpeg"
        assert asset.content.startswith(b"\xff\xd8")

    request_id = str(uuid.uuid4())
    session = move(client, initial, "hint", request_id=request_id).json()
    assert session["board"]["hints_left"] == 2
    assert session["board"]["found"] == []
    assert move(client, initial, "hint", request_id=request_id).json() == session
    assert client.post("/api/games/differences/sessions", json=body).json() == session
    assert session["expires_at"] == initial["expires_at"]
    assert client.get(f"/api/game-sessions/{session['id']}").json() == session
    assert move(client, initial, "0:0").status_code == 409
    session = move(client, session, "0:0").json()
    assert session["board"]["feedback"] == "mistake"
    for detail in initial["board"]["details"]:
        value = f"{round(detail['x'] * 10)}:{round(detail['y'] * 10)}"
        session = move(client, session, value).json()
    assert session["status"] == "completed"
    assert len(session["board"]["found"]) == 7
    assert client.get("/api/state").json()["balances"][member]["available"] == 25
    next_session = buy(client, member, "differences", difference_count=5)[0].json()
    assert next_session["board"]["scene"] != initial["board"]["scene"]


def test_word_game_purchase_without_clock_and_durable_progress(client):
    from app.games import words

    member = funded_member(client)
    for level in (None, 0, 5, True, "2", 2.5):
        assert buy(client, member, "words", word_level=level)[0].status_code == 422
    assert buy(client, member, "maze", word_level=1)[0].status_code == 422
    assert client.get("/api/state").json()["balances"][member]["available"] == 30
    response, body = buy(client, member, "words", word_level=4)
    assert response.status_code == 200
    session = response.json()
    assert session["expires_at"] is None
    assert client.get("/api/state").json()["game_sessions"] == [session]
    assert buy(client, member)[0].status_code == 409
    assert client.post("/api/games/words/sessions", json=body).json() == session
    assert (
        client.post("/api/games/words/sessions", json={**body, "word_level": 3}).status_code == 409
    )

    def stored():
        with client.app.state.runtime.database.connect() as db:
            return json.loads(
                db.execute(
                    "SELECT body FROM game_sessions WHERE id=?", (session["id"],)
                ).fetchone()[0]
            )

    board = stored()
    q = board["questions"][0]
    answer = words.correct_index(board, q)
    wrong = (answer + 1) % len(q["options"])
    session = move(client, session, wrong).json()
    request = str(uuid.uuid4())
    initial = session
    session = move(client, session, wrong, request_id=request).json()
    assert session["board"]["question"]["hint"] == answer
    assert move(client, initial, wrong, request_id=request).json() == session
    assert session["board"]["mistakes"] == 2
    assert move(client, initial, answer).status_code == 409
    while session["status"] == "active":
        board = stored()
        current = board["questions"][board["completed"]]
        session = move(client, session, words.correct_index(board, current)).json()
        assert client.get(f"/api/game-sessions/{session['id']}").json() == session
    assert session["board"]["completed"] == 10
    assert session["status"] == "completed"
    assert client.get("/api/state").json()["balances"][member]["available"] == 25
    next_session = buy(client, member, "words", word_level=2)[0].json()
    assert next_session["board"]["level"] == 2
    assert move(client, next_session, action="stop").json()["status"] == "stopped"
    assert client.get("/api/state").json()["game_sessions"] == []
