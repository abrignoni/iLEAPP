"""Regression tests for Foursquare Swarm blank-value handling from #3237."""
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import foursquareSwarm as module


def _col(headers, name):
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return names.index(name)


def _row_by_uid(headers, rows, uid_col, uid):
    idx = _col(headers, uid_col)
    matches = [row for row in rows if row[idx] == uid]
    if len(matches) != 1:
        raise AssertionError(f"expected 1 row for {uid_col}={uid!r}, got {len(matches)}")
    return matches[0]


class FoursquareSwarmBlankValueTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.db_path = os.path.join(self.root, 'foursquare.sqlite')
        self._build_db()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _context(self):
        seeker = SimpleNamespace(data_folder=self.root)
        return SimpleNamespace(
            get_source_file_path=lambda name: self.db_path if name == 'foursquare.sqlite' else None,
            get_seeker=lambda: seeker,
            get_filename_lookup_map=lambda: {},
            get_artifact_name=lambda: 'Foursquare Swarm',
            get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'),
        )

    def _build_db(self):
        db = sqlite3.connect(self.db_path)
        db.executescript("""
            CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME TEXT);
            CREATE TABLE ZFSSIMPLEFEEDITEM (Z_PK INTEGER PRIMARY KEY, ZCHECKIN INTEGER);
            CREATE TABLE ZFSUSER (
                Z_PK INTEGER PRIMARY KEY,
                ZMONGOID TEXT,
                ZRELATIONSHIP TEXT,
                ZFIRSTNAME TEXT,
                ZLASTNAME TEXT
            );
            CREATE TABLE ZFSVENUE (
                Z_PK INTEGER PRIMARY KEY,
                ZNAME TEXT,
                ZDISTANCE REAL,
                ZGEOLAT REAL,
                ZGEOLONG REAL,
                ZADDRESS TEXT,
                ZNEIGHBORHOOD TEXT,
                ZCOUNTRY TEXT,
                ZSTATE TEXT,
                ZCITY TEXT,
                ZCROSSSTREET TEXT,
                ZPOSTALCODE TEXT,
                ZPHONE TEXT,
                ZFACEBOOKID TEXT,
                ZTWITTER TEXT,
                ZINSTAGRAM TEXT,
                ZCANONICALURL TEXT,
                ZURL TEXT,
                ZDESCRIPTIONTEXT TEXT
            );
            CREATE TABLE ZFSCHECKIN (
                Z_PK INTEGER PRIMARY KEY,
                ZVENUE INTEGER,
                ZUSER INTEGER,
                ZCREATEDAT REAL,
                ZEDITED INTEGER,
                ZISAUTOMATIC INTEGER,
                ZPASSIVESTOPID TEXT,
                ZCHECKINTYPE TEXT,
                ZCHECKINSTATUS INTEGER,
                ZCHECKINRETRIES INTEGER,
                ZTIMEZONEOFFSET INTEGER,
                ZVISIBILITY TEXT,
                ZPRIVATE INTEGER,
                ZCHECKINSHORTURL TEXT,
                ZLIKE INTEGER,
                ZISMAYOR INTEGER,
                ZSHOUT TEXT,
                ZENTITIES BLOB,
                ZVENUELESSLAT REAL,
                ZVENUELESSLNG REAL,
                ZVENUELESSLOCATIONNAME TEXT,
                ZCONTEXTUALLOCATIONNAME TEXT,
                ZEXACTCONTEXTLINE TEXT,
                ZSOURCENAME TEXT,
                ZMONGOID TEXT
            );
            CREATE TABLE ZFSTIP (
                Z_PK INTEGER PRIMARY KEY,
                ZVENUE INTEGER,
                ZTEXT TEXT
            );
            CREATE TABLE ZFSPHOTO (
                Z_PK INTEGER PRIMARY KEY,
                ZCHECKIN INTEGER,
                ZTIP INTEGER,
                ZVENUE INTEGER,
                ZPREVIEWVENUE INTEGER,
                ZUSER INTEGER,
                ZCREATEDAT REAL,
                ZPHOTOTYPE TEXT,
                ZPENDING INTEGER,
                ZPUBLIC INTEGER,
                ZHASSTICKER INTEGER,
                ZPREFIX TEXT,
                ZSUFFIX TEXT,
                ZWIDTH INTEGER,
                ZHEIGHT INTEGER,
                ZSWARMPRIVACYSETTING TEXT,
                ZSOURCENAME TEXT,
                ZMONGOID TEXT
            );
            CREATE TABLE ZFSLIST (Z_PK INTEGER PRIMARY KEY, ZNAME TEXT);
            CREATE TABLE ZFSSTICKER (Z_PK INTEGER PRIMARY KEY, ZNAME TEXT);
            CREATE TABLE ZFSPLAN (
                Z_PK INTEGER PRIMARY KEY,
                ZUSER INTEGER,
                ZCREATEDAT REAL,
                ZLASTMODIFIEDTIME REAL,
                ZISGROUP INTEGER,
                ZTEXT TEXT,
                ZDRAFTCOMMENT TEXT,
                ZSTATUS INTEGER,
                ZHIDDENBYUSER INTEGER,
                ZINFEED INTEGER,
                ZISUNREAD INTEGER,
                ZMUTESTATE TEXT,
                ZREADMARKER TEXT,
                ZREADRECEIPT TEXT,
                ZINTERESTEDCOUNT INTEGER,
                ZINTERESTEDSUMMARY TEXT,
                ZCOMMENTSCOUNT INTEGER,
                ZENTITIES BLOB,
                ZMONGOID TEXT
            );
            CREATE TABLE ZFSCOMMENT (
                Z_PK INTEGER PRIMARY KEY,
                ZUSER INTEGER,
                ZCHECKIN INTEGER,
                ZPLAN INTEGER,
                ZTIP INTEGER,
                ZLIST INTEGER,
                ZSTICKER INTEGER,
                ZCREATEDAT REAL,
                ZTEXT TEXT,
                ZPENDING INTEGER,
                ZSTATUS INTEGER,
                ZPLANCOMMENTTYPE TEXT,
                ZMENTIONRANGESSTRING TEXT,
                ZENTITIES BLOB,
                ZLAT REAL,
                ZLNG REAL,
                ZMONGOID TEXT
            );
            CREATE TABLE ZFSCATEGORY (Z_PK INTEGER PRIMARY KEY, ZNAME TEXT);
            CREATE TABLE ZFSEVENT (
                Z_PK INTEGER PRIMARY KEY,
                ZVENUE INTEGER,
                ZPRIMARYCATEGORY INTEGER,
                ZSTARTAT REAL,
                ZENDAT REAL,
                ZDATE REAL,
                ZALLDAY INTEGER,
                ZNAME TEXT,
                ZEVENTTYPE TEXT,
                ZSUMMARY TEXT,
                ZHERENOWCOUNT INTEGER,
                ZCAST TEXT,
                ZDIRECTORS TEXT,
                ZGENRES TEXT,
                ZRATING TEXT,
                ZRUNNINGTIMESECONDS INTEGER,
                ZPROVIDERNAME TEXT,
                ZEVENTURL TEXT,
                ZMONGOID TEXT
            );

            INSERT INTO ZFSUSER VALUES (1, 'u1', 'self', 'Pat', 'Doe');

            -- Check-ins: NULL/NULL visibility + 0,0 venueless pair, plus controls
            INSERT INTO ZFSCHECKIN VALUES (
                1, NULL, 1, 700000000, 0, NULL, NULL, 'checkin', 2, 0, 0,
                NULL, NULL, NULL, 0, 0, 'null vis and zero pair', NULL,
                0.0, 0.0, 'Null Island', NULL, NULL, 'Swarm', 'ci-null'
            );
            INSERT INTO ZFSCHECKIN VALUES (
                2, NULL, 1, 700000001, 0, NULL, NULL, 'checkin', 2, 0, 0,
                NULL, 1, NULL, 0, 0, 'private flag', NULL,
                0.0, -74.0, 'Equator', NULL, NULL, 'Swarm', 'ci-priv'
            );
            INSERT INTO ZFSCHECKIN VALUES (
                3, NULL, 1, 700000002, 0, NULL, NULL, 'checkin', 2, 0, 0,
                NULL, 0, NULL, 0, 0, 'public flag', NULL,
                40.7, -74.0, 'NYC', NULL, NULL, 'Swarm', 'ci-pub'
            );
            INSERT INTO ZFSCHECKIN VALUES (
                4, NULL, 1, 700000003, 0, NULL, NULL, 'checkin', 2, 0, 0,
                'friends', 1, NULL, 0, 0, 'explicit vis', NULL,
                NULL, NULL, NULL, NULL, NULL, 'Swarm', 'ci-friends'
            );

            -- Photos: Unix zero point (-978307200 Core Data seconds) vs valid timestamp
            INSERT INTO ZFSPHOTO VALUES (
                1, NULL, NULL, NULL, NULL, 1, -978307200, 'checkin', 0, 1, 0,
                NULL, NULL, 100, 100, NULL, 'Swarm', 'ph-zero'
            );
            INSERT INTO ZFSPHOTO VALUES (
                2, NULL, NULL, NULL, NULL, 1, 700000000, 'checkin', 0, 1, 0,
                NULL, NULL, 100, 100, 'public', 'Swarm', 'ph-valid'
            );

            -- Plans: NULL, literal 'false', and raw marker
            INSERT INTO ZFSPLAN VALUES (
                1, 1, 700000000, 700000000, 0, 'null marker', NULL, 0, 0, 1, 0,
                '0', NULL, '0', 0, NULL, 0, NULL, 'pl-null'
            );
            INSERT INTO ZFSPLAN VALUES (
                2, 1, 700000001, 700000001, 0, 'false marker', NULL, 0, 0, 1, 0,
                '0', 'false', '0', 0, NULL, 0, NULL, 'pl-false'
            );
            INSERT INTO ZFSPLAN VALUES (
                3, 1, 700000002, 700000002, 0, 'raw marker', NULL, 0, 0, 1, 0,
                '0', 'abc123def456', '0', 0, NULL, 0, NULL, 'pl-raw'
            );

            -- Comments: NULL vs stored ZPLANCOMMENTTYPE
            INSERT INTO ZFSCOMMENT VALUES (
                1, 1, NULL, 1, NULL, NULL, NULL, 700000000, 'no type', 0, 2,
                NULL, NULL, NULL, NULL, NULL, 'cm-null'
            );
            INSERT INTO ZFSCOMMENT VALUES (
                2, 1, NULL, 1, NULL, NULL, NULL, 700000001, 'stored type', 0, 2,
                'status', NULL, NULL, NULL, NULL, 'cm-stored'
            );

            -- Events: NULL vs stored ZEVENTTYPE
            INSERT INTO ZFSEVENT VALUES (
                1, NULL, NULL, 700000000, 700003600, 700000000, 0, 'No type',
                NULL, NULL, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'ev-null'
            );
            INSERT INTO ZFSEVENT VALUES (
                2, NULL, NULL, 700000001, 700003601, 700000001, 0, 'Show',
                'concert', NULL, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'ev-stored'
            );
        """)
        db.commit()
        db.close()

    def test_checkins_blank_visibility_and_zero_venueless_pair(self):
        headers, (rows, html_rows), _ = module.foursquare_swarm_checkins.__wrapped__(self._context())
        vis_idx = _col(headers, 'Visibility')
        lat_idx = _col(headers, 'Venueless Latitude')
        lng_idx = _col(headers, 'Venueless Longitude')

        self.assertEqual(len(rows), 4)
        self.assertEqual(len(html_rows), 4)

        null_row = _row_by_uid(headers, rows, 'UID', 'ci-null')
        self.assertEqual(null_row[vis_idx], '')
        self.assertIsNone(null_row[lat_idx])
        self.assertIsNone(null_row[lng_idx])

        priv_row = _row_by_uid(headers, rows, 'UID', 'ci-priv')
        self.assertEqual(priv_row[vis_idx], 'Private')
        self.assertEqual((priv_row[lat_idx], priv_row[lng_idx]), (0.0, -74.0))

        pub_row = _row_by_uid(headers, rows, 'UID', 'ci-pub')
        self.assertEqual(pub_row[vis_idx], 'Public')
        self.assertEqual((pub_row[lat_idx], pub_row[lng_idx]), (40.7, -74.0))

        explicit_row = _row_by_uid(headers, rows, 'UID', 'ci-friends')
        self.assertEqual(explicit_row[vis_idx], 'Friends')

    def test_photos_unix_zero_created_at_is_blank(self):
        headers, (rows, _), _ = module.foursquare_swarm_photos.__wrapped__(self._context())
        created_idx = _col(headers, 'Created')

        zero_row = _row_by_uid(headers, rows, 'UID', 'ph-zero')
        self.assertIsNone(zero_row[created_idx])

        valid_row = _row_by_uid(headers, rows, 'UID', 'ph-valid')
        self.assertEqual(
            valid_row[created_idx],
            datetime.fromtimestamp(700000000 + 978307200, tz=timezone.utc),
        )

    def test_comments_plan_comment_type_as_stored(self):
        headers, (rows, _), _ = module.foursquare_swarm_comments.__wrapped__(self._context())
        type_idx = _col(headers, 'Plan Comment Type')

        self.assertIsNone(_row_by_uid(headers, rows, 'Unique ID', 'cm-null')[type_idx])
        self.assertEqual(_row_by_uid(headers, rows, 'Unique ID', 'cm-stored')[type_idx], 'status')

    def test_plans_read_marker_as_stored(self):
        headers, (rows, _), _ = module.foursquare_swarm_plans.__wrapped__(self._context())
        marker_idx = _col(headers, 'Read Marker')

        self.assertIsNone(_row_by_uid(headers, rows, 'UID', 'pl-null')[marker_idx])
        self.assertEqual(_row_by_uid(headers, rows, 'UID', 'pl-false')[marker_idx], 'false')
        self.assertEqual(_row_by_uid(headers, rows, 'UID', 'pl-raw')[marker_idx], 'abc123def456')

    def test_events_type_as_stored(self):
        headers, (rows, _), _ = module.foursquare_swarm_events.__wrapped__(self._context())
        type_idx = _col(headers, 'Event Type')

        self.assertIsNone(_row_by_uid(headers, rows, 'UID', 'ev-null')[type_idx])
        self.assertEqual(_row_by_uid(headers, rows, 'UID', 'ev-stored')[type_idx], 'concert')


if __name__ == '__main__':
    unittest.main()
