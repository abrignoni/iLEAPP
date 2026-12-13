__artifacts_v2__ = {
    "wisServingCells": {
        "name": "Cellular Insights - Serving Cells",
        "description": "Cellular cells recorded by wirelessinsightsd in FederatedMobility.sqlite, with the time each "
                       "was last seen, its network codes, area code, cell ID and radio technology",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            "Read from FederatedMobility.sqlite under /private/var/wireless/wirelessinsightsd, a Core Data store written "
            "by the wirelessinsightsd daemon. No Apple documentation of it was found. Entity and attribute names come "
            "from the store's own model, WISFederatedMobility.momd/FederatedMobility.mom in WirelessInsights.framework "
            "(read from the wilkerson_iphone16_ios26 image); its entity hashes equal those recorded in the "
            "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 stores. The dexter_ios18 store was written by an older "
            "version of the model; the entities reported from it are unchanged. Fields are reported as stored, except "
            "that a coordinate pair of 0, 0 is left blank with its accuracy; a field's meaning beyond its name is not "
            "established unless stated here. Times are Core Data (Cocoa) timestamps shown in UTC; read that way, none "
            "fell after the acquisition date of hill_iphone15pro_ios26 (2026-10-20) or wilkerson_iphone16_ios26 "
            "(2026-10-16). The write-ahead log changes the rows and is read: on dexter_ios18, 28 serving cells, 5 "
            "locations of interest and 11 out-of-service areas exist only with it applied. Rows present only in the main "
            "file there (49, 7 and 15), which the log removes, are not reported. One row per ServingCell record. Last "
            "Seen is lastSeen. MCC, MNC, TAC or LAC (tacOrLac) and Cell ID (cellID) are stored as integers, so an MNC "
            "with a leading zero has lost it. Radio Access Technology is stored as text of the form "
            "kCTCellMonitorRadioAccessTechnologyLTE, and held that value on every row of hill_iphone15pro_ios26. Band "
            "Info, Bandwidth and Deployment Type are reported as stored; their units and codes are not established. Seen "
            "Count held 0, 1 or 2. Subscription ID held 0 on every row of the three images. It is kept because on a device with two SIMs it may separate their rows; that case was not exercised. Not reported: pci (empty on "
            "every row of the three images). Not reported from the same store: TSPrediction (the daemon's own "
            "predictions), TSAnomalyTag (integer tags derived from events), Configuration (the daemon's settings, quoted "
            "in these notes where they bear on a field), CongestionOccurrence, CongestionPrevCell, and CellMapNode and "
            "CellMapEdge (empty on hill_iphone15pro_ios26 and wilkerson_iphone16_ios26, absent from dexter_ios18). "
            "persistent.db and the metric logs in the same folder are not read."
        ),
        "paths": ('*/wireless/wirelessinsightsd/FederatedMobility.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "radio",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 107 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 12 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 80 rows",
        },
    },
    "wisLocationsOfInterest": {
        "name": "Cellular Insights - Locations of Interest",
        "description": "Locations kept by wirelessinsightsd in FederatedMobility.sqlite, with coordinates, accuracy "
                       "and the time each was last seen",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            "Read from FederatedMobility.sqlite under /private/var/wireless/wirelessinsightsd, a Core Data store written "
            "by the wirelessinsightsd daemon. No Apple documentation of it was found. Entity and attribute names come "
            "from the store's own model, WISFederatedMobility.momd/FederatedMobility.mom in WirelessInsights.framework "
            "(read from the wilkerson_iphone16_ios26 image); its entity hashes equal those recorded in the "
            "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 stores. The dexter_ios18 store was written by an older "
            "version of the model; the entities reported from it are unchanged. Fields are reported as stored, except "
            "that a coordinate pair of 0, 0 is left blank with its accuracy; a field's meaning beyond its name is not "
            "established unless stated here. Times are Core Data (Cocoa) timestamps shown in UTC; read that way, none "
            "fell after the acquisition date of hill_iphone15pro_ios26 (2026-10-20) or wilkerson_iphone16_ios26 "
            "(2026-10-16). The write-ahead log changes the rows and is read: on dexter_ios18, 28 serving cells, 5 "
            "locations of interest and 11 out-of-service areas exist only with it applied. Rows present only in the main "
            "file there (49, 7 and 15), which the log removes, are not reported. One row per LocationOfInterest record: "
            "lastSeen, latitude, longitude and accuracy as stored. The unit of Accuracy is not established, nor is what "
            "makes a location one of interest. The daemon's strings include a log line saying it resets this database "
            "when CoreRoutine reports that significant locations were deleted. One row each on hill_iphone15pro_ios26 and "
            "wilkerson_iphone16_ios26 held latitude 0, longitude 0 and accuracy 0; Latitude, Longitude and Accuracy are "
            "left blank on those rows. On wilkerson_iphone16_ios26 these rows reach back to 2026-07-08, while its other "
            "tables start on 2026-09-23. Cellular Insights - Out of Service Areas shows the locations linked to each "
            "area. Not reported: seenCount (0 on every row of the three images)."
        ),
        "paths": ('*/wireless/wirelessinsightsd/FederatedMobility.sqlite*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 14 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 8 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 15 rows",
        },
    },
    "wisOutOfServiceAreas": {
        "name": "Cellular Insights - Out of Service Areas",
        "description": "Out-of-service areas recorded by wirelessinsightsd in FederatedMobility.sqlite: each area's "
                       "last seen time, its stored durations, entry and exit coordinates, the cells linked as "
                       "previous and next, and the locations of interest linked to it",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            "Read from FederatedMobility.sqlite under /private/var/wireless/wirelessinsightsd, a Core Data store written "
            "by the wirelessinsightsd daemon. No Apple documentation of it was found. Entity and attribute names come "
            "from the store's own model, WISFederatedMobility.momd/FederatedMobility.mom in WirelessInsights.framework "
            "(read from the wilkerson_iphone16_ios26 image); its entity hashes equal those recorded in the "
            "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 stores. The dexter_ios18 store was written by an older "
            "version of the model; the entities reported from it are unchanged. Fields are reported as stored, except "
            "that a coordinate pair of 0, 0 is left blank with its accuracy; a field's meaning beyond its name is not "
            "established unless stated here. Times are Core Data (Cocoa) timestamps shown in UTC; read that way, none "
            "fell after the acquisition date of hill_iphone15pro_ios26 (2026-10-20) or wilkerson_iphone16_ios26 "
            "(2026-10-16). The write-ahead log changes the rows and is read: on dexter_ios18, 28 serving cells, 5 "
            "locations of interest and 11 out-of-service areas exist only with it applied. Rows present only in the main "
            "file there (49, 7 and 15), which the log removes, are not reported. One row per OutOfServiceArea. Last Seen "
            "is lastSeen. Each area links to OutOfServiceDuration records, each holding a timestamp and a value named "
            "seconds. Occurrences lists them all, newest first, and Duration at Last Seen is the one whose timestamp "
            "equals Last Seen. On the three images every area had one duration record, its timestamp equal to Last Seen, "
            "and Seen Count held 1 on every row; it is kept because an area can hold several occurrences, where the count can differ. Whether a timestamp marks the start or the end of the outage is not "
            "established. The store's settings include FMOOSMinOOSAreaDurationSeconds = 10 on all three, and the shortest "
            "duration was 10 (wilkerson_iphone16_ios26), 11 (dexter_ios18) and 62 (hill_iphone15pro_ios26), which fits "
            "seconds. An area with several duration records stores its coordinates, cells, visits and Time of Day once, "
            "and which occurrence they describe is not established; that case was not exercised on the corpora in "
            "sample_data. Entry and exit coordinates and accuracies are reported as stored, except that a pair of 0, 0 is "
            "left blank with its accuracy; no row on the three images held one. Entry Latitude, Entry Longitude and Entry "
            "Accuracy were identical to Exit Latitude, Exit Longitude and Exit Accuracy on 23 of 36 rows (dexter_ios18), "
            "on all 4 rows of hill_iphone15pro_ios26 and on 21 of 24 (wilkerson_iphone16_ios26). Previous Cells and Next "
            "Cells are the ServingCell records linked through the prevCells and nextCells relationships, written here as "
            "MCC.MNC.TAC or LAC.Cell ID, one per line. The model marks prevCells as ordered, and Previous Cells follows "
            "the stored order. No area had more than 3 previous cells, and the settings include FMOOSPrevCellsInDatabase "
            "= 3. Previous, Current and Next Visit Location are the latitude and longitude of the LocationOfInterest "
            "records linked through prevVisit, curVisit and nextVisit. A location is blank when no record is linked or "
            "the linked record holds 0, 0. Current Visit Location had no link on 21 of 36 rows of dexter_ios18 and 9 of "
            "24 of wilkerson_iphone16_ios26. Previous Visit Location had no value on any of the 4 rows of "
            "hill_iphone15pro_ios26, each linked to a 0, 0 record. A 0, 0 record was also linked as Next Visit Location "
            "on 3 of 4 rows of hill_iphone15pro_ios26, and as Previous Visit Location on 5 of 24 and Current Visit "
            "Location on 1 of 24 rows of wilkerson_iphone16_ios26. Time of Day is timeOfDay as stored; on "
            "every row of the three images it equalled the minute of the day of Last Seen in UTC. Subscription ID held 0 "
            "on every row of the three images. It is kept because on a device with two SIMs it may separate their rows; that case was not exercised."
        ),
        "paths": ('*/wireless/wirelessinsightsd/FederatedMobility.sqlite*',),
        "output_types": "standard",
        "multiline_columns": ('Previous Cells', 'Next Cells', 'Occurrences (UTC Timestamp | Seconds)'),
        "artifact_icon": "wifi-off",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 36 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 4 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 24 rows",
        },
    },
    "wisAnomalyEvents": {
        "name": "Cellular Insights - Anomaly Events",
        "description": "Events linked to the cellular anomalies recorded by wirelessinsightsd in "
                       "FederatedMobility.sqlite, with each event's anomaly: cell changes, signal bar changes, and "
                       "visit starts and ends with coordinates",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            "Read from FederatedMobility.sqlite under /private/var/wireless/wirelessinsightsd, a Core Data store written "
            "by the wirelessinsightsd daemon. No Apple documentation of it was found. Entity and attribute names come "
            "from the store's own model, WISFederatedMobility.momd/FederatedMobility.mom in WirelessInsights.framework "
            "(read from the wilkerson_iphone16_ios26 image); its entity hashes equal those recorded in the "
            "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 stores. The dexter_ios18 store was written by an older "
            "version of the model; the entities reported from it are unchanged. Fields are reported as stored, except "
            "that a coordinate pair of 0, 0 is left blank with its accuracy; a field's meaning beyond its name is not "
            "established unless stated here. Times are Core Data (Cocoa) timestamps shown in UTC; read that way, none "
            "fell after the acquisition date of hill_iphone15pro_ios26 (2026-10-20) or wilkerson_iphone16_ios26 "
            "(2026-10-16). The write-ahead log changes the rows and is read: on dexter_ios18, 28 serving cells, 5 "
            "locations of interest and 11 out-of-service areas exist only with it applied. Rows present only in the main "
            "file there (49, 7 and 15), which the log removes, are not reported. One row per TSEvent, with the TSAnomaly "
            "it belongs to (eventOf); an anomaly with no events gets one row with the event columns blank (1 of 195 "
            "anomalies on hill_iphone15pro_ios26, none on wilkerson_iphone16_ios26). Event is the row's entity, read from "
            "the store's entity table (TSEventCellChanged, TSEventSignalStrengthChanged, TSEventVisitStarted or "
            "TSEventVisitEnded) and shown without the TSEvent prefix: Cell Changed, Signal Strength Changed, Visit "
            "Started or Visit Ended. An event has no stored time of its own, so each row carries Anomaly Start "
            "(startTime) and Seconds Before Anomaly (timeUntilAnomaly as stored). Those values ran from 0 to 1799 and the "
            "store's settings include FMTSWindowSizeInDatabaseSeconds = 1800, which fits seconds; no event time is "
            "computed here, and the artifact writes no KML, because a point there would carry the anomaly's start time. "
            "Anomaly Duration is duration: the shortest was 5 on both images and the settings include "
            "FMTSAnomalyStoringMinDurationSeconds = 5, which fits seconds. Anomaly Type is stored as 1, 2 or 3. The "
            "daemon has classes named FMTSAnomalyOutOfService, FMTSAnomalyLowSignalStrength and FMTSAnomalyCongestion, "
            "but which number is which is not established. From Cell and To Cell (fromCellGCI and toCellGCI) are stored "
            "as four numbers joined with dots. Of these values, 1,082 of 9,906 on wilkerson_iphone16_ios26 and 70 of "
            "5,346 on hill_iphone15pro_ios26 (75 of 938 and 10 of 361 distinct identifiers) equal a ServingCell record's "
            "MCC, MNC, TAC or LAC and Cell ID joined in that order; the others match no ServingCell record. From Bars and "
            "To Bars are fromBars and toBars, 0 to 5, on Signal Strength Changed rows. Latitude, Longitude and Accuracy "
            "are on Visit Started and Visit Ended rows (stored in the latitude1, longitude1 and accuracy1 columns for "
            "Visit Started). A visit row holding 0, 0 is left blank with its accuracy: 57 of 94 visit rows on "
            "hill_iphone15pro_ios26 and 19 of 69 on wilkerson_iphone16_ios26. Home PLMN held 310.260 on every row of both "
            "images; it is kept to compare the home networks recorded for anomalies, and whether it distinguishes SIMs is not established. dexter_ios18 has no anomalies, and its event table lacks the cell, bars and coordinate columns. Not "
            "reported: the event's type (one value per entity on both images) and details (empty on every row of both)."
        ),
        "paths": ('*/wireless/wirelessinsightsd/FederatedMobility.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 8252 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 8324 rows",
        },
    },
    "wisCongestionCells": {
        "name": "Cellular Insights - Congestion Cells",
        "description": "Cells recorded by wirelessinsightsd in FederatedMobility.sqlite around cellular congestion, "
                       "with the time each was last seen, its cell identifier, radio technology and signal "
                       "measurements",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": (
            "Read from FederatedMobility.sqlite under /private/var/wireless/wirelessinsightsd, a Core Data store written "
            "by the wirelessinsightsd daemon. No Apple documentation of it was found. Entity and attribute names come "
            "from the store's own model, WISFederatedMobility.momd/FederatedMobility.mom in WirelessInsights.framework "
            "(read from the wilkerson_iphone16_ios26 image); its entity hashes equal those recorded in the "
            "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 stores. The dexter_ios18 store was written by an older "
            "version of the model; the entities reported from it are unchanged. Fields are reported as stored, except "
            "that a coordinate pair of 0, 0 is left blank with its accuracy; a field's meaning beyond its name is not "
            "established unless stated here. Times are Core Data (Cocoa) timestamps shown in UTC; read that way, none "
            "fell after the acquisition date of hill_iphone15pro_ios26 (2026-10-20) or wilkerson_iphone16_ios26 "
            "(2026-10-16). The write-ahead log changes the rows and is read: on dexter_ios18, 28 serving cells, 5 "
            "locations of interest and 11 out-of-service areas exist only with it applied. Rows present only in the main "
            "file there (49, 7 and 15), which the log removes, are not reported. One row per CongestionCell, with the "
            "CongestionArea it belongs to. Role in Area is Bad Cell when the cell is linked through badCellOf and Good "
            "Cell when linked through goodCellOf, named after those relationships; what makes a cell good or bad is not "
            "established. Cell is gci as stored, four numbers joined with dots; 9 of 153 on wilkerson_iphone16_ios26 and "
            "0 of 50 on hill_iphone15pro_ios26 equal a ServingCell record read as in Cellular Insights - Anomaly Events. "
            "Radio Access Technology and RAT Type are as stored. RSRP, RSRQ, SINR, QoE Score and QoE Duration are as "
            "stored; their units are not established. Area Last Seen, Area Day of Week and Area Time of Day are the "
            "area's lastSeen, dayOfWeek and timeOfDay as stored. The daemon's strings include predicates selecting "
            "dayOfWeek 2 to 6 with timeOfDay 420 to 540 or 1020 to 1140, but the numbering is not established, and Area "
            "Time of Day equalled the minute of the day of Area Last Seen in UTC on no row. Subscription ID held 0 on "
            "every row of both images. It is kept because on a device with two SIMs it may separate their rows; that case was not exercised. Not reported: isSubway (0 on every row), psPref, mcc, mnc, the cell's and the "
            "area's seenCount, the area's subscriptionID, the data stall indicators and the bottleneck score counters. "
            "dexter_ios18 has no congestion rows."
        ),
        "paths": ('*/wireless/wirelessinsightsd/FederatedMobility.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "bar-chart-2",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 50 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 153 rows",
        },
    },
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, convert_cocoa_core_data_ts_to_utc, logfunc, \
    open_sqlite_db_readonly

EVENT_NAMES = {
    'TSEventCellChanged': 'Cell Changed',
    'TSEventSignalStrengthChanged': 'Signal Strength Changed',
    'TSEventVisitStarted': 'Visit Started',
    'TSEventVisitEnded': 'Visit Ended',
}


def _stores(context):
    return sorted({f for f in context.get_files_found()
                   if str(f).replace('\\', '/').endswith('/FederatedMobility.sqlite')})


def _utc(value):
    return convert_cocoa_core_data_ts_to_utc(value) if value else ''


def _utc_text(value):
    stamp = _utc(value)
    return stamp.strftime('%Y-%m-%d %H:%M:%S') if hasattr(stamp, 'strftime') else str(stamp)


def _columns(db, table):
    try:
        return {r[1].upper() for r in db.execute(f'PRAGMA table_info("{table}")')}
    except sqlite3.Error:
        return set()


def _col(cols, name):
    return name if name in cols else 'NULL'


def _entities(db):
    try:
        return {name: ent for ent, name in db.execute('SELECT Z_ENT, Z_NAME FROM Z_PRIMARYKEY')}
    except sqlite3.Error:
        return {}


def _rows(db, query, path):
    try:
        return db.execute(query).fetchall()
    except sqlite3.Error as ex:
        logfunc(f'wirelessInsightsFederatedMobility: query failed on {path}: {ex}')
        return []


def _cell_label(mcc, mnc, area, cell_id):
    if mcc is None and mnc is None and area is None and cell_id is None:
        return ''
    return '.'.join('' if v is None else str(v) for v in (mcc, mnc, area, cell_id))


def _location(lat, lon):
    if lat is None or lon is None or (lat == 0 and lon == 0):
        return None, None
    return lat, lon


def _open(path):
    db = open_sqlite_db_readonly(path)
    if db is None:
        logfunc(f'wirelessInsightsFederatedMobility: could not open {path}')
    return db


@artifact_processor
def wisServingCells(context):
    data_list = []
    sources = []
    for path in _stores(context):
        db = _open(path)
        if db is None:
            continue
        try:
            sources.append(path)
            if 'ZLASTSEEN' not in _columns(db, 'ZSERVINGCELL'):
                continue
            for row in _rows(db, '''
                    SELECT ZLASTSEEN, ZMCC, ZMNC, ZTACORLAC, ZCELLID, ZRADIOACCESSTECHNOLOGY, ZARFCNORUARFCN,
                           ZBANDINFO, ZBANDWIDTH, ZDEPLOYMENTTYPE, ZSUBSCRIPTIONID, ZSEENCOUNT
                    FROM ZSERVINGCELL ORDER BY ZLASTSEEN''', path):
                data_list.append((_utc(row[0]),) + tuple(row[1:]))
        finally:
            db.close()

    data_headers = (
        ('Last Seen', 'datetime'), ('MCC', 'number'), ('MNC', 'number'), ('TAC or LAC', 'number'),
        ('Cell ID', 'number'), 'Radio Access Technology', ('ARFCN or UARFCN', 'number'), ('Band Info', 'number'),
        ('Bandwidth', 'number'), ('Deployment Type', 'number'), ('Subscription ID', 'number'),
        ('Seen Count', 'number'))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def wisLocationsOfInterest(context):
    data_list = []
    sources = []
    for path in _stores(context):
        db = _open(path)
        if db is None:
            continue
        try:
            sources.append(path)
            if 'ZLASTSEEN' not in _columns(db, 'ZLOCATIONOFINTEREST'):
                continue
            for last_seen, lat, lon, acc in _rows(db, '''
                    SELECT ZLASTSEEN, ZLATITUDE, ZLONGITUDE, ZACCURACY
                    FROM ZLOCATIONOFINTEREST ORDER BY ZLASTSEEN''', path):
                lat, lon = _location(lat, lon)
                data_list.append((_utc(last_seen), lat, lon, acc if lat is not None else None))
        finally:
            db.close()

    data_headers = (('Last Seen', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    ('Accuracy', 'number'))
    return data_headers, data_list, '\n'.join(sources)


def _visit_text(visits, pk):
    if pk is None or pk not in visits:
        return ''
    lat, lon = visits[pk]
    if lat is None:
        return ''
    return f'{lat}, {lon}'


@artifact_processor
def wisOutOfServiceAreas(context):
    data_list = []
    sources = []
    for path in _stores(context):
        db = _open(path)
        if db is None:
            continue
        try:
            sources.append(path)
            if 'ZLASTSEEN' not in _columns(db, 'ZOUTOFSERVICEAREA'):
                continue
            ents = _entities(db)
            visits = {pk: _location(lat, lon) for pk, lat, lon in _rows(
                db, 'SELECT Z_PK, ZLATITUDE, ZLONGITUDE FROM ZLOCATIONOFINTEREST', path)}
            cells = {pk: _cell_label(*rest) for pk, *rest in _rows(
                db, 'SELECT Z_PK, ZMCC, ZMNC, ZTACORLAC, ZCELLID FROM ZSERVINGCELL', path)}
            linked = {'PREVCELLS': {}, 'NEXTCELLS': {}}
            area_ent, cell_ent = ents.get('OutOfServiceArea'), ents.get('ServingCell')
            if area_ent is not None and cell_ent is not None:
                for rel, of in (('PREVCELLS', 'PREVCELLOF'), ('NEXTCELLS', 'NEXTCELLOF')):
                    table = f'Z_{area_ent}{rel}'
                    table_cols = _columns(db, table)
                    if not table_cols:
                        continue
                    order_key = f'Z_FOK_{cell_ent}{rel}'
                    order = f'1, {order_key}, 2' if order_key in table_cols else '1, 2'
                    for area_pk, cell_pk in _rows(
                            db, f'SELECT Z_{area_ent}{of}, Z_{cell_ent}{rel} FROM {table} ORDER BY {order}', path):
                        linked[rel].setdefault(area_pk, []).append(cells.get(cell_pk, ''))
            durations = {}
            if {'ZDURATIONOF', 'ZSECONDS', 'ZTIMESTAMP'} <= _columns(db, 'ZOUTOFSERVICEDURATION'):
                for area_pk, ts, seconds in _rows(db, '''
                        SELECT ZDURATIONOF, ZTIMESTAMP, ZSECONDS FROM ZOUTOFSERVICEDURATION
                        ORDER BY ZTIMESTAMP DESC, Z_PK DESC''', path):
                    durations.setdefault(area_pk, []).append((ts, seconds))
            for row in _rows(db, '''
                    SELECT Z_PK, ZLASTSEEN, ZSEENCOUNT, ZENTRYLATITUDE, ZENTRYLONGITUDE, ZENTRYACCURACY,
                           ZEXITLATITUDE, ZEXITLONGITUDE, ZEXITACCURACY, ZTIMEOFDAY, ZSUBSCRIPTIONID,
                           ZPREVVISIT, ZCURVISIT, ZNEXTVISIT
                    FROM ZOUTOFSERVICEAREA ORDER BY ZLASTSEEN, Z_PK''', path):
                (pk, last_seen, seen, en_lat, en_lon, en_acc, ex_lat, ex_lon, ex_acc, tod, sub,
                 prev_visit, cur_visit, next_visit) = row
                occurrences = durations.get(pk, [])
                last_duration = next((sec for ts, sec in occurrences if ts == last_seen), None)
                en_lat, en_lon = _location(en_lat, en_lon)
                ex_lat, ex_lon = _location(ex_lat, ex_lon)
                data_list.append((
                    _utc(last_seen), seen, last_duration,
                    '\n'.join(f'{_utc_text(ts)} | {sec}' for ts, sec in occurrences),
                    en_lat, en_lon, en_acc if en_lat is not None else None,
                    ex_lat, ex_lon, ex_acc if ex_lat is not None else None,
                    '\n'.join(linked['PREVCELLS'].get(pk, [])), '\n'.join(linked['NEXTCELLS'].get(pk, [])),
                    _visit_text(visits, prev_visit), _visit_text(visits, cur_visit),
                    _visit_text(visits, next_visit), tod, sub))
        finally:
            db.close()

    data_headers = (
        ('Last Seen', 'datetime'), ('Seen Count', 'number'), ('Duration at Last Seen (Seconds)', 'number'),
        'Occurrences (UTC Timestamp | Seconds)', ('Entry Latitude', 'latitude'), ('Entry Longitude', 'longitude'),
        ('Entry Accuracy', 'number'),
        ('Exit Latitude', 'latitude'), ('Exit Longitude', 'longitude'), ('Exit Accuracy', 'number'),
        'Previous Cells', 'Next Cells', 'Previous Visit Location', 'Current Visit Location', 'Next Visit Location',
        ('Time of Day', 'number'), ('Subscription ID', 'number'))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def wisAnomalyEvents(context):
    data_list = []
    sources = []
    for path in _stores(context):
        db = _open(path)
        if db is None:
            continue
        try:
            sources.append(path)
            ev = _columns(db, 'ZTSEVENT')
            an = _columns(db, 'ZTSANOMALY')
            if 'ZEVENTOF' not in ev or 'ZSTARTTIME' not in an:
                continue
            names = {ent: name for name, ent in _entities(db).items()}
            for row in _rows(db, f'''
                    SELECT a.ZSTARTTIME, a.ZTYPE, a.ZDURATION, a.ZHOMEPLMN, e.Z_ENT, e.ZTIMEUNTILANOMALY,
                           {_col(ev, 'ZFROMCELLGCI')}, {_col(ev, 'ZTOCELLGCI')}, {_col(ev, 'ZFROMBARS')},
                           {_col(ev, 'ZTOBARS')},
                           COALESCE({_col(ev, 'ZLATITUDE')}, {_col(ev, 'ZLATITUDE1')}),
                           COALESCE({_col(ev, 'ZLONGITUDE')}, {_col(ev, 'ZLONGITUDE1')}),
                           COALESCE({_col(ev, 'ZACCURACY')}, {_col(ev, 'ZACCURACY1')})
                    FROM ZTSANOMALY a LEFT JOIN ZTSEVENT e ON e.ZEVENTOF = a.Z_PK
                    ORDER BY a.ZSTARTTIME, a.Z_PK, e.ZTIMEUNTILANOMALY DESC, e.Z_PK''', path):
                (start, a_type, duration, plmn, ent, until, from_gci, to_gci, from_bars, to_bars,
                 lat, lon, acc) = row
                ent_name = names.get(ent, '') if ent is not None else ''
                lat, lon = _location(lat, lon)
                data_list.append((
                    _utc(start), a_type, duration, plmn, EVENT_NAMES.get(ent_name, ent_name), until,
                    from_gci, to_gci, from_bars, to_bars, lat, lon, acc if lat is not None else None))
        finally:
            db.close()

    data_headers = (
        ('Anomaly Start', 'datetime'), ('Anomaly Type', 'number'), ('Anomaly Duration (Seconds)', 'number'),
        'Home PLMN', 'Event', ('Seconds Before Anomaly', 'number'), 'From Cell', 'To Cell',
        ('From Bars', 'number'), ('To Bars', 'number'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        ('Accuracy', 'number'))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def wisCongestionCells(context):
    data_list = []
    sources = []
    for path in _stores(context):
        db = _open(path)
        if db is None:
            continue
        try:
            sources.append(path)
            cc = _columns(db, 'ZCONGESTIONCELL')
            if 'ZGCI' not in cc:
                continue
            opt = {name: ('c.' + name if name in cc else 'NULL')
                   for name in ('ZRATTYPE', 'ZQOESCORE', 'ZQOEDURATION')}
            for row in _rows(db, f'''
                    SELECT c.ZLASTSEEN, c.ZGCI, c.ZRADIOACCESSTECHNOLOGY, {opt['ZRATTYPE']}, c.ZARFCNORUARFCN,
                           CASE WHEN c.ZBADCELLOF IS NOT NULL THEN 'Bad Cell'
                                WHEN c.ZGOODCELLOF IS NOT NULL THEN 'Good Cell' ELSE '' END,
                           c.ZRSRP, c.ZRSRQ, c.ZSINR, {opt['ZQOESCORE']}, {opt['ZQOEDURATION']},
                           ar.ZLASTSEEN, ar.ZDAYOFWEEK, ar.ZTIMEOFDAY, c.ZSUBSCRIPTIONID
                    FROM ZCONGESTIONCELL c
                    LEFT JOIN ZCONGESTIONAREA ar ON ar.Z_PK = COALESCE(c.ZBADCELLOF, c.ZGOODCELLOF)
                    ORDER BY c.ZLASTSEEN, c.Z_PK''', path):
                data_list.append((_utc(row[0]),) + tuple(row[1:11]) + (_utc(row[11]),) + tuple(row[12:]))
        finally:
            db.close()

    data_headers = (
        ('Last Seen', 'datetime'), 'Cell', 'Radio Access Technology', 'RAT Type', ('ARFCN or UARFCN', 'number'),
        'Role in Area', ('RSRP', 'number'), ('RSRQ', 'number'), ('SINR', 'number'), ('QoE Score', 'number'),
        ('QoE Duration', 'number'), ('Area Last Seen', 'datetime'), ('Area Day of Week', 'number'),
        ('Area Time of Day', 'number'), ('Subscription ID', 'number'))
    return data_headers, data_list, '\n'.join(sources)
