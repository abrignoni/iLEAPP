"""Synthetic tests for separate Creator and Imported by Bundle ID columns in Photos.sqlite parsers.

Photos.sqlite on iOS 12-14 stores ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID,
while iOS 15 and later stores ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER.
Both photosDbexif and photosMetadata expose the two values in separate columns so
the importing app is never reported as the creator and neither value is discarded
when both columns exist.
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


def _create_photos_db(db_path, attr_columns, rows, asset_table='ZASSET',
                      join_table='Z_26ASSETS', album_col='Z_26ALBUMS', asset_col='Z_3ASSETS'):
    """Create a minimal Photos.sqlite schema usable by both photosDbexif and photosMetadata."""
    attr_col_defs = ', '.join(f'{col} TEXT' for col in attr_columns)
    extra_cols = f', {attr_col_defs}' if attr_col_defs else ''
    asset_entity = 'GenericAsset' if asset_table == 'ZGENERICASSET' else 'Asset'
    album_ent = int(album_col.split('_')[1].replace('ALBUMS', ''))
    asset_ent = int(asset_col.split('_')[1].replace('ASSETS', ''))
    with contextlib.closing(sqlite3.connect(db_path)) as con:
        con.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)')
        con.executemany(
            'INSERT INTO Z_PRIMARYKEY VALUES (?, ?)',
            [(asset_ent, asset_entity), (album_ent, 'Album')],
        )
        con.execute(f'''
            CREATE TABLE {asset_table} (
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
        con.execute(f'CREATE TABLE {join_table} ({album_col} INTEGER, {asset_col} INTEGER)')
        con.execute('CREATE TABLE ZGENERICALBUM (Z_PK INTEGER PRIMARY KEY, ZTITLE TEXT)')

        for idx, row in enumerate(rows, start=1):
            filename = row['filename']
            con.execute(
                f'''INSERT INTO {asset_table}
                    (Z_PK, Z_ENT, ZADDITIONALATTRIBUTES, ZDATECREATED, ZMODIFICATIONDATE,
                     ZADDEDDATE, ZDIRECTORY, ZFILENAME, ZKIND, ZLATITUDE, ZLONGITUDE, ZMOMENT)
                    VALUES (?, ?, ?, 666532800.0, 666532800.0, 666532800.0,
                            'DCIM/100APPLE', ?, 0, -180.0, -180.0, NULL)''',
                (idx, asset_ent, idx, filename),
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
    """photosDbexif reports Bundle Creator and Imported by Bundle ID independently."""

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
            for data_row in data_list:
                self.assertEqual(len(data_row), len(headers))
            creator_idx = headers.index('Bundle Creator')
            imported_idx = headers.index('Imported by Bundle ID')
            filename_idx = headers.index('Filename')
            directory_idx = headers.index('Directory')
            return {
                r[filename_idx]: (r[creator_idx], r[imported_idx], r[directory_idx])
                for r in data_list
            }

    def test_pre_ios15_schema_populates_creator_only(self):
        result = self._run_dbexif(
            ['ZCREATORBUNDLEID'],
            [{'filename': 'IMG_0001.JPG', 'ZCREATORBUNDLEID': 'com.example.camera'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': ('com.example.camera', '', 'DCIM/100APPLE')})

    def test_ios15_plus_schema_populates_importer_only(self):
        result = self._run_dbexif(
            ['ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [{'filename': 'IMG_0001.JPG', 'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.messenger'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': ('', 'com.example.messenger', 'DCIM/100APPLE')})

    def test_dual_column_schema_preserves_both_independently(self):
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
                    'ZCREATORBUNDLEID': 'com.example.creator',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': None,
                },
            ],
        )
        self.assertEqual(result, {
            'IMG_0001.JPG': ('com.example.creator', 'com.example.importer', 'DCIM/100APPLE'),
            'IMG_0002.JPG': ('', 'com.example.importer', 'DCIM/100APPLE'),
            'IMG_0003.JPG': ('com.example.creator', '', 'DCIM/100APPLE'),
        })

    def test_absent_columns_leave_both_empty(self):
        result = self._run_dbexif(
            [],
            [{'filename': 'IMG_0001.JPG'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': ('', '', 'DCIM/100APPLE')})


class PhotosMetadataBundleColumnTests(unittest.TestCase):
    """photosMetadata reports Creator Bundle ID and Imported by Bundle ID independently."""

    def _run_metadata(self, ios_version, attr_columns, rows, **db_kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            db_path = root / 'Photos.sqlite'
            report_dir = root / 'report'
            report_dir.mkdir()
            _create_photos_db(db_path, attr_columns, rows, **db_kwargs)

            ctx = _MetadataContext(db_path, report_dir)
            thumb_calls = []

            def _fake_thumb(directory, filename, _seeker, _source):
                thumb_calls.append((directory, filename))
                return None

            with mock.patch.object(photosMetadata.iOS, 'get_version', return_value=ios_version), \
                 mock.patch.object(photosMetadata, '_thumbnail_ref', side_effect=_fake_thumb):
                headers, data_list, _source = photosMetadata.photosMetadata.__wrapped__(ctx)

            for data_row in data_list:
                self.assertEqual(len(data_row), len(headers))
            creator_idx = headers.index('Creator Bundle ID')
            imported_idx = headers.index('Imported by Bundle ID')
            filename_idx = headers.index('Filename')
            directory_idx = headers.index('Directory')
            return {
                r[filename_idx]: (r[creator_idx], r[imported_idx], r[directory_idx])
                for r in data_list
            }, thumb_calls

    def test_ios14_schema_populates_creator_only(self):
        result, _thumbs = self._run_metadata(
            '14.3',
            ['ZCREATORBUNDLEID'],
            [{'filename': 'IMG_0001.JPG', 'ZCREATORBUNDLEID': 'com.example.camera'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': ('com.example.camera', None, 'DCIM/100APPLE')})

    def test_ios15_schema_populates_importer_only(self):
        result, _thumbs = self._run_metadata(
            '15.0.2',
            ['ZIMPORTEDBYBUNDLEIDENTIFIER'],
            [{'filename': 'IMG_0001.JPG', 'ZIMPORTEDBYBUNDLEIDENTIFIER': 'com.example.messenger'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': (None, 'com.example.messenger', 'DCIM/100APPLE')})

    def test_dual_column_schema_preserves_both_independently(self):
        result, _thumbs = self._run_metadata(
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
                    'ZCREATORBUNDLEID': 'com.example.creator',
                    'ZIMPORTEDBYBUNDLEIDENTIFIER': None,
                },
            ],
        )
        self.assertEqual(result, {
            'IMG_0001.JPG': ('com.example.creator', 'com.example.importer', 'DCIM/100APPLE'),
            'IMG_0002.JPG': (None, 'com.example.importer', 'DCIM/100APPLE'),
            'IMG_0003.JPG': ('com.example.creator', None, 'DCIM/100APPLE'),
        })

    def test_absent_columns_leave_both_none(self):
        result, _thumbs = self._run_metadata(
            '15.0.2',
            [],
            [{'filename': 'IMG_0001.JPG'}],
        )
        self.assertEqual(result, {'IMG_0001.JPG': (None, None, 'DCIM/100APPLE')})

    def test_ios12_and_ios13_alignment_and_thumbnail_indexes(self):
        for ios_ver, join_table, album_col, asset_col in (
            ('12.4', 'Z_23ASSETS', 'Z_23ALBUMS', 'Z_30ASSETS'),
            ('13.3.1', 'Z_26ASSETS', 'Z_26ALBUMS', 'Z_34ASSETS'),
        ):
            with self.subTest(ios=ios_ver):
                result, thumbs = self._run_metadata(
                    ios_ver,
                    ['ZCREATORBUNDLEID'],
                    [{'filename': 'IMG_0001.JPG', 'ZCREATORBUNDLEID': 'com.example.camera'}],
                    asset_table='ZGENERICASSET',
                    join_table=join_table,
                    album_col=album_col,
                    asset_col=asset_col,
                )
                self.assertEqual(result, {'IMG_0001.JPG': ('com.example.camera', None, 'DCIM/100APPLE')})
                self.assertEqual(thumbs, [('DCIM/100APPLE', 'IMG_0001.JPG')])


if __name__ == '__main__':
    unittest.main()
