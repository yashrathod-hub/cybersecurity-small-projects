# File triage

Takes a first look at an unknown file without running it.

It reports the real file type, MD5 and SHA-256 hashes and entropy. It also warns about:

- a file extension that does not match the content
- Windows executables with UPX section names or high-entropy sections, which suggest packing
- PDF names linked to scripts and automatic actions, such as `/JS` and `/OpenAction`

## Run it

```
python triage.py suspicious.bin
```

There is no sample file here, because a fake packed program could set off antivirus software. The tests build theirs in memory.

## Limits

- A warning is a reason to look closer. Clean files can have these features too.
- No warnings does not mean the file is safe.
- PDF names inside compressed parts of the file are not found.
- Handle unknown files in an isolated virtual machine, even when you only plan to read them.
