# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Teaching material for the Python chapter of a cloud bootcamp. It is not one application: it is a set of course folders, written for beginners. Keep code in the same plain, standard-library, heavily commented style. Don't add classes, type hints, third-party packages or abstractions unless asked.

- `cloudbyte-ops-reporter/`: the running course project, and the only git repo (`git` commands must run inside it). A CLI that summarises CloudByte's access log. It grows by one feature per course section.
- `solutions/`: the instructor's worked solutions. `cloudbyte_report_sN_solution.py` is the reporter as it stands at the end of section N (s1 to s8), so diffing consecutive files shows what each section adds. `section-*` files are solutions to the warm-up and drill exercises.
- `warmup-exercises/`: student-facing templates (`*_template.py`, where answers are often parked in `'''` blocks) and scratch files.
- `vgr-demo-s1/`: a small standalone demo (roster CSV joined to an access log, counted per team).

## Running the reporter

There are no tests, no build, and no dependencies (`requirements.txt` is intentionally empty). A `.venv` exists in `cloudbyte-ops-reporter/`. Ruff has been used for linting.

```
cd cloudbyte-ops-reporter
source .venv/bin/activate
python3 cloudbyte_report.py                          # default log + users.csv
python3 cloudbyte_report.py some.log --roster users.csv --user alice -v
python3 cloudbyte_report.py > report.txt             # report on stdout, log messages on stderr
ruff check cloudbyte_report.py
```

To check a change, compare the output with `baseline-report.txt` / `report.txt` (for example `python3 cloudbyte_report.py | diff - baseline-report.txt`). The extra `.log` files are fixtures for edge cases: `bad.log` / `cloudbyte_access_bad.log` (malformed lines), `unknown-user.log` (a user missing from the roster), `backwards.log`.

## Reporter architecture (`cloudbyte_report.py`)

- **Two log formats.** `cloudbyte_access.log` is the original 3-field format (`<iso-ts> <user> <action>`). `cloudbyte_access_s7.log` adds `"<path>" <status>`. The `LOG_LINE` regex (named groups → `match.groupdict()` records) only accepts the 5-field format, so the original log now yields zero records and exits with status 1. The argparse default is `cloudbyte_access_s7.log`, although its help text still says `cloudbyte_access.log`.
- **Ranking pipeline.** Every report section uses `count_and_rank(records, get_key)` → `(count, key)` pairs sorted by `by_count_then_name` (busiest first, ties A to Z). Department views come from `total_and_rank(pairs, dept_of)`, which joins ranked user counts to the `users.csv` roster (`username,department`). A user missing from the roster raises `KeyError` there.
- **Small getter functions** (`get_user`, `get_hour`, `get_path`, ...) are passed as keys instead of lambdas. That is deliberate for teaching.
- **Output contract:** the report goes to stdout through `print()`. Diagnostics go through the module logger `log` to stderr (WARNING by default, INFO with `-v`). A malformed line is logged and skipped, not fatal.
- When you add a feature, match the matching `solutions/cloudbyte_report_sN_solution.py` (the current file is the s8 solution with a reworded parser description).
