"""Word exercises must always have exactly one correct choice and valid assets."""

import random

import pytest

from app.games import words
from app.games.word_audio import recordings
from app.games.word_catalog import BEGIN_WORDS, PICTURES, RHYMES, SPELLING


def test_catalog_and_all_possible_questions():
    assert len(PICTURES) >= 100
    assert len(set(PICTURES.values())) == len(PICTURES)
    assert all("".join(parts) == word for word, parts in SPELLING.items())
    assert len({word for family in RHYMES for word in family}) == sum(map(len, RHYMES))
    clips = recordings()
    assert all(f"word-{word}" in clips for word in PICTURES)
    assert all(clips[f"sound-{onset}"] == f"[[{onset}]]" for onset in BEGIN_WORDS)
    for level, pool in (
        (1, words.BEGIN_BY_WORD),
        (2, words.RHYME_WORDS),
        (3, SPELLING),
        (4, SPELLING),
    ):
        for word in pool:
            q = words.question(random.Random(word), level, word)
            options = q["options"]
            if level == 1:
                assert [
                    option["word"] for option in options if option["word"].startswith(q["onset"])
                ] == [options[q["answer"]]["word"]]
            elif level == 2:
                assert [
                    option["word"]
                    for option in options
                    if option["word"] in words.RHYME_WORDS[word]
                ] == [options[q["answer"]]["word"]]
                assert options[q["answer"]]["word"] != word
            elif level == 3:
                assert len(set(options)) == 4
                assert options[q["answer"]] == q["parts"][q["missing"]]
            else:
                assert set(q["parts"]) <= set(options)
                assert len(options) == len(set(options))


@pytest.mark.parametrize("level", words.LEVELS)
def test_complete_ten_unique_exercises_with_hints_and_no_repeat(level):
    board = words.create([], level=level)
    previous = {q["word"] for q in board["questions"]}
    assert len(previous) == words.QUESTION_COUNT
    next_board = words.create([], level=level, previous_words=previous)
    assert previous.isdisjoint(q["word"] for q in next_board["questions"])
    public = words.view(board)
    assert "questions" not in public
    assert "answer" not in public["question"]
    assert "hint" not in public["question"]

    current = board["questions"][0]
    wrong = (words.correct_index(board, current) + 1) % len(current["options"])
    for value in (True, "0", -1, len(current["options"])):
        with pytest.raises(ValueError):
            words.play(board, value)
    assert not words.play(board, wrong)
    assert "hint" not in words.view(board)["question"]
    assert not words.play(board, wrong)
    assert words.view(board)["question"]["hint"] == words.correct_index(board, current)
    assert board["completed"] == 0
    while board["completed"] < words.QUESTION_COUNT:
        current = board["questions"][board["completed"]]
        finished = words.play(board, words.correct_index(board, current))
        assert board["mistakes"] == 0
        assert finished == (board["completed"] == words.QUESTION_COUNT)
    assert words.view(board)["question"] is None
    with pytest.raises(ValueError):
        words.play(board, 0)
