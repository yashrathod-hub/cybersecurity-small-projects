"""Create sample.pcap: an ARP sweep, a port scan and one normal connection."""
import struct


def ip_bytes(text):
    return bytes(int(part) for part in text.split("."))


def ethernet(kind, body):
    return b"\x02\0\0\0\0\2" + b"\x02\0\0\0\0\1" + struct.pack("!H", kind) + body


def arp(source, target):
    return ethernet(0x0806, struct.pack("!HHBBH", 1, 0x0800, 6, 4, 1)
                    + b"\x02\0\0\0\0\1" + ip_bytes(source) + bytes(6) + ip_bytes(target))


def tcp(source, source_port, target, target_port, flags):
    segment = struct.pack("!HHIIBBHHH", source_port, target_port, 1, 0, 5 << 4, flags, 1024, 0, 0)
    header = struct.pack("!BBHHHBBH", 0x45, 0, 40, 1, 0, 64, 6, 0)
    return ethernet(0x0800, header + ip_bytes(source) + ip_bytes(target) + segment)


def build():
    scanner, server, user = "192.0.2.66", "192.0.2.10", "192.0.2.20"
    frames = [tcp(user, 40000, server, 80, 0x02), tcp(server, 80, user, 40000, 0x12)]
    frames += [arp(scanner, f"192.0.2.{n}") for n in range(1, 101)]
    for port in range(1, 201):
        frames.append(tcp(scanner, 55555, server, port, 0x02))
        reply = 0x12 if port in (22, 80) else 0x14     # SYN/ACK if open, else RST/ACK
        frames.append(tcp(server, port, scanner, 55555, reply))
    return frames


def write(path, frames):
    with open(path, "wb") as handle:
        handle.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
        for number, frame in enumerate(frames):
            micro = number * 5000
            handle.write(struct.pack("<IIII", 1_800_000_000 + micro // 1_000_000,
                                     micro % 1_000_000, len(frame), len(frame)) + frame)


if __name__ == "__main__":
    write("sample.pcap", build())
    print("Created sample.pcap")
