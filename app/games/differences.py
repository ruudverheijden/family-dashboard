"""Find differences in original illustrations, with persistent, validated hits."""

import random
import re

from .difference_scenes import SCENES

TITLE = "Zoek de verschillen"
DESCRIPTION = "Vind 5, 7 of 10 verschillen tussen twee vrolijke plaatjes."
ICON = "🔍"


def create(photos, *, count, previous_scene=None):
    if type(count) is not int or count not in (5, 7, 10):
        raise ValueError
    rng = random.SystemRandom()
    scene = rng.choice([key for key in SCENES if key != previous_scene])
    details = SCENES[scene]["details"]
    # Each illustration has seven easy, five medium and three small details.
    quotas = {5: (5, 0, 0), 7: (4, 3, 0), 10: (4, 4, 2)}[count]
    selected = []
    for pool, quota in zip((details[:7], details[7:12], details[12:]), quotas, strict=True):
        selected.extend(rng.sample(pool, quota))
    return {
        "scene": scene,
        "title": SCENES[scene]["title"],
        "details": selected,
        "found": [],
        "hints_left": 3,
        "hint": None,
        "feedback": "",
        "last": None,
    }


def play(board, value):
    if value == "hint":
        if not board["hints_left"]:
            raise ValueError
        remaining = [d["id"] for d in board["details"] if d["id"] not in board["found"]]
        if not remaining:
            raise ValueError
        board["hints_left"] -= 1
        board["hint"] = random.SystemRandom().choice(remaining)
        board["feedback"] = "hint"
        board["last"] = None
        return False

    match = re.fullmatch(r"(\d{1,4}):(\d{1,4})", value) if isinstance(value, str) else None
    if not match:
        raise ValueError
    x, y = map(int, match.groups())
    if not 0 <= x <= 1000 or not 0 <= y <= 1000:
        raise ValueError
    x, y = x / 10, y / 10
    board["hint"] = None
    board["last"] = [x, y]

    # Scale-independent touch margin. Select the nearest eligible centre;
    # clicking a previously found detail never awards a second hit.
    def distance(detail):
        rx, ry = max(4.5, detail["rx"] + 1.4), max(4.5, detail["ry"] + 1.4)
        return ((x - detail["x"]) / rx) ** 2 + ((y - detail["y"]) / ry) ** 2

    detail = min(board["details"], key=distance)
    if distance(detail) > 1:
        board["feedback"] = "mistake"
    elif detail["id"] in board["found"]:
        board["feedback"] = "repeat"
    else:
        board["found"].append(detail["id"])
        board["feedback"] = "correct"
    return len(board["found"]) == len(board["details"])


def view(board):
    return board
