"""Read a Linux SSH login log, flag password guessing and build a timeline.

Usage: python login_timeline.py sample_auth.log --csv timeline.csv
"""
import argparse
import csv
import re
from collections import defaultdict
from datetime import datetime, timedelta

# Example line:
# Dec 01 09:00:01 server sshd[812]: Failed password for root from 203.0.113.7 port 50112 ssh2
LINE = re.compile(
    r"^(?P<time>\w{3}\s+\d+ \d\d:\d\d:\d\d) \S+ sshd(?:-session)?\[\d+\]: "
    r"(?P<result>Failed|Accepted) (?P<method>\S+) for (?:invalid user )?"
    r"(?P<user>.*) from (?P<ip>\S+) port \d+"
)


def parse(lines, year):
    """Return a list of login events. These logs do not store the year."""
    events = []
    for number, line in enumerate(lines, start=1):
        match = LINE.match(line)
        if not match:
            continue
        clean_time = " ".join(match["time"].split())
        events.append({
            "time": datetime.strptime(f"{year} {clean_time}", "%Y %b %d %H:%M:%S"),
            "result": match["result"],
            "method": match["method"],
            "user": match["user"],
            "ip": match["ip"],
            "line": number,
            "note": "",
        })
    return sorted(events, key=lambda event: event["time"])


def flag(events, limit=5, minutes=10):
    """Mark an address once it has `limit` failures inside the time window."""
    window = timedelta(minutes=minutes)
    recent = defaultdict(list)   # address -> times of recent failures
    flagged = {}                 # address -> time it was first flagged
    alerts = []
    for event in events:
        ip = event["ip"]
        if event["result"] == "Failed":
            recent[ip] = [t for t in recent[ip] if event["time"] - t <= window]
            recent[ip].append(event["time"])
            if len(recent[ip]) >= limit and ip not in flagged:
                flagged[ip] = event["time"]
                event["note"] = f"{limit} failures within {minutes} minutes"
                alerts.append(event)
        elif ip in flagged:
            event["note"] = "login accepted after repeated failures"
            alerts.append(event)
    return alerts


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("log")
    parser.add_argument("--year", type=int, default=datetime.now().year)
    parser.add_argument("--limit", type=int, default=5, help="failures before an alert")
    parser.add_argument("--minutes", type=int, default=10, help="time window")
    parser.add_argument("--csv", help="write the full timeline to this file")
    args = parser.parse_args()

    with open(args.log, encoding="utf-8", errors="replace") as handle:
        events = parse(handle, args.year)
    alerts = flag(events, args.limit, args.minutes)

    failed = sum(event["result"] == "Failed" for event in events)
    print(f"{len(events)} login events: {failed} failed, {len(events) - failed} accepted")
    print(f"{len(alerts)} alerts")
    for event in alerts:
        print(f"  {event['time']}  {event['ip']:<15}  {event['user']:<8}  "
              f"{event['note']} (line {event['line']})")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle, ["time", "result", "method", "user", "ip", "line", "note"])
            writer.writeheader()
            writer.writerows(events)
        print(f"Timeline saved to {args.csv}")


if __name__ == "__main__":
    main()
