""" atxDatastore """
__artifacts_v2__ = {
    "atx_datastore": {
        "name": "iOS ATXDatastore",
        "description": (
            "Rows of the alog table in _ATXDataStore.db that have a matching alogAction row, with "
            "their action type and app. Latitude and Longitude are those of the routined learned location "
            "of interest (Local.sqlite) whose identifier equals the row's location value. They are "
            "the coordinates of a learned place, not a position fix at Timestamp, and are blank "
            "when none matches."),
        "author": "@magpol, Claude",
        "creation_date": "2023-10-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Do not read a row, or its KML point, as the device being at those coordinates at "
                 "Timestamp. The coordinates are those stored for a learned place. In iOS 18.2 code the "
                 "location is the learned place that the system's location manager returns as current when"
                 " the row is written, and Timestamp is the start date of the logged event, which is "
                 "earlier. On the sample_data images 130 of the 1,205 rows with coordinates were written "
                 "more than 5 minutes after Timestamp (creationDateInMilliseconds, which is not reported)."
                 " Timestamp falls in a visit recorded in Local.sqlite for 821 of the 1,205. Location and "
                 "Previous Location are 16-byte identifiers in hex. When Local.sqlite was read in full, a "
                 "Location with no coordinates has no match in it. Previous Location is not looked up. "
                 "When Local.sqlite is missing or cannot be read, as on ctf2020_ios12, the rows are "
                 "reported without coordinates. If only part of it can be read, the places read are used "
                 "and the log says so. Bundle ID is the name stored in alogBundleId for the row's app "
                 "number, the join iOS 18.2 code makes. It is blank when the number has no entry or the "
                 "table cannot be read. The geohash, coarseGeohash and motionType values are not reported "
                 "and their encoding is not established. Rows that match in every column except ID are "
                 "separate records. Reference for the code: a third-party decompile of iOS 18.2. Learned "
                 "place: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AppPredictionInternal.framework/ATXPredictionContextBuilder.m#L148-L180"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AppPredictionInternal.framework/ATXAppIntentMonitor.m#L1250-L1267."
                 " Timestamp: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AppPredictionInternal.framework/ATXAppIntentMonitor.m#L1487-L1489."
                 " Values as written: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AppPredictionInternal.framework/ATXDataStore.m#L3236-L3296."
                 " App: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AppPredictionInternal.framework/ATXDataStore.m#L3655."),
        "paths": (
            '*DuetExpertCenter/_ATXDataStore.db*', 
            '*routined/Local.sqlite*'
        ),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 172 rows",
            "dexter_ios18": "iOS 18.3.2 | 224 rows",
            "felix_ios17": "iOS 17.6.1 | 8 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 61 rows",
            "iphone11_ios17": "iOS 17.3 | 137 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 26 rows",
            "otto_ios17": "iOS 17.5.1 | 440 rows",
            "abe_ios16": "iOS 16.5 | 578 rows",
            "felix23_ios16": "iOS 16.5 | 69 rows",
            "hickman_ios13": "iOS 13.3.1 | 161 rows",
            "hickman_ios14": "iOS 14.3 | 72 rows",
            "jess_ios15": "iOS 15.0.2 | 167 rows",
            "magnet_ios16": "iOS 16.1.1 | 86 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 132 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 20 rows",
            "falken_ios26": "iOS 26.2.1 | 90 rows",
            "hc_ios17_2": "iOS 17.2.1 | 30 rows",
            "hc_ios26": "iOS 26.5.2 | 49 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 93 rows",
            "hickman_ios15": "iOS 15.3.1 | 176 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 96 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 30 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 100 rows",
        }
    }
}

import sqlite3

from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    does_table_exist_in_db,
    get_sqlite_db_records,
    logfunc,
)


def _learned_places(localdb):
    """{identifier: [(latitude, longitude), ...]} for the learned places that can be read.

    Read apart from the alog rows, so that damage in Local.sqlite costs coordinates and not rows.
    """
    places = {}
    try:
        for row in get_sqlite_db_records(localdb, '''
                SELECT ZIDENTIFIER, ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE
                FROM ZRTLEARNEDLOCATIONOFINTERESTMO
                WHERE ZIDENTIFIER IS NOT NULL'''):
            places.setdefault(row[0], []).append((row[1], row[2]))
    except sqlite3.DatabaseError as error:
        logfunc(f'ATXDatastore: Local.sqlite could not be read in full ({error}). Coordinates come '
                f'from the {len(places)} learned places read before the error')
    return places


def _bundle_ids(atxdb):
    """{number: bundle id}, read apart from the alog rows so that damage here costs names and not rows."""
    names = {}
    try:
        for row in get_sqlite_db_records(atxdb, 'SELECT id, bundleId FROM alogBundleId'):
            names[row[0]] = row[1]
    except sqlite3.DatabaseError as error:
        logfunc(f'ATXDatastore: alogBundleId could not be read in full ({error}), so Bundle ID can be blank')
    return names


@artifact_processor
def atx_datastore(context):
    """ see artifact description """
    data_list = []
    data_headers = (
        ('Timestamp', 'datetime'),
        ('AppSessionStartDate', 'datetime'),
        ('AppSessionEndDate', 'datetime'),
        'Bundle ID',
        'Type',
        'Latitude',
        'Longitude',
        'Location',
        'Previous Location',
        'ID'
    )

    atxdb = ''
    localdb = ''

    for file_found in context.get_files_found():
        file_name = str(file_found)
        if file_name.endswith('_ATXDataStore.db'):
            atxdb = str(file_found)
        elif file_name.endswith('Local.sqlite'):
            localdb = str(file_found)

    if not atxdb:
        logfunc('Required database not found: ATXDataStore')
        return data_headers, data_list, ''

    if localdb and does_table_exist_in_db(localdb, 'ZRTLEARNEDLOCATIONOFINTERESTMO'):
        sources = (atxdb, localdb)
        places = _learned_places(localdb)
    else:
        logfunc('ATXDatastore: no readable learned locations in Local.sqlite, so Latitude and Longitude are blank')
        sources = (atxdb,)
        places = {}

    query = '''
    SELECT
        alog.id AS Id,
        alog.bundleId AS app,
        alogAction.actionType AS ptype,
        alog.date AS date,
        alog.appSessionStartDate AS appSessionStartDate,
        alog.appSessionEndDate AS appSessionEndDate,
        alog.location AS place,
        hex(alog.location) AS location,
        hex(alog.prevLocation) AS prevLocation
    FROM alog
    INNER JOIN alogAction ON alogAction.id = alog.actionType
    '''

    bundle_ids = _bundle_ids(atxdb)
    all_rows = get_sqlite_db_records(atxdb, query)

    for row in all_rows:
        timestamp = convert_cocoa_core_data_ts_to_utc(row['date']) if row['date'] is not None else ''
        startdate = convert_cocoa_core_data_ts_to_utc(row['appSessionStartDate']) \
            if row['appSessionStartDate'] is not None else ''
        enddate = convert_cocoa_core_data_ts_to_utc(row['appSessionEndDate']) \
            if row['appSessionEndDate'] is not None else ''
        for latitude, longitude in places.get(row['place'], [(None, None)]):
            data_list.append((timestamp, startdate, enddate, bundle_ids.get(row['app'], ''), row['ptype'],
                              latitude, longitude, row['location'], row['prevLocation'], row['Id']))

    return data_headers, data_list, '\n'.join(sources)
