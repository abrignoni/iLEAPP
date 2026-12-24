"""Synthetic checks for the Google Duo and Google Meet artifacts. All values are invented."""
import os
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from scripts.artifacts import googleDuo  # pylint: disable=wrong-import-position

SCHEMA = '''
CREATE TABLE contact (record_id INTEGER PRIMARY KEY, contact_id TEXT, contact_name TEXT,
    contact_number_label TEXT, contact_sync_date INTEGER,
    contact_reg_data_timestamp INTEGER DEFAULT 0);
CREATE TABLE call_history (record_id INTEGER PRIMARY KEY, call_history_other_user_id TEXT,
    call_history_timestamp REAL, call_history_is_outgoing_call BOOLEAN,
    call_history_user_action INTEGER DEFAULT 0, call_history_duration REAL DEFAULT 0,
    call_history_is_video_call BOOLEAN, call_history_local_user_id TEXT);
CREATE TABLE media_clip_v2 (record_id INTEGER PRIMARY KEY, media_clip_clip_id TEXT,
    media_clip_message_id TEXT, media_clip_remote_user_id TEXT,
    media_clip_content_size INTEGER DEFAULT 0, media_clip_transferred_size INTEGER DEFAULT 0,
    media_clip_creation_date INTEGER DEFAULT 0, media_clip_local_id TEXT,
    media_clip_md5_checksum TEXT, media_clip_message_date INTEGER DEFAULT 0,
    media_clip_source INTEGER DEFAULT 0, media_clip_text_representation TEXT,
    media_clip_viewed_date INTEGER DEFAULT 0);
CREATE TABLE media_clip_remote_user (record_id INTEGER PRIMARY KEY,
    media_clip_remote_user_clip_id TEXT, media_clip_remote_user_remote_user_id TEXT);
INSERT INTO contact VALUES (1, 'user-a', 'Name A', 'mobile', 1700000000000000, 1690000000000000);
INSERT INTO contact VALUES (2, 'user-b', NULL, NULL, 1700000000000000, 0);
INSERT INTO call_history VALUES (1, 'user-a', 1700000100, 1, 2, 65, 1, 'local');
INSERT INTO call_history VALUES (2, 'user-b', 1700000200, 0, 16, 0, 0, 'local');
INSERT INTO media_clip_v2 (media_clip_clip_id, media_clip_message_id, media_clip_creation_date,
    media_clip_message_date, media_clip_viewed_date)
    VALUES ('clip-1', 'msg-1', 1700000000000000, 1700000001000000, 1700000002000000);
INSERT INTO media_clip_v2 (media_clip_clip_id, media_clip_message_id, media_clip_remote_user_id)
    VALUES ('clip-2', 'msg-2', 'user-direct');
INSERT INTO media_clip_v2 (media_clip_clip_id, media_clip_message_id) VALUES ('clip-3', 'msg-3');
INSERT INTO media_clip_remote_user VALUES (1, 'clip-1', 'user-b');
INSERT INTO media_clip_remote_user VALUES (2, 'clip-2', 'user-c');
INSERT INTO media_clip_remote_user VALUES (3, 'clip-1', 'user-a');
'''


class GoogleDuoTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = os.path.join(folder.name, 'DataStore')
        with open(os.path.join(folder.name, 'msg-1.png'), 'wb') as clip:
            clip.write(b'synthetic')
        connection = sqlite3.connect(self.db)
        connection.executescript(SCHEMA)
        connection.close()
        files = [self.db, clip.name]
        self.context = SimpleNamespace(get_files_found=lambda: files,
                                       get_relative_path=os.path.basename)

    def rows(self, function):
        with mock.patch.object(googleDuo, 'check_in_media', os.path.basename):
            headers, data_list, _ = function.__wrapped__(self.context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in data_list:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in data_list]

    def test_contact_registration_timestamp_of_zero_is_blank(self):
        first, second = self.rows(googleDuo.googleDuoContacts)
        self.assertEqual(first['Registration Data Timestamp'], '2023-07-22 04:26:40')
        self.assertEqual(first['Sync Date'], '2023-11-14 22:13:20')
        self.assertEqual((first['Name'], first['ID'], first['Number Label']),
                         ('Name A', 'user-a', 'mobile'))
        self.assertIsNone(second['Registration Data Timestamp'])

    def test_call_keeps_user_action_as_stored(self):
        rows = self.rows(googleDuo.googleDuoCallHistory)
        self.assertEqual([r['User Action (as stored)'] for r in rows], [2, 16])
        self.assertEqual([r['Call Duration'] for r in rows], ['00:01:05', '00:00:00'])

    def test_clip_with_several_remote_users_is_one_row(self):
        rows = self.rows(googleDuo.googleDuoClips)
        self.assertEqual([r['Message ID'] for r in rows], ['msg-1', 'msg-2', 'msg-3'])
        self.assertEqual([r['Remote User ID'] for r in rows],
                         ['user-b, user-a', 'user-direct', None])
        self.assertEqual([r['Clip'] for r in rows], ['msg-1.png', '', ''])

    def test_store_without_the_remote_user_table_keeps_its_clips(self):
        connection = sqlite3.connect(self.db)
        connection.execute('DROP TABLE media_clip_remote_user')
        connection.commit()
        connection.close()
        rows = self.rows(googleDuo.googleDuoClips)
        self.assertEqual([r['Message ID'] for r in rows], ['msg-1', 'msg-2', 'msg-3'])
        self.assertEqual([r['Remote User ID'] for r in rows], [None, 'user-direct', None])

    def test_clip_dates_of_zero_are_blank(self):
        rows = self.rows(googleDuo.googleDuoClips)
        dates = [[r[c] for c in ('Creation Date', 'Message Date', 'Viewed Date')] for r in rows]
        self.assertEqual(dates[0], ['2023-11-14 22:13:20', '2023-11-14 22:13:21',
                                    '2023-11-14 22:13:22'])
        self.assertEqual(dates[1], [None, None, None])


if __name__ == '__main__':
    unittest.main()
