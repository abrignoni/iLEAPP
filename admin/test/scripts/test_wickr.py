"""Wickr message visibility values and the source named for the keychain artifact.

Every value here is synthetic.
"""
import os
import plistlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts import ios_keychain
from scripts.artifacts import wickr


class TestWickrMessageVisibility(unittest.TestCase):
    def messages(self, visible_column, values):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, 'wickrLocal.sqlite')
            db = sqlite3.connect(path)
            extra = f', {visible_column}' if visible_column else ''
            db.executescript(f'''
                CREATE TABLE ZWICKR_MESSAGE (Z_PK INTEGER, ZTIMESTAMP, ZFULLTYPE, ZPRIMARYTYPE, ZISREAD,
                    ZISSTARRED, ZISLOCKED, ZISSYNCED, ZCLEANUPTIME, ZMSGID, ZCONVO, ZUSERSENDER{extra});
                CREATE TABLE ZSECEX_CONVO (Z_PK INTEGER, ZVGROUPID);
                CREATE TABLE ZSECEX_USER (Z_PK INTEGER, ZUSERIDHASH);
            ''')
            for index, value in enumerate(values):
                row = [index, 700000000 + index, 1000, 1, 1, 0, 0, 1, 702592000, f'synthetic{index}', 1, 1]
                row += [value] if visible_column else []
                db.execute(f'INSERT INTO ZWICKR_MESSAGE VALUES ({",".join("?" * len(row))})', row)
            db.commit()
            db.close()
            headers, rows, _ = wickr.wickr_messages.__wrapped__(
                SimpleNamespace(get_files_found=lambda: [path]))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows]

    def test_visible_value_is_reported_as_stored(self):
        rows = self.messages('ZISVISIBLE', [1, 0, None])
        self.assertEqual([row['ZISVISIBLE (as stored)'] for row in rows], [1, 0, None])
        self.assertEqual([row['Message ID'] for row in rows], ['synthetic0', 'synthetic1', 'synthetic2'])
        self.assertEqual([row['Is Synced'] for row in rows], ['Yes'] * 3)

    def test_store_without_the_column_keeps_its_rows(self):
        rows = self.messages('', [None, None])
        self.assertEqual([row['ZISVISIBLE (as stored)'] for row in rows], [None, None])


class TestWickrKeychainSource(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.keychain = os.path.join(folder.name, 'synthetic_keychain.plist')
        with open(self.keychain, 'wb') as handle:
            plistlib.dump({'genp': [{'agrp': 'W8RC3R952A.synthetic', 'acct': 'userID',
                                     'v_Data': b'synthetic'}]}, handle)

    def run_artifact(self, active, supplied):
        context = SimpleNamespace(get_files_found=lambda: ['/case/data/wickrLocal.sqlite'],
                                  get_keychain_path=lambda: supplied)
        with patch.object(wickr, 'active_keychain_path', return_value=active), \
                patch.object(wickr, 'logfunc'), patch.object(ios_keychain, 'logfunc'):
            return wickr.wickr_keychain_account.__wrapped__(context)

    def test_keychain_from_the_extraction_is_the_source(self):
        _, rows, source = self.run_artifact(self.keychain, None)
        self.assertEqual(rows, [('User ID', 'userID', 'synthetic', 9)])
        self.assertEqual(source, self.keychain)

    def test_supplied_keychain_is_named_without_its_folder(self):
        _, rows, source = self.run_artifact(self.keychain, self.keychain)
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, 'synthetic_keychain.plist')

    def test_no_keychain_names_no_source(self):
        _, rows, source = self.run_artifact(None, None)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
