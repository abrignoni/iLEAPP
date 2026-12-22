"""Apple Wallet - Nano Passes: the text of the stored plists. The PASS table and its values are made up."""
import os
import plistlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

from scripts.artifacts import appleWalletPasses as parser


class NanoPassesTests(unittest.TestCase):

    def _contents(self, blob):
        """(front, back, encoded) text of a row that stores blob in all three plist columns."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'nanopasses.sqlite3')
            with closing(sqlite3.connect(path)) as db:
                db.execute('CREATE TABLE PASS (UNIQUE_ID, ORGANIZATION_NAME, TYPE_ID, LOCALIZED_DESCRIPTION, '
                           'INGESTED_DATE, DELETE_PENDING, ENCODED_PASS, FRONT_FIELD_BUCKETS, BACK_FIELD_BUCKETS)')
                db.execute("INSERT INTO PASS VALUES ('id', 'org', 'type', 'text', 1, 0, ?, ?, ?)", (blob,) * 3)
                db.commit()
            context = SimpleNamespace(get_files_found=lambda: [path], get_relative_path=os.path.basename)
            headers, rows, _ = parser.get_appleWalletNanoPasses.__wrapped__(context)
        self.assertEqual(len(rows), 1)
        return [rows[0][headers.index(name)] for name in
                ('Front Fields Content', 'Back Fields Content', 'Encoded Pass Content')]

    def test_dictionary_shows_keys_and_values(self):
        for text in self._contents(plistlib.dumps({'gate': 'A1', 'seat': 12})):
            self.assertIn('gate: A1', text)
            self.assertIn('seat: 12', text)

    def test_list_items_are_unchanged(self):
        front, back, encoded = self._contents(plistlib.dumps([{'gate': 'A1'}, ['x', 'y'], 'z']))
        self.assertEqual(front, 'gate: A1<br><br>x<br><br>y<br><br>z<br><br>')
        self.assertEqual(encoded, front)
        self.assertEqual(back, 'gate: A1<br>x<br><br>y<br><br>z<br>')

    def test_single_value_is_not_split_into_characters(self):
        self.assertEqual(self._contents(plistlib.dumps('text'))[1], 'text<br>')

    def test_empty_and_unreadable_plists_give_no_text(self):
        for blob in (None, b'', b'not a plist'):
            with self.subTest(blob=blob):
                self.assertEqual(self._contents(blob), ['<br>', '', '<br>'])


if __name__ == '__main__':
    unittest.main()
