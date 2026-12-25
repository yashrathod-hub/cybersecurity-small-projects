"""Create sample_extraction.zip with made-up Android and iPhone databases."""
import os
import sqlite3
import tempfile
import zipfile

ANDROID = "android/data/data/com.android.providers"
IPHONE = "iphone/private/var/mobile/Library"
FILES = {
    f"{ANDROID}.telephony/databases/mmssms.db": """
        CREATE TABLE sms (_id INTEGER PRIMARY KEY, address TEXT, date INTEGER, type INTEGER, body TEXT);
        INSERT INTO sms VALUES (1, '+447700900101', 1796126400000, 1, 'Are you at the office?');
        INSERT INTO sms VALUES (2, '+447700900101', 1796126460000, 2, 'Yes, until six');""",
    f"{ANDROID}.contacts/databases/calllog.db": """
        CREATE TABLE calls (_id INTEGER PRIMARY KEY, number TEXT, date INTEGER, duration INTEGER, type INTEGER);
        INSERT INTO calls VALUES (1, '+447700900102', 1796126430000, 0, 3);""",
    f"{IPHONE}/SMS/sms.db": """
        CREATE TABLE handle (ROWID INTEGER PRIMARY KEY, id TEXT);
        CREATE TABLE message (ROWID INTEGER PRIMARY KEY, text TEXT, handle_id INTEGER, date INTEGER, is_from_me INTEGER);
        INSERT INTO handle VALUES (1, '+447700900103');
        INSERT INTO message VALUES (1, 'Meeting moved to 3pm', 1, 817819300000000000, 0);""",
    f"{IPHONE}/CallHistoryDB/CallHistory.storedata": """
        CREATE TABLE ZCALLRECORD (Z_PK INTEGER PRIMARY KEY, ZADDRESS TEXT, ZDATE REAL, ZDURATION REAL,
                                  ZORIGINATED INTEGER, ZANSWERED INTEGER);
        INSERT INTO ZCALLRECORD VALUES (1, '+447700900103', 817819400, 42.0, 1, 1);""",
}


def build(path):
    with tempfile.TemporaryDirectory() as folder, zipfile.ZipFile(path, "w") as archive:
        for number, (name, script) in enumerate(FILES.items()):
            temporary = os.path.join(folder, f"{number}.db")
            db = sqlite3.connect(temporary)
            db.executescript(script)
            db.close()
            archive.write(temporary, name)


if __name__ == "__main__":
    build("sample_extraction.zip")
    print("Created sample_extraction.zip")
