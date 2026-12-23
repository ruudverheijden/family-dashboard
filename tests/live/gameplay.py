"""Play complete games using only information exposed to normal clients."""

from collections import defaultdict, deque
from uuid import uuid4


def move(api, session, value):
    response = api.post(
        f"/api/game-sessions/{session['id']}/actions",
        json={
            "request_id": str(uuid4()),
            "action": "move",
            "version": session["version"],
            "value": value,
        },
    )
    assert response.is_success
    return response.json()


def finish_orchestra(api, session):
    while session["status"] == "active":
        for animal in session["board"]["sequence"]:
            session = move(api, session, animal)
    assert session["status"] == "completed"


def finish_maze(api, session):
    grid = session["board"]["grid"]
    queue = deque([((1, 1), [])])
    seen = {(1, 1)}
    while queue:
        (x, y), path = queue.popleft()
        if (x, y) == (7, 7):
            for direction in path:
                session = move(api, session, direction)
            assert session["status"] == "completed"
            return
        for direction, dx, dy in (("right", 1, 0), ("left", -1, 0), ("up", 0, -1), ("down", 0, 1)):
            target = x + dx, y + dy
            if target not in seen and not grid[target[1]][target[0]]:
                seen.add(target)
                queue.append((target, path + [direction]))
    raise AssertionError("Maze has no route to the goal")


def finish_memory(api, session):
    known = {}
    for index in range(12):
        if index not in known:
            session = move(api, session, index)
            known.update({i: photo for i, photo in enumerate(session["board"]["cards"]) if photo})
    pairs = defaultdict(list)
    for index, photo in known.items():
        pairs[photo].append(index)
    assert len(pairs) == 6
    for a, b in pairs.values():
        if a in session["board"]["matched"]:
            continue
        opened = session["board"]["open"]
        order = [b, a] if len(opened) == 2 and a in opened else [a, b]
        for index in order:
            if index not in session["board"]["open"] and index not in session["board"]["matched"]:
                session = move(api, session, index)
    assert session["status"] == "completed"


def finish_splits(api, session):
    for row, number in enumerate(session["board"]["numbers"]):
        session = move(api, session, f"{row}:{session['board']['total'] - number}")
    assert session["status"] == "completed"
