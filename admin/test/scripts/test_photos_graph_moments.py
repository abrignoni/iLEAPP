#!/usr/bin/env python3
"""Synthetic tests for the Photos Graph Moment Locations artifact (photosgraph.kgdb)."""

import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from scripts.artifacts import photosGraphMoments as module
from scripts.artifacts.photosGraphMoments import _media_root, _resolve, photosGraphMoments
from scripts.search_files import FileSeekerDir

START, END = 1776255287.0, 1776255806.0       # Unix seconds, as utcs / utce are stored
COCOA = 978307200


class _Context:
    def __init__(self, paths, seeker=None):
        self.paths = [str(p) for p in paths]
        self.seeker = seeker

    def get_seeker(self):
        return self.seeker

    def get_files_found(self):
        return self.paths

    def get_relative_path(self, path):
        return Path(path).name


def _write(path, statements):
    db = sqlite3.connect(path)
    try:
        with db:
            for statement, values in statements:
                db.execute(statement, values)
    finally:
        db.close()                                     # Windows cannot delete an open file
    return path


class _GraphCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)

    def _graph(self):
        # attribute ids: 1 lat, 2 lng, 3 utcs, 4 utce, 5 noa, 6 relevance, 7 name, 8 lclid, 9 cnt
        attrs = ['lat', 'lng', 'utcs', 'utce', 'noa', 'relevance', 'name', 'lclid', 'cnt']
        statements = [
            ('CREATE TABLE Attribute (identifier INTEGER PRIMARY KEY, name TEXT)', ()),
            ('CREATE TABLE Node (identifier INTEGER PRIMARY KEY, labels BLOB, edgesIn BLOB, edgesOut BLOB)', ()),
            ('CREATE TABLE Edge (identifier INTEGER PRIMARY KEY, labels BLOB, sourceNodeId INTEGER, '
             'targetNodeId INTEGER)', ()),
            ('CREATE TABLE NodeValue (elementId INTEGER, attributeId INTEGER, intValue INTEGER, '
             'realValue REAL, stringValue TEXT, dataType INTEGER)', ()),
            ('CREATE TABLE EdgeValue (elementId INTEGER, attributeId INTEGER, intValue INTEGER, '
             'realValue REAL, stringValue TEXT, dataType INTEGER)', ()),
        ]
        statements += [('INSERT INTO Attribute VALUES (?, ?)', (i + 1, n)) for i, n in enumerate(attrs)]
        statements += [
            ('INSERT INTO Node VALUES (10, NULL, NULL, NULL)', ()),     # moment
            ('INSERT INTO Node VALUES (20, NULL, NULL, NULL)', ()),     # address
            ('INSERT INTO Node VALUES (30, NULL, NULL, NULL)', ()),     # a scene, no location
            ('INSERT INTO NodeValue VALUES (10, 8, NULL, NULL, ?, 3)', ('MOMENT-UUID-1',)),
            ('INSERT INTO NodeValue VALUES (10, 9, 2, NULL, NULL, 1)', ()),
            ('INSERT INTO NodeValue VALUES (20, 7, NULL, NULL, ?, 3)', ('1 Example Rd, Albany',)),
            ('INSERT INTO NodeValue VALUES (20, 1, NULL, 42.6847, NULL, 2)', ()),
            ('INSERT INTO NodeValue VALUES (20, 2, NULL, -73.8186, NULL, 2)', ()),
            ('INSERT INTO Edge VALUES (100, NULL, 10, 20)', ()),
            ('INSERT INTO Edge VALUES (101, NULL, 10, 30)', ()),        # no lat: not reported
            ('INSERT INTO EdgeValue VALUES (100, 1, NULL, 42.6840, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (100, 2, NULL, -73.8185, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (100, 3, NULL, ?, NULL, 2)', (START,)),
            ('INSERT INTO EdgeValue VALUES (100, 4, NULL, ?, NULL, 2)', (END,)),
            ('INSERT INTO EdgeValue VALUES (100, 5, 2, NULL, NULL, 1)', ()),
            ('INSERT INTO EdgeValue VALUES (100, 6, NULL, 1.0, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (101, 6, NULL, 0.5, NULL, 2)', ()),
        ]
        return _write(self.root / 'photosgraph.kgdb', statements)


class PhotosGraphMomentsTest(_GraphCase):
    def _photos(self):
        folder = self.root / 'Media' / 'PhotoData'
        folder.mkdir(parents=True)
        return _write(folder / 'Photos.sqlite', [
            ('CREATE TABLE ZMOMENT (Z_PK INTEGER PRIMARY KEY, ZUUID TEXT)', ()),
            ('CREATE TABLE ZASSET (Z_PK INTEGER PRIMARY KEY, ZMOMENT INTEGER, ZDATECREATED REAL, '
             'ZDIRECTORY TEXT, ZFILENAME TEXT, ZLATITUDE REAL)', ()),
            ('INSERT INTO ZMOMENT VALUES (1, ?)', ('MOMENT-UUID-1',)),
            ('INSERT INTO ZMOMENT VALUES (2, ?)', ('OTHER',)),
            ('INSERT INTO ZASSET VALUES (2, 1, ?, ?, ?, 42.68)', (END - COCOA, 'DCIM/100APPLE', 'IMG_0002.HEIC')),
            ('INSERT INTO ZASSET VALUES (1, 1, ?, ?, ?, 42.68)', (START - COCOA, 'DCIM/100APPLE', 'IMG_0001.MOV')),
            ('INSERT INTO ZASSET VALUES (3, 2, ?, ?, ?, 42.68)', (START - COCOA, 'DCIM/100APPLE', 'IMG_0009.JPG')),
            # same moment, no location (-180): never listed
            ('INSERT INTO ZASSET VALUES (4, 1, ?, ?, ?, -180)', (START + 1 - COCOA, 'DCIM/100APPLE', 'IMG_0003.JPG')),
            # same moment, located, captured after the window: belongs to no listed place
            ('INSERT INTO ZASSET VALUES (5, 1, ?, ?, ?, 42.68)', (END + 60 - COCOA, 'DCIM/100APPLE', 'IMG_0004.JPG')),
        ])

    def test_moment_with_address_and_photos(self):
        graph, photos = self._graph(), self._photos()
        headers, rows, source = photosGraphMoments.__wrapped__(_Context([graph, photos]))
        self.assertEqual(len(rows), 1)                 # only the edge carrying lat / lng
        row = rows[0]
        self.assertEqual(len(row), len(headers))
        self.assertEqual(row[0], datetime.fromtimestamp(START, tz=timezone.utc))
        self.assertEqual(row[1], datetime.fromtimestamp(END, tz=timezone.utc))
        self.assertEqual(row[2:6], (42.6840, -73.8185, 2, '1 Example Rd, Albany'))
        self.assertEqual(row[6:9], (42.6847, -73.8186, 'MOMENT-UUID-1'))
        # located photos of that moment inside the edge's window only, in capture order
        self.assertEqual(row[10], 'DCIM/100APPLE/IMG_0001.MOV, DCIM/100APPLE/IMG_0002.HEIC')
        # no DCIM files collected: nothing attached, and the check says which and why
        self.assertEqual(row[11], '0 of 2 attached by path and size; not attached: '
                                  'DCIM/100APPLE/IMG_0001.MOV (no file found at that path under Media/DCIM), '
                                  'DCIM/100APPLE/IMG_0002.HEIC (no file found at that path under Media/DCIM)')
        self.assertIsNone(row[12])
        self.assertEqual(source.split('\n'), [str(graph), str(photos)])

    def test_without_photos_database(self):
        graph = self._graph()
        _headers, rows, source = photosGraphMoments.__wrapped__(_Context([graph]))
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0][10])
        self.assertIsNone(rows[0][11])
        self.assertEqual(source, str(graph))

    def test_two_places_split_by_window_and_count(self):
        graph, photos = self._graph(), self._photos()
        # a second place for the same moment: its window holds IMG_0004 only, but the graph
        # counts 2 there, so the photo is listed and not attached
        _write(graph, [
            ('INSERT INTO Node VALUES (40, NULL, NULL, NULL)', ()),
            ('INSERT INTO NodeValue VALUES (40, 7, NULL, NULL, ?, 3)', ('2 Other St, Troy',)),
            ('INSERT INTO Edge VALUES (102, NULL, 10, 40)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 1, NULL, 42.73, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 2, NULL, -73.69, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 3, NULL, ?, NULL, 2)', (END + 30,)),
            ('INSERT INTO EdgeValue VALUES (102, 4, NULL, ?, NULL, 2)', (END + 90,)),
            ('INSERT INTO EdgeValue VALUES (102, 5, 2, NULL, NULL, 1)', ()),
        ])
        _headers, rows, _source = photosGraphMoments.__wrapped__(_Context([graph, photos]))
        self.assertEqual([r[5] for r in rows], ['1 Example Rd, Albany', '2 Other St, Troy'])
        self.assertEqual([r[8] for r in rows], ['MOMENT-UUID-1', 'MOMENT-UUID-1'])
        self.assertEqual(rows[0][10], 'DCIM/100APPLE/IMG_0001.MOV, DCIM/100APPLE/IMG_0002.HEIC')
        self.assertEqual(rows[1][10], 'DCIM/100APPLE/IMG_0004.JPG')
        self.assertEqual(rows[1][11], 'located photos in the window: 1, the graph counts 2; '
                                      'not attached because the counts differ')
        self.assertIsNone(rows[1][12])

    def test_a_time_no_date_can_hold_is_blank_and_the_other_rows_stay(self):
        graph = self._graph()
        _write(graph, [
            ('INSERT INTO Edge VALUES (102, NULL, 10, 20)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 1, NULL, 42.73, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 3, NULL, 1e300, NULL, 2)', ()),
            ('INSERT INTO EdgeValue VALUES (102, 4, NULL, 1e15, NULL, 2)', ()),
        ])
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, _source = photosGraphMoments.__wrapped__(_Context([graph]))
        self.assertEqual([row[2] for row in rows], [42.6840, 42.73])
        self.assertEqual(rows[1][:2], (None, None))
        self.assertEqual(log.call_count, 2)

    def test_not_a_graph(self):
        path = _write(self.root / 'photosgraph.kgdb', [('CREATE TABLE Other (x)', ())])
        _headers, rows, _source = photosGraphMoments.__wrapped__(_Context([path]))
        self.assertEqual(rows, [])


class ResolvePhotoFileTest(unittest.TestCase):
    """The file attached for a photo: same Media folder, one file at the stored path, same size."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.media = self.root / 'private' / 'var' / 'mobile' / 'Media'
        self.photos_db = self.media / 'PhotoData' / 'Photos.sqlite'
        self.media_root = _media_root(self.photos_db)

    def _file(self, base, relative, data):
        path = base / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def test_same_path_and_size_is_attached(self):
        path = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [path], 'DCIM/100APPLE/IMG_0001.HEIC', 10), (path, None))

    def test_size_differs(self):
        path = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [path], 'DCIM/100APPLE/IMG_0001.HEIC', 11),
                         (None, 'size differs from Photos.sqlite'))

    def test_no_stored_size(self):
        path = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x')
        self.assertEqual(_resolve(self.media_root, [path], 'DCIM/100APPLE/IMG_0001.HEIC', None),
                         (None, 'no stored size to compare'))

    def test_same_name_in_another_folder_is_not_used(self):
        other = self._file(self.media, 'DCIM/101APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [other], 'DCIM/100APPLE/IMG_0001.HEIC', 10),
                         (None, 'no file found at that path under Media/DCIM'))

    def test_photo_stored_in_another_folder_was_not_searched_for(self):
        # the artifact looks under DCIM and PhotoData, so it cannot say whether this file exists
        dcim = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [dcim], 'Other/A.HEIC', 10),
                         (None, 'not searched for: outside Media/DCIM and Media/PhotoData'))

    def test_another_media_tree_is_not_used(self):
        # the same folder and name under a different Media folder (another copy of the tree)
        elsewhere = self._file(self.root / 'copy' / 'Media', 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [elsewhere], 'DCIM/100APPLE/IMG_0001.HEIC', 10),
                         (None, 'no file found at that path under Media/DCIM'))

    def test_more_than_one_file_at_the_path(self):
        path = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        twin = path.replace('IMG_0001.HEIC', 'img_0001.heic')    # a case variant of the same path
        self.assertEqual(_resolve(self.media_root, [path, twin], 'DCIM/100APPLE/IMG_0001.HEIC', 10),
                         (None, 'more than one file at that path'))


class PhotoDataMediaTest(_GraphCase):
    """A photo stored under PhotoData: its original, or the phone's thumbnail in its own column.
    The files are synthetic and the seeker is the real folder seeker."""

    GROUP = 'PhotoData/CPLAssets/group1'
    V2 = 'PhotoData/Thumbnails/V2'

    def setUp(self):
        super().setUp()
        self.media = self.root / 'image' / 'private' / 'var' / 'mobile' / 'Media'

    def _file(self, relative, size, media=None):
        path = (media or self.media) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'x' * size)

    def _photo_store(self, names, sizes):
        path = self.media / 'PhotoData' / 'Photos.sqlite'
        path.parent.mkdir(parents=True, exist_ok=True)
        _write(path, [
            ('CREATE TABLE ZMOMENT (Z_PK INTEGER PRIMARY KEY, ZUUID TEXT)', ()),
            ('CREATE TABLE ZASSET (Z_PK INTEGER PRIMARY KEY, ZMOMENT INTEGER, ZDATECREATED REAL, '
             'ZDIRECTORY TEXT, ZFILENAME TEXT, ZLATITUDE REAL)', ()),
            ('CREATE TABLE ZADDITIONALASSETATTRIBUTES (ZASSET INTEGER, ZORIGINALFILESIZE INTEGER)', ()),
            ('INSERT INTO ZMOMENT VALUES (1, ?)', ('MOMENT-UUID-1',))]
            + [('INSERT INTO ZASSET VALUES (?, 1, ?, ?, ?, 42.68)',
                (i, START + i - COCOA, self.GROUP, name)) for i, name in enumerate(names, 1)]
            + [('INSERT INTO ZADDITIONALASSETATTRIBUTES VALUES (?, ?)', pair) for pair in enumerate(sizes, 1)])

    def _clear_run(self):
        (self.root / 'photosgraph.kgdb').unlink()
        shutil.rmtree(self.root / 'staged')

    def _run(self, failing=(), failing_name=None):
        """(row, {media reference: evidence path}, every evidence path staged). A search whose
        pattern holds one of the failing texts raises an error, as does attaching failing_name."""
        data = self.root / 'staged'
        seeker = FileSeekerDir(str(self.root / 'image'), str(data))
        paths = [self._graph()]
        for pattern in module.__artifacts_v2__['photosGraphMoments']['paths']:
            paths += seeker.search(pattern)
        checked, search = {}, seeker.search

        def failing_search(pattern, *args, **kwargs):
            if any(text in pattern for text in failing):
                raise RuntimeError('synthetic read error')
            return search(pattern, *args, **kwargs)

        seeker.search = failing_search

        def check_in(path, name=''):
            if failing_name and name.endswith(failing_name):
                raise RuntimeError('synthetic attach error')
            checked[name] = seeker.file_infos[path].source_path
            return name

        with mock.patch.object(module, 'check_in_media', check_in):
            headers, rows, _source = photosGraphMoments.__wrapped__(_Context(paths, seeker))
        self.assertEqual(headers[12:], (('Photo Media', 'media'), ('Thumbnail (not the original)', 'media')))
        self.assertEqual({len(row) for row in rows}, {len(headers)})
        return rows[0], checked, [info.source_path for info in seeker.file_infos.values()]

    def test_original_first_and_thumbnail_only_without_it(self):
        self._photo_store(['A.HEIC', 'B.MOV'], [10, 10])
        self._file(f'{self.GROUP}/A.HEIC', 10)
        for name in ('A.HEIC', 'B.MOV', 'UNLISTED.HEIC'):
            self._file(f'{self.V2}/{self.GROUP}/{name}/5005.JPG', 3)
        self._file(f'{self.GROUP}/UNLISTED.HEIC', 10)
        row, checked, staged = self._run()
        original, thumbnail = f'{self.GROUP}/A.HEIC', f'Thumbnail of {self.GROUP}/B.MOV/5005.JPG'
        self.assertEqual(row[11], '1 of 2 attached by path and size; not attached: '
                                  f'{self.GROUP}/B.MOV (no file could be read at that path; thumbnail shown)')
        self.assertEqual(row[12:], ([original], [thumbnail]))
        base = 'private/var/mobile/Media'
        self.assertEqual(checked, {original: f'{base}/{self.GROUP}/A.HEIC',
                                   thumbnail: f'{base}/{self.V2}/{self.GROUP}/B.MOV/5005.JPG'})
        # neither the unlisted photo nor a thumbnail that is not shown is copied from the extraction
        self.assertEqual(sorted(staged), sorted([f'{base}/PhotoData/Photos.sqlite', *checked.values()]))

    def test_no_original_and_no_thumbnail(self):
        self._photo_store(['A.HEIC', 'B[1].HEIC'], [10, 10])
        # another photo's thumbnail, and the same path in another Media folder, are not this photo's
        self._file(f'{self.V2}/{self.GROUP}/B1.HEIC/5005.JPG', 3)
        other = self.root / 'image' / 'copy' / 'mobile' / 'Media'
        self._file(f'{self.GROUP}/A.HEIC', 10, other)
        self._file(f'{self.V2}/{self.GROUP}/A.HEIC/5005.JPG', 3, other)
        row, checked, _staged = self._run()
        self.assertEqual(row[11], '0 of 2 attached by path and size; not attached: '
                                  f'{self.GROUP}/A.HEIC (no file could be read at that path; no thumbnail could be read), '
                                  f'{self.GROUP}/B[1].HEIC (no file could be read at that path; no thumbnail could be read)')
        self.assertEqual((row[12:], checked), ((None, None), {}))

    def test_file_of_another_size_is_not_the_original(self):
        self._photo_store(['A.HEIC', 'B[1].HEIC'], [10, 10])
        self._file(f'{self.GROUP}/A.HEIC', 9)
        self._file(f'{self.GROUP}/B[1].HEIC', 10)
        self._file(f'{self.V2}/{self.GROUP}/A.HEIC/5005.JPG', 3)
        row, _checked, _staged = self._run()
        self.assertEqual(row[11], '1 of 2 attached by path and size; not attached: '
                                  f'{self.GROUP}/A.HEIC (size differs from Photos.sqlite; thumbnail shown)')
        self.assertEqual(row[12:], ([f'{self.GROUP}/B[1].HEIC'], [f'Thumbnail of {self.GROUP}/A.HEIC/5005.JPG']))

    def test_a_thumbnail_that_cannot_be_attached_keeps_the_others(self):
        self._photo_store(['A.HEIC', 'B.HEIC'], [10, 10])
        self._file(f'{self.GROUP}/B.HEIC', 10)
        for name in ('5003.JPG', '5005.JPG'):
            self._file(f'{self.V2}/{self.GROUP}/A.HEIC/{name}', 3)
        row, _checked, _staged = self._run(failing_name='5005.JPG')
        self.assertIn('thumbnail shown', row[11])
        self.assertEqual(row[13], [f'Thumbnail of {self.GROUP}/A.HEIC/5003.JPG'])

    def test_nothing_is_searched_for_when_the_counts_differ(self):
        self._photo_store(['A.HEIC'], [10])
        self._file(f'{self.GROUP}/A.HEIC', 10)
        row, checked, _staged = self._run()
        self.assertIn('not attached because the counts differ', row[11])
        self.assertEqual((row[12:], checked), ((None, None), {}))

    def test_an_error_on_one_photo_keeps_the_row_and_the_other_photos(self):
        self._photo_store(['A.HEIC', 'B.HEIC'], [10, 10])
        self._file(f'{self.GROUP}/B.HEIC', 10)
        self._file(f'{self.V2}/{self.GROUP}/A.HEIC/5005.JPG', 3)
        original, thumbnail = f'{self.GROUP}/B.HEIC', f'Thumbnail of {self.GROUP}/A.HEIC/5005.JPG'
        for failing, note, thumbnails in (
                (f'Media/{self.GROUP}/A', 'error while reading it; thumbnail shown', [thumbnail]),
                (f'{self.V2}/{self.GROUP}/A',
                 'no file could be read at that path; error while reading its thumbnail', None)):
            with self.subTest(failing=failing), mock.patch.object(module, 'logfunc') as log:
                row, _checked, _staged = self._run([failing])
                self.assertEqual(row[11], '1 of 2 attached by path and size; not attached: '
                                          f'{self.GROUP}/A.HEIC ({note})')
                self.assertEqual(row[12:], ([original], thumbnails))
                messages = [call.args[0] for call in log.call_args_list]
                self.assertEqual(len(messages), 2)
                self.assertIn('Looking for 2 photos', messages[0])
                self.assertIn('RuntimeError', messages[1])
            self._clear_run()


if __name__ == '__main__':
    unittest.main()
