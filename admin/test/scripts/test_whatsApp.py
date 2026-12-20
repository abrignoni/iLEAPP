"""whatsApp on a synthetic app group container (every value invented for the test).

Covers the columns added to WhatsApp - Messages (message type, call link and result, system
event, local media path, quoted message and sender, reactions), the ZMETADATA fields read with
the wire reader, the CallHistory.sqlite of ChatStorage.sqlite's own container, WhatsApp - Profile
Photos, and the path patterns (fnmatch, with a decoy).
"""
from contextlib import closing
import fnmatch
import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import whatsApp as module
# pylint: disable=protected-access  # test_metadata_fields calls the ZMETADATA reader directly
from scripts.ilapfuncs import check_output_types, convert_cocoa_core_data_ts_to_utc

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/A'
OTHER = 'private/var/mobile/Containers/Shared/AppGroup/B'


def _varint(n):
    out = b''
    while True:
        byte, n = n & 0x7f, n >> 7
        out += bytes([byte | (0x80 if n else 0)])
        if not n:
            return out


def _ld(field, raw):
    return _varint(field << 3 | 2) + _varint(len(raw)) + raw


def _vi(field, n):
    return _varint(field << 3) + _varint(n)


# ZRECEIPTINFO field 7: one 7.1 entry (key, JID, reaction, ms) and one 7.2 entry (key, reaction, ms)
RECEIPT = _ld(7, _ld(1, _ld(1, b'n1') + _ld(2, b'owner@lid') + _ld(3, '\U0001F44D'.encode()) +
                     _vi(4, 1700000000000)) +
              _ld(2, _ld(1, b'n2') + _ld(2, '❤'.encode()) + _vi(3, 1700000001000)))


def _db(path, script, *params):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(script)
    for statement, values in params:
        db.execute(statement, values)
    db.commit()
    db.close()
    return str(path)


class WhatsAppTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        group = self.root / GROUP
        self.chat = _db(group / 'ChatStorage.sqlite', '''
            CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR, ZCONTACTJID VARCHAR);
            CREATE TABLE ZWAMEDIAITEM (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER, ZMEDIALOCALPATH VARCHAR,
                ZXMPPTHUMBPATH VARCHAR, ZMETADATA BLOB, ZLATITUDE FLOAT, ZLONGITUDE FLOAT);
            CREATE TABLE ZWAMESSAGEINFO (Z_PK INTEGER PRIMARY KEY, ZRECEIPTINFO BLOB);
            CREATE TABLE ZWAPROFILEPICTUREITEM (Z_PK INTEGER PRIMARY KEY, ZJID VARCHAR, ZPATH VARCHAR);
            CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP, ZISFROMME INTEGER,
                ZFROMJID VARCHAR, ZTOJID VARCHAR, ZMEDIAITEM INTEGER, ZTEXT VARCHAR, ZSTARRED INTEGER,
                ZMESSAGETYPE INTEGER, ZCHATSESSION INTEGER, ZSTANZAID VARCHAR, ZGROUPEVENTTYPE INTEGER,
                ZMESSAGEINFO INTEGER);
            INSERT INTO ZWACHATSESSION VALUES (1, 'Person', '5550002@s.whatsapp.net');
            INSERT INTO ZWAMESSAGE VALUES (1, 100, 1, NULL, '5550002@s.whatsapp.net', NULL, 'hello', 0, 0, 1,
                'S1', NULL, 1);
            INSERT INTO ZWAMESSAGE VALUES (2, 200, 0, '5550002@s.whatsapp.net', NULL, 1, 'reply', 0, 0, 1,
                'S2', NULL, NULL);
            INSERT INTO ZWAMESSAGE VALUES (3, 300, 1, NULL, '5550002@s.whatsapp.net', NULL, NULL, 0, 59, 1,
                'CALL1', NULL, NULL);
            INSERT INTO ZWAMESSAGE VALUES (4, 400, 0, '5550002@s.whatsapp.net', NULL, NULL, NULL, 0, 10, 1,
                'S4', 2, NULL);
            INSERT INTO ZWAMESSAGE VALUES (5, 500, 0, '5550002@s.whatsapp.net', NULL, NULL, NULL, 0, 28, 1,
                'S5', NULL, NULL);
            INSERT INTO ZWAMESSAGE VALUES (6, 600, 0, '5550002@s.whatsapp.net', NULL, 2, 'orphan', 0, 0, 1,
                'S6', 2, NULL);
            INSERT INTO ZWAPROFILEPICTUREITEM VALUES (1, '5550003@lid', 'Media/Profile/5550003-111');
        ''', ('INSERT INTO ZWAMEDIAITEM VALUES (1, 2, ?, NULL, ?, NULL, NULL)',
              ('Media/5550002@s.whatsapp.net/a/b/photo.jpg',
               _ld(5, b'S1') + _vi(17, 3) + _ld(21, b'5550005@s.whatsapp.net'))),
            ('INSERT INTO ZWAMEDIAITEM VALUES (2, 6, NULL, NULL, ?, NULL, NULL)', (_ld(5, b'GONE'),)),
            ('INSERT INTO ZWAMESSAGEINFO VALUES (1, ?)', (RECEIPT,)))
        self.calls = _db(group / 'CallHistory.sqlite', '''
            CREATE TABLE ZWAAGGREGATECALLEVENT (Z_PK INTEGER PRIMARY KEY, ZVIDEO INTEGER);
            CREATE TABLE ZWACDCALLEVENT (Z_PK INTEGER PRIMARY KEY, ZCALLIDSTRING VARCHAR, ZOUTCOME INTEGER,
                ZDURATION FLOAT, Z1CALLEVENTS INTEGER);
            INSERT INTO ZWAAGGREGATECALLEVENT VALUES (1, 1);
            INSERT INTO ZWACDCALLEVENT VALUES (1, 'CALL1', 1, 5, 1);
            INSERT INTO ZWACDCALLEVENT VALUES (2, 'CALL2', 0, 60, NULL);
            INSERT INTO ZWACDCALLEVENT VALUES (3, 'CALL3', 0, 90000.5, NULL);
        ''')
        self.other_calls = _db(self.root / OTHER / 'CallHistory.sqlite', '''
            CREATE TABLE ZWACDCALLEVENT (Z_PK INTEGER PRIMARY KEY, ZCALLIDSTRING VARCHAR, ZOUTCOME INTEGER,
                ZDURATION FLOAT, Z1CALLEVENTS INTEGER);
            INSERT INTO ZWACDCALLEVENT VALUES (1, 'CALL1', 4, 99, NULL);
        ''')
        self.photos = []
        for container, name in ((GROUP, 'Photo.jpg'), (GROUP, '5550003-111.jpg'), (GROUP, '5550003-111.thumb'),
                                (GROUP, '5550004-222.thumb'), (GROUP, '5550004-100.jpg'),
                                (GROUP, '1234567890123456-333.jpg'), (GROUP, 'notes.txt'),
                                (OTHER, '5550009-1.jpg')):
            path = self.root / container / 'Media' / 'Profile' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'data')
            self.photos.append(str(path))

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, func, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=self._rel)
        with mock.patch.object(module, 'check_in_media', side_effect=lambda _path, name='': f'media-{name}'):
            return func.__wrapped__(context)

    def test_messages_added_columns(self):
        # the attachment is taken from the Message folder of the database's own container
        media = self.root / GROUP / 'Message' / 'Media' / '5550002@s.whatsapp.net' / 'a' / 'b' / 'photo.jpg'
        media.parent.mkdir(parents=True)
        media.write_bytes(b'data')
        headers, rows, source = self._run(module.whatsAppMessages,
                                          [self.other_calls, self.chat, self.calls, str(media)])
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(names[:21], ['Timestamp', 'Metadata Field 226 (scheduled time, observed)',
                                      'Push Name Field 1 (written time, observed)', 'Direction', 'Sender ID',
                                      'Chat Name', 'Message',
                                      'Attachment File', 'From ID', 'Group Sender Push Name',
                                      'Group Sender Address Book Name', 'Local User or Chat Name', 'Receiver',
                                      'To ID', 'Thumb', 'Starred?', 'Metadata Field 17 (forward count, observed)',
                                      'Metadata Field 21 (forwarder, observed)', 'Latitude', 'Longitude', 'Chat ID'])
        added = ('Message Type (as stored)', 'Call ID', 'Call Result', 'System Event', 'Local Path To Media',
                 'Quoted Sender', 'Quoted Message', 'Reactions')
        lid_added = ('Sender Phone Number (from LID)', 'Sender Address Book Name (from LID)',
                     'Sender Push Name (from LID)', 'Chat Phone Number (from LID)',
                     'Chat Address Book Name (from LID)')
        template_added = ('Template Buttons (built from metadata field 24, observed)',)
        self.assertEqual(tuple(names[21:]), added + lid_added + template_added + ('Scheduled (observed)',)
                         + ('App Group ID', 'Conversation Key'))
        self.assertEqual(source, f'{self.chat}\n{self.calls}')
        by_date = {row[0]: dict(zip(names, row)) for row in rows}
        by_pk = {pk: by_date[convert_cocoa_core_data_ts_to_utc(pk * 100)] for pk in range(1, 7)}
        self.assertEqual(len(rows), 6)
        cells = {pk: tuple(row[name] for name in added) for pk, row in by_pk.items()}
        self.assertEqual(cells, {
            1: (0, '', '', '', '', '', '', '\U0001F44D owner@lid; ❤'),
            2: (0, '', '', '', 'Media/5550002@s.whatsapp.net/a/b/photo.jpg', 'Local User', 'hello', ''),
            3: (59, 'CALL1', 'Outgoing video call · Not answered (outcome 1) · 00:00:05', '', '',
                '', '', ''),
            4: (10, '', '', 'End-to-end encryption notice', '', '', '', ''),
            5: (28, '', '', 'message type 28, event type  (as stored)', '', '', '', ''),
            6: (0, '', '', '', '', '', '[no match in this chat: stanza id GONE]', ''),
        })
        self.assertEqual(by_pk[2]['Attachment File'], 'media-photo.jpg')
        self.assertEqual((by_pk[2]['Metadata Field 17 (forward count, observed)'],
                          by_pk[2]['Metadata Field 21 (forwarder, observed)']), ('3', '5550005@s.whatsapp.net'))

    def test_quotes_are_resolved_in_the_reply_chat(self):
        with closing(sqlite3.connect(self.chat)) as db:
            db.executescript("""
                INSERT INTO ZWACHATSESSION VALUES (2, 'Other', 'other@lid');
                INSERT INTO ZWAMESSAGE (Z_PK, ZMESSAGEDATE, ZISFROMME, ZFROMJID, ZMESSAGETYPE,
                                        ZTEXT, ZCHATSESSION, ZSTANZAID)
                VALUES (7, 700, 0, 'other@lid', 0, 'other chat', 2, 'S1'),
                       (8, 800, 0, 'other@lid', 0, 'unrelated', 2, 'GONE');
            """)
        _, rows, _ = self._run(module.whatsAppMessages, [self.chat])
        quotes = {row[6]: row[26:28] for row in rows}
        self.assertEqual(quotes['reply'], ('Local User', 'hello'))
        self.assertEqual(quotes['orphan'], ('', '[no match in this chat: stanza id GONE]'))

    def test_messages_without_call_history(self):
        _, rows, source = self._run(module.whatsAppMessages, [self.chat])
        self.assertEqual([row[22:24] for row in rows if row[21] == 59], [('', '')])
        self.assertEqual(source, self.chat)

    def test_call_history_of_another_container_is_not_read(self):
        _, rows, source = self._run(module.whatsAppMessages, [self.chat, self.other_calls])
        self.assertEqual([row[22:24] for row in rows if row[21] == 59], [('', '')])
        self.assertEqual(source, self.chat)

    def test_metadata_fields(self):
        read = module._read_metadata_fields
        self.assertEqual(read(_ld(5, b'S1') + _vi(17, 2) + _ld(21, b'x@s.whatsapp.net')),
                         ('2', 'x@s.whatsapp.net', 'S1'))
        self.assertEqual(read(_vi(17, 4) + b'\x80'), ('4', '', ''))
        self.assertEqual(read(_vi(17, 4) + b'\x80' * 12), ('4', '', ''))
        self.assertEqual(read('text'), ('', '', ''))
        self.assertEqual(read(_ld(21, b'\xff')), ('', '', ''))
        # a field read before a truncated one is kept
        self.assertEqual(read(_vi(17, 2) + _ld(21, b'x@s.whatsapp.net') + b'\x2a\x05ab'),
                         ('2', 'x@s.whatsapp.net', ''))

    def test_a_call_duration_past_a_day_is_elapsed_time(self):
        self.assertEqual(module._calls_by_id(self.calls)['CALL3'][1], '25:00:00')

    def test_calls_by_id_without_aggregate_link_column(self):
        no_link_calls = _db(self.root / 'nolink' / 'CallHistory.sqlite', '''
            CREATE TABLE ZWAAGGREGATECALLEVENT (Z_PK INTEGER PRIMARY KEY, ZVIDEO INTEGER);
            CREATE TABLE ZWACDCALLEVENT (Z_PK INTEGER PRIMARY KEY, ZCALLIDSTRING VARCHAR, ZOUTCOME INTEGER,
                ZDURATION FLOAT);
            INSERT INTO ZWAAGGREGATECALLEVENT VALUES (1, 1);
            INSERT INTO ZWACDCALLEVENT VALUES (1, 'CALL1', 1, 5);
        ''')
        self.assertEqual(module._calls_by_id(no_link_calls), {'CALL1': (1, '00:00:05', None)})
        self.assertEqual(
            module._call_text(module._calls_by_id(no_link_calls)['CALL1'], from_me=True),
            'Outgoing call · Not answered (outcome 1) · 00:00:05',
        )

    def test_undated_profile_photos_stay_out_of_the_timeline(self):
        output_types = module.__artifacts_v2__['whatsAppProfilePhotos']['output_types']
        self.assertFalse(check_output_types('timeline', output_types))
        for export in ('html', 'tsv', 'lava'):
            self.assertTrue(check_output_types(export, output_types))

    def test_profile_photos(self):
        headers, rows, source = self._run(module.whatsAppProfilePhotos, [self.chat] + self.photos)
        self.assertEqual(headers, ('JID', 'User ID (file name)', 'Kind', ('Photo', 'media')))
        self.assertEqual(rows, [
            ('', '1234567890123456', 'Unknown', 'media-1234567890123456-333.jpg'),
            ('5550003@lid', '5550003', 'Contact (LID)', 'media-5550003-111.jpg'),
            ('', '5550004', 'Unknown', 'media-5550004-222.thumb'),
            ('', '5550004', 'Unknown', 'media-5550004-100.jpg'),
            ('', '', 'Local account (inferred)', 'media-Photo.jpg'),
        ])
        self.assertEqual([os.path.basename(p) for p in source.split('\n')],
                         ['1234567890123456-333.jpg', '5550003-111.jpg', '5550004-222.thumb', '5550004-100.jpg',
                          'Photo.jpg', 'ChatStorage.sqlite'])

    def test_the_path_patterns(self):
        base = '/private/var/mobile/Containers/Shared/AppGroup/A/'
        full = {'whatsAppCallHistory': base + 'CallHistory.sqlite', 'whatsAppMessages': base + 'ChatStorage.sqlite-wal',
                'whatsAppContacts': base + 'ContactsV2.sqlite', 'whatsAppProfilePhotos': base + 'Media/Profile/Photo.jpg'}
        for name, artifact in module.__artifacts_v2__.items():
            decoy = full[name].replace('/AppGroup/', '/AppGroup.decoy/')
            self.assertTrue(any(fnmatch.fnmatch(full[name], p) for p in artifact['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']), name)


if __name__ == '__main__':
    unittest.main()
