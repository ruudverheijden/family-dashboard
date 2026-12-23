import pytest

from app.games import splits


@pytest.mark.parametrize("total", range(1, 21))
def test_split_tower_has_distinct_operands_and_is_solvable(total):
    board = splits.create([], total=total)
    numbers = board["numbers"]
    assert len(numbers) == min(6, total + 1)
    assert len(set(numbers)) == len(numbers)
    assert all(0 <= number <= total for number in numbers)
    assert board["answers"] == [None] * len(numbers)
    for index, number in enumerate(numbers):
        assert splits.play(board, f"{index}:{total - number}") == (index == len(numbers) - 1)
    assert board["answers"] == [total - number for number in numbers]


def test_wrong_answers_remain_editable_and_zero_counts_as_correct():
    board = {"total": 20, "numbers": [20, 8], "answers": [None, None]}
    assert not splits.play(board, "1:99")
    assert board["feedback"] == "mistake"
    assert board["last_row"] == 1
    assert board["answers"] == [None, None]
    assert not splits.play(board, "1:12")
    assert board["feedback"] == "correct"
    assert splits.play(board, "0:0")
    assert board["answers"] == [0, 12]
    with pytest.raises(ValueError):
        splits.play(board, "0:0")


@pytest.mark.parametrize(
    "value", [None, 0, True, "0:-1", "0:001", "0:100", "0:1.5", "6:1", "1:1", "0:１", "0:1\n"]
)
def test_invalid_moves_are_rejected(value):
    board = {"total": 1, "numbers": [1], "answers": [None]}
    with pytest.raises(ValueError):
        splits.play(board, value)
    assert board["answers"] == [None]
