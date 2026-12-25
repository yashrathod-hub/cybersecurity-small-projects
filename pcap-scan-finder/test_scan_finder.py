import os
import tempfile
import unittest
from make_sample import build, write
from scan_finder import analyse, read_packets


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "test.pcap")

    def tearDown(self):
        self.folder.cleanup()

    def test_scan_sweep_and_open_ports(self):
        write(self.path, build())
        syns, opened, arps, _ = analyse(read_packets(self.path))
        self.assertEqual(len(syns["192.0.2.66"]), 200)
        self.assertEqual(len(arps["192.0.2.66"]), 100)
        self.assertEqual(opened["192.0.2.66"], {("192.0.2.10", 22), ("192.0.2.10", 80)})
        self.assertEqual(len(syns["192.0.2.20"]), 1)

    def test_other_files_are_rejected(self):
        with open(self.path, "wb") as handle:
            handle.write(b"hello" * 10)
        with self.assertRaises(ValueError):
            list(read_packets(self.path))


if __name__ == "__main__":
    unittest.main()
