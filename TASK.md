# Task: a cancelled job must not leave its task waiting

Read `contracts/around.md`, then `step.py` (about 45 lines).

**Reported fault (reproduce it first).** A task is in stage `handed_out` and its job is `cancelled`. `step_task` only
saves the task, each round again: nobody does the work, nobody is asked, and the task waits for ever.

## Step 1: reproduce
Write `test_repro.py` (plain `test_*` functions with `assert`, like `test_step.py`) with rows 1 and 2 of the table.
Run `python3 run_tests.py` twice: these must fail on the code as delivered, all else passes. If they do not fail, change
no code, deliver the test only and report **NOT-REPRODUCED**.

## Step 2: fix
When the job is `cancelled` (and no finished maker of this worker's own is there, which stays as it is), the work is done
here: the brief is made and kept in `x["facts"]["brief"]`, one `maker` is asked for with it, and the task moves to `making`
with the outcome `board_cancelled`.

But while the hub has not answered the cancel, another worker may have the job already. So as long as the cancel message
of THIS job is in the book's `out` and `cancelled_at` is less than `ASK_EVERY` seconds ago, the task waits.

| entry `cancelled`, and | result of one step |
|---|---|
| 1. nothing in `out` (whatever `cancelled_at` says, also missing) | one maker, stage `making`, outcome `board_cancelled` |
| 2. only messages of other jobs, or of this job with another `type`, in `out` | as row 1 |
| 3. this job's cancel in `out`, `cancelled_at` 0 to 1799 seconds ago | saved once, stays `handed_out`, no helper |
| 4. this job's cancel in `out`, `cancelled_at` 1800 seconds ago or more, or missing | as row 1 |
| 5. as row 1 or 4, but `helper` returns None | saved once, stays `handed_out`, no move |

Every other state behaves as today.

## Rules
- Change only the lines between `# >>> region r01` and `# <<< region r01` in `step.py`; keep the markers. No new import;
  use only names that `step.py` has already and what `contracts/around.md` names.
- The only new file is `test_repro.py`.

## Success
`python3 run_tests.py` ends with `RESULT: PASS`, run twice, with one case for each row of the table. Hidden checks run the
table over many values and compare every line outside the region.

## Report
In the pull request text: REPRODUCED or NOT-REPRODUCED, both outputs before and after, the number of tests.
