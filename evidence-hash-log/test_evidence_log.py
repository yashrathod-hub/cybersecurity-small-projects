import os
import tempfile
import unittest
from evidence_log import add, verify


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.log = os.path.join(self.folder.name, "case.jsonl")
        self.file = os.path.join(self.folder.name, "evidence.bin")
        with open(self.file, "wb") as handle:
            handle.write(b"original")
        for note in ("Received", "Copied", "Returned"):
            add(self.log, self.file, "A. Analyst", note)

    def tearDown(self):
        self.folder.cleanup()

    def edit_log(self, change):
        with open(self.log) as handle:
            lines = handle.readlines()
        with open(self.log, "w") as handle:
            handle.writelines(change(lines))

    def test_untouched_evidence_passes(self):
        self.assertEqual(verify(self.log), [])

    def test_changed_file_is_found(self):
        with open(self.file, "ab") as handle:
            handle.write(b"!")
        self.assertEqual(len(verify(self.log)), 3)

    def test_edited_entry_is_found(self):
        self.edit_log(lambda lines: [lines[0].replace("Received", "Found")] + lines[1:])
        self.assertIn("entry 1: this entry was edited", verify(self.log))

    def test_removed_entry_is_found(self):
        self.edit_log(lambda lines: [lines[0], lines[2]])
        self.assertIn("chain broken", verify(self.log)[0])


if __name__ == "__main__":
    unittest.main()
