"""Synthetic tests for iOS 15+ ZIMPORTEDBYBUNDLEIDENTIFIER support in Photos.sqlite parsers.

Photos.sqlite on iOS 12-14 stores the asset's originating bundle identifier in
ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID. From iOS 15 onward that column is
absent and ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER is present
instead. These tests verify both photosDbexif and photosMetadata across pre-iOS 15,
iOS 15+, dual-column, and absent-column schemas.
"""
import contextlib
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import photosDbexif, photosMetadata  # pylint: disable=wrong-import-position


class _DbexifContext:
    def __init__(self, db_path, media_map):
        self._db_path = str(db_path)
        self._media_map = {k.replace('\\', '/'): str(v) for k, v in media_map.items()}

    def get_files_found(self):
        return [self._db_path] + list(self._media_map.values())

    def get_source_file_path(self, partial):
        norm = partial.replace('\\', '/')
        for rel, full in self._media_map.items():
            if rel == norm or rel.endswith('/' + norm):
                return full
        return None

    def get_relative_path(self, path):
        return pathlib.Path(path).name


class _MetadataContext:
    def __init__(self, db_path, report_folder):
        self._db_path = str(db_path)
        self._report_folder = str(report_folder)

    def get_files_found(self):
        return [self._db_path]

    def get_seeker(self):
        return None

    def get_report_folder(self):
        return self._report_folder

    def get_relative_path(self, path):
        return pathlib.Path(path).name


def _write_exif_jpeg(path, dt_str='2022:02:14 12:00:00'):
    path.parent.mkdir(parents=True, exist_ok=True)
    exif = Image.Exif()
    exif[306] = dt_str
    exif.get_ifd(0x8769)[36867] = dt_str
    Image.new('RGB', (8, 8), 'gray').save(path, format='JPEG', exif=exif)


def _create_photos_db(db_path, attr_columns, rows):
    """Create a minimal Photos.sqlite schema usable by both photosDbexif and photosMetadata."""
    attr_col_defs = ', '.join(f'{col} TEXT' for col in attr_columns)
    extra_cols = f', {attr_col_defs}' if attr_col_defs else ''
    with contextlib.closing(sqlite3.connect(db_path)) as con:
        con.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)')
        con.executemany(
            'INSERT INTO Z_PRIMARYKEY VALUES (?, ?)',
            [(3, 'Asset'), (26, 'Album')],
        )
        con.execute('''
            CREATE TABLE ZASSET (
                Z_PK INTEGER PRIMARY KEY,
                Z_ENT INTEGER,
                ZADDITIONALATTRIBUTES INTEGER,
                ZDATECREATED REAL,
                ZMODIFICATIONDATE REAL,
                ZANALYSISSTATEMODIFICATIONDATE REAL,
                ZADDEDDATE REAL,
                ZDIRECTORY TEXT,
                ZFILENAME TEXT,
                ZKIND INTEGER,
                ZUNIFORMTYPEIDENTIFIER TEXT,
                ZSAVEDASSETTYPE INTEGER,
                ZFACEAREAPOINTS INTEGER,
                ZORIGINALCOLORSPACE TEXT,
                Zduration REAL,
                Zvideocpdurationvalue INTEGER,
                ZCOMPLETE INTEGER,
                ZVISIBILITYSTATE INTEGER,
                ZFAVORITE INTEGER,
                zhidden INTEGER,
                ZTRASHEDSTATE INTEGER,
                ZTRASHEDDATE REAL,
                ZLASTSHAREDDATE REAL,
                ZHASADJUSTMENTS INTEGER,
                ZADJUSTMENTTIMESTAMP REAL,
                ZHEIGHT INTEGER,
                ZWIDTH INTEGER,
                ZORIENTATION INTEGER,
                ZLOCATIONDATA BLOB,
                ZLATITUDE REAL,
                ZLONGITUDE REAL,
                Zthumbnailindex INTEGER,
                ZMOMENT INTEGER,
                ZUUID TEXT,
                ZMEDIAGROUPUUID TEXT,
                ZCLOUDASSETGUID TEXT
            )
        ''')
        con.execute(f'''
            CREATE TABLE ZADDITIONALASSETATTRIBUTES (
                Z_PK INTEGER PRIMARY KEY,
                ZASSET INTEGER,
                ZEXIFTIMESTAMPSTRING TEXT,
                ZSCENEANALYSISTIMESTAMP REAL,
                ZORIGINALFILENAME TEXT,
                ZEDITORBUNDLEID TEXT,
                ZVIEWCOUNT INTEGER,
                ZPLAYCOUNT INTEGER,
                ZSHARECOUNT INTEGER,
                ZORIGINALFILESIZE INTEGER,
                ZORIGINALHEIGHT INTEGER,
                ZORIGINALWIDTH INTEGER,
                ZORIGINALORIENTATION INTEGER,
                ZTIMEZONENAME TEXT,
                ZTIMEZONEOFFSET INTEGER,
                ZINFERREDTIMEZONEOFFSET INTEGER,
                ZSHIFTEDLOCATIONISVALID INTEGER,
                ZREVERSELOCATIONDATAISVALID INTEGER,
                ZREVERSELOCATIONDATA BLOB,
                ZEMBEDDEDTHUMBNAILWIDTH INTEGER,
                ZEMBEDDEDTHUMBNAILHEIGHT INTEGER,
                ZEMBEDDEDTHUMBNAILOFFSET INTEGER,
                ZEMBEDDEDTHUMBNAILLENGTH INTEGER,
                ZPUBLICGLOBALUUID TEXT,
                ZMASTERFINGERPRINT TEXT,
                ZADJUSTEDFINGERPRINT TEXT
                {extra_cols}
            )
        ''')
        con.execute('''
            CREATE TABLE ZMOMENT (
                Z_PK INTEGER PRIMARY KEY,
                ZTITLE TEXT,
                ZSTARTDATE REAL,
                Zrepresentativedate REAL,
                ZMODIFICATIONDATE REAL,
                ZENDDATE REAL,
                ZTRASHEDSTATE INTEGER,
                Zapproximatelatitude REAL,
                Zapproximatelongitude REAL
            )
        ''')
        con.execute('''
            CREATE TABLE ZDETECTEDFACE (
                Z_PK INTEGER PRIMARY KEY,
                ZASSET INTEGER,
                ZPERSON INTEGER,
                ZQUALITYMEASURE REAL,
                ZAGETYPE INTEGER,
                ZGENDERTYPE INTEGER,
                ZGLASSESTYPE INTEGER,
                ZFACIALHAIRTYPE INTEGER,
                ZBALDTYPE INTEGER
            )
        ''')
        con.execute('''
            CREATE TABLE ZPERSON (
                Z_PK INTEGER PRIMARY KEY,
                ZDISPLAYNAME TEXT,
                ZFULLNAME TEXT,
                ZFACECOUNT INTEGER,
                ZCONTACTMATCHINGDICTIONARY BLOB,
                ZPERSONUUID TEXT
            )
        ''')
        con.execute('CREATE TABLE Z_26ASSETS (Z_26ALBUMS INTEGER, Z_3ASSETS INTEGER)')
        con.execute('CREATE TABLE ZGENERICALBUM (Z_PK INTEGER PRIMARY KEY, ZTITLE TEXT)')

        for idx, row in enumerate(rows, start=1):
            filename = row['filename']
            con.execute(
                '''INSERT INTO ZASSET
                   (Z_PK, Z_ENT, ZADDITIONALATTRIBUTES, ZDATECREATED, ZMODIFICATIONDATE,
                    ZADDEDDATE, ZDIRECTORY, ZFILENAME, ZKIND, ZLATITUDE, ZLONGITUDE, ZMOMENT)
                   VALUES (?, 3, ?, 666532800.0, 666532800.0, 666532800.0,
                           'DCIM/100APPLE', ?, 0, -180.0, -180.0, NULL)''',
                (idx, idx, filename),
            )
            col_names = ['Z_PK', 'ZASSET', 'ZEXIFTIMESTAMPSTRING', 'ZORIGINALFILENAME'] + list(attr_columns)
            col_vals = [idx, idx, '2022:02:14 12:00:00', filename] + [row.get(c) for c in attr_columns]
            placeholders = ', '.join('?' * len(col_names))
            con.execute(
                f'INSERT INTO ZADDITIONALASSETATTRIBUTES ({", ".join(col_names)}) VALUES ({placeholders})',
                col_vals,
            )
        con.commit()


class PhotosDbexifBundleColumnTests(unittest.TestCase):
    """photosDbexif populates Bundle Creator from ZCREATORBUNDLEID or ZIMPORTEDBYBUNDLEIDENTIFIER."""

    def _run_dbexif(self, attr_columns, rows):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            db_path = root / 'Media' / 'PhotoData' / 'Photos.sqlite'
            db_path.parent.mkdir(parents=True, exist_ok=True)
            _create_photos_db(db_path, attr_columns, rows)

            media_map = {}
            for row in rows:
                rel = f"Media/DCIM/100APPLE/{row['filename']}"
                img_path = root / rel
                _write_exif_jpeg(img_path)
                media_map[rel] = img_path

            ctx = _DbexifContext(db_path, media_map)
            with mock.patch.object(photosDbexif, 'check_in_media', return_value=''):
                headers, data_list, _source = photosDbexif.photosDbexif.__wrapped__(ctx)
            bundle_idx = headers.index('Bundle Creator')
            filename_idx = headers.index('Filename')
            return {r[filename_idx]: r[bundle_idx] for r in data_list}

    def test_reads_zcreatorbundleid_on_pre_ios15_schema(self):
        result = self._run_dbexif(
            ['ZCREATORBUNDLEID'],
            [{'filename': 'IMG_0001.JPG', 'ZCREATORBUNDLEID': 'com.example.camera'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': 'com.example.camera'})

    def test_reads_zimportedbybundleidentifier_on_ios15_plus_schema(self):
        result = self._run_dbexif(
            ['ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [{'filename': 'IMG_0001.JPG', 'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.messenger'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': 'com.example.messenger'})

    def test_coalesces_when_both_columns_exist(self):
        result = self._run_dbexif(
            ['ZCREATORBUNDLEID', 'ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [
                {
                    'filename': 'IMG_0001.JPG',
                    'ZCREATORBUNDLEID': 'com.example.creator',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.importer',
                },
                {
                    'filename': 'IMG_0002.JPG',
                    'ZCREATORBUNDLEID': None,
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.importer',
                },
                {
                    'filename': 'IMG_0003.JPG',
                    'ZCREATORBUNDLEID': '',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.fallback',
                },
            ],
        )
        self.assertEqual(result, {
            'IMG_0001.JPG': 'com.example.creator',
            'IMG_0002.JPG': 'com.example.importer',
            'IMG_0003.JPG': 'com.example.fallback',
        })

    def test_empty_when_neither_bundle_column_exists(self):
        result = self._run_dbexif(
            [],
            [{'filename': 'IMG_0001.JPG'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': ''})

    def test_build_query_accepts_legacy_bool_argument(self):
        with_creator = photosDbexif._build_query('ZASSET', True, True, True, True)  # pylint: disable=protected-access
        without_creator = photosDbexif._build_query('ZASSET', True, True, False, True)  # pylint: disable=protected-access
        self.assertIn('ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID', with_creator)
        self.assertNotIn('ZCREATORBUNDLEID', without_creator)


class PhotosMetadataBundleColumnTests(unittest.TestCase):
    """photosMetadata populates Creator Bundle ID across iOS 14 and iOS 15+ schemas."""

    def _run_metadata(self, ios_version, attr_columns, rows):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            db_path = root / 'Photos.sqlite'
            report_dir = root / 'report'
            report_dir.mkdir()
            _create_photos_db(db_path, attr_columns, rows)

            ctx = _MetadataContext(db_path, report_dir)
            with mock.patch.object(photosMetadata.iOS, 'get_version', return_value=ios_version):
                headers, data_list, _source = photosMetadata.photosMetadata.__wrapped__(ctx)
            bundle_idx = headers.index('Creator Bundle ID')
            filename_idx = headers.index('Filename')
            return {r[filename_idx]: r[bundle_idx] for r in data_list}

    def test_reads_zcreatorbundleid_on_ios14_schema(self):
        result = self._run_metadata(
            '14.3',
            ['ZCREATORBUNDLEID'],
            [{'filename': 'IMG_0001.JPG', 'ZCREATORBUNDLEID': 'com.example.camera'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': 'com.example.camera'})

    def test_reads_zimportedbybundleidentifier_on_ios15_schema(self):
        result = self._run_metadata(
            '15.0.2',
            ['ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [{'filename': 'IMG_0001.JPG', 'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.messenger'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': 'com.example.messenger'})

    def test_coalesces_when_both_columns_exist(self):
        result = self._run_metadata(
            '15.0.2',
            ['ZCREATORBUNDLEID', 'ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [
                {
                    'filename': 'IMG_0001.JPG',
                    'ZCREATORBUNDLEID': 'com.example.creator',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.importer',
                },
                {
                    'filename': 'IMG_0002.JPG',
                    'ZCREATORBUNDLEID': None,
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.importer',
                },
                {
                    'filename': 'IMG_0003.JPG',
                    'ZCREATORBUNDLEID': '',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.fallback',
                },
            ],
        )
        self.assertEqual(result, {
            'IMG_0001.JPG': 'com.example.creator',
            'IMG_0002.JPG': 'com.example.importer',
            'IMG_0003.JPG': 'com.example.fallback',
        })

    def test_none_when_neither_bundle_column_exists(self):
        result = self._run_metadata(
            '15.0.2',
            [],
            [{'filename': 'IMG_0001.JPG'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': None})


if __name__ == '__main__':
    unittest.main()
