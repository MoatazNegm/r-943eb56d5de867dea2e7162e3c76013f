"""standins: small stand-ins for what step.py talks to (read only). No files, no network."""
import board

ASK_EVERY = 1800            # seconds
NOW = 1000000
JOB = "j-0123456789ab"


def handback(path):
    return {"app": "app1"}


class Desk:
    """Records what a step asks for. helpers: (role, brief); moves: (stage, outcome); saves: count; asks: codes;
    cmds: the argument tuples."""
    seat = "w1"

    def __init__(self, d, x, own=None, refuse=False):
        self.d, self.x, self.own, self.refuse, self.t = d, x, own, refuse, NOW
        self.helpers, self.moves, self.asks, self.cmds, self.saves = [], [], [], [], 0

    def own_maker(self, job):
        """The name of this worker's own finished maker for the job, else None."""
        return self.own

    def work_brief(self, x):
        return "Brief of %s." % x["item"]

    def helper(self, x, role, brief):
        """Asks for one helper. Its name; None when it can not be asked for (then the reason is noted already)."""
        if self.refuse:
            self.asks.append("no_helper")
            return None
        self.helpers.append((role, brief))
        x["facts"]["helper"] = "%s-%s-%d" % (role, x["item"], len(self.helpers))
        return x["facts"]["helper"]

    def need(self, x, code, why):
        self.asks.append(code)

    def cmd(self, x, *args, ok=(0,)):
        self.cmds.append(tuple(str(a) for a in args))
        return 0, ""

    def move(self, x, stage, outcome=None):
        x["stage"] = stage
        self.moves.append((stage, outcome))

    def save(self, x):
        self.saves += 1


def cancel_message(job=JOB):
    """A cancel that the hub has not answered yet, as it stands in the book's "out"."""
    return {"kind": "job_note", "data": {"job_id": job, "type": "cancel"}, "at": NOW, "sent": 0}


def play(entry, out=(), own=None, refuse=False, facts=None):
    """One step of a task whose job has this entry in the book (None: no entry). Returns the desk; desk.x is the task."""
    from step import Step
    board.BOOKS["d"] = {"mine": {JOB: entry} if entry is not None else {}, "won": {}, "out": list(out)}
    k = Step("d", {"item": "t1", "kind": "task", "stage": "handed_out", "facts": dict({"job": JOB}, **(facts or {}))},
             own=own, refuse=refuse)
    k.step_task(k.x)
    return k
