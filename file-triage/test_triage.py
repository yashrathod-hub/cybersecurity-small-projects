"""The test files are built in memory and contain no working code."""
import struct
import unittest
from triage import entropy, pdf_names, triage


def fake_exe(section):
    header = bytearray(64)
    header[:2] = b"MZ"
    struct.pack_into("<I", header, 0x3C, 64)
    body = bytes(range(256)) * 4
    coff = b"PE\0\0" + struct.pack("<HHIIIHH", 0x14C, 1, 0, 0, 0, 0, 0)
    entry = section.ljust(8, b"\0") + struct.pack("<IIII", 0, 0, len(body), 128) + bytes(16)
    return (bytes(header) + coff + entry).ljust(128, b"\0") + body


class TriageTests(unittest.TestCase):
    def test_entropy_limits(self):
        self.assertEqual(entropy(b"aaaa"), 0)
        self.assertEqual(entropy(bytes(range(256))), 8)

    def test_renamed_packed_exe(self):
        kind, warnings = triage(fake_exe(b"UPX1"), "invoice.pdf")
        self.assertEqual(kind, "Windows executable")
        self.assertEqual(len(warnings), 2)

    def test_high_entropy_section(self):
        _, warnings = triage(fake_exe(b".text"), "tool.exe")
        self.assertIn("possibly packed", warnings[0])

    def test_pdf_with_hidden_script_name(self):
        self.assertEqual(pdf_names(b"%PDF-1.4 /OpenAction /#4aS /JSON"),
                         {"/OpenAction": 1, "/JS": 1})

    def test_plain_pdf_is_quiet(self):
        self.assertEqual(triage(b"%PDF-1.4 /Type /Page", "a.pdf"), ("PDF", []))

    def test_damaged_exe_does_not_crash(self):
        self.assertEqual(triage(b"MZ", "a.exe")[0], "Windows executable")


if __name__ == "__main__":
    unittest.main()
