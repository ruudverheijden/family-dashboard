import random
from collections import Counter

import pytest

from app.games import memory


def photos(count):
    return [{"id": f"photo-{i:02}"} for i in range(count)]


@pytest.mark.parametrize("pairs", memory.PAIR_COUNTS)
def test_memory_board_size_hidden_cards_and_completion(pairs):
    board = memory.create(photos(30), pairs=pairs)
    assert len(board["cards"]) == pairs * 2
    counts = Counter(board["cards"])
    assert len(counts) == pairs and set(counts.values()) == {2}
    assert memory.view(board)["cards"] == [None] * (pairs * 2)
    for bad in (-1, pairs * 2, True, "0"):
        with pytest.raises(ValueError):
            memory.play(board, bad)
    for i, photo in enumerate(counts):
        a, b = [index for index, card in enumerate(board["cards"]) if card == photo]
        assert not memory.play(board, a)
        assert memory.play(board, b) == (i == pairs - 1)
    assert len(board["matched"]) == pairs * 2


def test_selection_samples_all_photos_and_prefers_new_ones(monkeypatch):
    monkeypatch.setattr(memory.random, "SystemRandom", lambda: random.Random(42))
    available = photos(20)
    first = memory.select_photos(available, 6)
    assert set(first) != {p["id"] for p in available[:6]}
    second = memory.select_photos(available, 10, first)
    assert not set(first) & set(second)
    # With a small album, use every new photo and only reuse what is necessary.
    small = photos(8)
    previous = [p["id"] for p in small[:6]]
    next_selection = memory.select_photos(small, 6, previous)
    assert len(set(next_selection)) == 6
    assert len(set(next_selection) & set(previous)) == 4
    assert len(memory.select_photos(photos(6), 6, previous)) == 6
    with pytest.raises(ValueError):
        memory.select_photos(small, 10)
