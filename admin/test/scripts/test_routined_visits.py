#!/usr/bin/env python3
"""Synthetic tests for the routined visit artifacts (Cache.sqlite, Cloud-V2.sqlite).

Each test builds a small routined database with the columns observed on iOS 18.7.8 and runs
the artifact over it, so the parsing logic is checked without any device image.
"""

import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from scripts.artifacts.routinedVisits import (routinedCacheVisits, routinedCloudTrips,
                                              routinedCloudVisits)

COCOA = 978307200
ENTRY = 800000000.5          # Cocoa seconds -> 2026-05-09 06:13:20.5 UTC
EXIT = 800003600.0


def _utc(cocoa):
    # convert_cocoa_core_data_ts_to_utc keeps whole seconds (the LAVA column is an integer epoch)
    return datetime.fromtimestamp(int(cocoa + COCOA), tz=timezone.utc)


class _Context:
    def __init__(self, path):
        self.path = str(path)

    def get_files_found(self):
        # the seeker hands the sidecars over too; the artifacts must skip them
        return [self.path, self.path + '-wal', self.path + '-shm']


class RoutinedDatabaseTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)

    def _database(self, name, statements):
        path = self.root / name
        db = sqlite3.connect(path)
        try:
            with db:                                   # commits
                for statement, values in statements:
                    db.execute(statement, values)
        finally:
            db.close()                                 # Windows cannot delete an open file
        return path


class RoutinedVisitsTest(RoutinedDatabaseTest):
    def test_cache_visits(self):
        path = self._database('Cache.sqlite', [
            ('CREATE TABLE ZRTVISITMO (Z_PK INTEGER PRIMARY KEY, ZDATAPOINTCOUNT, ZSOURCE, ZTYPE, '
             'ZCONFIDENCE, ZDETECTIONDATE, ZENTRYDATE, ZEXITDATE, ZLOCATIONDATE, '
             'ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, ZLOCATIONUNCERTAINTY)', ()),
            ('INSERT INTO ZRTVISITMO VALUES (1, 4, 1, 3, 1.0, ?, ?, ?, ?, 42.5, -73.5, 35.0)',
             (EXIT + 60, ENTRY, EXIT, ENTRY)),
            # an arrival-only row: no exit time
            ('INSERT INTO ZRTVISITMO VALUES (2, 2, 1, 1, 0.5, ?, ?, NULL, ?, 41.25, -73.0, 50.0)',
             (ENTRY + 7200, ENTRY + 7200, ENTRY + 7200)),
        ])
        headers, rows, source = routinedCacheVisits.__wrapped__(_Context(path))
        self.assertEqual(source, str(path))
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        first, second = rows
        self.assertEqual(first[0], _utc(ENTRY))
        self.assertEqual(first[1], _utc(EXIT))
        self.assertEqual(first[2], _utc(EXIT + 60))
        self.assertEqual(first[4:7], (42.5, -73.5, 35.0))
        self.assertEqual(first[9], 3)                  # type as stored
        self.assertIsNone(second[1])                   # no exit stays empty
        self.assertEqual(second[9], 1)

    def test_cache_visits_missing_table(self):
        path = self._database('Cache.sqlite', [('CREATE TABLE ZRTCLLOCATIONMO (Z_PK)', ())])
        _headers, rows, _source = routinedCacheVisits.__wrapped__(_Context(path))
        self.assertEqual(rows, [])

    def test_cloud_visits_with_place_address_and_device(self):
        path = self._database('Cloud-V2.sqlite', [
            ('CREATE TABLE ZRTDEVICEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICECLASS, ZDEVICEMODEL, '
             'ZDEVICENAME)', ()),
            ('CREATE TABLE ZRTMAPITEMMO (Z_PK INTEGER PRIMARY KEY, ZNAME, ZCATEGORY)', ()),
            ('CREATE TABLE ZRTADDRESSMO (Z_PK INTEGER PRIMARY KEY, ZMAPITEM, ZSUBTHOROUGHFARE, '
             'ZTHOROUGHFARE, ZLOCALITY, ZADMINISTRATIVEAREA, ZPOSTALCODE, ZCOUNTRY)', ()),
            ('CREATE TABLE ZRTLEARNEDPLACEMO (Z_PK INTEGER PRIMARY KEY, ZMAPITEM, ZCUSTOMLABEL)', ()),
            ('CREATE TABLE ZRTLEARNEDVISITMO (Z_PK INTEGER PRIMARY KEY, ZDEVICE, ZPLACE, '
             'ZCONFIDENCE, ZCREATIONDATE, ZENTRYDATE, ZEXITDATE, ZEXPIRATIONDATE, '
             'ZLOCATIONALTITUDE, ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, ZLOCATIONUNCERTAINTY, '
             'ZPLACECONFIDENCE)', ()),
            ('INSERT INTO ZRTDEVICEMO VALUES (1, ?, ?, NULL)', ('iPhone', 'D321AP')),
            ('INSERT INTO ZRTMAPITEMMO VALUES (7, ?, ?)', ('Example Park', 'Park')),
            ('INSERT INTO ZRTADDRESSMO VALUES (1, 7, ?, ?, ?, ?, ?, ?)',
             ('12', 'Main St', 'Albany', 'New York', '12203', 'United States')),
            ('INSERT INTO ZRTLEARNEDPLACEMO VALUES (3, 7, NULL)', ()),
            ('INSERT INTO ZRTLEARNEDVISITMO VALUES (1, 1, 3, 1.0, ?, ?, ?, ?, 90.0, 42.6, -73.8, '
             '20.0, 0.9)', (EXIT + 86400, ENTRY, EXIT, EXIT + 86400 * 30)),
            # a visit with no place: still reported, with the joined columns empty
            ('INSERT INTO ZRTLEARNEDVISITMO VALUES (2, NULL, NULL, 0.5, NULL, ?, NULL, NULL, NULL, '
             '41.0, -73.0, 100.0, NULL)', (ENTRY + 3,)),
        ])
        headers, rows, _source = routinedCloudVisits.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        named = rows[0]
        self.assertEqual(named[0], _utc(ENTRY))
        self.assertEqual(named[8:10], ('Example Park', 'Park'))
        self.assertEqual(named[11:16], ('12 Main St', 'Albany', 'New York', '12203', 'United States'))
        self.assertEqual(named[16:18], ('iPhone', 'D321AP'))   # class and model as stored
        self.assertIsNone(named[18])
        unnamed = rows[1]
        self.assertIsNone(unnamed[8])
        self.assertIsNone(unnamed[11])                 # no address -> empty, not ' '
        self.assertIsNone(unnamed[16])


DISTANT_PAST = -63114076800.0   # the start of the oldest trip in Local.sqlite on real devices


class RoutinedCloudTripsTest(RoutinedDatabaseTest):
    """Every coordinate, time and model here is made up."""

    CLOUD = [
        ('CREATE TABLE ZRTDEVICEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICECLASS, ZDEVICEMODEL)', ()),
        ("INSERT INTO ZRTDEVICEMO VALUES (1, 'iPhone', 'MODEL1'), (2, 'Watch', 'MODEL2')", ()),
        ('CREATE TABLE ZRTLEARNEDVISITMO (Z_PK INTEGER PRIMARY KEY, ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, '
         'ZLOCATIONUNCERTAINTY)', ()),
        ('INSERT INTO ZRTLEARNEDVISITMO VALUES (1, 10.0, 20.0, 5.0), (2, 30.0, 40.0, 6.0)', ()),
        ('CREATE TABLE ZRTLEARNEDTRANSITIONMO (Z_PK INTEGER PRIMARY KEY, ZSTARTDATE, ZSTOPDATE, ZORIGIN, '
         'ZDESTINATION, ZDEVICE, ZPREDOMINANTMOTIONACTIVITYTYPE)', ()),
    ]

    def _trips(self, trips, local=None):
        """Rows as dicts for Cloud-V2 trips (start, end, origin, destination, device) and Local (start, end) pairs."""
        paths = [str(self._database('Cloud-V2.sqlite', self.CLOUD + [
            ('INSERT INTO ZRTLEARNEDTRANSITIONMO VALUES (NULL, ?, ?, ?, ?, ?, 4)', trip) for trip in trips]))]
        if local is not None:
            paths.append(str(self._database('Local.sqlite', [
                ('CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO (ZSTARTDATE, ZSTOPDATE)', ()),
                *(('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO VALUES (?, ?)', pair) for pair in local)])))
        context = _Context('')
        context.get_files_found = lambda: paths
        headers, rows, _source = routinedCloudTrips.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual({len(row) for row in rows} - {len(names)}, set())
        return [dict(zip(names, row)) for row in rows]

    def test_both_coordinate_pairs_are_typed(self):
        headers, _rows, _source = routinedCloudTrips.__wrapped__(_Context(self._database('Cloud-V2.sqlite', self.CLOUD)))
        self.assertEqual([h for h in headers if h[1] in ('latitude', 'longitude')],
                         [('Origin Latitude', 'latitude'), ('Origin Longitude', 'longitude'),
                          ('Destination Latitude', 'latitude'), ('Destination Longitude', 'longitude')])

    def test_a_trip_gets_its_own_visits_and_device(self):
        full, bare = self._trips([(ENTRY, EXIT, 2, 1, 2), (ENTRY + 9000, EXIT + 9000, None, None, None)])
        self.assertEqual((full['Start DateTime'], full['End DateTime']), (_utc(ENTRY), _utc(EXIT)))
        self.assertEqual([full[c] for c in ('Origin Latitude', 'Origin Longitude', 'Origin Uncertainty',
                                            'Destination Latitude', 'Destination Longitude', 'Destination Uncertainty')],
                         [30.0, 40.0, 6.0, 10.0, 20.0, 5.0])
        self.assertEqual((full['Device Class (as stored)'], full['Device Model (as stored)']), ('Watch', 'MODEL2'))
        self.assertEqual(full['ZPREDOMINANTMOTIONACTIVITYTYPE'], 4)
        self.assertEqual(bare['Start DateTime'], _utc(ENTRY + 9000))
        self.assertIsNone(bare['Origin Latitude'])
        self.assertIsNone(bare['Device Model (as stored)'])

    def test_a_missing_or_damaged_helper_table_costs_no_trip(self):
        """The visits and the devices are each read on their own: the trips stay, and the log says what is missing."""
        filler = 'x' * 100
        trips = [(ENTRY + n * 9000, EXIT + n * 9000, 1 + n, 1 + n, 1 + n) for n in (0, 499)]
        wide = {'ZRTLEARNEDVISITMO': [
                    ('CREATE TABLE ZRTLEARNEDVISITMO (Z_PK INTEGER PRIMARY KEY, ZLOCATIONLATITUDE, '
                     'ZLOCATIONLONGITUDE, ZLOCATIONUNCERTAINTY, FILLER)', ()),
                    *(('INSERT INTO ZRTLEARNEDVISITMO VALUES (?, 10.0, 20.0, 5.0, ?)', (n, filler)) for n in range(1, 501))],
                'ZRTDEVICEMO': [
                    ('CREATE TABLE ZRTDEVICEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICECLASS, ZDEVICEMODEL, FILLER)', ()),
                    *(("INSERT INTO ZRTDEVICEMO VALUES (?, 'iPhone', 'MODEL1', ?)", (n, filler)) for n in range(1, 501))]}
        cells = {'ZRTLEARNEDVISITMO': ('Origin Latitude', 'Origin Longitude', 'Origin Uncertainty',
                                       'Destination Latitude', 'Destination Longitude', 'Destination Uncertainty'),
                 'ZRTDEVICEMO': ('Device Class (as stored)', 'Device Model (as stored)')}
        for hurt, other in (('ZRTLEARNEDVISITMO', 'ZRTDEVICEMO'), ('ZRTDEVICEMO', 'ZRTLEARNEDVISITMO')):
            for damaged in (False, True):
                with self.subTest(table=hurt, damaged=damaged):
                    self.setUp()
                    path = self._database('Cloud-V2.sqlite', [
                        self.CLOUD[-1], *(('INSERT INTO ZRTLEARNEDTRANSITIONMO VALUES (NULL, ?, ?, ?, ?, ?, 4)', trip)
                                          for trip in trips), *wide[other], *(wide[hurt] if damaged else [])])
                    if damaged:                         # the last page of the file holds that table's last rows
                        with open(path, 'r+b') as file:
                            file.seek(-4096, 2)
                            file.write(b'\xff' * 4096)
                    with mock.patch('scripts.ilapfuncs.logfunc') as core, \
                            mock.patch('scripts.artifacts.routinedVisits.logfunc') as own:
                        headers, rows, _source = routinedCloudTrips.__wrapped__(_Context(path))
                    names = [h[0] if isinstance(h, tuple) else h for h in headers]
                    first, last = [dict(zip(names, row)) for row in rows]
                    self.assertEqual((first['Start DateTime'], last['End DateTime']), (_utc(trips[0][0]), _utc(trips[1][1])))
                    self.assertEqual({last[c] for c in cells[hurt]}, {None})
                    self.assertEqual(None in {first[c] for c in cells[hurt]}, not damaged)
                    self.assertNotIn(None, {row[c] for row in (first, last) for c in cells[other]})
                    said = ' '.join(str(call.args[0]) for call in (*core.call_args_list, *own.call_args_list))
                    self.assertIn('could not be read in full' if damaged else f'no such table: {hurt}', said)

    def test_each_row_says_whether_local_holds_the_trip(self):
        trip = (ENTRY, EXIT, 1, 2, 1)
        for local, expected in (([(ENTRY, EXIT)], 'Same start and end'),
                                ([(ENTRY + 0.25, EXIT)], 'Overlaps in time'),      # one end differs by under a second
                                ([(ENTRY - 60, ENTRY + 60)], 'Overlaps in time'),
                                ([(ENTRY - 60, ENTRY)], 'No'),                     # ends as the other begins
                                ([(EXIT, EXIT + 60)], 'No'),
                                ([(DISTANT_PAST, EXIT)], 'Overlaps in time'),
                                ([(DISTANT_PAST, EXIT + 60)], 'No'),
                                ([(None, EXIT), (ENTRY, None)], 'No'),
                                ([], 'No'),
                                (None, None)):                                     # no Local.sqlite
            with self.subTest(local=local):
                self.setUp()
                self.assertEqual([row['Trip in Local.sqlite'] for row in self._trips([trip], local)], [expected])

    def test_an_unreadable_local_leaves_the_match_blank_and_keeps_the_trips(self):
        local = self.root / 'Local.sqlite'
        cloud = self._database('Cloud-V2.sqlite', self.CLOUD + [
            ('INSERT INTO ZRTLEARNEDTRANSITIONMO VALUES (1, ?, ?, 1, 2, 1, 4)', (ENTRY, EXIT))])
        context = _Context('')
        context.get_files_found = lambda: [str(local), str(cloud)]
        for count in (0, 1, 2000):          # no database, a one-page table, a table of many pages
            with self.subTest(trips=count):
                local.unlink(missing_ok=True)
                if count:
                    self._database('Local.sqlite', [
                        ('CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO (ZSTARTDATE, ZSTOPDATE)', ()),
                        *(('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO VALUES (?, ?)', (1.5, 2.5)),) * count])
                    with open(local, 'r+b') as file:    # damage the last page of the table
                        file.seek(-4096, 2)
                        file.write(b'\xff' * 4096)
                else:
                    local.write_bytes(b'not a database')
                headers, rows, _source = routinedCloudTrips.__wrapped__(context)
                self.assertEqual([row[headers.index('Trip in Local.sqlite')] for row in rows], [None])


if __name__ == '__main__':
    unittest.main()
