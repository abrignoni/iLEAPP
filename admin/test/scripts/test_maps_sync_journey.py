"""Maps Sync reads the waypoints of a route request and the first and last waypoint's position.

The store copies the ZHISTORYITEM and Z_PRIMARYKEY schema of the MapsSync_0.0.1 of the public
iphone11_ios17 image, and the route requests use the field numbers of that image's ZROUTEREQUESTSTORAGE
(waypoints at 1, a waypoint's position at 3 with latitude 1 and longitude 2); every value is invented.
"""
import sqlite3
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import mapsSync as module


HISTORY_SCHEMA = (
    'CREATE TABLE ZHISTORYITEM ( Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, Z_OPT INTEGER, ZPOSITIONINDEX INTEGER, '
    'ZCURATEDCOLLECTIONIDENTIFIER INTEGER, ZRESULTPROVIDERIDENTIFIER INTEGER, ZNAVIGATIONINTERRUPTED INTEGER, '
    'ZNAVIGATIONINTERRUPTED1 INTEGER, ZROUTEPROGRESSWAYPOINTINDEX INTEGER, ZTYPE INTEGER, ZMUID INTEGER, '
    'ZMAPITEM INTEGER, ZMUID1 INTEGER, ZCREATETIME TIMESTAMP, ZMODIFICATIONTIME TIMESTAMP, ZPOSITION FLOAT, '
    'ZREQUIREDCHARGE FLOAT, ZREQUIREDCHARGE1 FLOAT, ZLATITUDE FLOAT, ZLONGITUDE FLOAT, ZVEHICLEIDENTIFIER VARCHAR, '
    'ZVEHICLEIDENTIFIER1 VARCHAR, ZLANGUAGE VARCHAR, ZLOCATIONDISPLAY VARCHAR, ZQUERY VARCHAR, ZIDENTIFIER BLOB, '
    'ZSUPERSEDEDSEARCHID BLOB, ZROUTEREQUESTSTORAGE BLOB, ZSHAREDETADATA BLOB, ZROUTEREQUESTSTORAGE1 BLOB, '
    'ZSHAREDETADATA1 BLOB, ZENDWAYPOINT BLOB, ZSTARTWAYPOINT BLOB, ZGEOMAPREGION BLOB, ZTRANSITLINESTORAGE BLOB )')


def _delimited(field, value):
    return bytes([field << 3 | 2, len(value)]) + value


def waypoint(lat=None, lon=None):
    """A waypoint whose field 3 holds latitude (1) and longitude (2) as doubles, or no field 3."""
    if lat is None:
        return _delimited(1, _delimited(2, b'name'))
    position = b'\x09' + struct.pack('<d', lat) + b'\x11' + struct.pack('<d', lon)
    return _delimited(1, _delimited(3, position))


def make_store(path, blobs):
    connection = sqlite3.connect(path)
    connection.execute(HISTORY_SCHEMA)
    connection.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR, Z_SUPER INTEGER, '
                       'Z_MAX INTEGER)')
    connection.execute("INSERT INTO Z_PRIMARYKEY VALUES (15, 'HistoryDirectionsItem', 13, 3)")
    connection.executemany('INSERT INTO ZHISTORYITEM (Z_PK, Z_ENT, ZCREATETIME, ZMODIFICATIONTIME, ZLOCATIONDISPLAY, '
                           "ZROUTEREQUESTSTORAGE) VALUES (?, 15, 700000000, 700000001, 'display', ?)",
                           list(enumerate(blobs, 1)))
    connection.commit()
    connection.close()


class MapsSyncJourneyTest(unittest.TestCase):

    def test_two_waypoints_give_from_and_to(self):
        blob = waypoint(45.5, 9.1) + waypoint(46.0, 10.2)
        self.assertEqual(module._journey_columns(blob), (2, 45.5, 9.1, 46.0, 10.2))  # pylint: disable=protected-access

    def test_middle_waypoints_get_no_columns_and_positions_are_as_stored(self):
        blob = waypoint(45.5, 9.1) + waypoint(1.0, 2.0) + waypoint(0.0, 0.0)
        self.assertEqual(module._journey_columns(blob), (3, 45.5, 9.1, 0.0, 0.0))  # pylint: disable=protected-access
        blob = waypoint(91.0, 9.1) + waypoint()
        self.assertEqual(module._journey_columns(blob), (2, 91.0, 9.1, None, None))  # pylint: disable=protected-access

    def test_unreadable_waypoint_stays_in_place(self):
        # A different wire type for the position must not turn the middle stop into the origin.
        other = _delimited(1, b'\x18\x01')
        start, end = waypoint(1.0, 2.0), waypoint(3.0, 4.0)
        read = module._journey_columns  # pylint: disable=protected-access
        with mock.patch.object(module, 'logfunc'):
            self.assertEqual(read(other + start + end), (3, None, None, 3.0, 4.0))
            self.assertEqual(read(start + end + other), (3, 1.0, 2.0, None, None))
            self.assertEqual(read(start + _delimited(1, b'\x0f') + end), (3, 1.0, 2.0, 3.0, 4.0))

    def test_repeated_coordinate_keeps_last_value_including_zero(self):
        latitude = b'\x09' + struct.pack('<d', 1.0) + b'\x09' + struct.pack('<d', 0.0)
        longitude = b'\x11' + struct.pack('<d', 2.0) + b'\x11' + struct.pack('<d', 3.0)
        blob = _delimited(1, _delimited(3, latitude)) + _delimited(1, _delimited(3, longitude))
        self.assertEqual(module._journey_columns(blob), (2, 0.0, None, None, 3.0))  # pylint: disable=protected-access

    def test_split_position_occurrences_combine_in_stored_order(self):
        split_origin = _delimited(
            1,
            _delimited(3, b'\x09' + struct.pack('<d', 12.5))
            + _delimited(3, b'\x11' + struct.pack('<d', -45.25)),
        )
        split_override_zero = _delimited(
            1,
            _delimited(3, b'\x09' + struct.pack('<d', 10.0) + b'\x11' + struct.pack('<d', 20.0))
            + _delimited(3, b'\x09' + struct.pack('<d', 0.0)),
        )
        blob = split_origin + split_override_zero
        self.assertEqual(module._journey_columns(blob), (2, 12.5, -45.25, 0.0, 20.0))  # pylint: disable=protected-access

    def test_one_waypoint_gives_only_the_count(self):
        self.assertEqual(module._journey_columns(waypoint(45.5, 9.1)), (1, None, None, None, None))  # pylint: disable=protected-access

    def test_no_request_or_not_protobuf_is_empty(self):
        for blob in (None, b'', b'\x0f', b'\x0a\x05ab'):
            self.assertEqual(module._journey_columns(blob), (None,) * 5)  # pylint: disable=protected-access

    def test_rows_carry_the_journey_columns_and_unreadable_requests_are_logged(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / 'MapsSync_0.0.1'
            make_store(main, [waypoint(45.5, 9.1) + waypoint(46.0, 10.2), b'https://example.invalid/path', None])
            context = SimpleNamespace(get_files_found=lambda: [str(main)],
                                      get_relative_path=lambda path: Path(path).name)
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, _ = module.mapsSync.__wrapped__(context)
        self.assertEqual(headers[13:19], (
            'Journey Waypoints', ('Journey From Latitude', 'latitude'), ('Journey From Longitude', 'longitude'),
            ('Journey To Latitude', 'latitude'), ('Journey To Longitude', 'longitude'), 'Journey Destination Address'))
        self.assertEqual({row[3] for row in rows}, {'HistoryDirectionsItem'})
        self.assertEqual([row[13:18] for row in rows], [(2, 45.5, 9.1, 46.0, 10.2), (None,) * 5, (None,) * 5])
        log.assert_called_once_with('Maps Sync: could not read the route request for item 2')


if __name__ == '__main__':
    unittest.main()
