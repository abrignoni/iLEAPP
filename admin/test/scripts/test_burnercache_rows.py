"""burnerCache rows from a SYNTHETIC Cache.db: each message lists only its own media file, and the
burner ID, durations, contact notes and remaining limits are the values the response carries.
"""
import json
import os
import shutil
import sqlite3
import tempfile
import types
import unittest
from unittest import mock

from scripts.artifacts import burnerCache
from scripts.context import Context
from scripts.search_files import FileInfo

CACHES = 'private/var/mobile/Containers/Data/Application/A/Library/Caches/com.adhoclabs.burner'
USER = '00000000-0000-4000-8000-000000000001'
API = f'https://phoenix.burnerapp.com/user/{USER}'
MEDIA = 'https://s3.amazonaws.com/burner-example/'


def old_message(number, **values):
    return {'id': f'm{number}', 'dateCreated': 1700000000000 + number, 'direction': 1, 'state': 1,
            'messageType': 2, 'burnerId': 'burner-x', 'contactPhoneNumber': '+15550000001', **values}


class BurnerCacheRowsTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmpdir, ignore_errors=True)
        folder = os.path.join(self.tmpdir, CACHES)
        os.makedirs(folder)
        self.path = os.path.join(folder, 'Cache.db')
        Context.clear()
        self.addCleanup(Context.clear)
        Context.set_data_folder(self.tmpdir)
        Context.set_report_folder(self.tmpdir)
        Context.set_files_found([self.path])
        Context.set_seeker(types.SimpleNamespace(directory=self.tmpdir,
                                                 file_infos={self.path: FileInfo(f'{CACHES}/Cache.db', 0, 0)}))
        for name, replacement in (
                ('check_in_embedded_media', lambda source, data, *rest: data.decode()),
                ('lava_get_full_media_info', lambda ref: {'source_path': f'/{CACHES}/fsCachedData/{ref}'})):
            patcher = mock.patch.object(burnerCache, name, side_effect=replacement)
            patcher.start()
            self.addCleanup(patcher.stop)

    def rows(self, artifact, *responses):
        db = sqlite3.connect(self.path)
        db.execute('CREATE TABLE cfurl_cache_response (entry_ID INTEGER, request_key TEXT)')
        db.execute('CREATE TABLE cfurl_cache_receiver_data (entry_ID INTEGER, isDataOnFS INTEGER, receiver_data BLOB)')
        for number, (url, body) in enumerate(responses, 1):
            db.execute('INSERT INTO cfurl_cache_response VALUES (?, ?)', (number, url))
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            db.execute('INSERT INTO cfurl_cache_receiver_data VALUES (?, 0, ?)', (number, body))
        db.commit()
        db.close()
        headers, (rows, html_rows), _ = artifact.__wrapped__(Context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(rows), len(html_rows))
        self.assertEqual([len(row) for row in html_rows], [len(names)] * len(html_rows))
        return [dict(zip(names, row, strict=True)) for row in rows]

    def test_each_message_lists_only_its_own_media_file(self):
        messages = [old_message(0, assetUrl=MEDIA + 'one'), old_message(1, message='text'),
                    old_message(2, assetUrl=MEDIA + 'two')]
        rows = self.rows(burnerCache.burnerCache_messages, (f'{API}/messages', messages),
                         (MEDIA + 'one', b'one'), (MEDIA + 'two', b'two'))
        self.assertEqual([sorted(os.path.basename(p) for p in row['Source file name'].split(burnerCache.LINE_BREAK))
                          for row in rows], [['Cache.db', 'one'], ['Cache.db'], ['Cache.db', 'two']])

    def test_burner_id_and_durations_in_both_response_formats(self):
        old = [old_message(0, messageType=1, state=3, duration=2), old_message(1, messageType=1, state=5, messageDuration=4.5),
               old_message(2)]
        new = [{'id': 'n1', 'conversation': {'burnerId': 'burner-y'}, 'burnerId': 'burner-y', 'dateCreated': 1700000000000,
                'callDetails': {'durationMinutes': 0}, 'voicemail': {'durationSeconds': 7}}]
        rows = self.rows(burnerCache.burnerCache_messages, (f'{API}/messages', old),
                         (f'{API}/burners/{USER}/conversations/c/messages?pageSize=20', new))
        self.assertEqual([(row['Call Duration (as stored)'], row['Voicemail Duration (as stored)']) for row in rows],
                         [(2, None), (None, 4.5), (None, None), (0, 7)])
        self.assertEqual([row['Burner ID'] for row in rows], ['burner-x'] * 3 + ['burner-y'])

    def test_contact_notes(self):
        contacts = [{'id': 'c1', 'phoneNumber': '+15550000001', 'notes': {}},
                    {'id': 'c2', 'phoneNumber': '+15550000002', 'notes': {'a': 'note'}},
                    {'id': 'c3', 'phoneNumber': '+15550000003', 'notes': 'plain'}]
        rows = self.rows(burnerCache.burnerCache_contacts, (f'{API}/contacts?page=1', contacts))
        self.assertEqual([row['Notes'] for row in rows], ['', '{"a": "note"}', 'plain'])

    def test_a_limit_the_response_does_not_carry_is_blank(self):
        numbers = [{'id': 'b1', 'phoneNumber': '+15550000001', 'remainingMinutes': 0, 'totalMinutes': 20},
                   {'id': 'b2', 'phoneNumber': '+15550000002', 'entitlements': {'totalTexts': 60}}]
        rows = self.rows(burnerCache.burnerCache_numbers, (f'{API}/burners', numbers))
        self.assertEqual([(row['Remaining/Total minutes'], row['Remaining/Total messages']) for row in rows],
                         [('0/20', ''), ('', '/60')])


if __name__ == '__main__':
    unittest.main()
