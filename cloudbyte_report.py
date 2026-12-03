#!/usr/bin/env python3
"""CloudByte Ops Reporter: summarise CloudByte's activity from the command line."""

import argparse
import csv
import logging
import re
import sys

# Section 8 worked solution for the CloudByte Ops Reporter: the Section 7 tool
# given a command line and log messages. Three values that were written in the
# source of main() now come from the command line via argparse: the log path (a
# positional with a default), the roster path (--roster), and the one user the
# per-user report is about (--user; absent means skip that report). A module
# logger sends log messages to stderr instead of print() to stdout, so the report
# stays clean when it is redirected to a file, and a malformed log line is
# skipped-and-logged instead of crashing the whole run. -v turns on the
# INFO-level log messages.

LOG_LINE = r'(?P<date>\d\d\d\d-\d\d-\d\d)T(?P<time>\d\d:\d\d:\d\d) (?P<user>[a-z]+) (?P<action>[a-z]+) "(?P<path>[^"]+)" (?P<status>\d\d\d)'

log = logging.getLogger("cloudbyte_report")


def build_parser():
    """Build the command-line parser for the Ops Reporter."""
    parser = argparse.ArgumentParser(
        description="Summarise a day of CloudByte's access log for the operations team.",
    )
    parser.add_argument(
        "log", nargs="?", default="cloudbyte_access_s7.log",
        help="path to the access log (default: cloudbyte_access.log)",
    )
    parser.add_argument(
        "--roster", default="users.csv",
        help="path to the staff roster CSV (default: users.csv)",
    )
    parser.add_argument(
        "--user",
        help="also print the per-action report for this one username",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="show INFO-level log messages on stderr",
    )
    return parser


def count_and_rank(records, get_key):
    """Return (count, key) pairs for the records, ranked most-frequent first."""
    counts = {}
    for record in records:
        key = get_key(record)
        counts[key] = counts.get(key, 0) + 1
    pairs = [(count, key) for key, count in counts.items()]
    pairs.sort(key=by_count_then_name)
    return pairs


def total_and_rank(pairs, group_of):
    """Return (total, group) pairs, the counts totalled by group and ranked."""
    totals = {}
    for count, name in pairs:
        group = group_of[name]
        totals[group] = totals.get(group, 0) + count
    ranked = [(total, group) for group, total in totals.items()]
    ranked.sort(key=by_count_then_name)
    return ranked


def by_count_then_name(pair):
    """Sort key: busiest first, ties broken A-to-Z by name."""
    count, name = pair          # "name" is whatever was ranked: a username, hour, or action
    return (-count, name)       # busiest first (negated count), ties A->Z by name


def get_user(record):
    return record["user"]


def get_hour(record):
    return record["time"][:2]


def get_action(record):
    return record["action"]


def get_path(record):
    return record["path"]


def get_status(record):
    return record["status"]


def main():
    args = build_parser().parse_args()

    # Configure logging once, before any log call. -v raises the level to INFO;
    # otherwise only WARNING and above show. Log messages go to stderr, so the
    # report on stdout stays clean when it is redirected to a file.
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    # Read the access log into a list of records (one dict per event). A line
    # that does not match the pattern is skipped and logged, not crashed on.
    records = []
    with open(args.log) as f:
        for lineno, line in enumerate(f, start=1):
            match = re.fullmatch(LOG_LINE, line.strip())
            if match is None:
                log.warning("skipping malformed line %d in %s", lineno, args.log)
                continue
            records.append(match.groupdict())
    log.info("loaded %d records from %s", len(records), args.log)

    # A log with no valid line leaves nothing to report, and the header below
    # reads records[0]. Say so on stderr and stop, instead of an IndexError.
    if not records:
        log.error("no valid records in %s; nothing to report", args.log)
        sys.exit(1)

    # Read the staff roster into a {username: department} lookup.
    with open(args.roster) as f:
        dept_of = {row["username"]: row["department"] for row in csv.DictReader(f)}

    # Header: how many events, and the span from the first to the last.
    total = len(records)
    first = f"{records[0]['date']} {records[0]['time']}"
    last = f"{records[-1]['date']} {records[-1]['time']}"

    print("CloudByte Access Report")
    print(f"{total} events from {first} to {last}")
    print()

    # One reformatted line per event.
    for record in records:
        print(f"{record['date']} {record['time']}  {record['user']} {record['action']}")

    print()

    # Most active users.
    user_pairs = count_and_rank(records, get_user)
    print("Most active users")
    for rank, (count, username) in enumerate(user_pairs, start=1):
        print(f"  {rank}. {username}: {count} events")

    print()

    # Busiest hours.
    hour_pairs = count_and_rank(records, get_hour)
    print("Busiest hours")
    for count, hour in hour_pairs:
        print(f"  {hour}:00  {count} events")

    print()

    # Activity by type.
    action_pairs = count_and_rank(records, get_action)
    print("Activity by type")
    for rank, (count, action) in enumerate(action_pairs, start=1):
        print(f"  {rank}. {action}: {count} events")

    print()

    # Most active logins (login events only).
    logins = [r for r in records if get_action(r) == "login"]
    login_pairs = count_and_rank(logins, get_user)
    print("Most active logins")
    for rank, (count, username) in enumerate(login_pairs, start=1):
        print(f"  {rank}. {username}: {count} events")

    print()

    # Activity for one user (that person's events only) - only when --user is given.
    if args.user:
        person = args.user
        person_events = [r for r in records if get_user(r) == person]
        person_pairs = count_and_rank(person_events, get_action)
        print(f"Activity for {person}")
        for rank, (count, action) in enumerate(person_pairs, start=1):
            print(f"  {rank}. {action}: {count} events")
        print()
    else:
        log.info("no --user given; skipping the per-user report")

    # Activity by department (join the ranked user counts to the roster).
    dept_pairs = total_and_rank(user_pairs, dept_of)
    print("Activity by department")
    for rank, (count, department) in enumerate(dept_pairs, start=1):
        print(f"  {rank}. {department}: {count} events")

    print()

    # Most requested paths (the path field).
    path_pairs = count_and_rank(records, get_path)
    print("Most requested paths")
    for rank, (count, path) in enumerate(path_pairs, start=1):
        print(f"  {rank}. {path}: {count} requests")

    print()

    # Failed requests by department (the status field, through the roster join).
    failures = [r for r in records if get_status(r) != "200"]
    failed_pairs = count_and_rank(failures, get_user)
    failed_dept_pairs = total_and_rank(failed_pairs, dept_of)
    print("Failed requests by department")
    for rank, (count, department) in enumerate(failed_dept_pairs, start=1):
        print(f"  {rank}. {department}: {count} failed")

    print()

    # Failed requests by path (the same failures, ranked by the other field).
    failed_path_pairs = count_and_rank(failures, get_path)
    print("Failed requests by path")
    for rank, (count, path) in enumerate(failed_path_pairs, start=1):
        print(f"  {rank}. {path}: {count} failed")


if __name__ == "__main__":
    main()