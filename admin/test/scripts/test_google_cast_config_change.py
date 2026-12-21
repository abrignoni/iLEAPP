"""Google Cast Framework - Devices reports Device Config Change Timestamp as stored.

The column is declared VARCHAR in the stores that have it and held no value on any tested image, so a
made-up store stands in for one. The tables carry the columns the artifact reads, with the types the
tested stores declare.
"""
import datetime
import inspect
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from scripts.artifacts import googleHome

HEADER = 'Device Config Change Timestamp (as stored)'
# Digits a Core Data conversion would accept, so converting this value would change it.
STORED = '700000000'
STORE = 'Library/Caches/CastFrameworkDB.sqlite'


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(self.root / STORE)]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def build(root, with_column):
    store = Path(root) / STORE
    store.parent.mkdir(parents=True)
    column = 'ZDEVICECONFIGCHANGETIMESTAMP VARCHAR, ' if with_column else ''
    with closing(sqlite3.connect(store)) as db:
        db.execute('CREATE TABLE ZGCKDBDEVICEINFO (Z_PK INTEGER PRIMARY KEY, ZCAPABILITIES INTEGER, '
                   'ZDEVICEVERSION INTEGER, ZINTERNALSTATUS INTEGER, ZSTATUS INTEGER, '
                   f'ZLASTACCESSEDTIME TIMESTAMP, ZLASTPUBLISHEDTIME TIMESTAMP, {column}'
                   'ZENDPOINTDEVICEID VARCHAR, ZFRIENDLYNAME VARCHAR, ZMODELNAME VARCHAR)')
        db.execute('CREATE TABLE ZGCKDBLOCALCONNECTIONINFO (Z_PK INTEGER PRIMARY KEY, ZPORT INTEGER, '
                   'ZDEVICEINFO INTEGER)')
        db.execute('CREATE TABLE ZGCKDBDISCOVERYINFO (Z_PK INTEGER PRIMARY KEY, ZLOCALCONNECTIONINFO INTEGER, '
                   'ZLOCALCONNECTIONINFO1 INTEGER, ZLASTDISCOVEREDTIME TIMESTAMP, ZSERVICEINSTANCENAME VARCHAR)')
        db.execute('CREATE TABLE ZGCKDBNETWORKADDRESS (Z_PK INTEGER PRIMARY KEY, ZLOCALCONNECTIONINFO INTEGER, '
                   'ZIPADDRESS VARCHAR)')
        db.execute('INSERT INTO ZGCKDBDEVICEINFO (Z_PK, ZLASTACCESSEDTIME) VALUES (1, 700000000)')
        if with_column:
            db.execute('UPDATE ZGCKDBDEVICEINFO SET ZDEVICECONFIGCHANGETIMESTAMP = ?', (STORED,))
        db.commit()


def run(with_column):
    with tempfile.TemporaryDirectory() as root:
        build(root, with_column)
        headers, rows, _ = inspect.unwrap(googleHome.googleCastDevices)(Context(root))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return headers, [dict(zip(names, row)) for row in rows]


class ConfigChangeTimestampTests(unittest.TestCase):
    def test_the_value_is_reported_as_stored(self):
        headers, rows = run(with_column=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][HEADER], STORED)
        # A plain string header carries no type, so nothing downstream renders it as a date.
        self.assertIn(HEADER, headers)
        # The same digits in a time column do convert, so the row was read through the real path.
        self.assertEqual(rows[0]['Last Accessed Time'],
                         datetime.datetime(2023, 3, 8, 20, 26, 40, tzinfo=datetime.timezone.utc))

    def test_a_store_without_the_column_still_gives_its_row(self):
        _, rows = run(with_column=False)
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0][HEADER])


if __name__ == '__main__':
    unittest.main()
