import os
import sqlite3
import tempfile
import unittest
import zipfile
from make_sample import build
from phone_timeline import apple_time, build_timeline


class PhoneTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.zip = os.path.join(self.folder.name, "sample.zip")
        build(self.zip)

    def tearDown(self):
        self.folder.cleanup()

    def test_zip_and_folder_give_the_same_timeline(self):
        events, used, problems = build_timeline(self.zip)
        self.assertEqual((len(events), len(used), problems), (5, 4, []))
        self.assertEqual(events, sorted(events, key=lambda event: event[0]))
        unpacked = os.path.join(self.folder.name, "unpacked")
        with zipfile.ZipFile(self.zip) as archive:
            archive.extractall(unpacked)
        again = build_timeline(unpacked)[0]
        self.assertEqual([event[:5] for event in events], [event[:5] for event in again])

    def test_both_apple_time_formats(self):
        self.assertEqual(apple_time(0).year, 2001)
        self.assertEqual(apple_time(817_819_300), apple_time(817_819_300_000_000_000))

    def test_records_in_the_wal_file_are_read(self):
        folder = os.path.join(self.folder.name, "wal")
        os.mkdir(folder)
        db = sqlite3.connect(os.path.join(folder, "mmssms.db"))
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE sms (date INTEGER, address TEXT, type INTEGER, body TEXT)")
        db.execute("INSERT INTO sms VALUES (1796126400000, '+447700900101', 1, 'recent')")
        db.commit()
        events = build_timeline(folder)[0]      # still open, so the record is in the -wal file
        db.close()
        self.assertEqual(events[0][4], "recent")

    def test_damaged_database_is_reported(self):
        folder = os.path.join(self.folder.name, "bad")
        os.mkdir(folder)
        with open(os.path.join(folder, "sms.db"), "wb") as handle:
            handle.write(b"not a database" * 100)
        self.assertEqual(len(build_timeline(folder)[2]), 1)


if __name__ == "__main__":
    unittest.main()
