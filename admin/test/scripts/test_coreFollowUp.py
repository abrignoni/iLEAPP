"""coreFollowUp reads the items of CoreFollowUp's items.db with their notifications.

The database is synthetic, written here, so no value comes from an extraction. The cases are an
item with a notification, an item without one (each row with its Source File), and a file named
items.db that is not a database (logged, skipped), plus the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import coreFollowUp as module

STORE = os.path.join('private', 'var', 'mobile', 'Library', 'CoreFollowUp')
STORE_POSIX = STORE.replace(os.sep, '/')


class CoreFollowUpTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _folder(self, image):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder)
        return os.path.join(folder, 'items.db')

    def _store(self):
        path = self._folder('a')
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, uuid TEXT, client_identifier TEXT, '
                   'group_identifier TEXT, category_identifier TEXT, target_bundle_identifier TEXT, title TEXT, '
                   'body TEXT)')
        db.execute('CREATE TABLE notifications (item_id INTEGER, creationDate REAL, relevance_date REAL, '
                   'title TEXT, body TEXT)')
        db.execute("INSERT INTO items VALUES (1, 'U1', 'com.example.client', 'G', 'C', 'com.example.app', "
                   "'Item title', 'Item body')")
        db.execute("INSERT INTO items VALUES (2, 'U2', 'com.example.client', NULL, NULL, NULL, 'Second', "
                   "'Second body')")
        db.execute("INSERT INTO notifications VALUES (1, 1700000000, 1700000600, 'Shown title', NULL)")
        db.commit()
        db.close()
        return path

    def _not_a_database(self):
        path = self._folder('b')
        with open(path, 'wb') as handle:
            handle.write(b'not a database' * 10)
        return path

    def _run(self, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'))
        return module.coreFollowUps.__wrapped__(context)

    def test_items_with_and_without_notification(self):
        store = self._store()
        headers, rows, source = self._run([store, store + '-shm'])
        self.assertEqual(headers[0], ('Notification Created', 'datetime'))
        self.assertEqual(rows, [
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 22, 23, 20, tzinfo=timezone.utc), 'U1', 'com.example.client', 'G', 'C',
             'com.example.app', 'Shown title', 'Item body', 'a/' + STORE_POSIX + '/items.db'),
            ('', '', 'U2', 'com.example.client', None, None, None, 'Second', 'Second body',
             'a/' + STORE_POSIX + '/items.db'),
        ])
        self.assertEqual(source, store)

    def test_items_without_notifications_table_and_infinite_time(self):
        path = self._folder('c')
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, uuid TEXT, client_identifier TEXT, '
                   'group_identifier TEXT, category_identifier TEXT, target_bundle_identifier TEXT, title TEXT, '
                   'body TEXT)')
        db.execute("INSERT INTO items VALUES (1, 'U3', 'com.example.client', NULL, NULL, NULL, 'T', 'B')")
        db.commit()
        db.close()
        _, rows, source = self._run([path])
        self.assertEqual(rows, [('', '', 'U3', 'com.example.client', None, None, None, 'T', 'B',
                                 'c/' + STORE_POSIX + '/items.db')])
        self.assertEqual(source, path)
        self.assertEqual(module._unix(float('inf')), '')  # pylint: disable=protected-access

    def test_bad_file_is_skipped(self):
        _, rows, source = self._run([self._not_a_database()])
        self.assertEqual((rows, source), ([], ''))

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/CoreFollowUp/items.db'
        decoy = 'x/private/var/mobile/Library/CoreFollowUp/items.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
