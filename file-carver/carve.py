"""Recover JPEG, PNG and PDF files from a raw disk image by their signatures.

Usage: python carve.py disk.img recovered
"""
import argparse
import csv
import hashlib
import mmap
import os

# type: (start bytes, end bytes, largest size to try)
TYPES = {
    "jpg": (b"\xff\xd8\xff", b"\xff\xd9", 20_000_000),
    "png": (b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82", 20_000_000),
    "pdf": (b"%PDF-", b"%%EOF", 50_000_000),
}


def jpeg_scan_start(data, start, stop):
    """Step over the JPEG headers, which can hold a thumbnail with its own end mark."""
    position = start + 2
    while position + 4 <= stop and data[position] == 0xFF:
        marker = data[position + 1]
        length = int.from_bytes(data[position + 2:position + 4], "big")
        position += 2 + length
        if marker == 0xDA:            # image data starts after this header
            return position
    return None


def find_end(data, kind, start):
    """Return the offset just after the file, or None if no end is found."""
    head, tail, limit = TYPES[kind]
    stop = min(len(data), start + limit)
    if kind == "pdf":
        # An edited PDF has several %%EOF marks, so take the last one
        # before the next PDF begins.
        following = data.find(head, start + len(head), stop)
        if following != -1:
            stop = following
        end = data.rfind(tail, start, stop)
    elif kind == "jpg":
        scan = jpeg_scan_start(data, start, stop)
        end = -1 if scan is None else data.find(tail, scan, stop)
    else:
        end = data.find(tail, start + len(head), stop)
    return None if end == -1 else end + len(tail)


def carve(data):
    """Return (type, start, end) for every file found, in disk order."""
    found = []
    for kind, (head, _, _) in TYPES.items():
        start = data.find(head)
        while start != -1:
            end = find_end(data, kind, start)
            if end:
                found.append((kind, start, end))
            start = data.find(head, end or start + 1)
    return sorted(found, key=lambda item: item[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image")
    parser.add_argument("output", help="folder for recovered files")
    args = parser.parse_args()
    if os.path.getsize(args.image) == 0:
        raise SystemExit("Error: the image is empty")
    os.makedirs(args.output, exist_ok=True)

    # The image is opened read-only so the evidence is not changed.
    with open(args.image, "rb") as handle, \
            mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as data, \
            open(os.path.join(args.output, "report.csv"), "w", newline="") as report:
        writer = csv.writer(report)
        writer.writerow(["file", "offset", "size", "sha256"])
        found = carve(data)
        for kind, start, end in found:
            content = data[start:end]
            name = f"{start:010d}.{kind}"
            with open(os.path.join(args.output, name), "wb") as output:
                output.write(content)
            digest = hashlib.sha256(content).hexdigest()
            writer.writerow([name, start, len(content), digest])
            print(f"{name}  {len(content)} bytes  sha256 {digest[:16]}...")
    print(f"{len(found)} files recovered to {args.output}")


if __name__ == "__main__":
    main()
