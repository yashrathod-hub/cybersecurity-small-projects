# Evidence hash log

Records evidence files with their SHA-256 hash and shows whether a file or the log was changed later.

Each entry stores the time, the person, a note and the hash of the entry before it. Editing or removing an earlier entry breaks that chain.

## Run it

```
python evidence_log.py add case.jsonl disk.img --person "A. Analyst" --note "Received from client"
python evidence_log.py verify case.jsonl
```

If everything matches, `verify` prints:

```
OK: 1 entries and their files match
```

Otherwise it lists each problem and exits with code 1.

## Limits

- Someone who can edit the log could rebuild the whole chain, or delete the last entries. Keep a copy of the last `entry_hash` somewhere else.
- The time comes from the computer's clock.
- The person's name is typed in and is not checked.
- It supports a chain of custody record. It does not replace the signed form.
