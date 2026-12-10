"""weChat on a synthetic account folder (every value invented for the test).

Covers the body decoding (a blob in the clear, a zstd frame that needs a dictionary, with and
without a search index document), the attachment files linked by Chat_ table and MesLocalID,
WeChat - Media Files with each Message Row state, WeChat - Moments, and the public columns and
contacts that must not change, and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import hashlib
import os
import pathlib
import shutil
import sqlite3
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import weChat as module
from scripts.ilapfuncs import convert_unix_ts_to_utc

ACCOUNT = 'private/var/mobile/Containers/Data/Application/APP/Documents/' + 'a' * 32
FRIEND = 'wxid_friend'
F = hashlib.md5(FRIEND.encode()).hexdigest()
UNKNOWN = 'f' * 32
NO_TABLE = 'e' * 32
# a zstd frame header naming dictionary 5 (single segment, one-byte dictionary id)
DICT_FRAME = bytes.fromhex('28b52ffd') + bytes([0x21, 5]) + bytes(4)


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


def _double(field, x):
    return _varint(field << 3 | 1) + struct.pack('<d', x)


def _db(path, script, *params):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(script)
    for statement, values in params:
        db.execute(statement, values)
    db.commit()
    db.close()
    return str(path)


class WeChatTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        account = self.root / 'img' / ACCOUNT
        self.mm = _db(account / 'DB' / 'MM.sqlite', f'''
            CREATE TABLE "Chat_{F}" (MesLocalID INTEGER PRIMARY KEY, CreateTime INTEGER, Des INTEGER,
                Type INTEGER, Message TEXT, MesSvrID INTEGER);
            CREATE TABLE "Chat_{UNKNOWN}" (MesLocalID INTEGER PRIMARY KEY, CreateTime INTEGER, Des INTEGER,
                Type INTEGER, Message TEXT, MesSvrID INTEGER);
            INSERT INTO "Chat_{F}" VALUES (1, 1700000000, 0, 1, 'hello', 11);
            INSERT INTO "Chat_{UNKNOWN}" VALUES (1, 1700000400, 1, 1, 'unresolved', 15);
        ''', (f'INSERT INTO "Chat_{F}" VALUES (2, 1700000100, 1, 3, ?, 12)', (DICT_FRAME,)),
            (f'INSERT INTO "Chat_{F}" VALUES (3, 1700000200, 1, 1, ?, 13)', (DICT_FRAME,)),
            (f'INSERT INTO "Chat_{F}" VALUES (4, 1700000300, 0, 1, ?, 14)', ('café'.encode(),)))
        self.contact = _db(account / 'DB' / 'WCDB_Contact.sqlite', '''
            CREATE TABLE Friend (userName TEXT, dbContactRemark BLOB, type INTEGER);
            INSERT INTO Friend VALUES ('grp@chatroom', NULL, 2);
        ''', ('INSERT INTO Friend VALUES (?, ?, 3)', (FRIEND, _ld(1, b'Friend Name'))))
        self.fts = _db(account / 'fts' / 'fts_message.db', '''
            CREATE TABLE fts_username_id (usernameid INTEGER, UsrName TEXT);
            CREATE TABLE fts5_message_table_0_content (id INTEGER, c0, c1, c2, c3, c4, c5);
            INSERT INTO fts_username_id VALUES (1, 'wxid_friend');
            INSERT INTO fts5_message_table_0_content VALUES (1, 'indexed text', 1700000100, 2, NULL, NULL, 1);
            INSERT INTO fts5_message_table_0_content VALUES (2, 'older message', 1699999999, 3, NULL, NULL, 1);
        ''')
        self.media = []
        for relative in (f'Img/{F}/1.pic_thum', f'Img/{F}/1.pic', f'Audio/{F}/9.aud', f'Img/{NO_TABLE}/3.pic'):
            path = account / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'data')
            self.media.append(str(path))
        self.files = [self.mm, self.contact, self.fts] + self.media

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, func, files=None):
        context = SimpleNamespace(get_files_found=lambda: files or self.files, get_relative_path=self._rel)
        with mock.patch.object(module, 'check_in_media', side_effect=lambda _path, name='': f'media-{name}'), \
                mock.patch.object(module, 'zstd', None):
            return func.__wrapped__(context)

    def test_messages(self):
        headers, rows, source = self._run(module.weChatMessages)
        self.assertEqual(headers[:7], (('CreateTime', 'datetime'), 'Direction (as stored)', 'Type (as stored)',
                                       'Message', 'Chat Partner', 'Chat Partner Name', ('Attachment File', 'media')))
        friend = (FRIEND, 'Friend Name')
        self.assertEqual(rows, [
            (convert_unix_ts_to_utc(1700000000), 0, 1, 'hello') + friend +
            ('media-1.pic', '1.pic\n1.pic_thum', 'message table', 'Private', f'Chat_{F}'),
            (convert_unix_ts_to_utc(1700000100), 1, 3, 'indexed text') + friend +
            ('', '', 'search index', 'Private', f'Chat_{F}'),
            (convert_unix_ts_to_utc(1700000200), 1, 1, '[zstd-compressed body, dictionary 5: not decoded]') + friend +
            ('', '', 'message table', 'Private', f'Chat_{F}'),
            (convert_unix_ts_to_utc(1700000300), 0, 1, 'café') + friend +
            ('', '', 'message table', 'Private', f'Chat_{F}'),
            (convert_unix_ts_to_utc(1700000400), 1, 1, 'unresolved', '', '',
             '', '', 'message table', '', f'Chat_{UNKNOWN}'),
        ])
        self.assertEqual(source, f'{self.mm}\n{self.fts}')

    def test_an_index_document_with_another_createtime_is_not_used(self):
        # the index holds MesLocalID 3 with another CreateTime: an id reused after a deletion is not this row
        _, rows, _ = self._run(module.weChatMessages)
        self.assertEqual([row[3] for row in rows if row[0] == convert_unix_ts_to_utc(1700000200)],
                         ['[zstd-compressed body, dictionary 5: not decoded]'])

    def test_media_files(self):
        headers, rows, _ = self._run(module.weChatMediaFiles)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        by_name = {row[names.index('File Name')]: dict(zip(names, row)) for row in rows}
        self.assertEqual({name: row['Message Row'] for name, row in by_name.items()}, {
            '1.pic': 'Row found', '1.pic_thum': 'Row found', '9.aud': 'No row with this MesLocalID',
            '3.pic': 'No Chat_ table for this folder'})
        self.assertEqual(by_name['1.pic']['CreateTime'], convert_unix_ts_to_utc(1700000000))
        self.assertEqual(by_name['1.pic']['File'], 'media-1.pic')
        self.assertEqual((by_name['9.aud']['Folder'], by_name['9.aud']['MesLocalID'], by_name['9.aud']['CreateTime']),
                         ('Audio', 9, ''))

    def test_a_folder_named_like_a_message_file_is_not_a_file(self):
        # a real extraction holds OpenData/<chat>/<MesLocalID> folders; opening one ended the whole artifact
        folder = pathlib.Path(self.mm).parents[1] / 'OpenData' / F / '4'
        folder.mkdir(parents=True)
        files = self.files + [str(folder)]
        _, rows, _ = self._run(module.weChatMessages, files)
        self.assertEqual([row[6:8] for row in rows if row[3] == 'café'], [('', '')])
        _, rows, _ = self._run(module.weChatMediaFiles, files)
        self.assertNotIn('4', {row[2] for row in rows})

    def test_an_index_key_held_by_two_different_documents_gives_no_text(self):
        db = sqlite3.connect(self.fts)
        db.execute("INSERT INTO fts5_message_table_0_content VALUES (3, 'other text', 1700000100, 2, NULL, NULL, 1)")
        db.commit()
        db.close()
        _, rows, _ = self._run(module.weChatMessages)
        self.assertEqual([row[3] for row in rows if row[0] == convert_unix_ts_to_utc(1700000100)],
                         ['[zstd-compressed body, dictionary 5: not decoded]'])

    def test_a_file_matching_two_message_rows_is_not_given_one_of_them(self):
        second = _db(pathlib.Path(self.mm).with_name('message_1.sqlite'), f'''
            CREATE TABLE "Chat_{F}" (MesLocalID INTEGER PRIMARY KEY, CreateTime INTEGER, Des INTEGER,
                Type INTEGER, Message TEXT, MesSvrID INTEGER);
            INSERT INTO "Chat_{F}" VALUES (1, 1600000000, 1, 1, 'same id', 21);
        ''')
        _, rows, _ = self._run(module.weChatMediaFiles, self.files + [second])
        states = {row[2]: (row[4], row[0], row[5]) for row in rows}
        self.assertEqual(states['1.pic'], ('More than one row with this MesLocalID', '', ''))

    def test_media_files_not_compared(self):
        broken = pathlib.Path(self.mm).with_name('message_1.sqlite')
        broken.write_bytes(b'not a database')
        _, rows, _ = self._run(module.weChatMediaFiles, self.files + [str(broken)])
        states = {row[2]: row[4] for row in rows}
        self.assertEqual(states['9.aud'], 'Not compared')
        self.assertEqual(states['1.pic'], 'Row found')

    def test_contacts_unchanged(self):
        _, rows, source = self._run(module.weChatContacts)
        self.assertEqual(rows, [('grp@chatroom', '', 2, self._rel(self.contact)),
                                 (FRIEND, 'Friend Name', 3, self._rel(self.contact))])
        self.assertEqual(source, self.contact)

    def test_moments(self):
        attachment = _ld(13, _ld(1, b'https://example.invalid/a.jpg'))
        content = _vi(5, 1) + _ld(1, b'Title') + _ld(11, _varint(len(attachment)) + attachment)
        post = (_ld(2, b'p1') + _ld(5, b'wxid_author') + _ld(6, b'Author') + _vi(7, 1700000500) + _ld(18, content)
                + _ld(19, _ld(1, b'Place')) + _ld(23, b'post text') + _ld(39, _double(2, 9.2) + _double(3, 45.5)))
        path = _db(self.root / 'img' / ACCOUNT / 'wc' / 'wc005_008.db', f'''
            CREATE TABLE MyWC_Timeline01 (Buffer BLOB);
            CREATE TABLE "MyWC01_{F}" (Buffer BLOB);
            CREATE TABLE Other (Buffer BLOB);
        ''', ('INSERT INTO MyWC_Timeline01 VALUES (?)', (post,)),
            ('INSERT INTO MyWC_Timeline01 VALUES (?)', (b'\xff',)),
            (f'INSERT INTO "MyWC01_{F}" VALUES (?)', (post,)),
            ('INSERT INTO Other VALUES (?)', (_ld(2, b'p2'),)))
        headers, rows, source = self._run(module.weChatMoments, [path, path + '-wal'])
        self.assertIn(('Latitude', 'latitude'), headers)
        self.assertIn(('Longitude', 'longitude'), headers)
        self.assertEqual(rows, [(convert_unix_ts_to_utc(1700000500), 'wxid_author', 'Author', 'post text', 1,
                                 'Title', '', '', 1, 'https://example.invalid/a.jpg', 45.5, 9.2, 'Place', 'p1')])
        self.assertEqual(source, path)

    def test_an_attachment_that_is_not_protobuf_is_not_counted(self):
        whole = _ld(13, _ld(1, b'https://example.invalid/a.jpg'))
        bad = b'\xff\xff\xff'
        buf = _varint(len(whole)) + whole + _varint(len(bad)) + bad
        self.assertEqual(len(module._attachments(buf)), 1)  # pylint: disable=protected-access

    def test_a_username_stored_as_bytes_does_not_end_the_artifacts(self):
        for path, statements in (
                (self.fts, ("INSERT INTO fts_username_id VALUES (2, CAST('wxid_b' AS BLOB))",
                            "INSERT INTO fts5_message_table_0_content VALUES (9, 'x', 1, 1, NULL, NULL, 2)")),
                (self.contact, ("INSERT INTO Friend VALUES (CAST('wxid_b' AS BLOB), NULL, 3)",))):
            db = sqlite3.connect(path)
            for statement in statements:
                db.execute(statement)
            db.commit()
            db.close()
        _, rows, _ = self._run(module.weChatMessages)
        self.assertEqual(len(rows), 5)
        _, rows, _ = self._run(module.weChatMediaFiles)
        self.assertEqual(len(rows), 4)

    def test_media_files_list_the_stores_of_a_matched_row(self):
        _, _, source = self._run(module.weChatMediaFiles)
        self.assertIn(self.mm, source.split('\n'))
        self.assertIn(self.contact, source.split('\n'))

    def test_a_truncated_attachment_is_not_counted(self):
        whole = _ld(13, _ld(1, b'https://example.invalid/a.jpg'))
        cut = _ld(13, _ld(1, b'https://example.invalid/b.jpg'))
        buf = _varint(len(whole)) + whole + _varint(len(cut)) + cut[:-5]
        self.assertEqual(len(module._attachments(buf)), 1)  # pylint: disable=protected-access

    def test_a_post_with_one_coordinate_has_no_location(self):
        path = _db(self.root / 'img' / ACCOUNT / 'wc' / 'wc005_008.db', '''
            CREATE TABLE MyWC_Timeline01 (Buffer BLOB);
        ''', ('INSERT INTO MyWC_Timeline01 VALUES (?)', (_ld(2, b'p1') + _ld(39, _double(3, 45.5)),)),
            ('INSERT INTO MyWC_Timeline01 VALUES (?)', (_ld(2, b'p2') + _ld(39, _double(2, 0.0) + _double(3, 45.5)),)))
        _, rows, _ = self._run(module.weChatMoments, [path])
        self.assertEqual({row[-1]: row[10:12] for row in rows}, {'p1': ('', ''), 'p2': (45.5, 0.0)})

    def test_moments_without_a_post_id_are_all_reported(self):
        path = _db(self.root / 'img' / ACCOUNT / 'wc' / 'wc005_008.db', '''
            CREATE TABLE MyWC_Timeline01 (Buffer BLOB);
        ''', ('INSERT INTO MyWC_Timeline01 VALUES (?)', (_ld(23, b'first'),)),
            ('INSERT INTO MyWC_Timeline01 VALUES (?)', (_ld(23, b'second'),)))
        _, rows, _ = self._run(module.weChatMoments, [path])
        self.assertEqual([row[3] for row in rows], ['first', 'second'])

    def test_the_path_patterns(self):
        account = '/private/var/mobile/Containers/Data/Application/APP/Documents/' + 'a' * 32
        full = {'weChatMessages': account + '/DB/MM.sqlite-wal', 'weChatMediaFiles': account + '/DB/message_1.sqlite',
                'weChatContacts': account + '/DB/WCDB_Contact.sqlite', 'weChatMoments': account + '/wc/wc005_008.db'}
        for name, artifact in module.__artifacts_v2__.items():
            decoy = full[name].replace('/Documents/', '/Documents.decoy/')
            self.assertTrue(any(fnmatch.fnmatch(full[name], p) for p in artifact['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']), name)


if __name__ == '__main__':
    unittest.main()
