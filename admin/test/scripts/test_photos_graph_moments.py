#!/usr/bin/env python3
"""Synthetic tests for the Photos Graph Moment Locations artifact (photosgraph.kgdb)."""

import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from scripts.artifacts.photosGraphMoments import _media_root, _resolve, photosGraphMoments

START, END = 1776255287.0, 1776255806.0       # Unix seconds, as utcs / utce are stored
COCOA = 978307200


class _Context:
    def __init__(self, paths):
        self.paths = [str(p) for p in paths]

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


class PhotosGraphMomentsTest(unittest.TestCase):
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

    def test_photo_outside_dcim_was_not_searched_for(self):
        # the artifact collects Media/DCIM only, so it cannot say whether this file exists
        dcim = self._file(self.media, 'DCIM/100APPLE/IMG_0001.HEIC', b'x' * 10)
        self.assertEqual(_resolve(self.media_root, [dcim], 'PhotoData/CPLAssets/group1/A.HEIC', 10),
                         (None, 'not searched for: outside Media/DCIM'))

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


if __name__ == '__main__':
    unittest.main()
