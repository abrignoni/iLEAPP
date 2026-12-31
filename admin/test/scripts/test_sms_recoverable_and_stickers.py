"""SMS: the chat_recoverable_message_join fallback and the StickerCache attachment path.

SYNTHETIC input only: a reduced Messages database (sms.db) written here, with handles in the
reserved 555-01xx range and fixed texts and times. The extraction is a folder staged by a real
FileSeekerDir, searched with the sms artifact's own paths, and the artifact runs the way a run
calls it, through Context.

Each test carries a control that fails without the code it covers:

- the recoverable tests run again on the same database with chat_recoverable_message_join
  dropped, and the chat and delete_date go blank;
- the StickerCache test runs again with that pattern left out of the paths, and the sticker
  gets no media while an attachment under Library/SMS/Attachments still does.
"""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.artifacts import sms as sms_module  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

SMS_DIR = 'private/var/mobile/Library/SMS'
NS = 1_000_000_000
BASE = 794059200  # 2026-03-01 12:00:00 UTC as Cocoa seconds
ALICE = '+15550100001'
BOB = '+15550100002'
PNG = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR' + b'\x00' * 64
STICKER = 'StickerCache/0a1b2c3d/sticker-0001.png'
ATTACHMENT = 'Attachments/0a/00/AAAAAAAA-0000-0000-0000-000000000001/photo-0001.png'

SCHEMA = '''
CREATE TABLE handle (ROWID INTEGER PRIMARY KEY, id TEXT);
CREATE TABLE chat (ROWID INTEGER PRIMARY KEY, chat_identifier TEXT, display_name TEXT,
                   account_login TEXT);
CREATE TABLE chat_handle_join (chat_id INTEGER, handle_id INTEGER);
CREATE TABLE message (ROWID INTEGER PRIMARY KEY, guid TEXT, text TEXT, attributedBody BLOB,
                      handle_id INTEGER, service TEXT, account TEXT, date INTEGER,
                      date_read INTEGER, date_delivered INTEGER, is_from_me INTEGER,
                      is_sent INTEGER, is_delivered INTEGER, is_read INTEGER,
                      destination_caller_id TEXT, error INTEGER);
CREATE TABLE chat_message_join (chat_id INTEGER, message_id INTEGER, message_date INTEGER);
CREATE TABLE chat_recoverable_message_join (chat_id INTEGER, message_id INTEGER,
                                            delete_date INTEGER);
CREATE TABLE attachment (ROWID INTEGER PRIMARY KEY, filename TEXT, transfer_name TEXT,
                         mime_type TEXT, total_bytes INTEGER, created_date INTEGER);
CREATE TABLE message_attachment_join (message_id INTEGER, attachment_id INTEGER);
'''


def _message(rowid, text, date):
    return (rowid, f'GUID-{rowid:04d}', text, None, 1, 'iMessage', 'e:', date, 0, 0, 0, 1, 1, 0,
            ALICE)


class SmsArtifactRun(unittest.TestCase):
    """Stage a synthetic extraction and run the sms artifact over it."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        root = pathlib.Path(self.tmpdir)
        self.input = root / 'input'
        self.report = root / 'report'
        self.sms_dir = self.input / SMS_DIR
        self.sms_dir.mkdir(parents=True)
        self.db_path = self.sms_dir / 'sms.db'
        db = sqlite3.connect(self.db_path)
        try:
            db.executescript(SCHEMA)
            db.executemany('INSERT INTO handle VALUES (?, ?)', [(1, ALICE), (2, BOB)])
            db.executemany('INSERT INTO chat VALUES (?, ?, ?, ?)', [
                (1, ALICE, '', 'E:'), (2, BOB, '', 'E:'), (3, 'chat000000000000000003', 'Group', 'E:')])
            db.executemany('INSERT INTO chat_handle_join VALUES (?, ?)', [(1, 1), (2, 2), (3, 1), (3, 2)])
            self.populate(db)
            db.commit()
        finally:
            db.close()

    def tearDown(self):
        if lavafuncs.lava_db is not None:
            try:
                lavafuncs.lava_db.close()
            except sqlite3.ProgrammingError:
                pass
            lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        Context.set_output_params(None)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def populate(self, db):
        """Write the rows a test needs."""
        raise NotImplementedError

    def drop_recoverable_table(self):
        db = sqlite3.connect(self.db_path)
        try:
            db.execute('DROP TABLE chat_recoverable_message_join')
            db.commit()
        finally:
            db.close()

    def run_sms(self, patterns=None):
        """Run the artifact as a run does and return its rows as dicts keyed by header."""
        if patterns is None:
            patterns = sms_module.__artifacts_v2__['sms']['paths']
        if self.report.exists():
            if lavafuncs.lava_db is not None:
                lavafuncs.lava_db.close()
                lavafuncs.lava_db = None
            shutil.rmtree(self.report)
        data_folder = self.report / 'data'
        media_folder = self.report / 'media'
        html_media_folder = self.report / '_HTML' / 'media'
        report_folder = self.report / 'Messages'
        for folder in (data_folder, media_folder, html_media_folder, report_folder):
            folder.mkdir(parents=True, exist_ok=True)
        lavafuncs.initialize_lava(str(self.report), str(self.report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media_folder),
            data_folder=str(data_folder), output_folder_base=str(self.report)))
        seeker = FileSeekerDir(str(self.input), str(data_folder))
        found = [path for pattern in patterns for path in seeker.search(pattern)]
        self.assertTrue(any(path.endswith('sms.db') for path in found), 'sms.db was not staged')
        Context.set_report_folder(str(report_folder))
        Context.set_seeker(seeker)
        Context.set_files_found(found)
        Context.set_module_name('sms')
        Context.set_artifact_name('SMS')
        headers, rows, _source = sms_module.sms.__wrapped__(Context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]


class RecoverableChatTests(SmsArtifactRun):
    """A message with no chat_message_join row takes its chat from chat_recoverable_message_join."""

    def populate(self, db):
        db.executemany('INSERT INTO message VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)', [
            _message(1, 'Synthetic linked message', (BASE + 60) * NS),
            _message(2, 'Synthetic recently deleted message', (BASE + 120) * NS),
            _message(3, 'Synthetic message deleted twice', (BASE + 180) * NS),
        ])
        db.execute('INSERT INTO chat_message_join VALUES (1, 1, ?)', ((BASE + 60) * NS,))
        # Message 1 is still in its chat. A recoverable row for it must not move it or give
        # it a delete_date.
        # Message 2 has one recoverable row.
        # Message 3 has two. The latest delete_date names chat 2, which is neither the first
        # row inserted nor the larger chat_id, so a pick by ROWID or by chat_id gets chat 3.
        db.executemany('INSERT INTO chat_recoverable_message_join VALUES (?, ?, ?)', [
            (3, 1, (BASE + 900) * NS),
            (1, 2, (BASE + 600) * NS),
            (3, 3, (BASE + 700) * NS),
            (2, 3, (BASE + 800) * NS),
        ])

    def by_row_id(self, rows):
        result = {}
        for row in rows:
            result.setdefault(row['Message Row ID'], []).append(row)
        return result

    def test_chat_and_delete_date_come_from_the_recoverable_table(self):
        rows = self.by_row_id(self.run_sms())
        deleted = rows[2]
        self.assertEqual(len(deleted), 1)
        self.assertEqual(deleted[0]['Chat ID'], 1)
        self.assertEqual(deleted[0]['Chat Contact ID'], ALICE)
        self.assertEqual(str(deleted[0]['Recoverable delete_date'])[:19], '2026-03-01 12:10:00')

    def test_a_message_still_in_its_chat_keeps_it_and_has_no_delete_date(self):
        rows = self.by_row_id(self.run_sms())
        linked = rows[1]
        self.assertEqual(len(linked), 1)
        self.assertEqual(linked[0]['Chat ID'], 1)
        self.assertEqual(linked[0]['Recoverable delete_date'], '')

    def test_two_recoverable_rows_give_one_row_with_the_latest_delete_date(self):
        rows = self.by_row_id(self.run_sms())
        twice = rows[3]
        self.assertEqual(len(twice), 1)
        self.assertEqual(twice[0]['Chat ID'], 2)
        self.assertEqual(twice[0]['Chat Contact ID'], BOB)
        self.assertEqual(str(twice[0]['Recoverable delete_date'])[:19], '2026-03-01 12:13:20')
        self.assertEqual(len(self.run_sms()), 3)

    def test_control_without_the_recoverable_table_the_chat_is_blank(self):
        self.drop_recoverable_table()
        rows = self.by_row_id(self.run_sms())
        self.assertEqual(rows[1][0]['Chat ID'], 1)
        for rowid in (2, 3):
            self.assertEqual(len(rows[rowid]), 1)
            self.assertIsNone(rows[rowid][0]['Chat ID'])
            self.assertIsNone(rows[rowid][0]['Chat Contact ID'])
            self.assertEqual(rows[rowid][0]['Recoverable delete_date'], '')


class StickerCacheTests(SmsArtifactRun):
    """A sticker stored under Library/SMS/StickerCache gets media."""

    def populate(self, db):
        db.executemany('INSERT INTO message VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)', [
            _message(1, 'Synthetic message with a photo', (BASE + 60) * NS),
            _message(2, None, (BASE + 120) * NS),
        ])
        db.executemany('INSERT INTO chat_message_join VALUES (1, ?, ?)',
                       [(1, (BASE + 60) * NS), (2, (BASE + 120) * NS)])
        db.executemany('INSERT INTO attachment VALUES (?, ?, ?, ?, ?, ?)', [
            (1, f'~/Library/SMS/{ATTACHMENT}', 'photo-0001.png', 'image/png', len(PNG), BASE + 60),
            (2, f'~/Library/SMS/{STICKER}', 'sticker-0001.png', 'image/png', len(PNG), BASE + 120),
        ])
        db.executemany('INSERT INTO message_attachment_join VALUES (?, ?)', [(1, 1), (2, 2)])
        for rel_path, tag in ((ATTACHMENT, b'photo'), (STICKER, b'sticker')):
            path = self.input / SMS_DIR / rel_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(PNG + tag)

    def media(self, patterns=None):
        return {row['Attachment Name']: row['Attachment File'] for row in self.run_sms(patterns)}

    @staticmethod
    def media_source(media_ref_id):
        return lavafuncs.lava_db.execute(
            'SELECT i.source_path FROM _lava_media_references r '
            'JOIN _lava_media_items i ON i.id = r.media_item_id WHERE r.id = ?',
            (media_ref_id,)).fetchone()[0]

    def test_a_sticker_under_sticker_cache_gets_media(self):
        media = self.media()
        self.assertIsNotNone(media['sticker-0001.png'])
        self.assertEqual(self.media_source(media['sticker-0001.png']), f'{SMS_DIR}/{STICKER}')
        self.assertIsNotNone(media['photo-0001.png'])
        self.assertEqual(self.media_source(media['photo-0001.png']), f'{SMS_DIR}/{ATTACHMENT}')

    def test_control_without_the_sticker_cache_pattern_the_sticker_gets_no_media(self):
        paths = sms_module.__artifacts_v2__['sms']['paths']
        without = tuple(p for p in paths if 'StickerCache' not in p)
        self.assertEqual(len(without), len(paths) - 1)
        media = self.media(without)
        self.assertIsNone(media['sticker-0001.png'])
        self.assertIsNotNone(media['photo-0001.png'])


if __name__ == '__main__':
    unittest.main()
