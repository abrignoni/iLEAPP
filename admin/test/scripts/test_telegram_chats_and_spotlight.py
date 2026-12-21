"""Telegram read states, Spotlight folder names and the about text of group records."""
import inspect
import json
import sqlite3
import struct
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

from scripts.artifacts import telegramAccounts as module


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def id_based(namespace, count, flags=0):
    return struct.pack('<ib5i', namespace, 0, 1, 2, 3, count, flags)


def index_based(namespace, count, flags=0):
    index = struct.pack('<iqii', 1, 7, namespace, 2)
    return struct.pack('<ib', namespace, 1) + index * 2 + struct.pack('<ii', count, flags)


def read_state(*records):
    return struct.pack('<i', len(records)) + b''.join(records)


def text_field(key, text):
    return bytes([len(key)]) + key.encode() + b'\x04' + struct.pack('<i', len(text)) + text.encode()


def record_of_type(name, payload):
    return b'\x01_\x05' + struct.pack('<ii', module._murmur(name), len(payload)) + payload  # pylint: disable=protected-access


class TelegramChatsAndSpotlight(unittest.TestCase):
    def run_module(self, function, tables, files=None):
        with tempfile.TemporaryDirectory() as root:
            store = Path(root) / 'telegram-data/account-1/postbox/db/db_sqlite'
            store.parent.mkdir(parents=True)
            with closing(sqlite3.connect(store)) as db:
                for name, rows in tables.items():
                    db.execute(f'CREATE TABLE {name} (key, value)')
                    db.executemany(f'INSERT INTO {name} VALUES (?, ?)', rows)
                db.commit()
            for name, text in (files or {}).items():
                path = Path(root) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
            return named(inspect.unwrap(function)(Context(root)))

    def unread(self, value):
        chat = struct.pack('>iHibiqb', 0, 0, 1700000000, 0, 5, 7, 1)
        states = [] if value is None else [(struct.pack('>q', 7), value)]
        row, = self.run_module(module.telegramChats,
                               {'t2': [], 't7': [], 't9': [(chat, b'')], 't14': states})
        return row['Unread Count'], row['Marked Unread']

    def test_read_state_kinds(self):
        self.assertEqual(self.unread(read_state(id_based(0, 4))), (4, ''))
        self.assertEqual(self.unread(read_state(index_based(0, 5, 1))), (5, 'Yes'))
        self.assertEqual(self.unread(read_state(id_based(0, 2), index_based(1, 3))), (5, ''))

    def test_no_readable_read_state_is_blank(self):
        self.assertEqual(self.unread(None), ('', ''))
        self.assertEqual(self.unread(read_state(struct.pack('<ib', 0, 9))), ('', ''))
        self.assertEqual(self.unread(read_state(id_based(0, 4))[:12]), ('', ''))

    def test_spotlight_folder_spellings(self):
        # A colon cannot be written in a file name on every platform, so the path is handed over.
        for folder in ('p_7', 'p:7'):
            path = f'/x/telegram-data/accounts-metadata/spotlight/{folder}/data.json'
            real_open = open

            def fake_open(name, *args, real_open=real_open, path=path, **kwargs):
                if name == path:
                    return mock.mock_open(read_data=json.dumps({'firstName': 'A'}))()
                return real_open(name, *args, **kwargs)

            with self.subTest(folder=folder), mock.patch.object(
                    Context, 'get_files_found',
                    lambda self, path=path: [str(self.root / 'telegram-data/account-1/postbox/db/db_sqlite'),
                                             path]), mock.patch('builtins.open', fake_open):
                rows = self.run_module(module.telegramContacts, {
                    't2': [(struct.pack('>q', peer), record_of_type('TelegramUser', b'')) for peer in (7, 8)],
                    't7': [], 't16': []})
            self.assertEqual([row['In Spotlight Cache'] for row in rows], ['Yes', ''])

    def test_signed_account_id_matches_its_folder(self):
        folder, signed = 'account-18446744073709551611', -5
        with tempfile.TemporaryDirectory() as root:
            store = Path(root) / 'telegram-data' / folder / 'postbox/db/db_sqlite'
            store.parent.mkdir(parents=True)
            with closing(sqlite3.connect(store)) as db:
                db.execute('CREATE TABLE t0 (key, value)')
                db.execute('INSERT INTO t0 VALUES (2, ?)', (b'\x06peerId\x01' + struct.pack('<q', 7),))
                db.commit()
            state = Path(root) / 'telegram-data/accounts-metadata/atomic-state'
            state.parent.mkdir(parents=True)
            state.write_text(json.dumps({'currentRecordId': signed, 'records': [
                {'id': signed, 'attributes': []}, {'id': 9, 'attributes': []}]}), encoding='utf-8')
            rows = named(inspect.unwrap(module.telegramAccounts)(Context(root)))
        self.assertEqual([(row['Account ID'], row['Active Account'], row['User ID']) for row in rows],
                         [('18446744073709551611', 'Yes', 7), ('9', '', '')])

    def test_placeholder_times_are_blank(self):
        for time, blank in ((1700000000, False), (0, True), (2147483646, True), (2147483647, True)):
            chat = struct.pack('>iHibiqb', 0, 0, time, 0, 5, 7, 2)
            row, = self.run_module(module.telegramChats, {'t2': [], 't7': [], 't9': [(chat, b'')]})
            self.assertEqual((row['Chat List Index Time'] == '', row['Entry Type']), (blank, 'Hole'))

    def test_about_key_per_record_type(self):
        payload = text_field('a', 'from a') + text_field('ab', 'from ab')
        rows = self.run_module(module.telegramCachedPeerData, {'t18': [
            (struct.pack('>q', 7), record_of_type(name, payload))
            for name in ('CachedUserData', 'CachedGroupData', 'CachedChannelData')]})
        self.assertEqual([(row['Record Type'], row['About / Description']) for row in rows],
                         [('User', 'from a'), ('Group', 'from ab'), ('Channel', 'from a')])


if __name__ == '__main__':
    unittest.main()
