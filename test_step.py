"""What must stay as it is: these cases pass before and after the change (read only)."""
from standins import NOW, play


def waits(k):
    assert (k.x["stage"], k.moves, k.helpers, k.cmds, k.asks, k.saves) == ("handed_out", [], [], [], [], 1), vars(k)


def test_open_states_wait():
    waits(play({"state": "offered", "winner": None}))
    waits(play({"state": "granted", "winner": "w2", "granted_at": NOW - 60}))
    waits(play({"state": "working", "winner": "w2", "granted_at": NOW - 60, "cancelled_at": NOW - 90}))
    waits(play({"state": "fetching", "winner": "w2"}))


def test_no_entry_is_asked():
    k = play(None)
    assert (k.asks, k.moves, k.helpers) == (["job_lost"], [], []), vars(k)


def test_done_and_failed():
    k = play({"state": "done", "outcome": "done", "winner": "w2"})
    assert (k.moves, k.helpers) == ([("approved", "made_by_w2")], []), vars(k)
    k = play({"state": "done", "outcome": "failed", "winner": "w2"})
    assert (k.moves, k.helpers) == ([("making", "board_failed")], [("maker", "Brief of t1.")]), vars(k)


def test_own_finished_work_is_taken():
    k = play({"state": "cancelled", "winner": None, "cancelled_at": NOW - 60}, own="maker-j-1")
    assert (k.moves, k.helpers, k.x["facts"]["helper"]) == ([("making", "held_handback")], [], "maker-j-1"), vars(k)


def test_silent_winner_is_asked():
    k = play({"state": "working", "winner": "w2", "granted_at": NOW - 7200})
    assert len(k.cmds) == 1 and k.cmds[0][:2] == ("chat", "send") and k.moves == [], vars(k)
