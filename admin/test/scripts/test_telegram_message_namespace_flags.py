"""Namespace, send flags and _partial files are named in the row. All test data is synthetic."""
from contextlib import closing
from pathlib import Path
import sqlite3
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import mmh3

from scripts.artifacts import telegramMesssages as module

UNSENT, FAILED, INCOMING, SENDING, UNNAMED = 1, 2, 4, 32, 2048
FILE_ID = 99


def blob(value):
    return struct.pack('<i', len(value)) + value


def message(flags, forward=None, embedded=()):
    # Forward info: flags byte, author id, date.
    fwd = struct.pack('<b', 0) if forward is None else struct.pack('<bqi', 1, *forward)
    return (struct.pack('<bIIBII', 0, 1, 0, 0, flags, 0) + fwd + struct.pack('<b', 0)
            + blob(b'synthetic') + struct.pack('<i', 0)
            + struct.pack('<i', len(embedded)) + b''.join(blob(m) for m in embedded)
            + struct.pack('<i', 0))


def encoded_object(type_name, fields):
    return struct.pack('<i', mmh3.hash(type_name, seed=4157243346)) + blob(fields)


def run(messages, media_files=()):
    """messages: (namespace, value) pairs, one row each, in id order."""
    with tempfile.TemporaryDirectory() as temporary:
        postbox = Path(temporary) / 'telegram-data/account-1/postbox'
        path = postbox / 'db/db_sqlite'
        path.parent.mkdir(parents=True)
        files = [str(path)]
        for name in media_files:
            media = postbox / 'media' / name
            media.parent.mkdir(exist_ok=True)
            media.write_bytes(b'synthetic media')
            files.append(str(media))
        with closing(sqlite3.connect(path)) as db:
            for table in ('t2', 't6', 't7'):
                db.execute(f'CREATE TABLE {table} (key, value)')
            db.executemany('INSERT INTO t7 VALUES (?, ?)', [
                (struct.pack('>qiii', 7, namespace, 1700000000, number), value)
                for number, (namespace, value) in enumerate(messages)])
            db.commit()
        with patch.object(module, 'logfunc'), \
                patch.object(module, 'check_in_media', side_effect=lambda file_path: Path(file_path).name):
            headers, rows, _ = module.telegramMessages.__wrapped__(
                SimpleNamespace(get_files_found=lambda: files))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class TelegramMessageNamespaceFlags(unittest.TestCase):
    def details(self, messages):
        return [row['Media and Action Details'] for row in run(messages)]

    def test_cloud_message_without_send_flags_adds_nothing(self):
        self.assertEqual(self.details([(0, message(INCOMING | UNNAMED)), (0, message(0))]), ['', ''])

    def test_other_namespace_is_shown_with_its_name_or_number_alone(self):
        self.assertEqual(self.details([(1, message(INCOMING)), (42, message(0))]),
                         ['Message namespace: 1 (Local)', 'Message namespace: 42'])

    def test_send_flags_are_named(self):
        self.assertEqual(
            self.details([(0, message(FAILED | UNNAMED)), (1, message(UNSENT | SENDING))]),
            ['Message flags: Failed', 'Message namespace: 1 (Local); Message flags: Unsent, Sending'])

    def test_forward_header_date_column(self):
        row = run([(0, message(INCOMING, forward=(5, 1600000000)))])[0]
        self.assertEqual(row['Original Message Timestamp'].timestamp(), 1600000000)

    def test_partial_file_is_attached_and_named(self):
        resource = b'\x01f\x01' + struct.pack('<q', FILE_ID) + b'\x01d\x00' + struct.pack('<i', 2)
        media = b'\x01_\x05' + encoded_object(
            'TelegramMediaFile',
            b'\x01r\x05' + encoded_object('CloudDocumentMediaResource', resource))
        name = f'telegram-cloud-document-2-{FILE_ID}_partial'
        row = run([(0, message(INCOMING, embedded=[media]))], media_files=[name])[0]
        self.assertEqual(row['Media'], name)
        self.assertTrue(row['Media and Action Details'].endswith(
            '; Only a _partial file was found for this media'))


if __name__ == '__main__':
    unittest.main()
