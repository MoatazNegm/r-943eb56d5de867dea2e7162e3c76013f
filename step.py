"""step: one round of a task that was handed out as a job on a shared board and waits for it (stage "handed_out")."""
import json, os

import board as J
from standins import ASK_EVERY, Desk, handback


class Step(Desk):
    def step_task(self, x):
        f = x["facts"]
        j = J.load(self.d)["mine"].get(f.get("job") or "")
        if not j:
            return self.need(x, "job_lost", "the board job of this task is not in the book") or self.save(x)
        mine = None
        if j["state"] not in ("done", "received", "closed", "fetching") and j.get("winner") != self.seat:
            mine = self.own_maker(f.get("job"))
        if mine:                                             # the work is here already: the task takes it
            if j["state"] == "offered":
                self.cmd(x, "jobs", "cancel", "--id", f["job"], ok=(0, 1, 2))
            f["helper"], f["brief"] = mine, self.work_brief(x)
            return self.move(x, "making", "held_handback")
        # >>> region r01
        if j["state"] == "cancelled":
            book = J.load(self.d)       # entry and "out" from one copy: the hub may have answered since the first read
            j = book["mine"].get(f["job"]) or {}
            if j.get("state") != "cancelled":
                return self.save(x)     # no longer cancelled: the next round sees what it is now
            asked = any((m.get("data") or {}).get("job_id") == f["job"] and m["data"].get("type") == "cancel"
                        for m in book["out"])
            if asked and j.get("cancelled_at") and self.t - j["cancelled_at"] < ASK_EVERY:
                return self.save(x)     # the hub has not answered yet: another worker may have the job
            f["brief"] = self.work_brief(x)
            if self.helper(x, "maker", f["brief"]):
                return self.move(x, "making", "board_cancelled")
            return self.save(x)
        # <<< region r01
        if j["state"] in ("done", "received", "closed"):
            out = os.path.join(self.d, "jobs-out", f["job"], "out")
            if j.get("outcome") != "done":
                f["brief"] = self.work_brief(x)
                if self.helper(x, "maker", f["brief"]):
                    return self.move(x, "making", "board_" + str(j.get("outcome")))
                return self.save(x)
            f["package"] = out
            f["app"] = (handback(os.path.join(out, "handback.txt")) or {}).get("app", "app")
            x["who"] = j.get("winner") or j.get("done_by")
            return self.move(x, "approved", "made_by_" + str(x["who"]))
        last = max([int(n.get("at") or 0) for n in j.get("notes") or []] + [int(j.get("granted_at") or 0)])
        if j.get("winner") and last and self.t - last > ASK_EVERY and self.t - int(f.get("chased") or 0) > ASK_EVERY:
            if self.cmd(x, "chat", "send", "--text", "@%s the job %s has had no news for %d minutes: is it "
                        "moving? If you can't finish it, give it back (jobs back) and it goes to another worker." % (
                            j["winner"], f["job"], (self.t - last) // 60)):
                f["chased"] = self.t
        return self.save(x)
