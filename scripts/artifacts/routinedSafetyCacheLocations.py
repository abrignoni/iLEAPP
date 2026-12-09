__artifacts_v2__ = {
    "routinedSafetyCacheLocations": {
        "name": "Routined SafetyCache Initiator Locations (SafetyCache.sqlite)",
        "description": "Rows of ZSMINITIATORLOCATIONMO in the routined SafetyCache.sqlite: the "
                       "time, coordinates, altitude and uncertainty of each stored location, with "
                       "the row's identifier.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "The table belongs to the SMInitiatorLocationMO entity of the store's Core Data "
                 "model, which sits with the other SM-prefixed entities in the same file; what "
                 "makes iOS write a row was not established. Date is ZDATE, Cocoa (Core Data) "
                 "seconds converted to UTC. On hc_ios18_7 (3 of 3 rows), hc_ios26 (6 of 7) and "
                 "hc_ios17_2 (12 of 13 rows inside the cache's time span), a row matched a fix in "
                 "routined's own location cache (ZRTCLLOCATIONMO in Cache.sqlite) with the same "
                 "coordinates within 5 seconds, and on those rows Altitude, Horizontal Uncertainty "
                 "(ZHUNC) and Vertical Uncertainty (ZVUNC) equalled a matching fix's altitude, "
                 "horizontal accuracy and vertical accuracy, so those rows are locations of the "
                 "device itself. On otto_ios17 2,468 of 2,477 rows and on felix_ios17 52 of 54 "
                 "were older than anything in that cache, so this table can hold locations older "
                 "than anything in the cache. Uncertainty values are as stored; their unit was not "
                 "established. On the images checked, every row with Vertical Uncertainty -1 had "
                 "Altitude 0; whether that marks an altitude that was not available was not "
                 "established. Identifier is ZIDENTIFIER, a 16-byte value shown as a UUID; it was "
                 "different on every row of the images checked, so it does not group rows. On five "
                 "of the public images checked the store's persistent history (ACHANGE) records "
                 "deletions of these rows, so the table is not a full history; the deletion "
                 "records held no coordinates on the images checked and are not read. The other SM "
                 "tables (session configurations, session manager, monitor and destination "
                 "states, ZSMLOCATIONMO and others) are not read. Of the 15 public images with the "
                 "file, each held one row in ZSMSESSIONMANAGERSTATUSMO and only otto_ios17 held "
                 "rows in any other of them. Also mapped on private samples.",
        "paths": ('*/Library/Caches/com.apple.routined/SafetyCache.sqlite*',),
        "output_types": ["html", "tsv", "lava", "kml", "timeline"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 2477 rows",
            "felix_ios17": "iOS 17.6.1 | 54 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 20 rows",
            "hc_ios17_2": "iOS 17.2.1 | 14 rows",
            "iphone11_ios17": "iOS 17.3 | 13 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 12 rows",
            "fsfull002_ios17": "iOS 17.1 | 8 rows",
            "hc_ios26": "iOS 26.5.2 | 7 rows",
            "iphone14plus_ios18": "iOS 18.0 | 6 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "hc_ios27": "iOS 27.2 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows (no file matched)",
        },
    }
}

import uuid

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc)

_QUERY = '''
SELECT ZDATE, ZLATITUDE, ZLONGITUDE, ZALTITUDE, ZHUNC, ZVUNC, ZIDENTIFIER
FROM ZSMINITIATORLOCATIONMO
ORDER BY ZDATE
'''


def _utc(cocoa):
    return convert_cocoa_core_data_ts_to_utc(cocoa) if cocoa is not None and cocoa > 0 else None


def _identifier(value):
    if isinstance(value, bytes) and len(value) == 16:
        return str(uuid.UUID(bytes=value)).upper()
    if isinstance(value, bytes):
        return value.hex()
    return '' if value is None else str(value)


@artifact_processor
def routinedSafetyCacheLocations(context):
    data_list, sources = [], []
    for path in sorted(context.get_files_found(), key=str):
        if not str(path).endswith('SafetyCache.sqlite'):
            continue
        if not does_table_exist_in_db(path, 'ZSMINITIATORLOCATIONMO'):
            logfunc(f'SafetyCache: no ZSMINITIATORLOCATIONMO in {context.get_relative_path(path)}')
            continue
        sources.append(str(path))
        for row in get_sqlite_db_records(path, _QUERY):
            data_list.append((_utc(row[0]), row[1], row[2], row[3], row[4], row[5],
                              _identifier(row[6])))
    headers = (('Date', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
               ('Altitude', 'number'), ('Horizontal Uncertainty', 'number'),
               ('Vertical Uncertainty', 'number'), 'Identifier')
    return headers, data_list, '\n'.join(sources)
