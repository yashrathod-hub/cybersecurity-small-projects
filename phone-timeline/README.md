# Phone timeline

Puts messages and calls from a phone extraction onto one timeline in UTC.

Tools such as Cellebrite UFED and MSAB XRY can export a phone's file system as a folder or zip. This script searches that export for the databases below and merges their records.

| Phone | Database | Records |
| --- | --- | --- |
| Android | `mmssms.db` | SMS |
| Android | `calllog.db`, or `contacts2.db` on older versions | Calls |
| iPhone | `sms.db` | SMS and iMessage |
| iPhone | `CallHistory.storedata` | Calls |

## Run it

```
python make_sample.py
python phone_timeline.py sample_extraction.zip --csv timeline.csv
```

Part of the output:

```
2026-12-01 12:00:00  SMS      received  +447700900101   Are you at the office?
2026-12-01 12:00:30  Call     missed    +447700900102   0 s
2026-12-01 12:01:00  SMS      sent      +447700900101   Yes, until six
```

The script works on copies of the databases and prints the start of each one's SHA-256 hash. The CSV also names the source database for every record. The sample data is made up.

## Limits

- It has only been tested on made-up databases, not on a real UFED or XRY export.
- It does not open `.ufdr` or `.xry` case files. Export the file system from the vendor's software first.
- It does not recover deleted records, MMS or chat apps such as WhatsApp.
- Some phone makers use their own databases, which it will not find.
- Newer iPhones store some message text in another format. Those rows say so.

Only use it on a phone you own or have legal authority to examine. Extractions hold private data, so never upload one here.
