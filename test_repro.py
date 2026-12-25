"""A cancelled job must not leave its task waiting: one case for each row of the table in TASK.md."""
import board
from standins import JOB, NOW, cancel_message, play


def made(k):
    assert (k.x["stage"], k.moves, k.helpers, k.x["facts"].get("brief")) == (
        "making", [("making", "board_cancelled")], [("maker", "Brief of t1.")], "Brief of t1."), vars(k)


def test_row1_nothing_in_out():
    made(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 60}))
    made(play({"state": "cancelled", "winner": None}))


def test_row2_only_other_messages_in_out():
    other_type = cancel_message()
    other_type["data"]["type"] = "note"
    made(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 60},
              out=[cancel_message("j-ffffffffffff"), other_type]))


def stays(k):
    assert (k.x["stage"], k.moves, k.helpers, k.cmds, k.saves) == ("handed_out", [], [], [], 1), vars(k)


def test_row3_cancel_not_answered_yet():
    for ago in (0, 1, 1799):
        k = play({"state": "cancelled", "winner": None, "cancelled_at": NOW - ago}, out=[cancel_message()])
        stays(k)
        assert k.asks == [], vars(k)


def test_row4_cancel_unanswered_too_long():
    made(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 1800}, out=[cancel_message()]))
    made(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 7200}, out=[cancel_message()]))
    made(play({"state": "cancelled", "winner": None}, out=[cancel_message()]))


def test_row5_no_helper():
    stays(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 60}, refuse=True))
    stays(play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 1800}, out=[cancel_message()],
               refuse=True))


def test_refusal_written_during_the_step():
    load, reads = board.load, []

    def refused_after_first_read(d):
        book = load(d)
        if not reads:
            board.BOOKS[d]["mine"][JOB].update(state="granted", winner="w2")
            board.BOOKS[d]["out"] = []
        reads.append(d)
        return book

    board.load = refused_after_first_read
    try:
        k = play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 60}, out=[cancel_message()])
    finally:
        board.load = load
    stays(k)
