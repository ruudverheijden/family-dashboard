import random

from app.games import orchestra


def test_new_games_sample_four_distinct_animals_from_the_eight_animal_pool(monkeypatch):
    # A seeded sampler exercises the real selection without probabilistic assertions.
    sampler = random.Random(42)
    monkeypatch.setattr(orchestra.secrets, "SystemRandom", lambda: sampler)
    boards = [orchestra.create([]) for _ in range(20)]
    selections = [tuple(board["animals"]) for board in boards]
    assert all(len(set(selection)) == 4 for selection in selections)
    assert len(set(map(frozenset, selections))) > 1
    assert {animal for selection in selections for animal in selection} == set(orchestra.ANIMALS)
    assert len(orchestra.ANIMALS) == 8
    for board in boards:
        assert len(board["sequence"]) == 6
        assert all(0 <= value < len(board["animals"]) for value in board["sequence"])


def test_animal_selection_and_progress_are_stable_across_rounds_and_mistakes():
    board = orchestra.create([])
    selected = board["animals"][:]
    sequence = board["sequence"]
    assert orchestra.view(board)["animals"] == selected
    assert not orchestra.play(board, sequence[0])
    assert board["round"] == 2
    assert board["input"] == []
    assert not orchestra.play(board, sequence[0])
    assert orchestra.view(board)["input"] == sequence[:1]
    assert not orchestra.play(board, (sequence[1] + 1) % 4)
    assert orchestra.view(board)["input"] == []
    assert board["round"] == 2
    assert orchestra.view(board)["animals"] == selected


def test_existing_games_keep_the_original_animals_and_moves():
    board = {
        "sequence": [3, 0, 1, 2, 0, 1],
        "round": 1,
        "input": [],
        "mistakes": 0,
    }
    assert orchestra.view(board)["animals"] == ["frog", "cat", "dog", "chick"]
    assert not orchestra.play(board, 3)
    assert orchestra.view(board)["animals"] == ["frog", "cat", "dog", "chick"]
    assert orchestra.view(board)["sequence"] == [3, 0]
    assert "animals" not in board
