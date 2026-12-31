"""Conversations that share a name or a number stay apart in the conversation view.

Every id, name and number is made up.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from admin.test.scripts.test_burner_headers import SCHEMA  # noqa: E402  pylint: disable=wrong-import-position
from scripts.artifacts import burner, burnerCache, houseparty  # noqa: E402  pylint: disable=wrong-import-position

CONTACT = '+13055550102'
LABEL = f'{CONTACT} (Synthetic Contact)'


class ConversationKeys(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def _conversations(self, module, artifact, store):
        """{(key, label): messages} the way the view groups the rows."""
        context = SimpleNamespace(get_files_found=lambda: [str(store)], get_relative_path=lambda p: p,
                                  get_seeker=lambda: None)
        headers, rows, _ = getattr(module, artifact).__wrapped__(context)
        if isinstance(rows, tuple):
            rows, html_rows = rows
            self.assertEqual([row[-1] for row in rows], [row[-1] for row in html_rows])
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        view = module.__artifacts_v2__[artifact]['data_views']['conversation']
        for column in view.get('extraColumns', []):
            self.assertIn(column, names)
        groups = {}
        for row in rows:
            row = dict(zip(names, row, strict=True))
            key = (row[view['conversationDiscriminatorColumn']], row[view['conversationLabelColumn']])
            groups.setdefault(key, []).append(row[view['textColumn']])
        return groups

    def test_one_contact_on_two_burner_numbers(self):
        store = self.root / 'Phoenix.sqlite'
        conn = sqlite3.connect(store)
        conn.executescript(SCHEMA + '''
            DELETE FROM ZMESSAGE;
            ALTER TABLE ZMESSAGE ADD COLUMN ZCONTACTPHONENUMBER;
            INSERT INTO ZMESSAGETHREAD VALUES (2, 1, 'thread-2');
            INSERT INTO ZMESSAGE (Z_PK, ZMESSAGETHREAD, ZDATECREATED, ZDIRECTION, ZREAD, ZSTATE, ZTYPE, ZBODY, ZBURNERID)
            VALUES (1, 1, 700000000, 1, 1, 1, 2, 'one', 'burner-1'), (2, 2, 700000001, 1, 1, 1, 2, 'two', 'burner-2'),
                   (3, 1, 700000002, 2, 1, 1, 2, 'three', 'burner-1'), (4, 1, 700000003, 1, 1, 1, 2, 'no id', NULL),
                   (5, NULL, 700000004, 1, 1, 1, 2, 'no contact', 'burner-1'),
                   (6, NULL, 700000005, 1, 1, 1, 2, 'other number', 'burner-1'),
                   (7, NULL, 700000006, 1, 1, 1, 2, 'nothing stored', 'burner-1');
            UPDATE ZMESSAGE SET ZCONTACTPHONENUMBER = '+13055550103' WHERE Z_PK = 5;
            UPDATE ZMESSAGE SET ZCONTACTPHONENUMBER = '+13055550104' WHERE Z_PK = 6;
            UPDATE ZMESSAGE SET ZCONTACTPHONENUMBER = '' WHERE Z_PK = 7;''')
        conn.close()
        self.assertEqual(self._conversations(burner, 'get_burner_messages', store),
                         {(f'burner-1:{LABEL}', LABEL): ['one', 'three'], (f'burner-2:{LABEL}', LABEL): ['two'],
                          (f':{LABEL}', LABEL): ['no id'], ('burner-1:+13055550103', None): ['no contact'],
                          ('burner-1:+13055550104', None): ['other number'], ('burner-1:', None): ['nothing stored']})

    def test_one_contact_on_two_burner_numbers_in_the_cache(self):
        store = self.root / 'Cache.db'
        user = '00000000-0000-4000-8000-000000000001'
        entries = [{'id': text, 'message': text, 'dateCreated': 1700000000000, 'direction': 1, 'state': 1,
                    'messageType': 2, 'burnerId': number, 'contactPhoneNumber': CONTACT}
                   for text, number in (('one', 'burner-1'), ('two', 'burner-2'), ('no id', None))]
        conn = sqlite3.connect(store)
        conn.execute('CREATE TABLE cfurl_cache_response (entry_ID INTEGER, request_key TEXT)')
        conn.execute('CREATE TABLE cfurl_cache_receiver_data (entry_ID INTEGER, isDataOnFS INTEGER, receiver_data BLOB)')
        # a list of messages, then one message on its own
        for number, body in enumerate((entries[:2], entries[2]), 1):
            conn.execute('INSERT INTO cfurl_cache_response VALUES (?, ?)',
                         (number, f'https://phoenix.burnerapp.com/user/{user}/messages'))
            conn.execute('INSERT INTO cfurl_cache_receiver_data VALUES (?, 0, ?)', (number, json.dumps(body).encode()))
        conn.commit()
        conn.close()
        with mock.patch.object(burnerCache, 'get_device_file_path', side_effect=lambda path, seeker: path), \
                mock.patch.dict(burnerCache.burner_uid_map, {}, clear=True):
            self.assertEqual(self._conversations(burnerCache, 'burnerCache_messages', store),
                             {(f'burner-1:{CONTACT}', CONTACT): ['one'], (f'burner-2:{CONTACT}', CONTACT): ['two'],
                              (f':{CONTACT}', CONTACT): ['no id']})

    def test_two_houseparty_accounts_with_one_name(self):
        tables = {
            'class_RealmGlobals': [{'currentUserId': 'me'}],
            'class_RealmPublicUser': [{'id': 'a', 'username': 'Sam'}, {'id': 'b', 'username': 'Sam'}],
            'class_RealmNote': [{'senderId': sender, 'recipientId': recipient, 'content': text}
                                for sender, recipient, text in (('a', 'me', 'one'), ('me', 'b', 'two'), ('me', 'a', 'three'))],
        }
        with mock.patch.object(houseparty, '_stores', return_value=[({'realm': 'store.realm', 'mp4': {}}, tables)]), \
                mock.patch.object(houseparty, '_rows', side_effect=lambda source, name: source.get(name, [])):
            self.assertEqual(self._conversations(houseparty, 'housepartyMessages', 'store.realm'),
                             {('a', 'Sam'): ['one', 'three'], ('b', 'Sam'): ['two']})


if __name__ == '__main__':
    unittest.main()
