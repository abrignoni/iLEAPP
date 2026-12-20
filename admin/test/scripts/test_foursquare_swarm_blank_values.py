"""Foursquare Swarm on a constructed store: values the store does not hold stay blank."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import foursquareSwarm

COCOA_OFFSET = 978307200
# 2021-06-01 00:00:00 UTC as Cocoa seconds.
COCOA_TIME = 1622505600 - COCOA_OFFSET

TABLES = {
    'ZFSUSER': 'ZFIRSTNAME, ZLASTNAME, ZRELATIONSHIP, ZMONGOID',
    'ZFSVENUE': ('ZADDRESS, ZCANONICALURL, ZCITY, ZCOUNTRY, ZCROSSSTREET, ZDESCRIPTIONTEXT, ZDISTANCE, '
                 'ZFACEBOOKID, ZGEOLAT, ZGEOLONG, ZINSTAGRAM, ZNAME, ZNEIGHBORHOOD, ZPHONE, '
                 'ZPOSTALCODE, ZSTATE, ZTWITTER, ZURL'),
    'ZFSCHECKIN': ('ZCHECKINRETRIES, ZCHECKINSHORTURL, ZCHECKINSTATUS, ZCHECKINTYPE, '
                   'ZCONTEXTUALLOCATIONNAME, ZCREATEDAT TIMESTAMP, ZEDITED, ZENTITIES, ZEXACTCONTEXTLINE, '
                   'ZISAUTOMATIC, ZISMAYOR, ZLIKE, ZMONGOID, ZPASSIVESTOPID, ZPRIVATE, ZSHOUT, ZSOURCENAME, '
                   'ZTIMEZONEOFFSET, ZUSER, ZVENUE, ZVENUELESSLAT FLOAT, ZVENUELESSLNG FLOAT, '
                   'ZVENUELESSLOCATIONNAME, ZVISIBILITY'),
    'ZFSSIMPLEFEEDITEM': 'ZCHECKIN',
    'ZFSPHOTO': ('ZCHECKIN, ZCREATEDAT TIMESTAMP, ZHASSTICKER, ZHEIGHT, ZMONGOID, ZPENDING, ZPHOTOTYPE, '
                 'ZPREFIX, ZPREVIEWVENUE, ZPUBLIC, ZSOURCENAME, ZSUFFIX, ZSWARMPRIVACYSETTING, ZTIP, '
                 'ZUSER, ZVENUE, ZWIDTH'),
    'ZFSTIP': 'ZTEXT, ZVENUE',
    'ZFSCOMMENT': ('ZCHECKIN, ZCREATEDAT TIMESTAMP, ZDISPLAYGEO, ZENTITIES, ZLAT, ZLIST, ZLNG, '
                   'ZMENTIONRANGESSTRING, ZMONGOID, ZPENDING, ZPLAN, ZPLANCOMMENTTYPE, ZSTATUS, ZSTICKER, '
                   'ZTEXT, ZTIP, ZUSER'),
    'ZFSPLAN': ('ZCOMMENTSCOUNT, ZCREATEDAT TIMESTAMP, ZDRAFTCOMMENT, ZENTITIES, ZHIDDENBYUSER, ZINFEED, '
                'ZINTERESTEDCOUNT, ZINTERESTEDSUMMARY, ZISGROUP, ZISUNREAD, ZLASTMODIFIEDTIME, ZMONGOID, '
                'ZMUTESTATE, ZREADMARKER, ZREADRECEIPT, ZSTATUS, ZTEXT, ZUSER'),
    'ZFSLIST': 'ZNAME',
    'ZFSSTICKER': 'ZNAME',
    'ZFSEVENT': ('ZALLDAY, ZCAST, ZDATE, ZDIRECTORS, ZENDAT, ZEVENTTYPE, ZEVENTURL, ZGENRES, ZHERENOWCOUNT, '
                 'ZMONGOID, ZNAME, ZPRIMARYCATEGORY, ZPROVIDERNAME, ZRATING, ZRUNNINGTIMESECONDS, '
                 'ZSTARTAT, ZSUMMARY, ZVENUE'),
    'ZFSCATEGORY': 'ZNAME',
    'ZFSROBINDISPLAYGEO': 'ZDISPLAYNAME',
}


class FakeSeeker:
    data_folder = None

    def search(self, *_args, **_kwargs):
        return []


def run(function, rows):
    """Build foursquare.sqlite from {table: [row dicts]} and return (headers, LAVA rows)."""
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'foursquare.sqlite'
        conn = sqlite3.connect(db)
        with conn:
            conn.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER, Z_NAME VARCHAR)')
            for name, columns in TABLES.items():
                conn.execute(f'CREATE TABLE {name} (Z_PK INTEGER PRIMARY KEY, {columns})')
            for table, records in rows.items():
                for record in records:
                    names = ', '.join(record)
                    marks = ', '.join('?' for _ in record)
                    conn.execute(f'INSERT INTO {table} ({names}) VALUES ({marks})', tuple(record.values()))
        conn.close()
        seeker = FakeSeeker()
        seeker.data_folder = temp
        context = SimpleNamespace(get_source_file_path=lambda _name: str(db),
                                  get_artifact_name=lambda: function.__name__,
                                  get_seeker=lambda: seeker,
                                  get_filename_lookup_map=lambda: {},
                                  get_files_found=lambda: [str(db)])
        headers, (data_list, _html), _ = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return names, data_list


def column(names, rows, header):
    index = names.index(header)
    return [row[index] for row in rows]


class TestFoursquareSwarmBlankValues(unittest.TestCase):
    def test_checkin_visibility_is_blank_when_nothing_is_stored(self):
        checkins = [
            {'Z_PK': 1, 'ZCREATEDAT': COCOA_TIME + 3, 'ZVISIBILITY': None, 'ZPRIVATE': None},
            {'Z_PK': 2, 'ZCREATEDAT': COCOA_TIME + 2, 'ZVISIBILITY': None, 'ZPRIVATE': 1},
            {'Z_PK': 3, 'ZCREATEDAT': COCOA_TIME + 1, 'ZVISIBILITY': None, 'ZPRIVATE': 0},
            {'Z_PK': 4, 'ZCREATEDAT': COCOA_TIME, 'ZVISIBILITY': 'friends', 'ZPRIVATE': 1},
        ]
        names, rows = run(foursquareSwarm.foursquare_swarm_checkins, {'ZFSCHECKIN': checkins})
        self.assertEqual(column(names, rows, 'Visibility'), ['', 'Private', 'Public', 'Friends'])

    def test_venueless_zero_pair_is_blank_and_one_zero_is_kept(self):
        checkins = [
            {'Z_PK': 1, 'ZCREATEDAT': COCOA_TIME + 2, 'ZVENUELESSLAT': 0.0, 'ZVENUELESSLNG': 0.0},
            {'Z_PK': 2, 'ZCREATEDAT': COCOA_TIME + 1, 'ZVENUELESSLAT': 0.0, 'ZVENUELESSLNG': 12.5},
            {'Z_PK': 3, 'ZCREATEDAT': COCOA_TIME, 'ZVENUELESSLAT': 40.25, 'ZVENUELESSLNG': -73.5},
        ]
        names, rows = run(foursquareSwarm.foursquare_swarm_checkins, {'ZFSCHECKIN': checkins})
        pairs = list(zip(column(names, rows, 'Venueless Latitude'),
                         column(names, rows, 'Venueless Longitude')))
        self.assertEqual(pairs, [(None, None), (0.0, 12.5), (40.25, -73.5)])

    def test_photo_time_at_the_unix_zero_point_is_blank(self):
        photos = [
            {'Z_PK': 1, 'ZCREATEDAT': COCOA_TIME},
            {'Z_PK': 2, 'ZCREATEDAT': -COCOA_OFFSET},
        ]
        names, rows = run(foursquareSwarm.foursquare_swarm_photos, {'ZFSPHOTO': photos})
        created = column(names, rows, names[0])
        self.assertEqual(len(created), 2)
        self.assertEqual(created[0].isoformat(), '2021-06-01T00:00:00+00:00')
        self.assertIsNone(created[1])

    def test_plan_comment_type_is_shown_as_stored(self):
        comments = [{'Z_PK': i, 'ZCREATEDAT': COCOA_TIME - i, 'ZPLANCOMMENTTYPE': value}
                    for i, value in enumerate([None, '', 'default', '1', 'other'], start=1)]
        names, rows = run(foursquareSwarm.foursquare_swarm_comments, {'ZFSCOMMENT': comments})
        self.assertEqual(column(names, rows, 'Plan Comment Type'), [None, '', 'default', '1', 'other'])

    def test_read_marker_is_shown_as_stored(self):
        plans = [{'Z_PK': i, 'ZCREATEDAT': COCOA_TIME - i, 'ZREADMARKER': value}
                 for i, value in enumerate([None, 'false', 650000000.5], start=1)]
        names, rows = run(foursquareSwarm.foursquare_swarm_plans, {'ZFSPLAN': plans})
        self.assertEqual(column(names, rows, 'Read Marker'), [None, 'false', 650000000.5])

    def test_event_type_is_shown_as_stored(self):
        events = [{'Z_PK': 1, 'ZEVENTTYPE': None, 'ZSTARTAT': COCOA_TIME},
                  {'Z_PK': 2, 'ZEVENTTYPE': 'movie', 'ZSTARTAT': COCOA_TIME}]
        names, rows = run(foursquareSwarm.foursquare_swarm_events, {'ZFSEVENT': events})
        self.assertEqual(sorted(column(names, rows, 'Event Type'), key=lambda v: v or ''), [None, 'movie'])


if __name__ == '__main__':
    unittest.main()
