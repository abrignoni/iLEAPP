"""Read CoreFollowUp items and notification dates from synthetic stores."""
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
                   'body TEXT, expiration_date REAL)')
        db.execute('CREATE TABLE notifications (item_id INTEGER, creationDate REAL, relevance_date REAL, '
                   'title TEXT, body TEXT)')
        db.execute("INSERT INTO items VALUES (1, 'U1', 'com.example.client', 'G', 'C', 'com.example.app', "
                   "'Item title', 'Item body', 1700001200)")
        db.execute("INSERT INTO items VALUES (2, 'U2', 'com.example.client', NULL, NULL, NULL, 'Second', "
                   "'Second body', NULL)")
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
        self.assertEqual(headers[:3], (('Notification Created', 'datetime'), ('Relevant', 'datetime'),
                                      ('Item Expiration', 'datetime')))
        self.assertEqual(headers[-4:], ('Item Title', 'Item Body', 'Notification Title', 'Notification Body'))
        self.assertCountEqual(rows, [
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 22, 23, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 22, 33, 20, tzinfo=timezone.utc),
             'U1', 'com.example.client', 'G', 'C', 'com.example.app', 'Item title', 'Item body', 'Shown title', None),
            ('', '', '', 'U2', 'com.example.client', None, None, None, 'Second', 'Second body', None, None),
        ])
        self.assertEqual(source, store)

    def test_older_items_and_partial_notifications(self):
        store = self._folder('old')
        db = sqlite3.connect(store)
        db.executescript("""
            CREATE TABLE items (id INTEGER PRIMARY KEY, uuid TEXT, title TEXT, body TEXT);
            INSERT INTO items VALUES (1, 'U3', 'Item title', 'Item body');
            CREATE TABLE notifications (item_id INTEGER, creationDate REAL, title TEXT);
            INSERT INTO notifications VALUES (1, 1700000000, 'Notification title');
        """)
        db.close()
        _, rows, source = self._run([store])
        self.assertEqual(rows, [(datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
                                 '', '', 'U3', None, None, None, None, 'Item title', 'Item body', 'Notification title', None)])
        self.assertEqual(source, store)

    def test_empty_store_and_missing_join_key(self):
        store = self._store()
        empty = self._folder('empty')
        for path in (store, empty):
            db = sqlite3.connect(path)
            if path == empty:
                db.execute('CREATE TABLE items (id INTEGER PRIMARY KEY)')
            else:
                db.execute('DROP TABLE notifications')
                db.execute('CREATE TABLE notifications (title TEXT)')
                db.execute("INSERT INTO notifications VALUES ('Unrelated')")
            db.commit()
            db.close()
        _, rows, source = self._run([empty, store])
        self.assertCountEqual([row[-4] for row in rows], ['Item title', 'Second'])
        self.assertEqual(source, store)

    def test_unrepresentable_seconds_are_blank(self):
        self.assertEqual(module._unix(1000000000000), '')  # pylint: disable=protected-access

    def test_bad_file_is_skipped(self):
        _, rows, source = self._run([self._not_a_database()])
        self.assertEqual((rows, source), ([], ''))

    def test_nested_copy_under_subdirectory_is_skipped(self):
        store = self._store()
        nested = os.path.join(self.root, 'a', STORE, 'items.db.backup', 'items.db')
        os.makedirs(os.path.dirname(nested))
        shutil.copy2(store, nested)
        _, rows, source = self._run([store, nested])
        self.assertCountEqual([row[3] for row in rows], ['U1', 'U2'])
        self.assertEqual(source, store)

    def test_a_file_given_on_its_own_is_read(self):
        store = self._store()
        alone = os.path.join(self.root, 'items.db')
        shutil.copy2(store, alone)
        _, rows, source = self._run([alone])
        self.assertCountEqual([row[3] for row in rows], ['U1', 'U2'])
        self.assertEqual(source, alone)

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/CoreFollowUp/items.db'
        decoy = 'x/private/var/mobile/Library/CoreFollowUp/items.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
