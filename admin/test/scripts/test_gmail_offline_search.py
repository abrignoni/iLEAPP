"""Gmail offline search: the sender split and the store's own "has" column.

All data is synthetic.
"""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts.gmail import gmailOfflineSearch  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

TS = 1756684800000.0  # 2025-09-01 00:00:00 UTC


class TestGmailOfflineSearch(unittest.TestCase):

    def setUp(self):
        self.tmpdir = pathlib.Path(tempfile.mkdtemp())
        Context.clear()

    def tearDown(self):
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _rows(self, messages, columns=10):
        """messages: (sender, has) pairs, written to a store with that many positional columns."""
        account = self.tmpdir / 'user@example.com'
        account.mkdir()
        store = account / 'searchsqlitedb'
        db = sqlite3.connect(store)
        db.execute('CREATE TABLE offline_search_content (id INTEGER PRIMARY KEY, '
                   + ', '.join(f'c{i}' for i in range(columns)) + ')')
        for sender, has in messages:
            values = (TS, 'thread-1', 'msg-1', sender, 'to@example.com', '', '', 'Subject', 'Body', has)[:columns]
            db.execute(f"INSERT INTO offline_search_content VALUES (NULL, {', '.join('?' * columns)})", values)
        db.commit()
        db.close()
        Context.set_files_found([str(store)])
        headers, rows, _source = gmailOfflineSearch.__wrapped__(Context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def _sender(self, sender):
        row = self._rows([(sender, '')])[0]
        return row['Sender Name'], row['Sender Email']

    def test_name_and_address(self):
        self.assertEqual(self._sender('Example Name,name@example.com'), ('Example Name', 'name@example.com'))

    def test_address_alone_is_the_sender_email(self):
        self.assertEqual(self._sender('name@example.com'), ('', 'name@example.com'))

    def test_text_alone_is_the_sender_name(self):
        self.assertEqual(self._sender('(unknown sender)'), ('(unknown sender)', ''))

    def test_name_that_holds_a_comma(self):
        self.assertEqual(self._sender('Name, Example,name@example.com'), ('Name, Example', 'name@example.com'))

    def test_comma_with_no_address_stays_whole(self):
        self.assertEqual(self._sender('Example, Inc.'), ('Example, Inc.', ''))

    def test_sender_with_no_value_keeps_the_row(self):
        self.assertEqual(self._sender(None), ('', ''))

    def test_has_is_shown_as_stored(self):
        rows = self._rows([('name@example.com', 'attachment'), ('name@example.com', '')])
        self.assertEqual([r['Has (as stored)'] for r in rows], ['attachment', ''])
        self.assertEqual([(r['Body'], r['Thread ID'], r['Message ID']) for r in rows],
                         [('Body', 'thread-1', 'msg-1')] * 2)

    def test_store_without_the_has_column_keeps_its_rows(self):
        rows = self._rows([('Example Name,name@example.com', None)], columns=9)
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]['Has (as stored)'])
        self.assertEqual((rows[0]['Subject'], rows[0]['Body'], rows[0]['Message ID']), ('Subject', 'Body', 'msg-1'))


if __name__ == '__main__':
    unittest.main()
