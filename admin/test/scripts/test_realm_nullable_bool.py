"""Nullable true/false columns in Realm files older than file format 10.

The fixture is format9_nullable_bool.realm from crush-forensics
(github.com/kalink0/crush-forensics, commit e4ad3446b2cea4a9a7a25275b7ce58e5ac49bb9c,
Apache-2.0), contributed there by jsibitoye. Realm Core v5.23.9 wrote it and its
records are synthetic. Both tables hold the same five records; only the column
order differs, because the first decoded column sets the row count.
"""

import hashlib
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.realm_parser import parse_realm_file  # pylint: disable=wrong-import-position

FIXTURE = REPO_ROOT / 'admin' / 'test' / 'fixtures' / 'format9_nullable_bool.realm'
FIXTURE_SHA256 = '44bfe5a9567be76382513b426c4600e6d058accc634971f5198869e110878543'


class RealmNullableBoolTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.parsed = parse_realm_file(str(FIXTURE))

    def _column(self, table_name, column_name):
        table = self.parsed['active'][table_name]
        return table['columns'][table['column_names'].index(column_name)]

    def test_fixture_is_the_published_file_and_is_pre_cluster(self):
        self.assertEqual(hashlib.sha256(FIXTURE.read_bytes()).hexdigest(), FIXTURE_SHA256)
        self.assertEqual(self.parsed['pre_cluster_format'], 9)

    def test_null_marker_is_not_read_as_a_row(self):
        for name in ('class_Flags', 'class_ById'):
            with self.subTest(table=name):
                self.assertEqual(self.parsed['active'][name]['row_count'], 5)
                flags = self._column(name, 'flag')
                self.assertEqual(flags, [True, None, False, True, False])
                self.assertTrue(all(v is None or isinstance(v, bool) for v in flags))

    def test_other_columns_are_unchanged(self):
        for name in ('class_Flags', 'class_ById'):
            with self.subTest(table=name):
                self.assertEqual(self._column(name, 'id'), [1, 2, 3, 4, 5])
                active = self._column(name, 'active')
                self.assertEqual(active, [False, True, False, True, False])
                self.assertTrue(all(isinstance(v, bool) for v in active))


if __name__ == '__main__':
    unittest.main()
