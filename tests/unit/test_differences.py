import pytest

from app.games import differences
from app.games.difference_scenes import SCENES


def coordinate(detail):
    return f"{round(detail['x'] * 10)}:{round(detail['y'] * 10)}"


@pytest.mark.parametrize("count", [5, 7, 10])
def test_random_selection_and_unique_hits(count):
    previous = None
    scenes = set()
    for _ in range(40):
        board = differences.create([], count=count, previous_scene=previous)
        assert board["scene"] != previous
        previous = board["scene"]
        scenes.add(previous)
        assert len({d["id"] for d in board["details"]}) == count
        first, *rest = board["details"]
        assert not differences.play(board, coordinate(first))
        assert not differences.play(board, coordinate(first))
        assert board["feedback"] == "repeat"
        assert board["found"] == [first["id"]]
        for detail in rest:
            complete = differences.play(board, coordinate(detail))
        assert complete
        assert len(board["found"]) == count
    assert len(scenes) > 1


def test_wrong_tap_and_three_hints_do_not_count_as_hits():
    board = differences.create([], count=5)
    assert not differences.play(board, "0:0")
    assert board["feedback"] == "mistake"
    assert board["found"] == []
    for expected in [2, 1, 0]:
        assert not differences.play(board, "hint")
        assert board["hints_left"] == expected
        assert board["hint"] in {d["id"] for d in board["details"]}
        assert not board["found"]
    with pytest.raises(ValueError):
        differences.play(board, "hint")
    for value in [None, True, 12, "1001:0", "-1:1", "1.5:0", "bogus"]:
        with pytest.raises(ValueError):
            differences.play(board, value)


def test_all_scene_catalog_entries_have_fifteen_valid_details():
    assert set(SCENES) == {
        "bakery",
        "balloons",
        "beach",
        "camping",
        "castle",
        "dinos",
        "farm",
        "garden",
        "market",
        "music",
        "ocean",
        "pirates",
        "robots",
        "safari",
        "snow",
        "space",
        "train",
        "unicorn",
    }
    for scene in SCENES.values():
        assert len(scene["details"]) == 15
        assert [d["id"] for d in scene["details"]] == list(range(15))
        for detail in scene["details"]:
            assert 0 < detail["x"] < 100 and 0 < detail["y"] < 100
            assert 0 < detail["rx"] < 25 and 0 < detail["ry"] < 25


def test_every_detail_center_is_playable_in_either_order():
    for scene in SCENES.values():
        for details in (scene["details"], list(reversed(scene["details"]))):
            board = {"details": details, "found": [], "hint": None, "feedback": "", "last": None}
            for index, detail in enumerate(details):
                assert differences.play(board, coordinate(detail)) == (index == len(details) - 1)
                assert board["found"][-1] == detail["id"]


def test_added_shapes_have_their_own_location():
    # A spot or decoration should not be entirely inside another detail:
    # children must be able to recognise it as a separate difference.
    for name, scene in SCENES.items():
        for stamp in (d for d in scene["details"] if d["kind"] == "stamp"):
            for other in scene["details"]:
                if stamp is other:
                    continue
                assert (
                    abs(stamp["x"] - other["x"]) + 0.83 * stamp["rx"] > other["rx"] + 0.3
                    or abs(stamp["y"] - other["y"]) + 0.83 * stamp["ry"] > other["ry"] + 0.3
                ), (name, stamp["id"], other["id"])
