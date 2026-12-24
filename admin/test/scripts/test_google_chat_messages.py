"""Google Chat reports deleted messages, edit and delete times, and tells groups apart by ID.

A deleted message keeps a row whose sender is the word tombstone, so a join to users dropped it,
and two conversations with one name were shown as one. Every value here is constructed.
"""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from admin.test.scripts.test_google_chat_calls import (  # pylint: disable=wrong-import-position
    ENDED_UTC, LINK, ended_call)
from scripts.artifacts import googleChat  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

SENT = 1_700_000_000_000_000
SENT_UTC = datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc)
NONE = b'\xfe\xff\x00'


def _run(store):
    """ The artifact's rows for one store, as dicts keyed by header. """
    class _Context(Context):
        """ A context holding only the constructed store. """
        @staticmethod
        def get_files_found():
            return [str(store)]

        @staticmethod
        def get_relative_path(full_path):
            return pathlib.Path(full_path).name

    headers, rows, _source = getattr(googleChat.google_chat, '__wrapped__')(_Context)
    headers = [header[0] if isinstance(header, tuple) else header for header in headers]
    return headers, [dict(zip(headers, row)) for row in rows]


class GoogleChatMessagesTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            live = pathlib.Path(folder) / 'live.db'
            store = pathlib.Path(folder) / 'user_accounts' / 'owner' / 'dynamite.db'
            store.parent.mkdir(parents=True)
            db = sqlite3.connect(live, isolation_level=None)
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA wal_autocheckpoint=0')
            db.execute('CREATE TABLE topic_messages (id, group_id, topic_id, creator_id, group_type, '
                       'create_time, edit_time, text_body, annotation, reactions, delete_time, '
                       'is_tombstone)')
            db.execute('CREATE TABLE Groups (group_id, name)')
            db.execute('CREATE TABLE users (user_id, name)')
            db.execute("INSERT INTO users VALUES ('owner', 'User A'), ('2', 'User B')")
            db.execute("INSERT INTO Groups VALUES ('g1', 'Same name'), ('g2', 'Same name')")
            for number, (message, group, sender, text) in enumerate((
                    ('m1', 'g1', 'owner', 'one'), ('m2', 'g2', '2', 'two'),
                    ('m3', 'g2', '2', 'three'), ('m4', 'g1', 'not in users', 'four'))):
                db.execute('INSERT INTO topic_messages VALUES (?,?,?,?,2,?,NULL,?,?,?,NULL,0)',
                           (message, group, 't', sender, SENT + number * 1_000_000, text, NONE, NONE))
            db.execute("INSERT INTO topic_messages VALUES ('m5', 'g1', 't', 'owner', 2, ?, NULL, '', "
                       "?, ?, NULL, 0)", (SENT + 4_000_000, ended_call(), NONE))
            db.execute("UPDATE topic_messages SET edit_time = ? WHERE id = 'm1'", (SENT + 5_000_000,))
            db.execute("UPDATE topic_messages SET creator_id = 'tombstone', text_body = '', "
                       "is_tombstone = 1, delete_time = ? WHERE id = 'm3'", (SENT + 9_000_000,))
            for suffix in ('', '-wal'):
                shutil.copyfile(f'{live}{suffix}', f'{store}{suffix}')
            db.close()

            cls.headers, cls.rows = _run(store)

    def _row(self, message, origin):
        found = [row for row in self.rows
                 if (row['Message ID'], row['Record Origin']) == (message, origin)]
        self.assertEqual(len(found), 1)
        return found[0]

    def test_a_deleted_message_is_reported_once_without_a_sender_or_a_direction(self):
        row = self._row('m3', 'Deleted')
        self.assertEqual(row['Timestamp'], SENT_UTC.replace(second=22))
        self.assertEqual(row['Delete Time'], SENT_UTC.replace(second=29))
        self.assertEqual((row['Is Sent'], row['Message Author'], row['Message']), ('', None, ''))
        self.assertEqual((row['Group ID'], row['Conversation Name']), ('g2', 'Same name'))

    def test_its_earlier_text_is_a_row_with_the_same_ids(self):
        row = self._row('m3', 'Earlier version')
        self.assertEqual((row['Message'], row['Message Author'], row['Is Sent'], row['Group ID']),
                         ('three', 'User B', 0, 'g2'))
        self.assertEqual(row['Delete Time'], '')

    def test_edit_time(self):
        self.assertEqual(self._row('m1', 'Live')['Edit Time'], SENT_UTC.replace(second=25))
        self.assertEqual(self._row('m2', 'Live')['Edit Time'], '')

    def test_a_sender_the_users_table_lacks_does_not_drop_the_message(self):
        row = self._row('m4', 'Live')
        self.assertEqual((row['Message'], row['Message Author'], row['Is Sent']), ('four', None, 0))
        self.assertEqual(len(self.rows), 6)

    def test_a_call_fills_its_own_columns(self):
        row = self._row('m5', 'Live')
        self.assertEqual((row['Timestamp'], row['Call End Time'], row['Call Status'], row['Meeting Link']),
                         (SENT_UTC.replace(second=24), ENDED_UTC, 'CALL_ENDED', LINK))

    def test_a_message_without_a_call_leaves_the_call_columns_blank(self):
        for row in self.rows:
            if row['Message ID'] != 'm5':
                self.assertEqual((row['Call End Time'], row['Call Status'], row['Meeting Link']),
                                 ('', '', ''))

    def test_the_conversation_view_splits_by_group_and_shows_the_name(self):
        view = googleChat.__artifacts_v2__['google_chat']['data_views']['conversation']
        self.assertEqual(view['conversationDiscriminatorColumn'], 'Group ID')
        self.assertEqual(view['conversationLabelColumn'], 'Conversation Name')
        for role, header in view.items():
            if role != 'directionSentValue':
                self.assertIn(header, self.headers)
        self.assertEqual(self._row('m1', 'Live')['Group ID'], 'g1')

    def test_a_store_without_the_edit_and_delete_columns_keeps_its_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            store = pathlib.Path(folder) / 'user_accounts' / 'owner' / 'dynamite.db'
            store.parent.mkdir(parents=True)
            db = sqlite3.connect(store)
            db.execute('CREATE TABLE topic_messages (id, group_id, topic_id, creator_id, group_type, '
                       'create_time, text_body, annotation, reactions)')
            db.execute('CREATE TABLE Groups (group_id, name)')
            db.execute('CREATE TABLE users (user_id, name)')
            db.execute("INSERT INTO topic_messages VALUES ('m1', 'g1', 't', 'owner', 2, ?, 'one', ?, ?)",
                       (SENT, NONE, NONE))
            db.commit()
            db.close()
            _headers, rows = _run(store)
        self.assertEqual([(row['Message'], row['Edit Time'], row['Delete Time'], row['Record Origin'])
                          for row in rows], [('one', '', '', 'Live')])


if __name__ == '__main__':
    unittest.main()
