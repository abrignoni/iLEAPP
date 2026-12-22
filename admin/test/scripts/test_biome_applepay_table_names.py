"""The ApplePay.Security.Features tables are read whatever the letter case of their names."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import biomeApplePaySecurity as module  # noqa: E402


class TableNames(unittest.TestCase):

    def openings(self, table):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / module.DB_BASENAME
            db = sqlite3.connect(path)
            db.execute(f'CREATE TABLE {table} (eventTimestamp, bundleID, starting, launchType)')
            db.execute(f'INSERT INTO {table} VALUES (1700000000.5, ?, 1, ?)', ('com.example.app', 'x'))
            db.commit()
            db.close()
            context = mock.Mock()
            context.get_files_found.return_value = [str(path)]
            with mock.patch.object(module, 'logfunc') as log:
                _, rows, source = module.biomeDbAppOpenings.__wrapped__(context)
            self.assertEqual(source, str(path))
            return [row[1:] for row in rows], log.called

    def test_both_spellings_are_read(self):
        for table in ('AppOpeningsRawMatView', 'appopeningsrawmatview'):
            with self.subTest(table=table):
                self.assertEqual(self.openings(table), ([('com.example.app', 1, 'x')], False))

    def test_an_absent_table_is_logged(self):
        self.assertEqual(self.openings('something_else'), ([], True))


if __name__ == '__main__':
    unittest.main()
