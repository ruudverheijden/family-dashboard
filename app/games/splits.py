"""One split tower with unique, shuffled operands and server-checked answers."""

import random
import re

TITLE = "Splitspalen"
DESCRIPTION = "Oefen het splitsen van getallen van 1 tot 20. Vul de ontbrekende getallen in."
ICON = "🔢"


def create(photos, *, total):
    if type(total) is not int or not 1 <= total <= 20:
        raise ValueError
    numbers = random.SystemRandom().sample(range(total + 1), min(6, total + 1))
    return {
        "total": total,
        "numbers": numbers,
        "answers": [None] * len(numbers),
        "last_row": None,
        "feedback": "",
    }


def play(board, value):
    # The existing scalar move envelope carries a row index and a decimal answer.
    match = re.fullmatch(r"([0-5]):([0-9]|[1-9][0-9])", value) if isinstance(value, str) else None
    if not match:
        raise ValueError
    row, answer = map(int, match.groups())
    if row >= len(board["numbers"]) or board["answers"][row] is not None:
        raise ValueError
    board["last_row"] = row
    if board["numbers"][row] + answer != board["total"]:
        board["feedback"] = "mistake"
        return False
    board["answers"][row] = answer
    board["feedback"] = "correct"
    return all(answer is not None for answer in board["answers"])


def view(board):
    return board
