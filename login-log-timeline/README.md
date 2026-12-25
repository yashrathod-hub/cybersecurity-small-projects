# Login log timeline

Reads a Linux SSH login log, flags password guessing and saves every login attempt to a timeline.

An address is flagged after 5 failed logins within 10 minutes. If that address then logs in, you get a second alert, because a guessed password may have worked.

## Run it

```
python login_timeline.py sample_auth.log --year 2026 --csv timeline.csv
```

Output:

```
16 login events: 13 failed, 3 accepted
2 alerts
  2026-12-01 09:00:25  203.0.113.7      backup    5 failures within 10 minutes (line 6)
  2026-12-01 09:01:05  203.0.113.7      backup    login accepted after repeated failures (line 9)
```

Change the rule with `--limit` and `--minutes`.

## Limits

- It misses slow guessing. In the sample, 198.51.100.9 fails once an hour and is not flagged.
- This log format has no year, so you have to give it. A log that runs over New Year needs splitting first.
- It counts each address on its own, so guessing spread over many addresses is missed.
