"""GroupMe - Messages shows the cached copy of an image attachment. Every address and byte is invented."""
import fnmatch
import hashlib
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import groupMe  # pylint: disable=wrong-import-position

URL = 'https://i.example.com/10x10.jpeg.aaaa'


class GroupMePicturesTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.app = self.container('AAAA')
        self.context = SimpleNamespace(
            get_files_found=self.files, get_relative_path=lambda path: os.path.relpath(path, self.root),
            get_seeker=lambda: SimpleNamespace(search=lambda pattern: [
                path for path in self.files() if fnmatch.fnmatch('/' + os.path.relpath(path, self.root), pattern)]))
        for name, fake in (('check_in_media', lambda path, name='', **kind: 'file:' + os.path.basename(path) + kind.get('force_type', '')),
                           ('check_in_embedded_media', lambda path, data, name='', **kind: data.decode()),
                           ('logfunc', lambda *args: None)):
            patch = mock.patch.object(groupMe, name, side_effect=fake)
            patch.start()
            self.addCleanup(patch.stop)

    def files(self):
        return sorted(os.path.join(folder, name) for folder, _, names in os.walk(self.root) for name in names)

    def container(self, name):
        return os.path.join(self.root, 'private/var/mobile/Containers/Data/Application', name)

    def put(self, *parts, data=b'picture'):
        path = os.path.join(*parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as handle:
            handle.write(data)

    def store(self, *urls):
        folder = os.path.join(self.app, 'Documents')
        os.makedirs(folder)
        db = sqlite3.connect(os.path.join(folder, 'GroupMe.sqlite'))
        db.execute('CREATE TABLE ZGMMESSAGE (Z_PK INTEGER PRIMARY KEY, ZCREATEDAT, ZGROUP, ZUSER, ZMESSAGE)')
        db.execute('CREATE TABLE ZGMCHAT (Z_PK INTEGER PRIMARY KEY, ZNAME, ZCHATID)')
        db.execute('CREATE TABLE ZGMATTACHMENT (Z_PK INTEGER PRIMARY KEY, ZMESSAGE, ZTYPE, ZURL, ZFILENAME, '
                   'ZLAT, ZLNG, ZVENUENAME)')
        db.execute("INSERT INTO ZGMMESSAGE VALUES (1, 700000000, NULL, NULL, 'a'), (2, 700000001, NULL, NULL, 'b')")
        db.executemany("INSERT INTO ZGMATTACHMENT (ZMESSAGE, ZTYPE, ZURL) VALUES (1, 'image', ?)", [(u,) for u in urls])
        db.commit()
        db.close()

    def web_cache(self, folder, *rows):
        path = os.path.join(self.app, 'Library/Caches', folder, 'Cache.db')
        os.makedirs(os.path.dirname(path))
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE cfurl_cache_response (entry_ID INTEGER PRIMARY KEY, request_key TEXT, time_stamp)')
        db.execute('CREATE TABLE cfurl_cache_receiver_data (entry_ID INTEGER PRIMARY KEY, isDataOnFS, receiver_data BLOB)')
        for number, (address, on_disk, body) in enumerate(rows):
            db.execute('INSERT INTO cfurl_cache_response VALUES (?, ?, ?)',
                       (number, address, f'2026-01-01 12:00:{59 - number}'))
            db.execute('INSERT INTO cfurl_cache_receiver_data VALUES (?, ?, ?)', (number, on_disk, body))
        db.commit()
        db.close()

    @staticmethod
    def image_name(address):
        return hashlib.sha512(''.join(c for c in address if c.isalnum()).encode()).hexdigest()

    def pictures(self):
        headers, rows, _ = groupMe.groupMeMessages.__wrapped__(self.context)
        self.assertEqual({len(row) for row in rows}, {len(headers)})
        return [row[headers.index(('Picture', 'media'))] for row in rows]

    def test_full_copy_comes_before_a_smaller_one(self):
        self.store(URL)
        self.web_cache('com.groupme.iphone-app', (URL + '.large', 1, 'LARGE'))
        self.put(self.app, 'Library/Caches/com.groupme.iphone-app/fsCachedData/LARGE')
        self.assertEqual(self.pictures(), ['file:LARGE', ''])
        self.put(self.app, 'Library/Caches/imagecache', self.image_name(URL))
        self.assertEqual(self.pictures(), ['file:' + self.image_name(URL), ''])

    def test_image_fetch_cache_and_bytes_kept_in_the_database(self):
        self.store(URL, URL + 'b')
        self.web_cache('ImageFetch', (URL, 0, b'inline'), (URL + 'b', 1, 'GONE'))
        self.assertEqual(self.pictures(), ['inline', ''])

    def test_missing_file_in_one_cache_does_not_hide_the_copy_in_the_other(self):
        self.store(URL)
        self.web_cache('com.groupme.iphone-app', (URL, 1, 'GONE'))
        self.web_cache('ImageFetch', (URL, 0, b'inline'))
        self.assertEqual(self.pictures(), ['inline', ''])

    def test_two_pictures_on_one_message(self):
        self.store(URL, URL + 'b')
        self.web_cache('ImageFetch', (URL, 0, b'one'), (URL + 'b', 0, b'two'))
        self.assertEqual(self.pictures(), [['one', 'two'], ''])

    def test_another_container_is_not_read(self):
        self.store(URL)
        self.put(self.container('BBBB'), 'Library/Caches/imagecache', self.image_name(URL))
        self.assertEqual(self.pictures(), ['', ''])

    def test_damaged_cache_keeps_the_messages(self):
        self.store(URL)
        self.put(self.app, 'Library/Caches/ImageFetch/Cache.db', data=b'not a database' * 100)
        self.put(self.app, 'Library/Caches/imagecache', self.image_name(URL + '.large'))
        self.assertEqual(self.pictures(), ['file:' + self.image_name(URL + '.large'), ''])

    def cached(self):
        headers, rows, _ = groupMe.groupMeCachedPictures.__wrapped__(self.context)
        self.assertEqual({len(row) for row in rows} or {len(headers)}, {len(headers)})
        names = [name[0] if isinstance(name, tuple) else name for name in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_ten_bit_heic_is_listed_as_heic(self):
        self.store(URL)
        heic = b'\x00\x00\x00\x18ftypheix\x00\x00\x00\x00mif1heix'
        self.put(self.app, 'Library/Caches/imagecache', self.image_name(URL), data=heic)
        self.put(self.app, 'Library/Caches/imagecache', 'unnamed', data=heic)
        self.assertEqual([row['Picture'] for row in self.cached()],
                         ['file:' + self.image_name(URL) + 'image/heic', 'file:unnamedimage/heic'])

    def test_time_with_no_zone_is_shown_as_stored(self):
        self.store(URL)
        self.put(self.app, 'Library/Caches/imagecache', self.image_name(URL), data=b'\x89PNG')
        self.put(self.app, 'Library/Caches/imagecache', 'unnamed', data=b'\x00\x00\x00\x18ftypavis\x00\x00\x00\x00avifavis')
        with mock.patch.object(groupMe, '_file_times', return_value=(None, '2026-01-01 12:00:00')):
            rows = self.cached()
        self.assertEqual([(row['File Modified'], row['Modified (no zone, as stored)']) for row in rows],
                         [('', '2026-01-01 12:00:00')] * 2)

    def test_cached_pictures_with_and_without_a_message(self):
        jpeg = b'\xff\xd8\xff\xe0'
        other = 'https://i.example.com/20x20.png.bbbb'
        self.store(URL)
        self.web_cache('com.groupme.iphone-app', (URL + '.large', 1, 'LARGE'), (URL, 1, 'FULL'), (other + '.preview', 1, 'P'),
                       ('https://api.example.com/x', 0, b'{"a": 1}'),
                       ('https://powerups.s3.amazonaws.com/s.png', 0, jpeg),
                       ('https://i.example.com/v.mp4', 0, b'\x00\x00\x00\x18ftypmp42'))
        for name in ('FULL', 'LARGE', 'P'):
            self.put(self.app, 'Library/Caches/com.groupme.iphone-app/fsCachedData', name, data=jpeg)
        self.put(self.app, 'Library/Caches/imagecache', 'unnamed', data=b'\x89PNG')
        self.put(self.app, 'Library/Caches/imagecache', self.image_name('https://powerups.s3.amazonaws.com/s.png'),
                 data=b'\x89PNG')
        rows = self.cached()
        self.assertEqual([(row['Picture'], row['Recorded In'], row['Picture Address'], row['Size']) for row in rows],
                         [('file:FULL', 'Message attachment', URL, 'full'), ('file:P', '', other, 'preview'),
                          ('file:unnamed', '', '', '')])
        self.assertEqual(str(rows[0]['Cached']), '2026-01-01 12:00:58+00:00')
        self.assertEqual(rows[2]['Cached'], '')


if __name__ == '__main__':
    unittest.main()
