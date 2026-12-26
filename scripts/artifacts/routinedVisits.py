__artifacts_v2__ = {
    "routinedCacheVisits": {
        "name": "Routined Visits (Cache.sqlite)",
        "description": "Rows of ZRTVISITMO in the routined Cache.sqlite: the entry, exit, detection "
                       "and location times, coordinates and uncertainty of each visit record, with "
                       "the confidence, source and type values as stored.",
        "author": "Heather Charpentier, Claude",
        "creation_date": "2026-10-14",
        "last_update_date": "2026-10-14",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Times are Cocoa (Core Data) seconds converted to UTC. ZTYPE, ZSOURCE and "
                 "ZCONFIDENCE are reported as stored; no meaning is assigned to their values. "
                 "Latitude and longitude are reported as stored. Observed on the eight images in "
                 "sample_data (iOS 17.3 to 26.5.2): 195 of 381 rows are ZTYPE 1, every ZTYPE 1 row "
                 "has no exit time and every ZTYPE 3 row has one. On hc_ios18_7, 19 of the 26 "
                 "ZTYPE 1 rows share their entry time with a ZTYPE 3 row; the artifact does not "
                 "establish whether such pairs describe one stay. Rows are not merged. Location "
                 "DateTime is empty on 373 of the 381 rows. Not covered: the ZPLACEINFERENCE* "
                 "columns (place type, user type, confidence and map item identifier values), "
                 "which this artifact does not report or resolve. Background on the routined "
                 "Cache.sqlite: Ian Whiffin, 'Locations, Locations, Locations', "
                 "https://doubleblak.com/blogPost.php?k=Locations",
        "paths": ('*/Library/Caches/com.apple.routined/Cache.sqlite*',),
        "output_types": ["html", "tsv", "lava", "kml", "timeline"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 79 rows",
            "felix_ios17": "iOS 17.6.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 50 rows",
            "hc_ios26": "iOS 26.5.2 | 8 rows",
            "iphone11_ios17": "iOS 17.3 | 111 rows",
            "iphone12_ios18": "iOS 18.7 | 26 rows",
            "iphone14plus_ios18": "iOS 18.0 | 4 rows",
            "otto_ios17": "iOS 17.5.1 | 101 rows",
        }
    },
    "routinedCloudVisits": {
        "name": "Routined Learned Visits (Cloud-V2.sqlite)",
        "description": "Rows of ZRTLEARNEDVISITMO in the routined Cloud-V2.sqlite with entry, exit, "
                       "creation and expiration times, coordinates, uncertainty and altitude, joined "
                       "to the learned place, its map item name and category, its address, and the "
                       "device record named by ZDEVICE.",
        "author": "Heather Charpentier, Claude",
        "creation_date": "2026-10-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Times are Cocoa (Core Data) seconds converted to UTC. The place, map item, "
                 "address and device are left-joined, so a visit with no matching row still "
                 "appears with those columns empty. The Device columns report the ZRTDEVICEMO row "
                 "the visit's ZDEVICE points to, as stored; this artifact does not establish which "
                 "device recorded a visit. Observed on the images in sample_data: on dexter_ios18, "
                 "felix_ios17, otto_ios17 and hc_ios26 the visits point to more than one device "
                 "row, with Device Class iPad on dexter_ios18 and Mac14,12 on felix_ios17; Device "
                 "Name and Custom Label held no value on any of the eight images. Many rows repeat a visit "
                 "that Significant Locations Visits (routined) reports from "
                 "ZRTLEARNEDLOCATIONOFINTERESTVISITMO: 12 of 12 rows on hc_ios18_7 and 45 of 70 on "
                 "felix_ios17 share an entry time with a row there. This artifact adds the place, "
                 "address and device joins and the rows with no such match. ZCONFIDENCE and "
                 "ZPLACECONFIDENCE are reported as stored. Not covered: the finer-granularity "
                 "map item fields. The trips that ZINBOUND and ZOUTBOUND name are in Routined "
                 "Learned Trips (Cloud-V2.sqlite).",
        "paths": ('*/Library/Caches/com.apple.routined/Cloud-V2.sqlite*',),
        "output_types": ["html", "tsv", "lava", "kml", "timeline"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 245 rows",
            "felix_ios17": "iOS 17.6.1 | 70 rows",
            "hc_ios18_7": "iOS 18.7.8 | 12 rows",
            "hc_ios26": "iOS 26.5.2 | 40 rows",
            "iphone11_ios17": "iOS 17.3 | 168 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 302 rows",
        }
    },
    "routinedCloudTrips": {
        "name": "Routined Learned Trips (Cloud-V2.sqlite)",
        "description": ("Rows of ZRTLEARNEDTRANSITIONMO in the routined Cloud-V2.sqlite: the start and end time "
                 "of each stored trip, the coordinates and uncertainty of the origin and destination "
                 "visits it names, the device record named by ZDEVICE, and whether Local.sqlite holds a "
                 "trip for the same time."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-24",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Times are Cocoa (Core Data) seconds converted to UTC. The origin and destination columns"
                 " come from the ZRTLEARNEDVISITMO rows that ZORIGIN and ZDESTINATION name. They are blank"
                 " when the trip names no such visit, as on 372 (origin) and 301 (destination) of the "
                 "2,438 rows on the images in sample_data. On all the others the trip starts at the stored"
                 " exit time of its origin visit and ends at the stored entry time of its destination "
                 "visit. Many of these trips are also in Apple Maps Trips (routined), whose rows came from"
                 " Local.sqlite on these images, so the two row counts must not be added. Trip in "
                 "Local.sqlite compares the stored times with that store: Same start and end means a trip "
                 "there has exactly the same two times (1,393 rows), Overlaps in time means a trip there "
                 "covers part of the same time (800 rows, 624 of them with the same start or the same "
                 "end), and No means neither (245 rows). A trip there with no real start time counts as "
                 "overlapping only when its end falls within this trip. Ten of the No rows end before such"
                 " a trip ends, so an overlap is not ruled out. A trip with the same start and end can "
                 "show a different place there. On 180 of the 1,393 the origin or destination differs by "
                 "more than 1 metre, at most 744. On 18 the origin is blank here but shown there, and on 3"
                 " the destination. The column is blank when no readable Local.sqlite is beside "
                 "Cloud-V2.sqlite. The Device columns are blank on 31 rows that name no device record. "
                 "This report does not say which record is the phone examined, and it does not establish "
                 "which device recorded a trip. A visit or device record that cannot be read also leaves "
                 "its columns blank, and the log says so. The trips of a Watch, a Mac or another iPhone "
                 "can be here, so a row does not by itself show that this phone moved. A match in "
                 "Local.sqlite does not show it either: on otto_ios17 the 152 trips with the same start "
                 "and end name two device records (129 and 23). 278 rows on five images overlap in time "
                 "with a row of another device record, so the row count is not a count of journeys. Four "
                 "trips, three on dexter_ios18 and one on wilkerson_iphone16_ios26, are stored twice with "
                 "the same identifier, once without a device, and both rows are shown. "
                 "ZPREDOMINANTMOTIONACTIVITYTYPE is shown as stored, and what its values mean is not "
                 "established. The unit of the uncertainty values is not established here."),
        "paths": ('*/Library/Caches/com.apple.routined/Cloud-V2.sqlite*',
                  '*/Library/Caches/com.apple.routined/Local.sqlite*'),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 495 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 14 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 306 rows",
            "falken_ios26": "iOS 26.2.1 | 10 rows",
            "felix23_ios16": "iOS 16.5 | 33 rows",
            "felix_ios17": "iOS 17.6.1 | 69 rows",
            "fsfull002_ios17": "iOS 17.1 | 32 rows",
            "hc_ios17_2": "iOS 17.2.1 | 82 rows",
            "hc_ios18_7": "iOS 18.7.8 | 14 rows",
            "hc_ios26": "iOS 26.5.2 | 41 rows",
            "hickman_ios13": "iOS 13.3.1 | 25 rows",
            "hickman_ios14": "iOS 14.3 | 164 rows",
            "hickman_ios15": "iOS 15.3.1 | 120 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 115 rows",
            "iphone11_ios17": "iOS 17.3 | 189 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 23 rows",
            "jess_ios15": "iOS 15.0.2 | 9 rows",
            "magnet_ios16": "iOS 16.1.1 | 28 rows",
            "otto_ios17": "iOS 17.5.1 | 383 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 284 rows",
        }
    }
}

import sqlite3
from pathlib import Path

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)


def _sqlite_sources(files_found):
    """The database files themselves, not their -wal / -shm / -journal sidecars."""
    return [str(f) for f in files_found if str(f).endswith('.sqlite')]


def _utc(cocoa):
    """Cocoa seconds to UTC; None for a missing or non-positive value."""
    return convert_cocoa_core_data_ts_to_utc(cocoa) if cocoa is not None and cocoa > 0 else None


@artifact_processor
def routinedCacheVisits(context):
    data_headers = (('Entry DateTime', 'datetime'), ('Exit DateTime', 'datetime'),
                    ('Detection DateTime', 'datetime'), ('Location DateTime', 'datetime'),
                    ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Uncertainty (as stored)', 'Confidence (as stored)',
                    'Data Point Count', 'Type (as stored)', 'Source (as stored)')
    data_list = []
    sources = _sqlite_sources(context.get_files_found())
    for db in sources:
        if not does_table_exist_in_db(db, 'ZRTVISITMO'):
            continue
        rows = get_sqlite_db_records(db, null_absent_columns(db, '''
            SELECT ZENTRYDATE, ZEXITDATE, ZDETECTIONDATE, ZLOCATIONDATE,
                   ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, ZLOCATIONUNCERTAINTY, ZCONFIDENCE,
                   ZDATAPOINTCOUNT, ZTYPE, ZSOURCE
            FROM ZRTVISITMO
            ORDER BY ZENTRYDATE
        '''))
        for r in rows:
            data_list.append((_utc(r[0]), _utc(r[1]), _utc(r[2]), _utc(r[3]),
                              r[4], r[5], r[6], r[7], r[8], r[9], r[10]))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def routinedCloudVisits(context):
    data_headers = (('Entry DateTime', 'datetime'), ('Exit DateTime', 'datetime'),
                    ('Created DateTime', 'datetime'), ('Expiration DateTime', 'datetime'),
                    ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Uncertainty (as stored)', 'Altitude (as stored)',
                    'Place Name', 'Place Category', 'Custom Label', 'Street', 'City', 'State',
                    'Postal Code', 'Country', 'Device Class (as stored)', 'Device Model (as stored)',
                    'Device Name',
                    'Confidence (as stored)', 'Place Confidence (as stored)')
    data_list = []
    sources = _sqlite_sources(context.get_files_found())
    for db in sources:
        if not does_table_exist_in_db(db, 'ZRTLEARNEDVISITMO'):
            continue
        rows = get_sqlite_db_records(db, null_absent_columns(db, '''
            SELECT V.ZENTRYDATE, V.ZEXITDATE, V.ZCREATIONDATE, V.ZEXPIRATIONDATE,
                   V.ZLOCATIONLATITUDE, V.ZLOCATIONLONGITUDE, V.ZLOCATIONUNCERTAINTY,
                   V.ZLOCATIONALTITUDE,
                   M.ZNAME, M.ZCATEGORY, P.ZCUSTOMLABEL,
                   TRIM(COALESCE(A.ZSUBTHOROUGHFARE, '') || ' ' || COALESCE(A.ZTHOROUGHFARE, '')),
                   A.ZLOCALITY, A.ZADMINISTRATIVEAREA, A.ZPOSTALCODE, A.ZCOUNTRY,
                   D.ZDEVICECLASS, D.ZDEVICEMODEL, D.ZDEVICENAME,
                   V.ZCONFIDENCE, V.ZPLACECONFIDENCE
            FROM ZRTLEARNEDVISITMO V
            LEFT JOIN ZRTLEARNEDPLACEMO P ON P.Z_PK = V.ZPLACE
            LEFT JOIN ZRTMAPITEMMO M ON M.Z_PK = P.ZMAPITEM
            LEFT JOIN ZRTADDRESSMO A ON A.ZMAPITEM = M.Z_PK
            LEFT JOIN ZRTDEVICEMO D ON D.Z_PK = V.ZDEVICE
            ORDER BY V.ZENTRYDATE
        '''))
        for r in rows:
            street = r[11] or None
            data_list.append((_utc(r[0]), _utc(r[1]), _utc(r[2]), _utc(r[3]),
                              r[4], r[5], r[6], r[7], r[8], r[9], r[10], street,
                              r[12], r[13], r[14], r[15], r[16], r[17], r[18], r[19], r[20]))
    return data_headers, data_list, '\n'.join(sources)


def _local_trips(cloud_db, sources):
    """Stored (start, end) of each trip in the Local.sqlite beside this store; None if it cannot be read."""
    table = 'ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO'
    beside = Path(cloud_db).with_name('Local.sqlite')
    local = next((db for db in sources if Path(db) == beside), None)
    if not local or not does_table_exist_in_db(local, table):
        return None
    try:
        # The outer join gives one row of NULLs for an empty table, so no row at all means a failed query.
        rows = [tuple(r) for r in get_sqlite_db_records(
            local, f'SELECT ZSTARTDATE, ZSTOPDATE FROM (SELECT 1) LEFT JOIN {table}')]
    except sqlite3.DatabaseError as ex:
        logfunc(f'The trips of Local.sqlite could not be read in full, so Trip in Local.sqlite is blank: {ex}')
        return None
    return [row for row in rows if None not in row] if rows else None


def _match_in_local(start, end, local_trips):
    """What Local.sqlite holds for this time, comparing the stored values unrounded."""
    if local_trips is None or start is None or end is None:
        return None
    if (start, end) in local_trips:
        return 'Same start and end'
    for local_start, local_end in local_trips:
        # A negative start is a placeholder, so only the end of that trip can be compared.
        begins_in_time = local_start < end if local_start >= 0 else local_end <= end
        if begins_in_time and start < local_end:
            return 'Overlaps in time'
    return 'No'


def _by_key(cloud_db, query, records):
    """Rows of a table that trips point to, by Z_PK. Read on its own, so a missing or damaged one costs no trip."""
    found = {}
    try:
        for row in get_sqlite_db_records(cloud_db, null_absent_columns(cloud_db, query)):
            found[row[0]] = tuple(row)[1:]
    except sqlite3.DatabaseError as ex:
        logfunc(f'The {records} records of Cloud-V2.sqlite could not be read in full, '
                f'so some trips can lack them: {ex}')
    return found


@artifact_processor
def routinedCloudTrips(context):
    data_headers = (('Start DateTime', 'datetime'), ('End DateTime', 'datetime'),
                    ('Origin Latitude', 'latitude'), ('Origin Longitude', 'longitude'), ('Origin Uncertainty', 'number'),
                    ('Destination Latitude', 'latitude'), ('Destination Longitude', 'longitude'), ('Destination Uncertainty', 'number'),
                    'ZPREDOMINANTMOTIONACTIVITYTYPE', 'Trip in Local.sqlite',
                    'Device Class (as stored)', 'Device Model (as stored)')
    data_list = []
    sources = _sqlite_sources(context.get_files_found())
    for db in sources:
        if Path(db).name != 'Cloud-V2.sqlite' or not does_table_exist_in_db(db, 'ZRTLEARNEDTRANSITIONMO'):
            continue
        local_trips = _local_trips(db, sources)
        visits = _by_key(db, '''SELECT Z_PK, ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, ZLOCATIONUNCERTAINTY
                                FROM ZRTLEARNEDVISITMO''', 'visit')
        devices = _by_key(db, 'SELECT Z_PK, ZDEVICECLASS, ZDEVICEMODEL FROM ZRTDEVICEMO', 'device')
        rows = get_sqlite_db_records(db, null_absent_columns(db, '''
            SELECT ZSTARTDATE, ZSTOPDATE, ZORIGIN, ZDESTINATION, ZDEVICE, ZPREDOMINANTMOTIONACTIVITYTYPE
            FROM ZRTLEARNEDTRANSITIONMO
            ORDER BY ZSTARTDATE
        '''))
        for start, end, origin, destination, device, motion in rows:
            data_list.append((_utc(start), _utc(end), *visits.get(origin, (None,) * 3),
                              *visits.get(destination, (None,) * 3), motion,
                              _match_in_local(start, end, local_trips), *devices.get(device, (None,) * 2)))
    return data_headers, data_list, '\n'.join(sources)
