"""One board of photo pairs; hidden cards stay on the server."""

import random

TITLE = "Foto-memory"
DESCRIPTION = "Zoek 6, 8 of 10 fotoparen. Eén bord, maximaal 3 minuten."
ICON = "🃏"
PAIR_COUNTS = (6, 8, 10)


def select_photos(photos, pairs, previous_cards=()):
    available = {p["id"] for p in photos}
    if type(pairs) is not int or pairs not in PAIR_COUNTS or len(available) < pairs:
        raise ValueError
    previous = set(previous_cards)
    fresh = sorted(available - previous)
    rng = random.SystemRandom()
    selected = rng.sample(fresh, min(pairs, len(fresh)))
    selected += rng.sample(sorted(available & previous), pairs - len(selected))
    return selected


def create(photos, *, pairs=6, previous_cards=(), photo_ids=None):
    if photo_ids is None:
        photo_ids = select_photos(photos, pairs, previous_cards)
    else:
        available = {p["id"] for p in photos}
        selected = set(photo_ids)
        fresh = available - set(previous_cards)
        if (
            type(pairs) is not int
            or pairs not in PAIR_COUNTS
            or len(photo_ids) != pairs
            or len(selected) != pairs
            or not selected <= available
            or len(selected & fresh) != min(pairs, len(fresh))
        ):
            raise ValueError
    cards = photo_ids * 2
    random.SystemRandom().shuffle(cards)
    return {"cards": cards, "open": [], "matched": [], "moves": 0}


def play(board, value):
    if type(value) is not int or not 0 <= value < len(board["cards"]):
        raise ValueError
    if value in board["matched"] or value in board["open"]:
        raise ValueError
    if len(board["open"]) == 2:
        board["open"] = []
    board["open"].append(value)
    if len(board["open"]) == 2:
        board["moves"] += 1
        a, b = board["open"]
        if board["cards"][a] == board["cards"][b]:
            board["matched"].extend([a, b])
            board["open"] = []
    return len(board["matched"]) == len(board["cards"])


def view(board):
    visible = board["open"] + board["matched"]
    return {
        **board,
        "cards": [card if i in visible else None for i, card in enumerate(board["cards"])],
    }
