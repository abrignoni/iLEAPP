"""sharedAlbums reads the albums, members, posts and comments of MediaStream's albumshare Model.sqlite.

The database and its archived objects are synthetic, written here, so no value comes from an
extraction; names and addresses are placeholders on example.com. The cases are an album with a
subscription and one without, a member and an invitation, a post with three asset entries, a comment,
a like, a comment on a post that is not in the store, a Model.sqlite in a second account folder
that is not a database, a store without the table an artifact reads (logged, listed as a source),
and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from plistlib import UID
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import sharedAlbums as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
SHARE = os.path.join('private', 'var', 'mobile', 'Library', 'MediaStream', 'albumshare')


def archived(fields):
    """An NSKeyedArchiver plist whose root holds fields: text and lists by reference, dates as NSDate."""
    objects = ['$null', {}]

    def ref(value):
        objects.append(value)
        return UID(len(objects) - 1)

    def cls(name):
        return ref({'$classname': name, '$classes': [name, 'NSObject']})

    root = objects[1]
    for key, value in fields.items():
        if isinstance(value, str):
            root[key] = ref(value)
        elif key.endswith('Date'):
            root[key] = ref({'NS.time': value, '$class': cls('NSDate')})
        elif isinstance(value, list):
            items = []
            for item in value:
                entry = dict(item)
                entry['$class'] = cls('Asset')
                items.append(ref(entry))
            root[key] = ref({'NS.objects': items, '$class': cls('NSArray')})
        else:
            root[key] = value
    root['$class'] = cls('Record')
    return plistlib.dumps({'$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(1)},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def at(seconds):
    return MAC + timedelta(seconds=seconds)


class SharedAlbumsTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.store = self._store()
        self.rel_store = self._rel(self.store)
        bad_folder = os.path.join(self.root, SHARE, 'ACCOUNT2')
        os.makedirs(bad_folder)
        self.bad = os.path.join(bad_folder, 'Model.sqlite')
        with open(self.bad, 'wb') as handle:
            handle.write(b'not a database' * 10)
        self.paths = [self.store, self.store + '-wal', self.bad]

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _store(self):
        folder = os.path.join(self.root, SHARE, 'ACCOUNT1')
        os.makedirs(folder)
        path = os.path.join(folder, 'Model.sqlite')
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE Albums (GUID TEXT, name TEXT, url TEXT, obj BLOB)')
        db.execute('CREATE TABLE AccessControls (albumGUID TEXT, email TEXT, obj BLOB)')
        db.execute('CREATE TABLE Invitations (albumGUID TEXT, email TEXT, obj BLOB)')
        db.execute('CREATE TABLE AssetCollections (GUID TEXT, albumGUID TEXT, batchDate REAL, photoDate REAL, '
                   'obj BLOB)')
        db.execute('CREATE TABLE Comments (timestamp REAL, assetCollectionGUID TEXT, isCaption INTEGER, '
                   'isMine INTEGER, obj BLOB)')
        db.executemany('INSERT INTO Albums VALUES (?, ?, ?, ?)', [
            ('A1', 'Trip', 'https://www.example.com/a1', archived({
                'subscriptionDate': 700000000.0, 'ownerFullName': 'Owner Name', 'ownerEmail': 'owner@example.com',
                'relationshipState': 2, 'familySharedAlbum': False})),
            ('A2', 'Mine', None, archived({})),
        ])
        db.execute('INSERT INTO AccessControls VALUES (?, ?, ?)', ('A1', 'member@example.com', archived({
            'fullName': 'Member Name', 'isMine': False, 'state': 1, 'personID': 'P1',
            'subscriptionDate': 700000500.0})))
        db.execute('INSERT INTO Invitations VALUES (?, ?, ?)', ('A2', 'invitee@example.com', archived({'state': 0})))
        db.execute('INSERT INTO AssetCollections VALUES (?, ?, ?, ?, ?)', ('C1', 'A1', 700001000.0, 699990000.0,
                   archived({'fullName': 'Owner Name', 'email': 'owner@example.com', 'isMine': False,
                             'fileName': 'IMG_0001.JPG', 'assets': [{'mediaAssetType': 1}, {'mediaAssetType': 2},
                                                                   {'mediaAssetType': 1}]})))
        db.executemany('INSERT INTO Comments VALUES (?, ?, ?, ?, ?)', [
            (700002000.0, 'C1', 0, 1, archived({'fullName': 'Member Name', 'email': 'member@example.com',
                                                'content': 'Nice', 'isLike': False})),
            (700002100.0, 'C1', 0, 0, archived({'isLike': True})),
            (700002200.0, 'C9', 0, 0, b'\x00'),
        ])
        db.commit()
        db.close()
        return path

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, function):
        context = SimpleNamespace(get_files_found=lambda: self.paths, get_relative_path=self._rel)
        return function.__wrapped__(context)

    def test_albums(self):
        _, rows, source = self._run(module.sharedAlbums)
        self.assertEqual(rows, [
            (at(700000000), 'A1', 'Trip', 'Owner Name', 'owner@example.com', 'https://www.example.com/a1', 2, False),
            ('', 'A2', 'Mine', '', '', None, '', ''),
        ])
        self.assertEqual(source, f'{self.store}\n{self.bad}')

    def test_members(self):
        _, rows, _ = self._run(module.sharedAlbumMembers)
        self.assertEqual(rows, [
            (at(700000500), 'P1', 'Trip', 'A1', 'Member', 'Member Name', 'member@example.com', False, 1),
            ('', '', 'Mine', 'A2', 'Invitation', '', 'invitee@example.com', '', 0),
        ])

    def test_posts(self):
        _, rows, _ = self._run(module.sharedAlbumPosts)
        self.assertEqual(rows, [(at(700001000), at(699990000), 'C1', 'Trip', 'A1', 'Owner Name', 'owner@example.com',
                                 False, 'IMG_0001.JPG', '1, 2')])

    def test_comments(self):
        _, rows, source = self._run(module.sharedAlbumComments)
        self.assertEqual(rows, [
            (at(700002000), 'C1', 'Trip', 'A1', 'Member Name', 'member@example.com', 'Nice', False, 0, 1),
            (at(700002100), 'C1', 'Trip', 'A1', '', '', '', True, 0, 0),
            (at(700002200), 'C9', '', '', '', '', '', '', 0, 0),
        ])
        self.assertEqual(source, f'{self.store}\n{self.bad}')

    def test_bad_store_alone_gives_no_rows_and_is_listed(self):
        self.paths = [self.bad]
        _, rows, source = self._run(module.sharedAlbums)
        self.assertEqual((rows, source), ([], self.bad))

    def test_an_album_without_a_name_keeps_its_guid(self):
        db = sqlite3.connect(self.store)
        db.execute("UPDATE Albums SET name = NULL WHERE GUID = 'A1'")
        db.execute("UPDATE Albums SET name = '' WHERE GUID = 'A2'")
        db.commit()
        db.close()
        self.assertEqual([row[2] for row in self._run(module.sharedAlbumMembers)[1]], ['A1', 'A2'])
        self.assertEqual([row[3] for row in self._run(module.sharedAlbumPosts)[1]], ['A1'])
        self.assertEqual([row[2] for row in self._run(module.sharedAlbumComments)[1]], ['A1', 'A1', ''])

    def test_comments_without_lookup_tables(self):
        folder = os.path.join(self.root, SHARE, 'ACCOUNT3')
        os.makedirs(folder)
        path = os.path.join(folder, 'Model.sqlite')
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE Comments (timestamp REAL, assetCollectionGUID TEXT, isCaption INTEGER, '
                   'isMine INTEGER, obj BLOB)')
        db.execute('INSERT INTO Comments VALUES (?, ?, ?, ?, ?)',
                   (700002000.0, 'C1', 0, 1, archived({'content': 'Nice'})))
        db.commit()
        db.close()
        self.paths = [path]
        _, rows, source = self._run(module.sharedAlbumComments)
        self.assertEqual(rows, [(at(700002000), 'C1', '', '', '', '', 'Nice', '', 0, 1)])
        self.assertEqual(source, path)

    def test_a_store_without_the_table_is_logged_and_listed(self):
        folder = os.path.join(self.root, SHARE, 'ACCOUNT4')
        os.makedirs(folder)
        path = os.path.join(folder, 'Model.sqlite')
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE Albums (GUID TEXT, name TEXT, url TEXT, obj BLOB)')
        db.commit()
        db.close()
        self.paths = [path]
        for function in (module.sharedAlbumMembers, module.sharedAlbumPosts, module.sharedAlbumComments):
            with mock.patch.object(module, 'logfunc') as log:
                _, rows, source = self._run(function)
            self.assertEqual((rows, source), ([], path))
            self.assertIn('not read', log.call_args[0][0])

    def test_the_path_patterns(self):
        for name, artifact in module.__artifacts_v2__.items():
            full = '/private/var/mobile/Library/MediaStream/albumshare/ACCOUNT1/Model.sqlite-wal'
            decoy = full.replace('albumshare', 'albumshare.decoy')
            self.assertTrue(any(fnmatch.fnmatch(full, p) for p in artifact['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']), name)


if __name__ == '__main__':
    unittest.main()
