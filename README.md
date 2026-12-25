# Cybersecurity small projects

Small Python tools for cyber security and digital forensics. Each one has its own folder with a README, sample data where it helps, and tests.

I set up this GitHub in December 2026. The projects are based on topics from my MSc coursework at De Montfort University: malware analysis and penetration testing (March 2026), digital forensics (May 2026), and cryptography and network analysis (October 2026).

| Folder | What it does |
| --- | --- |
| [phone-timeline](phone-timeline) | Puts messages and calls from a phone extraction on one timeline |
| [file-carver](file-carver) | Recovers deleted files from a disk image |
| [evidence-hash-log](evidence-hash-log) | Records evidence hashes and detects later changes |
| [file-triage](file-triage) | Checks an unknown file without running it |
| [login-log-timeline](login-log-timeline) | Flags password guessing in SSH logs |
| [pcap-scan-finder](pcap-scan-finder) | Finds port scans in a network capture |
| [vigenere-breaker](vigenere-breaker) | Breaks the Vigenère cipher without the key |

## Run them

You need Python 3.10 or later and no other packages. Go into a folder and follow its README. To run its tests:

```
python -m unittest
```

These are learning projects. Check their results with an established tool before relying on them, and only use them on systems and data you own or have permission to examine.
