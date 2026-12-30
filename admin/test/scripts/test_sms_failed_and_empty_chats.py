"""sms.db: the error code of a message, chats that hold no message, and the link to an HEIC on the threaded page.

SYNTHETIC input only.
"""
import plistlib
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import sms

SCHEMA = '''
CREATE TABLE message (ROWID INTEGER PRIMARY KEY, guid TEXT, text TEXT, handle_id INTEGER, attributedBody BLOB,
    service TEXT, account TEXT, error INTEGER DEFAULT 0, date INTEGER, date_read INTEGER, date_delivered INTEGER,
    is_delivered INTEGER, is_from_me INTEGER, is_read INTEGER, is_sent INTEGER, destination_caller_id TEXT);
CREATE TABLE handle (ROWID INTEGER PRIMARY KEY, id TEXT, service TEXT);
CREATE TABLE chat (ROWID INTEGER PRIMARY KEY, properties BLOB, chat_identifier TEXT, service_name TEXT,
    account_login TEXT, last_addressed_handle TEXT, display_name TEXT, is_filtered INTEGER,
    last_read_message_timestamp INTEGER);
CREATE TABLE chat_handle_join (chat_id INTEGER, handle_id INTEGER);
CREATE TABLE chat_message_join (chat_id INTEGER, message_id INTEGER, message_date INTEGER);
CREATE TABLE attachment (ROWID INTEGER PRIMARY KEY, filename TEXT, created_date INTEGER, mime_type TEXT,
    transfer_name TEXT, total_bytes INTEGER);
CREATE TABLE message_attachment_join (message_id INTEGER, attachment_id INTEGER);
'''
RECOVERABLE = '''
CREATE TABLE chat_recoverable_message_join (chat_id INTEGER, message_id INTEGER, delete_date INTEGER);
INSERT INTO chat (ROWID, chat_identifier, service_name) VALUES (6, 'deleted@example.com', 'iMessage');
INSERT INTO message (ROWID, guid, text, date, is_from_me) VALUES (3, 'g3', 'recoverable', 3, 0);
INSERT INTO chat_recoverable_message_join VALUES (6, 3, 4);
'''
SENT = datetime(2026, 3, 1, 12, 0)


class SmsTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'sms.db'
        db = sqlite3.connect(self.path)
        db.executescript(SCHEMA)
        db.executemany('INSERT INTO handle VALUES (?, ?, ?)', [(1, 'a@example.com', 'SMS'), (2, 'b@example.com', 'SMS')])
        db.executemany(
            'INSERT INTO chat VALUES (?, ?, ?, ?, NULL, NULL, NULL, ?, ?)',
            [(1, None, 'a@example.com', 'SMS', 0, 0),
             (2, None, 'a@example.com', 'iMessage', 1, 0),
             (3, plistlib.dumps({'LSMD': SENT}), 'b@example.com', 'SMS', 2, 700_000_000_000_000_000),
             (4, b'not a plist', 'c@example.com', 'SMS', 9, 0),
             (5, None, 'd@example.com', 'SMS', None, 0)])
        db.executemany('INSERT INTO chat_handle_join VALUES (?, ?)', [(1, 1), (2, 1), (3, 2)])
        # Chat 5 has a join row that leads to no message.
        db.executemany('INSERT INTO chat_message_join VALUES (?, ?, 1)', [(1, 1), (1, 2), (5, 99)])
        db.executemany(
            'INSERT INTO message (ROWID, guid, text, date, error, is_from_me, is_sent) VALUES (?, ?, ?, ?, ?, 1, ?)',
            [(1, 'g1', 'went out', 1, 0, 1), (2, 'g2', 'did not', 2, 22, 0)])
        db.commit()
        db.close()

    def context(self):
        return SimpleNamespace(get_files_found=lambda: [str(self.path)], get_relative_path=lambda value: value,
                               get_report_folder=lambda: '', get_source_file_path=lambda value: None)

    def rows(self, function):
        headers, rows, _source = function.__wrapped__(self.context())
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows]

    def add(self, script):
        db = sqlite3.connect(self.path)
        db.executescript(script)
        db.close()

    def test_error_code_is_the_stored_value_and_blank_for_zero(self):
        with mock.patch.object(sms, 'ArtifactHtmlReport'):
            rows = {row['Message']: row for row in self.rows(sms.sms)}
        self.assertIsNone(rows['went out']['Error Code'])
        self.assertEqual(rows['went out']['Is Sent'], 'Yes')
        self.assertEqual(rows['did not']['Error Code'], 22)
        self.assertEqual(rows['did not']['Is Sent'], '')

    def test_chats_without_messages(self):
        rows = self.rows(sms.smsChatsWithoutMessages)
        self.assertEqual([row['Chat ID'] for row in rows], [2, 3, 4, 5])
        self.assertEqual([row['Conversation List'] for row in rows], ['Unknown Senders', 'Junk', 9, None])
        self.assertEqual([row['Other Chats With Messages'] for row in rows], ['1 (SMS)', None, None, None])
        self.assertEqual([row['LSMD (as stored)'] for row in rows],
                         [None, SENT.replace(tzinfo=timezone.utc), None, None])
        self.assertEqual(str(rows[1]['Last Read Message Timestamp'])[:10], '2023-03-08')
        self.assertEqual(rows[1]['Chat Participants'], 'b@example.com')

    def test_a_chat_with_only_recently_deleted_messages_is_not_listed(self):
        self.add(RECOVERABLE)
        self.assertEqual([row['Chat ID'] for row in self.rows(sms.smsChatsWithoutMessages)], [2, 3, 4, 5])

    def test_threaded_page_links_an_heic_and_draws_a_converted_copy(self):
        self.add("INSERT INTO attachment VALUES (1, '~/a.heic', 0, 'image/heic', 'a.heic', 1);"
                 "INSERT INTO message_attachment_join VALUES (1, 1);")
        for stored, wanted in (('media/a.HEIC', '<a href="media/a.HEIC">'), ('media/a.jpeg', '<img src="media/a.jpeg"')):
            with mock.patch.object(sms, 'ArtifactHtmlReport') as report, \
                    mock.patch.object(sms, 'check_in_media', return_value='ref'), \
                    mock.patch.object(sms, 'lava_get_full_media_info', return_value={'extraction_path': stored}), \
                    mock.patch.object(sms, 'render_chat', side_effect=sms.render_chat) as render:
                self.rows(sms.sms)
            self.assertTrue(report.called)
            bodies = ''.join(render.call_args.args[0]['body_to_render'])
            self.assertIn(wanted, bodies)
            self.assertEqual(bodies.count('<img'), int('<img' in wanted))


if __name__ == '__main__':
    unittest.main()
