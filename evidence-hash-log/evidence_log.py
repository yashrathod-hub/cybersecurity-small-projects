"""Record evidence files with SHA-256 and detect later changes.

Usage:
  python evidence_log.py add case.jsonl disk.img --person "A. Analyst" --note "Received"
  python evidence_log.py verify case.jsonl
"""
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone

FIRST = "0" * 64


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while block := handle.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def hash_entry(entry):
    """Hash every field except the entry's own hash."""
    fields = {key: value for key, value in entry.items() if key != "entry_hash"}
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def read_log(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def add(log, path, person, note):
    entries = read_log(log)
    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "file": os.path.abspath(path),
        "size": os.path.getsize(path),
        "sha256": hash_file(path),
        "person": person,
        "note": note,
        # Each entry stores the hash of the one before it, so changing or
        # removing an earlier entry breaks the chain.
        "previous": entries[-1]["entry_hash"] if entries else FIRST,
    }
    entry["entry_hash"] = hash_entry(entry)
    with open(log, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")
    return entry


def verify(log):
    """Return a list of problems. An empty list means everything matches."""
    problems = []
    previous = FIRST
    for number, entry in enumerate(read_log(log), start=1):
        if entry.get("previous") != previous:
            problems.append(f"entry {number}: chain broken, an earlier entry was changed or removed")
        if entry.get("entry_hash") != hash_entry(entry):
            problems.append(f"entry {number}: this entry was edited")
        if not os.path.exists(entry["file"]):
            problems.append(f"entry {number}: file missing: {entry['file']}")
        elif hash_file(entry["file"]) != entry["sha256"]:
            problems.append(f"entry {number}: file changed: {entry['file']}")
        previous = entry.get("entry_hash")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add", help="record a file")
    adding.add_argument("log")
    adding.add_argument("file")
    adding.add_argument("--person", required=True)
    adding.add_argument("--note", default="")
    checking = commands.add_parser("verify", help="check the log and the files")
    checking.add_argument("log")
    args = parser.parse_args()

    if args.command == "add":
        entry = add(args.log, args.file, args.person, args.note)
        print(f"Recorded {entry['file']}\nsha256 {entry['sha256']}")
        return
    if not read_log(args.log):
        raise SystemExit("Error: the log is missing or empty")
    problems = verify(args.log)
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    print(f"OK: {len(read_log(args.log))} entries and their files match")


if __name__ == "__main__":
    main()
