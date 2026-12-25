"""Find TCP SYN port scans and ARP sweeps in a .pcap file.

Usage: python scan_finder.py sample.pcap
"""
import argparse
import struct
from collections import defaultdict

SYN, RST, ACK = 0x02, 0x04, 0x10


def address(raw):
    return ".".join(str(byte) for byte in raw)


def read_packets(path):
    """Yield (frame number, time in seconds, bytes) from a classic pcap file."""
    with open(path, "rb") as handle:
        header = handle.read(24)
        magic = header[:4]
        if magic in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1"):
            order = "<"
        elif magic in (b"\xa1\xb2\xc3\xd4", b"\xa1\xb2\x3c\x4d"):
            order = ">"
        else:
            raise ValueError("not a classic pcap file (save pcapng as pcap in Wireshark first)")
        if len(header) < 24:
            raise ValueError("the pcap header is cut short")
        fraction = 1e-9 if magic in (b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d") else 1e-6
        if struct.unpack(order + "I", header[20:24])[0] & 0xFFFF != 1:
            raise ValueError("only Ethernet captures are supported")
        number = 0
        while len(record := handle.read(16)) == 16:
            seconds, part, saved, _ = struct.unpack(order + "IIII", record)
            data = handle.read(saved)
            if len(data) < saved:
                break
            number += 1
            yield number, seconds + part * fraction, data


def analyse(packets):
    """Collect probes per source address."""
    syns = defaultdict(dict)       # source -> {(target, port): first frame}
    opened = defaultdict(set)      # scanner -> {(target, port)}
    arps = defaultdict(set)        # source -> addresses asked for
    times = defaultdict(list)      # source -> times of its SYN packets
    for number, when, data in packets:
        if len(data) < 14:
            continue
        kind = struct.unpack("!H", data[12:14])[0]
        body = data[14:]
        if kind == 0x0806 and len(body) >= 28:
            if struct.unpack("!H", body[6:8])[0] == 1:          # ARP request
                arps[address(body[14:18])].add(address(body[24:28]))
        elif kind == 0x0800 and len(body) >= 20 and body[9] == 6:
            if struct.unpack("!H", body[6:8])[0] & 0x1FFF:      # later fragment
                continue
            tcp = body[(body[0] & 0x0F) * 4:]
            if len(tcp) < 14:
                continue
            source, target = address(body[12:16]), address(body[16:20])
            source_port, target_port = struct.unpack("!HH", tcp[:4])
            flags = tcp[13] & (SYN | RST | ACK)
            if flags == SYN:
                syns[source].setdefault((target, target_port), number)
                times[source].append(when)
            elif flags == SYN | ACK and (source, source_port) in syns[target]:
                opened[target].add((source, source_port))
    return syns, opened, arps, times


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pcap")
    parser.add_argument("--ports", type=int, default=20,
                        help="different target ports before a source is reported")
    parser.add_argument("--hosts", type=int, default=20,
                        help="different ARP targets before a source is reported")
    args = parser.parse_args()
    try:
        syns, opened, arps, times = analyse(read_packets(args.pcap))
    except (OSError, ValueError) as error:
        raise SystemExit(f"Error: {error}")

    found = False
    for source, asked in arps.items():
        if len(asked) >= args.hosts:
            found = True
            print(f"ARP sweep from {source}: {len(asked)} addresses requested")
    for source, probes in syns.items():
        if len(probes) >= args.ports:
            found = True
            hosts = {host for host, _ in probes}
            length = max(times[source]) - min(times[source])
            print(f"Port scan from {source}: {len(probes)} host/port pairs on "
                  f"{len(hosts)} hosts in {length:.1f} s, first frame {min(probes.values())}")
            for host, port in sorted(opened[source]):
                print(f"  open: {host} port {port}")
    if not found:
        print("No scans found")


if __name__ == "__main__":
    main()
