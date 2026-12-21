"""WhatsApp - Call History, Contacts, Message Reactions, Channel Reaction Tallies, Group Events and Group
Membership Changes with two app group containers (every value invented for the test).

Both containers have the same Z_PK values and JIDs, so a lookup that crosses containers shows up as a
wrong value or an extra row.
"""
from contextlib import closing
import fnmatch
import os
import pathlib
import plistlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import whatsAppExtended as extended  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.artifacts import whatsApp as module  # noqa: E402  # pylint: disable=wrong-import-position

APP_GROUP = 'private/var/mobile/Containers/Shared/AppGroup'
PLIST = '.com.apple.mobile_container_manager.metadata.plist'
FIRST, SECOND = '11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-222222222222'
FIRST_ID, SECOND_ID = 'group.first.whatsapp.example', 'group.second.whatsapp.example'
JID = '5550002@s.whatsapp.net'


def _varint(n):
    out = b''
    while True:
        byte, n = n & 0x7f, n >> 7
        out += bytes([byte | (0x80 if n else 0)])
        if not n:
            return out


def _ld(field, raw):
    return _varint(field << 3 | 2) + _varint(len(raw)) + raw


def _receipt(reaction):
    """ZRECEIPTINFO field 7 with one 7.1 entry (key, JID, reaction, ms) and one 7.3 tally (reaction, count)."""
    entry = _ld(1, b'n1') + _ld(2, b'someone@lid') + _ld(3, reaction) + _varint(4 << 3) + _varint(1700000000000)
    tally = _ld(1, _ld(1, reaction) + _varint(2 << 3) + _varint(1234))
    return _ld(7, _ld(1, entry) + _ld(3, tally))


def _db(path, script, *statements):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.executescript(script)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
    return str(path)


def _container(root, name, label, identifier, reaction, with_contacts=True):
    folder = root / APP_GROUP / name
    files = [_db(folder / 'ChatStorage.sqlite', f'''
        CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR, ZCONTACTJID VARCHAR);
        CREATE TABLE ZWAMESSAGEINFO (Z_PK INTEGER PRIMARY KEY, ZRECEIPTINFO BLOB);
        CREATE TABLE ZWAGROUPMEMBERSCHANGE (Z_PK INTEGER PRIMARY KEY, ZCHANGEDATE TIMESTAMP, ZCHANGETYPE INTEGER,
            ZGROUPJID VARCHAR, ZMEMBERJIDS VARCHAR);
        CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP, ZISFROMME INTEGER,
            ZFROMJID VARCHAR, ZTOJID VARCHAR, ZTEXT VARCHAR, ZMESSAGETYPE INTEGER, ZCHATSESSION INTEGER,
            ZGROUPEVENTTYPE INTEGER, ZMESSAGEINFO INTEGER);
        INSERT INTO ZWACHATSESSION VALUES (1, 'Chat of {label}', '1-2@g.us');
        INSERT INTO ZWAMESSAGE VALUES (1, 100, 1, NULL, '1-2@g.us', '{label} hello', 0, 1, 0, 1);
        INSERT INTO ZWAMESSAGE VALUES (2, 200, 0, '1-2@g.us', NULL, '{label} event', 6, 1, 7, NULL);
        INSERT INTO ZWAGROUPMEMBERSCHANGE VALUES (1, 300, 1, '1-2@g.us', '{label}@s.whatsapp.net');
        ''', ('INSERT INTO ZWAMESSAGEINFO VALUES (1, ?)', (_receipt(reaction),)))]
    files.append(_db(folder / 'CallHistory.sqlite', f'''
        CREATE TABLE ZWACDCALLEVENT (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, ZDURATION FLOAT, ZOUTCOME INTEGER,
            ZCALLIDSTRING VARCHAR, Z1CALLEVENTS INTEGER);
        CREATE TABLE ZWACDCALLEVENTPARTICIPANT (Z_PK INTEGER PRIMARY KEY, ZJIDSTRING VARCHAR,
            Z1PARTICIPANTS INTEGER);
        INSERT INTO ZWACDCALLEVENT VALUES (1, 400, 5, 0, 'call of {label}', 1);
        INSERT INTO ZWACDCALLEVENTPARTICIPANT VALUES (1, '{JID}', 1);
        '''))
    if with_contacts:
        files.append(_db(folder / 'ContactsV2.sqlite', f'''
            CREATE TABLE ZWAADDRESSBOOKCONTACT (Z_PK INTEGER PRIMARY KEY, ZWHATSAPPID VARCHAR, ZFULLNAME VARCHAR,
                ZABOUTTEXT VARCHAR, ZABOUTTIMESTAMP TIMESTAMP, ZPHONENUMBER VARCHAR, ZPHONENUMBERLABEL VARCHAR,
                ZIDENTIFIER VARCHAR);
            INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (1, '{JID}', 'Book of {label}', NULL, NULL, '5550002', NULL,
                NULL);
            '''))
    if identifier:
        plist = folder / PLIST
        plist.write_bytes(plistlib.dumps({'MCMMetadataIdentifier': identifier}))
        files.append(str(plist))
    return files


# artifact -> (its function, the column that tells the two containers apart, its value for each)
ARTIFACTS = {
    'whatsAppCallHistory': (module, 'Call ID', 'call of {}'),
    'whatsAppContacts': (module, 'Fullname', 'Book of {}'),
    'whatsAppReactions': (extended, 'Message', '{} hello'),
    'whatsAppChannelReactionTallies': (extended, 'Message', '{} hello'),
    'whatsAppGroupEvents': (extended, 'Text', '{} event'),
    'whatsAppGroupMembershipChanges': (extended, 'Member JIDs', '{}@s.whatsapp.net'),
}
STORE = {'whatsAppCallHistory': 'CallHistory.sqlite', 'whatsAppContacts': 'ContactsV2.sqlite'}


class EveryStoreTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _build(self, second_contacts=True, second_id=SECOND_ID):
        return (_container(self.root, FIRST, 'first', FIRST_ID, b'A') +
                _container(self.root, SECOND, 'second', second_id, b'B', second_contacts))

    def _run(self, name, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda path: os.path.relpath(path, self.root))
        headers, rows, source = getattr(ARTIFACTS[name][0], name).__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], source.split('\n')

    def test_each_container_adds_its_own_rows_and_app_group(self):
        files = self._build()
        for name, (_, column, value) in ARTIFACTS.items():
            with self.subTest(artifact=name):
                rows, sources = self._run(name, files)
                self.assertEqual([(row[column], row['App Group ID']) for row in rows],
                                 [(value.format('first'), FIRST_ID), (value.format('second'), SECOND_ID)])
                store = STORE.get(name, 'ChatStorage.sqlite')
                for folder in (FIRST, SECOND):
                    self.assertIn(str(self.root / APP_GROUP / folder / store), sources)
                    self.assertIn(str(self.root / APP_GROUP / folder / PLIST), sources)
                self.assertEqual(len(sources), len(set(sources)))

    def test_the_order_of_the_files_does_not_change_the_output(self):
        files = self._build()
        for name in ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual(self._run(name, files), self._run(name, files[::-1]))

    def test_a_received_database_and_another_apps_database_are_not_read(self):
        files = self._build()
        extra = []
        for store in ('ChatStorage.sqlite', 'CallHistory.sqlite', 'ContactsV2.sqlite'):
            received = self.root / APP_GROUP / FIRST / 'Message' / 'Media' / JID / 'a' / 'b' / store
            received.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(str(self.root / APP_GROUP / SECOND / store), str(received))
            extra += [str(received), _db(self.root / APP_GROUP / 'other' / store, 'CREATE TABLE OTHER (A);')]
        for name in ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual(self._run(name, files + extra), self._run(name, files))

    def test_calls_take_names_from_their_own_container_only(self):
        rows, sources = self._run('whatsAppCallHistory', self._build())
        self.assertEqual([row['Contact Fullname'] for row in rows], ['Book of first', 'Book of second'])
        shutil.rmtree(self.root / APP_GROUP)
        rows, sources = self._run('whatsAppCallHistory', self._build(second_contacts=False))
        self.assertEqual([(row['Contact Fullname'], row['Phone Number']) for row in rows],
                         [('Book of first', '5550002'), (None, None)])
        self.assertIn(str(self.root / APP_GROUP / FIRST / 'ContactsV2.sqlite'), sources)

    def test_contacts_are_a_source_of_calls_only_where_they_supplied_a_value(self):
        files = self._build()
        book = self.root / APP_GROUP / SECOND / 'ContactsV2.sqlite'
        with closing(sqlite3.connect(book)) as db:
            db.execute('DELETE FROM ZWAADDRESSBOOKCONTACT')
            db.commit()
        rows, sources = self._run('whatsAppCallHistory', files)
        self.assertEqual(len(rows), 2)
        self.assertNotIn(str(book), sources)

    def test_calls_are_kept_when_the_address_book_has_no_contact_table(self):
        files = self._build(second_contacts=False)
        files.append(_db(self.root / APP_GROUP / SECOND / 'ContactsV2.sqlite', 'CREATE TABLE OTHER (A);'))
        self.assertEqual(len(self._run('whatsAppCallHistory', files)[0]), 2)

    def test_app_group_is_blank_without_a_plist(self):
        files = self._build(second_id=None)
        for name in ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual([row['App Group ID'] for row in self._run(name, files)[0]], [FIRST_ID, ''])

    def test_no_database_gives_no_rows_and_no_source(self):
        for name in ARTIFACTS:
            with self.subTest(artifact=name):
                self.assertEqual(self._run(name, []), ([], ['']))

    def test_the_path_patterns_find_the_database_and_the_plist(self):
        for name, (owner, _, _) in ARTIFACTS.items():
            for wanted in (STORE.get(name, 'ChatStorage.sqlite'), PLIST):
                with self.subTest(artifact=name, file=wanted):
                    self.assertTrue(any(fnmatch.fnmatch(f'/x/{APP_GROUP}/{FIRST}/{wanted}', pattern)
                                        for pattern in owner.__artifacts_v2__[name]['paths']))


if __name__ == '__main__':
    unittest.main()
