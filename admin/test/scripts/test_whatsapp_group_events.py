"""WhatsApp - Group Events: System Event uses the labels of WhatsApp - Messages. Synthetic data."""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import whatsApp  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.artifacts import whatsAppExtended as parser  # noqa: E402  # pylint: disable=wrong-import-position


class WhatsAppGroupEventsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.db = self.root / 'ChatStorage.sqlite'
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZCONTACTJID TEXT, '
                       'ZPARTNERNAME TEXT)')
            db.execute('CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE REAL, '
                       'ZGROUPEVENTTYPE INTEGER, ZMESSAGETYPE INTEGER, ZTEXT TEXT, ZFROMJID TEXT, '
                       'ZCHATSESSION INTEGER)')
            db.execute("INSERT INTO ZWACHATSESSION VALUES (1, 'chat@g.us', 'Chat')")
            db.executemany('INSERT INTO ZWAMESSAGE VALUES (?, ?, ?, ?, NULL, NULL, 1)', [
                (1, 100.0, 2, 10),    # labelled in WhatsApp - Messages
                (2, 200.0, 121, 10),  # labelled in WhatsApp - Messages
                (3, 300.0, 7, 10),    # system row with no label
                (4, 400.0, 2, 0),     # event type on a non-system row
            ])
            db.commit()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_system_event_matches_messages_labels(self):
        ctx = SimpleNamespace(get_files_found=lambda: [str(self.db)], get_relative_path=str)
        headers, rows, _ = parser.whatsAppGroupEvents.__wrapped__(ctx)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertIn('System Event', names)
        got = [(r[names.index('Message Type (as stored)')], r[names.index('Group Event Type (as stored)')],
                r[names.index('System Event')]) for r in rows]
        self.assertEqual(got, [
            (10, 2, whatsApp._SYSTEM_EVENTS[(10, 2)]),  # pylint: disable=protected-access
            (10, 121, whatsApp._SYSTEM_EVENTS[(10, 121)]),  # pylint: disable=protected-access
            (10, 7, ''),
            (0, 2, ''),
        ])


if __name__ == '__main__':
    unittest.main()
