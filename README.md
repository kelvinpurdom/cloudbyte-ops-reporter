# CloudByte Ops Reporter

A command-line tool that summarises CloudByte Solutions' operational activity.
Built across the Python chapter of the cloud bootcamp, one feature per section.

## Setting it up

Make a virtual environment in the project folder and activate it before you run the tool:

```
python3 -m venv .venv
source .venv/bin/activate
```

The tool uses only Python's standard library, so there is nothing to install.

## Running it

```
python3 cloudbyte_report.py
```

With no arguments it reads CloudByte's access log (`cloudbyte_access_s7.log`) and the staff
roster (`users.csv`), then prints the access report.

### Options

| Option | What it does | Default |
| --- | --- | --- |
| `log` (positional) | Path to the access log to read | `cloudbyte_access_s7.log` |
| `--roster PATH` | Path to the staff roster CSV | `users.csv` |
| `--user NAME` | Also print a per-action report for this one user | skipped |
| `-v`, `--verbose` | Show INFO-level log messages on stderr | off |
| `-h`, `--help` | Show the help text | |

Examples:

```
python3 cloudbyte_report.py some.log --roster users.csv --user alice -v
python3 cloudbyte_report.py > report.txt
```

## Input files

**Access log**: one event per line, in this format:

```
2026-06-15T08:42:13 alice login "/auth/login" 200
```

That is: timestamp, username, action, the requested path in quotes, and the HTTP status code.
A line that does not match this format is skipped, and a warning is logged with its line number.
If no line in the log is valid, the tool logs an error and exits with status 1.

**Roster** (`users.csv`): a CSV with `username` and `department` columns. The department
reports use it. Every user in the log must be listed in the roster.

## What the report shows

1. **Header**: the total number of events and the time span from first to last
2. **Event list**: one tidy line per event (date, time, user, action)
3. **Most active users**
4. **Busiest hours**
5. **Activity by type** (login, upload, and so on)
6. **Most active logins** (login events only)
7. **Activity for one user**, only when `--user` is given
8. **Activity by department** (user counts joined to the roster)
9. **Most requested paths**
10. **Failed requests by department** (any status other than `200`)
11. **Failed requests by path**

Every ranked list is sorted busiest first. Ties are broken alphabetically.

## Output and logging

The report is printed to **stdout**. Warnings and errors (and INFO messages with `-v`) go to
**stderr**. When you redirect the report to a file with `> report.txt`, it stays clean.
