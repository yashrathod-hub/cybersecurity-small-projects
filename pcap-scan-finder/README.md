# PCAP scan finder

Finds TCP SYN port scans and ARP sweeps in a network capture, and lists the open ports the scanner found.

I looked for these by hand in Wireshark during my MSc. This script does the same counting. It reads the pcap file directly, so it needs no extra packages.

## Run it

```
python make_sample.py
python scan_finder.py sample.pcap
```

Output:

```
ARP sweep from 192.0.2.66: 100 addresses requested
Port scan from 192.0.2.66: 200 host/port pairs on 1 hosts in 2.0 s, first frame 103
  open: 192.0.2.10 port 22
  open: 192.0.2.10 port 80
```

Frame numbers match the "No." column in Wireshark. Change what counts as a scan with `--ports` and `--hosts`.

## Limits

- It reads classic pcap files with Ethernet and IPv4. In Wireshark, save a pcapng file as pcap first.
- A busy client that connects to many servers can look like a scan, so check the frames before drawing a conclusion.
- It does not look for UDP scans.
