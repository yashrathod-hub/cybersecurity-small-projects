"""First look at an unknown file without running it.

Usage: python triage.py suspicious.bin
"""
import argparse
import hashlib
import math
import os
import re
import struct
from collections import Counter

SIGNATURES = [
    (b"MZ", "Windows executable", {".exe", ".dll", ".sys", ".scr", ".ocx", ".cpl"}),
    (b"%PDF-", "PDF", {".pdf"}),
    (b"\x7fELF", "Linux executable", {"", ".so", ".elf", ".o"}),
    (b"PK\x03\x04", "ZIP or Office file",
     {".zip", ".docx", ".xlsx", ".pptx", ".docm", ".xlsm", ".jar", ".apk", ".odt"}),
    (b"\x89PNG\r\n\x1a\n", "PNG", {".png"}),
    (b"\xff\xd8\xff", "JPEG", {".jpg", ".jpeg"}),
]
PDF_NAMES = ["/JavaScript", "/JS", "/OpenAction", "/AA", "/Launch", "/EmbeddedFile", "/XFA"]


def entropy(data):
    """0 means every byte is the same, 8 means the bytes look random."""
    if not data:
        return 0.0
    total = len(data)
    return sum(-n / total * math.log2(n / total) for n in Counter(data).values())


def file_type(data):
    for magic, name, extensions in SIGNATURES:
        if data.startswith(magic):
            return name, extensions
    return "unknown", None


def pe_sections(data):
    """Return (name, entropy) for each section of a Windows executable."""
    if len(data) < 64:
        return []
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe:pe + 4] != b"PE\0\0" or len(data) < pe + 24:
        return []
    count = struct.unpack_from("<H", data, pe + 6)[0]
    optional_size = struct.unpack_from("<H", data, pe + 20)[0]
    table = pe + 24 + optional_size
    sections = []
    for index in range(count):
        entry = data[table + index * 40:table + index * 40 + 40]
        if len(entry) < 40:
            break
        size, offset = struct.unpack_from("<II", entry, 16)
        name = entry[:8].rstrip(b"\0").decode("ascii", "replace")
        sections.append((name, entropy(data[offset:offset + size])))
    return sections


def pdf_names(data):
    """Count risky names. PDF lets /JS be written as /#4aS, so undo that first."""
    plain = re.sub(rb"#([0-9a-fA-F]{2})", lambda m: bytes([int(m[1], 16)]), data)
    counts = {}
    for name in PDF_NAMES:
        hits = len(re.findall(re.escape(name.encode()) + rb"(?![A-Za-z0-9])", plain))
        if hits:
            counts[name] = hits
    return counts


def triage(data, filename):
    """Return (type, list of warnings)."""
    kind, extensions = file_type(data)
    warnings = []
    extension = os.path.splitext(filename)[1].lower()
    if extensions is not None and extension not in extensions:
        warnings.append(f"content is {kind} but the extension is '{extension or 'none'}'")
    if kind == "Windows executable":
        for name, value in pe_sections(data):
            if name.upper().startswith("UPX"):
                warnings.append(f"section {name} suggests UPX packing")
            elif value > 7.2:
                warnings.append(f"section {name} has entropy {value:.2f}, possibly packed")
    if kind == "PDF":
        for name, count in pdf_names(data).items():
            warnings.append(f"PDF contains {name} ({count})")
    return kind, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file")
    args = parser.parse_args()
    with open(args.file, "rb") as handle:
        data = handle.read()
    kind, warnings = triage(data, os.path.basename(args.file))
    print(f"Type:    {kind}")
    print(f"Size:    {len(data)} bytes")
    print(f"MD5:     {hashlib.md5(data).hexdigest()}")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
    print(f"Entropy: {entropy(data):.2f} out of 8")
    if kind == "Windows executable":
        for name, value in pe_sections(data):
            print(f"  section {name:<8} entropy {value:.2f}")
    print("Warnings:" if warnings else "No warnings")
    for warning in warnings:
        print(f"  - {warning}")


if __name__ == "__main__":
    main()
