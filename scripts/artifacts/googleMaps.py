"""
Parses Apple iOS Google Maps application artifacts.

Paths and fields in this module were derived from an iOS Data container whose
.com.apple.mobile_container_manager.metadata.plist records
MCMMetadataIdentifier = com.google.Maps.

The On Device Location History stores (odlh-storage.db) carry the same table and
column names as the Android copy that ALEAPP's googleOdlh module reads, so the
queries here are the iOS counterpart of that module rather than a new derivation.
On Android the store sits under com.google.android.gms; on iOS it sits inside the
Google Maps Data container.
"""

import os
import plistlib
import re
import sqlite3
import struct
from datetime import datetime, timezone, timedelta

from scripts.ilapfuncs import (
    artifact_processor, get_sqlite_db_records, convert_unix_ts_to_utc,
    convert_cocoa_core_data_ts_to_utc, logfunc
)
from scripts import blackboxprotobuf

UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

__artifacts_v2__ = {
    "googleMapsSemanticSegments": {
        "name": "Google Maps - Semantic Location Segments",
        "description": (
            "Time-bounded segments held in the SemanticLocation store "
            "(odlh-storage.db, semantic_segment_table). For segments whose "
            "semantic_segment protobuf embeds a coordinate pair the latitude and "
            "longitude are decoded; for activity segments the start and end coordinates are "
            "decoded, and for path segments the number of path points is given (the points "
            "are in Google Maps - Path Points). The segment type is reported as stored."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Coordinates are read as E7 fixed-point integers (the value divided by 10,000,000) "
            "inside the semantic_segment protobuf, at the positions ALEAPP's googleOdlh module "
            "reads on Android. No documentation of the scale or of the fields was found. "
            "Activity, path, start and end are working labels carried over from that module. "
            "Latitude and Longitude come from path 3 > 1 > 4 > 5, the Activity Start pair from 3 "
            "> 2 > 1 and the Activity End pair from 3 > 2 > 2. Path Point Count is the number of "
            "coordinate pairs held in 3 > 3 > 4 and 3 > 3 > 5. What each point represents is not "
            "established. Measured on three images: on otto_ios17 the 242 segment_type 1 rows "
            "yielded one pair each, the 215 segment_type 2 rows a start and an end pair, and the "
            "276 segment_type 3 rows 4,626 path points; on iphone11_ios17 the counts were 5, 4 "
            "and 8 rows with 61 points, and on dexter_ios18 2, 0 and 2 rows with 2 points. Every "
            "value fell inside valid latitude and longitude bounds, and no row held more than one "
            "of the three kinds. The protobuf holds other values that are not reported, among "
            "them 3 > 1 > 1, 3 > 1 > 2 and 3 > 1 > 6, and 3 > 2 > 3, 3 > 2 > 4 and 3 > 2 > 6 on "
            "activity segments. segment_type is an integer reported as stored; no mapping from "
            "the value to a name was found in the evidence. start_timestamp_seconds and "
            "end_timestamp_seconds are Unix seconds. Record Written is timestamp_millis, Unix "
            "milliseconds: triggers in the store set it to the current time when a row is "
            "inserted without one and again on every update, so it is the time of the last write "
            "to the row, unless the row was inserted with a value already set and not updated "
            "since. It is not the time of the movement. Shown In Timeline, Is Finalized and "
            "Hierarchy Level are reported as stored and their meaning is not established. A blank "
            "is a stored NULL; Shown In Timeline was NULL on all 754 rows of the three images. "
            "obfuscated_gaia_id is reported as stored; what it identifies is not established here "
            "and it was not resolved to an account. The SemanticLocation folder is not named for "
            "an app, so the owning app is resolved per container from its own "
            ".com.apple.mobile_container_manager.metadata.plist and reported in Container App. On "
            "the five of the nine sample_data images that hold odlh-storage.db the container "
            "resolved to com.google.Maps; the column is present so a container belonging to "
            "another app is visible rather than silently reported as Google Maps."),
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/SemanticLocation/odlh-storage.db*',
            '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | com.google.Maps | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | com.google.Maps | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | com.google.Maps | 4 rows",
            "hc_ios18_7": "iOS 18.7 | com.google.Maps | 0 rows",
            "hc_ios26": "iOS 26.5.2 | com.google.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.google.Maps | 17 rows",
            "iphone12_ios18": "iOS 18.7 | com.google.Maps | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.google.Maps | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.google.Maps | 733 rows",
        },
    },
    "googleMapsPathPoints": {
        "name": "Google Maps - Path Points",
        "description": (
            "Coordinate points of the path segments held in the SemanticLocation store "
            "(odlh-storage.db, semantic_segment_table), one row per point, with a time derived "
            "from the segment start and the point's stored offset, read as minutes (see notes)."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from segments whose semantic_segment protobuf has path 3 > 3, the positions "
            "ALEAPP's googleOdlh module (path points by Heather Charpentier) reads on Android. "
            "Field 3 > 3 > 4 holds packed 32-bit latitudes and 3 > 3 > 5 the matching longitudes, "
            "both read as E7 fixed-point (the value divided by 10,000,000); 3 > 3 > 6 holds "
            "packed integer offsets, reported in Offset (as stored). Point Time (derived) is not "
            "stored: it is the segment's start_timestamp_seconds plus the offset times 60, so it "
            "is only as fine as one minute. It is blank for a point with no offset, which was not "
            "seen on the tested images. No documentation of the offset unit was found. On "
            "iphone11_ios17 (8 segments, 61 points), otto_ios17 (276 segments, 4,626 points) and "
            "dexter_ios18 (2 segments, 2 points) every point had an offset, offsets never "
            "decreased within a segment, and none read as minutes put a point after the segment "
            "end: each of those segments is 7,200 seconds long and the largest offset is 120. The "
            "median speed between consecutive points of iphone11_ios17 and otto_ios17 is 33 and "
            "17 km/h with the offsets read as minutes, against about 2,000 and 1,000 km/h read as "
            "seconds. The unit is inferred from these measures and not from a source. The points "
            "are what the segment stores; whether they are every fix recorded or a reduced route "
            "is not established. obfuscated_gaia_id is reported as stored; it was not resolved to "
            "an account. The owning app is resolved per container from its own "
            ".com.apple.mobile_container_manager.metadata.plist and reported in Container App, "
            "because the SemanticLocation folder is not named for an app."),
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/SemanticLocation/odlh-storage.db*',
            '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "all",
        "artifact_icon": "route",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | com.google.Maps | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | com.google.Maps | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | com.google.Maps | 2 rows",
            "hc_ios18_7": "iOS 18.7 | com.google.Maps | 0 rows",
            "hc_ios26": "iOS 26.5.2 | com.google.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.google.Maps | 61 rows",
            "iphone12_ios18": "iOS 18.7 | com.google.Maps | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.google.Maps | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.google.Maps | 4626 rows",
        },
    },
    "googleMapsEditedSegments": {
        "name": "Google Maps - Edited Location Segments",
        "description": (
            "Entries in the edited_segment_table of the SemanticLocation store "
            "(odlh-storage.db): the start, end, block start and block end time columns and the "
            "is_edit_uploaded value as stored."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "The table and the eight columns ALEAPP's googleOdlh module reads on Android are "
            "present here; hierarchy_level is read in addition. All four timestamp columns are "
            "named as seconds and are converted by a shared helper that picks the unit from the "
            "size of the value; no row was available to check the unit. segment_type and "
            "is_edit_uploaded are reported as stored, and what the block range and the uploaded "
            "value record is not established. The table also has a semantic_segment column, which "
            "is not read, so no coordinates are given for edited segments. The table was present "
            "and empty on otto_ios17, iphone11_ios17, hc_ios18_7, cookbook_ios1751 and "
            "dexter_ios18, so this reader has been exercised only against the empty case; the "
            "column list comes from the CREATE TABLE statement in the evidence. The "
            "SemanticLocation folder is not named for an app, so the owning app is resolved per "
            "container from its own .com.apple.mobile_container_manager.metadata.plist and "
            "reported in Container App. On the five of the nine sample_data images that hold "
            "odlh-storage.db the container resolved to com.google.Maps; the column is present so "
            "a container belonging to another app is visible rather than silently reported as "
            "Google Maps."),
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/SemanticLocation/odlh-storage.db*',
            '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "edit",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | com.google.Maps | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | com.google.Maps | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | com.google.Maps | 0 rows",
            "hc_ios18_7": "iOS 18.7 | com.google.Maps | 0 rows",
            "hc_ios26": "iOS 26.5.2 | com.google.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.google.Maps | 0 rows",
            "iphone12_ios18": "iOS 18.7 | com.google.Maps | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.google.Maps | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.google.Maps | 0 rows",
        },
    },
    "googleMapsPlaceIndex": {
        "name": "Google Maps - Place Index Cells",
        "description": (
            "Rows of the on-device place index (place-index.db, l1_table). Each row "
            "records the s2_cell_id value, the stored time_inserted value, and the size "
            "of the s2_cell_with_places payload, which is not decoded."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "s2_cell_id is the signed 64-bit integer as stored; add 2^64 to a negative value to "
            "get the unsigned form. On the five images with rows each value had the form of a "
            "level 18 S2 cell id. This module does not convert it to latitude and longitude. The "
            "s2_cell_with_places payload is not decoded and no position is reported from it, "
            "which does not mean it holds none; Payload Bytes is its size. The same store has a "
            "second table, l2_table (fprint, place_info, time_inserted), which is not read: it "
            "held 20,198 rows on abe_ios16, 588 on iphone11_ios17 and 3,453 on otto_ios17, and no "
            "place_info value on those images has a run of eight or more ASCII letters. "
            "time_inserted is Unix milliseconds, converted at this call site; on otto_ios17 the "
            "newest value agrees with the file's own modified time to within a second. Presence "
            "of a cell records that the index held it, which is not by itself evidence the device "
            "was inside that cell. The SemanticLocation folder is not named for an app, so the "
            "owning app is resolved per container from its own "
            ".com.apple.mobile_container_manager.metadata.plist and reported in Container App. On "
            "the five of the nine sample_data images that hold place-index.db the container "
            "resolved to com.google.Maps; the column is present so a container belonging to "
            "another app is visible rather than silently reported as Google Maps."),
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/SemanticLocation/place-index.db*',
            '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "map",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | com.google.Maps | 30770 rows",
            "cookbook_ios1751": "iOS 17.5.1 | com.google.Maps | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | com.google.Maps | 103 rows",
            "hc_ios18_7": "iOS 18.7 | com.google.Maps | 0 rows",
            "hc_ios26": "iOS 26.5.2 | com.google.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.google.Maps | 2814 rows",
            "iphone12_ios18": "iOS 18.7 | com.google.Maps | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.google.Maps | 41 rows",
            "otto_ios17": "iOS 17.5.1 | com.google.Maps | 15532 rows",
        },
    },
    "googleMapsCachedObjects": {
        "name": "Google Maps - Cached Objects",
        "description": (
            "Entries in the app's Core Data object cache (GMSCacheStorage-Objects, "
            "Objects.sqlite, ZGMSCACHEDOBJECT): the cache key, its type and version, and "
            "the stored updated date."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "ZUPDATEDDATE is a Core Data date, counted in seconds from 2001-01-01 UTC: the "
            "store's own model cache types the attribute as a date. Read as Unix seconds the same "
            "values would land 31 years earlier, in 1992 on abe_ios16 and in 1993 on "
            "iphone11_ios17 and otto_ios17. What the app does when it sets the date is not "
            "established. ZTYPE is an integer reported as stored. In the tested images most Entry "
            "Name values are URLs or path-like strings that end in an image file name, and "
            "entries with ZTYPE 6 or 7 hold short names. What each ZTYPE is used for is not "
            "established. The cached content is in ZGMSCACHEDOBJECTBLOB (ZDATA), which is not "
            "read. Entry names are cache keys written by the app, not necessarily places the user "
            "visited or searched. The write ahead log has to be read with this store and the path "
            "pattern picks it up: on seven of the eight sample_data images that hold this store "
            "the main file alone returned fewer rows than with the WAL applied, and on "
            "iphone12_ios18 it returned none against 44. GMSCacheStorage is not named for an app, "
            "so the owning app is resolved per container from its own "
            ".com.apple.mobile_container_manager.metadata.plist and reported in Container App. On "
            "those eight images the container resolved to com.google.Maps; the column is present "
            "so a container belonging to another app is visible rather than silently reported as "
            "Google Maps."),
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GMSCacheStorage-Objects/Objects.sqlite*',
            '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | com.google.Maps | 625 rows",
            "cookbook_ios1751": "iOS 17.5.1 | com.google.Maps | 141 rows",
            "dexter_ios18": "iOS 18.3.2 | com.google.Maps | 152 rows",
            "hc_ios18_7": "iOS 18.7 | com.google.Maps | 172 rows",
            "hc_ios26": "iOS 26.5.2 | com.google.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.google.Maps | 238 rows",
            "iphone12_ios18": "iOS 18.7 | com.google.Maps | 44 rows",
            "magnet_ios16": "iOS 16.1.1 | com.google.Maps | 142 rows",
            "otto_ios17": "iOS 17.5.1 | com.google.Maps | 517 rows",
        },
    },
}


CONTAINER_RE = re.compile(r'/Containers/Data/Application/([^/]+)/', re.I)


def _container_owners(context):
    """Map container directory name to the bundle id its own metadata plist records.

    The container directory is a UUID, so the owning app is only knowable from
    .com.apple.mobile_container_manager.metadata.plist inside that container. That file
    is declared in this artifact's own paths so it is staged regardless of the order
    artifacts run in; a filesystem sibling check would depend on run order because the
    seeker copies matches into a shared staging folder.
    """
    owners = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.com.apple.mobile_container_manager.metadata.plist'):
            continue
        try:
            with open(file_found, 'rb') as handle:
                parsed = plistlib.load(handle)
        except (plistlib.InvalidFileException, ValueError, OSError):
            continue
        identifier = parsed.get('MCMMetadataIdentifier')
        if identifier:
            owners[os.path.basename(os.path.dirname(file_found))] = identifier
    return owners


def _container_app(path, owners):
    """Bundle id of the container the file sits in, or '' when it cannot be resolved."""
    match = CONTAINER_RE.search(str(path).replace('\\', '/'))
    if not match:
        return ''
    return owners.get(match.group(1), '')


def _db_files(context, name):
    """Database files matching the file name, without -wal/-shm/-journal sidecars."""
    result = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) == name:
            result.append(file_found)
    return result


def _unix_ms_to_utc(value):
    """Unix milliseconds. Converted here because the column's unit is known, rather
    than handing the value to a converter that infers the unit from magnitude."""
    if not isinstance(value, int) or value == 0:
        return ''
    return UNIX_EPOCH + timedelta(milliseconds=value)


def _pb_get(node, *path):
    """Defensively walk a blackboxprotobuf dict."""
    current = node
    for key in path:
        if isinstance(current, list):
            current = current[0] if current else None
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _e7_to_degrees(value, limit):
    """E7 fixed-point coordinate stored as an unsigned varint; negative values wrap."""
    if not isinstance(value, int):
        return ''
    if value > 2**31:
        value -= 2**32
    degrees = value / 1e7
    if abs(degrees) > limit:
        return ''
    return degrees


def _segment_coordinates(blob):
    """Latitude and longitude of the place coordinate a semantic_segment protobuf
    embeds, if any. Returns empty strings when the field path is absent."""
    if not blob:
        return '', ''
    try:
        info, _ = blackboxprotobuf.decode_message(blob)
    except Exception:  # pylint: disable=broad-exception-caught
        return '', ''
    point = _pb_get(info, '3', '1', '4', '5')
    if not isinstance(point, dict):
        return '', ''
    latitude = _e7_to_degrees(point.get('1'), 90)
    longitude = _e7_to_degrees(point.get('2'), 180)
    if latitude == '' or longitude == '':
        return '', ''
    return latitude, longitude


# The readers below follow ALEAPP's googleOdlh module. Activity and path fields are read from
# the protobuf wire format: a type-guessing decoder can take a packed path field for a message.

def _packed_e7(data, limit):
    """Packed little-endian 32-bit E7 values; an out-of-range value becomes ''."""
    if not isinstance(data, bytes):
        return []
    values = []
    for (value,) in struct.iter_unpack('<i', data[:len(data) // 4 * 4]):
        degrees = value / 1e7
        values.append(degrees if abs(degrees) <= limit else '')
    return values


def _packed_varints(data):
    """Packed unsigned varints."""
    if not isinstance(data, bytes):
        return []
    values, value, shift = [], 0, 0
    for byte in data:
        value |= (byte & 0x7F) << shift
        shift += 7
        if byte < 0x80:
            values.append(value)
            value, shift = 0, 0
    return values


def _wire_fields(data):
    """{field number: [value, ...]} of one protobuf message read from the wire format:
    varints as int, length-delimited fields as bytes, fixed64 / fixed32 as raw bytes.
    Unlike a type-guessing decoder, a length-delimited field is never reinterpreted as a
    nested message. Raises ValueError on a malformed message."""
    fields, i = {}, 0

    def varint():
        nonlocal i
        value = shift = 0
        while True:
            if i >= len(data):
                raise ValueError('truncated varint')
            byte = data[i]
            i += 1
            value |= (byte & 0x7F) << shift
            shift += 7
            if byte < 0x80:
                return value

    while i < len(data):
        key = varint()
        number, wire_type = key >> 3, key & 7
        if wire_type == 0:
            value = varint()
        elif wire_type in (1, 2, 5):
            size = 8 if wire_type == 1 else 4 if wire_type == 5 else varint()
            if i + size > len(data):
                raise ValueError('truncated field')
            value = data[i:i + size]
            i += size
        else:
            raise ValueError(f'unsupported wire type {wire_type}')
        fields.setdefault(number, []).append(value)
    return fields


def _wire_message(fields, number):
    """The first length-delimited field with that number, read as a message, or {}."""
    value = (fields.get(number) or [None])[0]
    if not isinstance(value, bytes):
        return {}
    try:
        return _wire_fields(value)
    except ValueError:
        return {}


def _wire_lat_lon(point):
    """(latitude, longitude) of an E7 pair message with fixed32 fields 1 and 2, or ('', '')."""
    values = []
    for number, limit in ((1, 90), (2, 180)):
        value = (point.get(number) or [None])[0]
        if not isinstance(value, bytes) or len(value) != 4:
            return '', ''
        degrees = struct.unpack('<i', value)[0] / 1e7
        if abs(degrees) > limit:
            return '', ''
        values.append(degrees)
    return tuple(values)


def _segment_body(blob, kind):
    """The message at path 3 > <kind> of a semantic_segment protobuf, read from the wire
    format, or {}."""
    if not isinstance(blob, bytes):
        return {}
    try:
        top = _wire_fields(blob)
    except ValueError:
        return {}
    return _wire_message(_wire_message(top, 3), kind)


def _activity_coordinates(blob):
    """Start and end latitude and longitude of an activity segment (path 3 > 2); empty
    strings otherwise."""
    activity = _segment_body(blob, 2)
    return (*_wire_lat_lon(_wire_message(activity, 1)), *_wire_lat_lon(_wire_message(activity, 2)))


def _path_points(blob):
    """[(latitude, longitude, minute offset or None), ...] of a path segment (path 3 > 3),
    read from the wire format so packed fields are never mistaken for messages."""
    path = _segment_body(blob, 3)
    if not path:
        return []

    def first(number):
        return (path.get(number) or [None])[0]

    latitudes = _packed_e7(first(4), 90)
    longitudes = _packed_e7(first(5), 180)
    offsets = _packed_varints(first(6))
    return [(lat, lon, offsets[i] if i < len(offsets) else None)
            for i, (lat, lon) in enumerate(zip(latitudes, longitudes))]


@artifact_processor
def googleMapsSemanticSegments(context):
    data_list = []
    source_path = ''
    owners = _container_owners(context)

    for file_found in _db_files(context, 'odlh-storage.db'):
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT start_timestamp_seconds, end_timestamp_seconds, timestamp_millis,
                       segment_type, semantic_segment, shown_in_timeline, is_finalized,
                       hierarchy_level, segment_id, obfuscated_gaia_id
                FROM semantic_segment_table
                ORDER BY start_timestamp_seconds DESC, semantic_segment_table.rowid
            ''')
        except sqlite3.Error as ex:
            logfunc(f'Unable to read semantic_segment_table in {file_found}: {ex}')
            continue

        for record in db_records:
            source_path = file_found
            latitude, longitude = _segment_coordinates(record[4])
            points = _path_points(record[4])
            data_list.append((
                convert_unix_ts_to_utc(record[0]),
                convert_unix_ts_to_utc(record[1]),
                _unix_ms_to_utc(record[2]),
                record[3],
                latitude,
                longitude,
                *_activity_coordinates(record[4]),
                len(points) if points else '',
                record[5],
                record[6],
                record[7],
                record[8],
                record[9],
                _container_app(file_found, owners),
            ))

    data_headers = (
        ('Start Time', 'datetime'),
        ('End Time', 'datetime'),
        ('Record Written', 'datetime'),
        'Segment Type (as stored)',
        'Latitude',
        'Longitude',
        'Activity Start Latitude',
        'Activity Start Longitude',
        'Activity End Latitude',
        'Activity End Longitude',
        'Path Point Count',
        'Shown In Timeline',
        'Is Finalized',
        'Hierarchy Level',
        'Segment ID',
        'Obfuscated GAIA ID',
        'Container App',
    )
    return data_headers, data_list, source_path


@artifact_processor
def googleMapsPathPoints(context):
    data_list = []
    source_paths = []
    owners = _container_owners(context)

    for file_found in _db_files(context, 'odlh-storage.db'):
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT start_timestamp_seconds, end_timestamp_seconds, semantic_segment,
                       segment_id, obfuscated_gaia_id
                FROM semantic_segment_table
                ORDER BY start_timestamp_seconds DESC, semantic_segment_table.rowid
            ''')
        except sqlite3.Error as ex:
            logfunc(f'Unable to read semantic_segment_table in {file_found}: {ex}')
            continue

        source_paths.append(file_found)
        for record in db_records:
            points = _path_points(record[2])
            start = record[0]
            for number, (latitude, longitude, offset) in enumerate(points, 1):
                timed = isinstance(start, (int, float)) and offset is not None
                data_list.append((
                    convert_unix_ts_to_utc(start + offset * 60) if timed else '',
                    convert_unix_ts_to_utc(start),
                    convert_unix_ts_to_utc(record[1]),
                    latitude,
                    longitude,
                    offset if offset is not None else '',
                    number,
                    len(points),
                    record[3],
                    record[4],
                    _container_app(file_found, owners),
                ))

    data_headers = (
        ('Point Time (derived)', 'datetime'),
        ('Segment Start Time', 'datetime'),
        ('Segment End Time', 'datetime'),
        'Latitude',
        'Longitude',
        'Offset (as stored)',
        'Point Number',
        'Points In Segment',
        'Segment ID',
        'Obfuscated GAIA ID',
        'Container App',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def googleMapsEditedSegments(context):
    data_list = []
    source_path = ''
    owners = _container_owners(context)

    for file_found in _db_files(context, 'odlh-storage.db'):
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT start_timestamp_seconds, end_timestamp_seconds,
                       block_start_timestamp_seconds, block_end_timestamp_seconds,
                       segment_type, is_edit_uploaded, hierarchy_level,
                       segment_id, obfuscated_gaia_id
                FROM edited_segment_table
                ORDER BY start_timestamp_seconds DESC
            ''')
        except sqlite3.Error as ex:
            logfunc(f'Unable to read edited_segment_table in {file_found}: {ex}')
            continue

        for record in db_records:
            source_path = file_found
            data_list.append((
                convert_unix_ts_to_utc(record[0]),
                convert_unix_ts_to_utc(record[1]),
                convert_unix_ts_to_utc(record[2]),
                convert_unix_ts_to_utc(record[3]),
                record[4],
                record[5],
                record[6],
                record[7],
                record[8],
                _container_app(file_found, owners),
            ))

    data_headers = (
        ('Start Time', 'datetime'),
        ('End Time', 'datetime'),
        ('Block Start Time', 'datetime'),
        ('Block End Time', 'datetime'),
        'Segment Type (as stored)',
        'Is Edit Uploaded',
        'Hierarchy Level',
        'Segment ID',
        'Obfuscated GAIA ID',
        'Container App',
    )
    return data_headers, data_list, source_path


@artifact_processor
def googleMapsPlaceIndex(context):
    data_list = []
    source_path = ''
    owners = _container_owners(context)

    for file_found in _db_files(context, 'place-index.db'):
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT time_inserted, s2_cell_id, length(s2_cell_with_places)
                FROM l1_table
                ORDER BY time_inserted DESC, l1_table.rowid
            ''')
        except sqlite3.Error as ex:
            logfunc(f'Unable to read l1_table in {file_found}: {ex}')
            continue

        for record in db_records:
            source_path = file_found
            data_list.append((
                _unix_ms_to_utc(record[0]),
                record[1],
                record[2],
                _container_app(file_found, owners),
            ))

    data_headers = (
        ('Time Inserted', 'datetime'),
        'S2 Cell ID (as stored)',
        'Payload Bytes',
        'Container App',
    )
    return data_headers, data_list, source_path


@artifact_processor
def googleMapsCachedObjects(context):
    data_list = []
    source_path = ''
    owners = _container_owners(context)

    for file_found in _db_files(context, 'Objects.sqlite'):
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT ZUPDATEDDATE, ZNAME, ZTYPE, ZVERSION
                FROM ZGMSCACHEDOBJECT
                ORDER BY ZUPDATEDDATE DESC
            ''')
        except sqlite3.Error as ex:
            logfunc(f'Unable to read ZGMSCACHEDOBJECT in {file_found}: {ex}')
            continue

        for record in db_records:
            source_path = file_found
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(record[0]),
                record[1],
                record[2],
                record[3],
                _container_app(file_found, owners),
            ))

    data_headers = (
        ('Updated', 'datetime'),
        'Entry Name',
        'Type (as stored)',
        'Version',
        'Container App',
    )
    return data_headers, data_list, source_path
