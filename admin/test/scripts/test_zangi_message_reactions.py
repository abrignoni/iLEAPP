"""Zangi message reactions: rows from made-up stores.

Table and column names follow the app's databases. Every value is invented.
"""
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import ZangiMessenger as mod

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/AAAA'
REACTION = ('CREATE TABLE message_reaction (message_reaction_id INTEGER PRIMARY KEY NOT NULL, '
            'message_reaction_emoji TEXT, message_reaction_time INTEGER, message_reaction_user_number TEXT, '
            'message_reaction_messageId TEXT, message_reaction_is_seen INTEGER, '
            'message_reaction_conversationId TEXT)')
OLD_REACTION = ('CREATE TABLE message_reaction (message_reaction_id INTEGER PRIMARY KEY NOT NULL, '
                'message_reaction_emoji TEXT, message_reaction_time INTEGER, '
                'message_reaction_user_number TEXT, message_reaction_messageId TEXT)')


class ZangiReactionsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def db(self, name, *statements, group=GROUP):
        path = self.root / group / name
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        for statement in statements:
            con.execute(statement)
        con.commit()
        con.close()
        return str(path)

    def message_store(self, name='zangidb_123.sqlite', table='ZZANGIMESSAGE', group=GROUP):
        return self.db(
            name,
            f'CREATE TABLE {table} (Z_PK INTEGER PRIMARY KEY, ZMESSAGEID VARCHAR, ZMESSAGETIME TIMESTAMP, '
            'ZMESSAGE VARCHAR, ZISRECEIVED INTEGER)',
            f"INSERT INTO {table} VALUES (1, 'msgA1', 700000000, 'hello', 1)",
            'CREATE TABLE ZCONTACTNUMBER (Z_PK INTEGER PRIMARY KEY, ZFULLNUMBER VARCHAR)',
            "INSERT INTO ZCONTACTNUMBER VALUES (5, '100200')",
            'CREATE TABLE Z_4CONTACTNUMBER (Z_4CONTACT INTEGER, Z_5CONTACTNUMBER INTEGER)',
            'INSERT INTO Z_4CONTACTNUMBER VALUES (7, 5)',
            'CREATE TABLE ZCONTACT (Z_PK INTEGER PRIMARY KEY, ZFIRSTNAME VARCHAR, ZLASTNAME VARCHAR)',
            "INSERT INTO ZCONTACT VALUES (7, 'Ann', 'Example')", group=group)

    @staticmethod
    def run_artifact(files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.zangi_message_reactions.__wrapped__(context)

    def test_reaction_joined_to_its_message(self):
        modern = self.db('db_123Modern.sqlite', REACTION,
                         "INSERT INTO message_reaction VALUES (1, 'x', 1678307300, '100200', 'msgA1', 1, '9')")
        files = [modern, self.message_store(), self.message_store('zangidb_Unknown.sqlite')]
        headers, rows, source = self.run_artifact(files)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(row['Reaction Time'].timestamp(), 1678307300)
        self.assertEqual(row['Message Time'].timestamp(), 700000000 + 978307200)
        self.assertEqual((row['Reactor Name'], row['Reactor Number'], row['Reaction']), ('Ann Example', '100200', 'x'))
        self.assertEqual((row['Message Text'], row['Message Direction']), ('hello', 'Incoming'))
        self.assertEqual((row['Conversation ID'], row['Is Seen (as stored)']), ('9', 1))
        self.assertEqual(row['Message Database'], files[1], 'the database with the same number is used')
        self.assertEqual(source, modern + '\n' + files[1])

    def test_older_layouts(self):
        modern = self.db('db_123Modern.sqlite', OLD_REACTION,
                         "INSERT INTO message_reaction VALUES (1, 'x', 1678307300, '999', 'msgA1')")
        files = [modern, self.message_store('zangidb.sqlite', table='ZZMESSAGE')]
        headers, rows, _ = self.run_artifact(files)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual((row['Message Text'], row['Conversation ID'], row['Is Seen (as stored)']), ('hello', '', ''))
        self.assertEqual((row['Reactor Name'], row['Message Database']), ('', files[1]))

    def test_other_folder_and_missing_message(self):
        modern = self.db('db_123Modern.sqlite', REACTION,
                         "INSERT INTO message_reaction VALUES (1, 'x', 1678307300, '1', 'gone', NULL, NULL)")
        files = [modern, self.message_store(group='private/var/mobile/Containers/Shared/AppGroup/BBBB')]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(rows[0][4:7], ('', '', ''))
        self.assertEqual(rows[0][10], '', 'a message database in another folder is not used')

    def test_failed_read_is_logged(self):
        broken = self.db('db_123Modern.sqlite', 'CREATE TABLE other (a)')
        with mock.patch.object(mod, 'logfunc') as log:
            self.assertIsNone(getattr(mod, '_query')(broken, 'SELECT b FROM other'))
        self.assertIn('db_123Modern.sqlite', log.call_args[0][0])
        self.assertEqual(self.run_artifact([broken])[1], [])


if __name__ == '__main__':
    unittest.main()
