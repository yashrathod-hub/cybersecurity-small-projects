"""Build one timeline of messages and calls from a phone file system extraction.

Usage: python phone_timeline.py extraction.zip --csv timeline.csv
The input can be a folder or a .zip file.
"""
import argparse
import csv
import hashlib
import os
import shutil
import sqlite3
import tempfile
import zipfile
from datetime import datetime, timedelta, timezone

APPLE_START = datetime(2001, 1, 1, tzinfo=timezone.utc)
UNIX_START = datetime(1970, 1, 1, tzinfo=timezone.utc)
ANDROID_CALLS = {1: "incoming", 2: "outgoing", 3: "missed", 4: "voicemail", 5: "rejected", 6: "blocked"}
ANDROID_SMS = {1: "received", 2: "sent", 3: "draft", 4: "outbox", 5: "failed", 6: "queued"}


def android_time(value):
    return UNIX_START + timedelta(milliseconds=value or 0)


def apple_time(value):
    value = value or 0
    # Since iOS 11 message times are in nanoseconds. Older ones are in seconds.
    if value > 1_000_000_000_000:
        value /= 1_000_000_000
    return APPLE_START + timedelta(seconds=value)


def android_sms(db):
    for when, number, kind, body in db.execute("SELECT date, address, type, body FROM sms"):
        yield android_time(when), "SMS", ANDROID_SMS.get(kind, f"type {kind}"), number, body


def android_calls(db):
    for when, number, kind, length in db.execute("SELECT date, number, type, duration FROM calls"):
        yield android_time(when), "Call", ANDROID_CALLS.get(kind, f"type {kind}"), number, f"{length} s"


def ios_messages(db):
    query = ("SELECT message.date, handle.id, message.is_from_me, message.text FROM message "
             "LEFT JOIN handle ON message.handle_id = handle.ROWID")
    for when, number, sent, body in db.execute(query):
        # Newer iOS versions can keep the text in attributedBody instead.
        yield (apple_time(when), "Message", "sent" if sent else "received", number,
               body if body is not None else "[no plain text stored]")


def ios_calls(db):
    query = "SELECT ZDATE, ZADDRESS, ZORIGINATED, ZANSWERED, ZDURATION FROM ZCALLRECORD"
    for when, number, outgoing, answered, length in db.execute(query):
        if isinstance(number, bytes):
            number = number.decode("utf-8", "replace")
        direction = "outgoing" if outgoing else "incoming" if answered else "missed"
        yield apple_time(when), "Call", direction, number, f"{length or 0:.0f} s"


# file name: list of (table that must exist, reader)
DATABASES = {
    "mmssms.db": [("sms", android_sms)],
    "calllog.db": [("calls", android_calls)],
    "contacts2.db": [("calls", android_calls)],      # calls on older Android versions
    "sms.db": [("message", ios_messages)],
    "CallHistory.storedata": [("ZCALLRECORD", ios_calls)],
}


def copy_databases(source, folder):
    """Copy known databases to a working folder. Yield (original path, copy).

    Recent records can sit in the -wal file next to a database, so that is
    copied too. SQLite then only ever opens the copies.
    """
    archive = zipfile.ZipFile(source) if os.path.isfile(source) else None
    if archive:
        names = [item.filename for item in archive.infolist() if not item.is_dir()]
    else:
        names = [os.path.relpath(os.path.join(root, name), source)
                 for root, _, files in os.walk(source) for name in files]
    available = set(names)
    try:
        for number, name in enumerate(sorted(names)):
            base = name.replace("\\", "/").rsplit("/", 1)[-1]
            if base not in DATABASES:
                continue
            copy = os.path.join(folder, f"{number}.db")
            for ending in ("", "-wal"):
                if name + ending not in available:
                    continue
                opened = (archive.open(name + ending) if archive
                          else open(os.path.join(source, name + ending), "rb"))
                with opened as original, open(copy + ending, "wb") as output:
                    shutil.copyfileobj(original, output)
            yield name, copy
    finally:
        if archive:
            archive.close()


def build_timeline(source):
    """Return (events, databases read, problems)."""
    events, used, problems = [], [], []
    with tempfile.TemporaryDirectory() as folder:
        for name, copy in copy_databases(source, folder):
            with open(copy, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            base = name.replace("\\", "/").rsplit("/", 1)[-1]
            db = sqlite3.connect(copy)
            try:
                tables = {row[0] for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'")}
                for table, reader in DATABASES[base]:
                    if table in tables:
                        rows = [(*row, name) for row in reader(db)]
                        events.extend(rows)
                        used.append((name, digest, len(rows)))
            except (sqlite3.Error, OverflowError) as error:
                problems.append(f"{name}: {error}")
            finally:
                db.close()
    return sorted(events, key=lambda event: event[0]), used, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", help="extraction folder or .zip")
    parser.add_argument("--csv", help="write the timeline to this file")
    args = parser.parse_args()
    if not os.path.exists(args.source):
        raise SystemExit("Error: source not found")
    try:
        events, used, problems = build_timeline(args.source)
    except zipfile.BadZipFile:
        raise SystemExit("Error: the source is not a folder or a zip file")
    for name, digest, count in used:
        print(f"{name}: {count} records, sha256 {digest[:16]}...")
    for problem in problems:
        print(f"Could not read {problem}")
    print(f"\n{len(events)} events, times in UTC")
    for when, kind, direction, number, detail, _ in events:
        print(f"{when:%Y-%m-%d %H:%M:%S}  {kind:<7}  {direction:<8}  {number or 'unknown':<14}  {detail or ''}")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.writer(handle)
            writer.writerow(["time_utc", "type", "direction", "contact", "detail", "source"])
            for when, *rest in events:
                writer.writerow([when.isoformat(), *rest])
        print(f"\nTimeline saved to {args.csv}")


if __name__ == "__main__":
    main()
