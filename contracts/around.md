# What step.py talks to

**Book** (`board.load(d)`, a fresh copy): `{"mine": {job id: entry}, "won": {}, "out": [message, ...]}`.

Entry of `mine`: `state` (`putting`, `offered`, `granted`, `working`, `fetching`, `done`, `received`, `closed`,
`cancelled`), `winner` (a worker's name or None), `outcome` (`done`, `failed`), `cancelled_at`, `granted_at` (whole
seconds; may be missing), `notes`.

**How `cancelled` comes about**
- Somebody cancels the job here: the entry is `cancelled` with `cancelled_at` at once, and a message goes into `out`:
  `{"kind": "job_note", "data": {"job_id": "j-0123456789ab", "type": "cancel"}, "at": 1000000, "sent": 0}`.
  The message leaves `out` when the hub has answered it.
- The hub refuses the cancel because another worker took the job just before: the entry becomes `granted` or `working`
  again (`cancelled_at` stays). If that worker later gives the job back, the entry is `cancelled` again, with the old
  `cancelled_at`, and nothing is in `out`.
`out` also holds other messages: of other jobs, and of this job with another `type`.

**Desk** (base class)
- `self.t`: the time now, whole seconds. `ASK_EVERY`: 1800 seconds.
- `self.work_brief(x) -> str`; it is kept in `x["facts"]["brief"]` before the helper is asked for.
- `self.helper(x, "maker", brief) -> str | None`: asks for one helper; None: it could not be asked for, and why is noted.
- `self.move(x, stage, outcome)`: moves the task and saves it.
- `self.save(x)`: saves the task where it is.

Sample: entry `{"state": "done", "outcome": "failed"}` -> `helper(x, "maker", ...)`, `move(x, "making", "board_failed")`.
