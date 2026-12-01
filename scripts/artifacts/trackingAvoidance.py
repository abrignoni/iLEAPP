__artifacts_v2__ = {
    "trackingAvoidanceVisitDevices": {
        "name": "Tracking Avoidance - Devices Seen at Visits",
        "description": "Devices recorded for each visit in the tracking avoidance store under locationd's cache folder, "
                       "by 6-byte address, with the visit's arrival, departure and coordinates and the dates of the "
                       "earliest and latest advertisement stored for each device in that visit",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found. The store's key names are not strings in the "
            "locationd binary of wilkerson_iphone16_ios26, which links TrackingAvoidance.framework. On 14 of the images "
            "the framework folder holds only Info.plist and a code signature. iphone12_ios18 holds the dyld shared cache, "
            "and the file name and several of the key names are strings in it; that code was not read for this artifact. "
            "Column names follow the stored keys, and a field's meaning beyond its key name is not established unless "
            "stated here. The folder and framework names suggest Apple's unwanted tracking alerts, which is not "
            "established either. Times are stored dates shown in UTC, cut to the whole second. A date in year 4000 or "
            "later is left blank; the only such value on the corpora was 4001-01-01 00:00:00, the Cocoa distant-future "
            "date. Device Address is the stored 6-byte address in hex; whether an address is fixed or changes over time "
            "is not established. A location with no coordinates, or with 0, 0, would be left blank with its accuracy and "
            "time; no row on the corpora held 0, 0. One row per address recorded in a visit of VisitState VisitBuffer; a "
            "visit with no address gives no row. Earliest Advertisement and Earliest RSSI come from the visit's "
            "EarliestAdv entry for the address, and Latest Advertisement and Latest RSSI from its LatestAdv entry. Visit "
            "Arrival, Visit Departure, Latitude, Longitude and Horizontal Accuracy are the visit's RepVisit; Visit "
            "Departure held the distant-future date, shown blank, on 199 of 547 rows, all of them rows whose Visit Closed "
            "was False. Visit Closed is the visit's Closed flag. Every device in one visit carries the visit's arrival as "
            "its timeline time. On wilkerson_iphone16_ios26 all 4 rows came from one visit, so Visit Arrival, Visit "
            "Departure, Latitude, Longitude, Horizontal Accuracy and Visit Closed held one value there. 542 distinct "
            "addresses appeared in the 547 rows. RSSI is reported as stored; it held 127 on 1 earliest and 3 latest "
            "values. Not reported, among others: the visit's LOI value, LatestLoc, LatestLocInside, distanceToLOI, "
            "entryDuration, exitBegin, LoiUpdateTime, display events and counts (numDisplay, numUnique, maxNSigma, "
            "displayOnCalc), LRUAdv, RepVisit Date and Confidence, and the advertisement Data, UUID, Status, Reserved, "
            "DetailsBitmask and ProtocolIDString fields. Also not reported from the same store, among others: VisitState "
            "LOIs, ScanReq, the Settings dictionaries, LastPurgeDate, LastScanAttemptDate and UUIDToAddress. "
            "separationalerts.bin in the same folder is not read. It is present on 6 of the images; 2 of them hold 5 "
            "session records, each with an identifier and two integers, and their geofence and start-date keys were "
            "empty."
        ),
        "paths": ('*/Library/Caches/locationd/TrackingAvoidance/trackingavoidance.bin',),
        "output_types": "all",
        "artifact_icon": "bluetooth",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 68 rows",
            "felix23_ios16": "iOS 16.5 | 33 rows",
            "felix_ios17": "iOS 17.6.1 | 21 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 14 rows",
            "iphone11_ios17": "iOS 17.3 | 138 rows",
            "iphone12_ios18": "iOS 18.7 | 260 rows",
            "iphone14plus_ios18": "iOS 18.0 | 4 rows",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 4 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    },
    "trackingAvoidanceTravelDevices": {
        "name": "Tracking Avoidance - Devices Seen Between Visits",
        "description": "Devices recorded between visits in the tracking avoidance store under locationd's cache "
                       "folder, by 6-byte address, with the first and last location stored for each device and the "
                       "stored duration and distance",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found. The store's key names are not strings in the "
            "locationd binary of wilkerson_iphone16_ios26, which links TrackingAvoidance.framework. On 14 of the images "
            "the framework folder holds only Info.plist and a code signature. iphone12_ios18 holds the dyld shared cache, "
            "and the file name and several of the key names are strings in it; that code was not read for this artifact. "
            "Column names follow the stored keys, and a field's meaning beyond its key name is not established unless "
            "stated here. The folder and framework names suggest Apple's unwanted tracking alerts, which is not "
            "established either. Times are stored dates shown in UTC, cut to the whole second. A date in year 4000 or "
            "later is left blank; the only such value on the corpora was 4001-01-01 00:00:00, the Cocoa distant-future "
            "date. Device Address is the stored 6-byte address in hex; whether an address is fixed or changes over time "
            "is not established. A location with no coordinates, or with 0, 0, would be left blank with its accuracy and "
            "time; no row on the corpora held 0, 0. One row per address in the accumMetrics of each segment in VisitState "
            "InterVisitBuffer, plus the segment in InterBackup, whose IsClosed was False on every store that held one. "
            "Segment names which of the two the row came from, and held InterVisitBuffer on all 205 rows of "
            "wilkerson_iphone16_ios26. Latest Advertisement and Latest RSSI come from LatestAdvertisement and lead the "
            "row because every row has them. First Location Time, Latitude, Longitude and Horizontal Accuracy come from "
            "the segment's firstLoc entry for the address, and the Last columns from its lastLoc entry; 67 of 487 rows "
            "had neither. This artifact writes no KML, because a map point would carry the advertisement's time, not the "
            "location's. Segment Start and Segment Last Update are the segment's "
            "InitTime and LastUpdateTime. Duration and Distance are accumMetrics Duration and Distance as stored, and "
            "their units are not established: Duration was negative on 61 rows, was never more than the segment's span in "
            "seconds (to within a second), and matched the sum of the stored DurationPerMotionState values to within "
            "0.00001 on every row; Distance was 0 on 467 of 487 rows. Associated Locations is NumOfAssociatedLocs. RSSI "
            "is reported as stored and held 127 on 1 row. 484 distinct addresses appeared in the 487 rows. Not reported, "
            "among others: SampledObservedLocations, DurationPerMotionState, the accumulation settings, the segment's "
            "LastAdv and IsClosed, the other firstLoc and lastLoc fields (altitude, speed, course and others), and the "
            "advertisement Data, UUID, Status, Reserved, DetailsBitmask and ProtocolIDString fields. SampledObservedLocations "
            "holds several locations per address and would need a row each; the rest have no established meaning and "
            "no value an examiner could act on without one. Also not reported "
            "from the same store, among others: VisitState LOIs, ScanReq, the Settings dictionaries, LastPurgeDate, "
            "LastScanAttemptDate and UUIDToAddress. separationalerts.bin in the same folder is not read. It is present on "
            "6 of the images; 2 of them hold 5 session records, each with an identifier and two integers, and their "
            "geofence and start-date keys were empty."
        ),
        "paths": ('*/Library/Caches/locationd/TrackingAvoidance/trackingavoidance.bin',),
        "output_types": "standard",
        "artifact_icon": "route",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 19 rows",
            "felix23_ios16": "iOS 16.5 | 9 rows",
            "felix_ios17": "iOS 17.6.1 | 20 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 21 rows",
            "iphone11_ios17": "iOS 17.3 | 28 rows",
            "iphone12_ios18": "iOS 18.7 | 177 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 205 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "trackingAvoidanceDeviceRecords": {
        "name": "Tracking Avoidance - Device Records",
        "description": "Per-device records in locationd's tracking avoidance store: the stored first-observed, "
                       "creation, staged and first-surfaced dates, the staged and surfaced counts, and the AISInfo "
                       "manufacturer, model, serial number, identifier and battery level where stored",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found. The store's key names are not strings in the "
            "locationd binary of wilkerson_iphone16_ios26, which links TrackingAvoidance.framework. On 14 of the images "
            "the framework folder holds only Info.plist and a code signature. iphone12_ios18 holds the dyld shared cache, "
            "and the file name and several of the key names are strings in it; that code was not read for this artifact. "
            "Column names follow the stored keys, and a field's meaning beyond its key name is not established unless "
            "stated here. The folder and framework names suggest Apple's unwanted tracking alerts, which is not "
            "established either. Times are stored dates shown in UTC, cut to the whole second. A date in year 4000 or "
            "later is left blank; the only such value on the corpora was 4001-01-01 00:00:00, the Cocoa distant-future "
            "date. Device Address is the stored 6-byte address in hex; whether an address is fixed or changes over time "
            "is not established. One row per entry of DeviceRecord; only wilkerson_iphone16_ios26 holds any (3). First "
            "Observed is firstObsDate, Created CreationDate, Staged stagedDate and First Surfaced firstSurfaceDate. First "
            "Surfaced held the distant-future date, shown blank, on all 3, and Staged on 2. Surfaced is the stored "
            "Surfaced flag and held False on all 3 rows; it is kept because it is the store's own flag for that step and "
            "can differ on another device. Times Staged is nStaged and Times Surfaced is nSurfaced, which "
            "held 0 on all 3 rows. The names staged and surfaced suggest steps toward an alert, which is not established. "
            "Type and State are reported as stored integers; their codes are not established. Latest Advertisement and "
            "Latest RSSI come from LatestAdvert. Manufacturer, Model, Serial Number, Identifier and Battery Level come "
            "from AISInfo, present on 1 record, where Manufacturer and Model were identical, both holding unknown, and "
            "Serial Number was stored empty. The other 2 records have no AISInfo, so these columns are blank for them. "
            "Not reported, among others: the integers nBOM, nPSF, nPSS, nPotentialSurfaced, AISCount, AISState and fsat, "
            "the beepOnMove and fBOM dates, KeepAliveInterval, the lsad, lpsad and laisad values, the record UUID, the "
            "Background and StagedResults values, and the other AISInfo and advertisement fields; none has an established "
            "meaning, and the reported columns already give each record's dates, counts and accessory identity. Also not "
            "reported from "
            "the same store, among others: VisitState LOIs, ScanReq, the Settings dictionaries, LastPurgeDate, "
            "LastScanAttemptDate and UUIDToAddress. separationalerts.bin in the same folder is not read. It is present on "
            "6 of the images; 2 of them hold 5 session records, each with an identifier and two integers, and their "
            "geofence and start-date keys were empty."
        ),
        "paths": ('*/Library/Caches/locationd/TrackingAvoidance/trackingavoidance.bin',),
        "output_types": "standard",
        "artifact_icon": "alert-triangle",
        "sample_data": {
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 3 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
}

from datetime import datetime

from scripts.ilapfuncs import artifact_processor, convert_plist_date_to_utc, get_plist_file_content, logfunc


def _stores(context):
    stores = []
    for path in sorted(context.get_files_found()):
        if str(path).replace('\\', '/').endswith('/trackingavoidance.bin'):
            content = get_plist_file_content(path)
            if isinstance(content, dict) and isinstance(content.get('VisitState'), dict):
                stores.append((path, content))
            else:
                logfunc(f'trackingAvoidance: no VisitState in {path}')
    return stores


def _utc(value):
    """A stored date in UTC, blank for a missing value or a far-future placeholder (year 4000 or later)."""
    if not isinstance(value, datetime) or value.year >= 4000:
        return ''
    return convert_plist_date_to_utc(value)


def _address(value):
    if isinstance(value, (bytes, bytearray)) and value:
        return ':'.join(f'{b:02X}' for b in value)
    return ''


def _dict(value):
    return value if isinstance(value, dict) else {}


def _loc(value):
    value = _dict(value)
    lat, lon = value.get('Latitude'), value.get('Longitude')
    if lat is None or lon is None or (lat == 0 and lon == 0):
        return '', None, None, None
    return _utc(value.get('Date')), lat, lon, value.get('HorizontalAccuracy')


@artifact_processor
def trackingAvoidanceVisitDevices(context):
    data_list = []
    sources = []
    for path, content in _stores(context):
        sources.append(path)
        buffer = _dict(content['VisitState'].get('VisitBuffer')).get('Buffer')
        for visit in buffer if isinstance(buffer, list) else []:
            if not isinstance(visit, dict):
                continue
            rep = _dict(visit.get('RepVisit'))
            _, lat, lon, acc = _loc(rep)
            latest = _dict(visit.get('LatestAdv'))
            for key, earliest in _dict(visit.get('EarliestAdv')).items():
                earliest = _dict(earliest)
                last = _dict(latest.get(key))
                data_list.append((
                    _utc(rep.get('ArrivalDate')), _utc(rep.get('DepartureDate')), lat, lon, acc,
                    _address(earliest.get('Address')), _utc(earliest.get('Date')), _utc(last.get('Date')),
                    earliest.get('RSSI'), last.get('RSSI'), visit.get('Closed')))

    data_headers = (
        ('Visit Arrival', 'datetime'), ('Visit Departure', 'datetime'), ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), ('Horizontal Accuracy', 'number'), 'Device Address',
        ('Earliest Advertisement', 'datetime'), ('Latest Advertisement', 'datetime'),
        ('Earliest RSSI', 'number'), ('Latest RSSI', 'number'), 'Visit Closed')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def trackingAvoidanceTravelDevices(context):
    data_list = []
    sources = []
    for path, content in _stores(context):
        sources.append(path)
        state = content['VisitState']
        buffer = _dict(state.get('InterVisitBuffer')).get('Buffer')
        segments = [('InterVisitBuffer', s) for s in (buffer if isinstance(buffer, list) else [])]
        segments.append(('InterBackup', state.get('InterBackup')))
        for origin, segment in segments:
            if not isinstance(segment, dict):
                continue
            first_locs = _dict(segment.get('firstLoc'))
            last_locs = _dict(segment.get('lastLoc'))
            for key, metrics in _dict(segment.get('accumMetrics')).items():
                metrics = _dict(metrics)
                advert = _dict(metrics.get('LatestAdvertisement'))
                f_time, f_lat, f_lon, f_acc = _loc(first_locs.get(key))
                l_time, l_lat, l_lon, l_acc = _loc(last_locs.get(key))
                data_list.append((
                    _utc(advert.get('Date')), f_time, f_lat, f_lon, f_acc, l_time, l_lat, l_lon, l_acc,
                    _address(advert.get('Address')), advert.get('RSSI'),
                    metrics.get('Duration'), metrics.get('Distance'), metrics.get('NumOfAssociatedLocs'),
                    _utc(segment.get('InitTime')), _utc(segment.get('LastUpdateTime')), origin))

    data_headers = (
        ('Latest Advertisement', 'datetime'), ('First Location Time', 'datetime'), ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), ('Horizontal Accuracy', 'number'), ('Last Location Time', 'datetime'),
        ('Last Latitude', 'latitude'), ('Last Longitude', 'longitude'), ('Last Horizontal Accuracy', 'number'),
        'Device Address', ('Latest RSSI', 'number'), ('Duration', 'number'),
        ('Distance', 'number'), ('Associated Locations', 'number'), ('Segment Start', 'datetime'),
        ('Segment Last Update', 'datetime'), 'Segment')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def trackingAvoidanceDeviceRecords(context):
    data_list = []
    sources = []
    for path, content in _stores(context):
        sources.append(path)
        records = _dict(_dict(content.get('DeviceRecord')).get('DeviceRecord'))
        for record in records.values():
            record = _dict(record)
            info = _dict(record.get('AISInfo'))
            advert = _dict(record.get('LatestAdvert'))
            data_list.append((
                _utc(record.get('firstObsDate')), _utc(record.get('CreationDate')), _utc(record.get('stagedDate')),
                _utc(record.get('firstSurfaceDate')), _address(record.get('Address')), record.get('Type'),
                record.get('State'), record.get('Surfaced'), record.get('nStaged'), record.get('nSurfaced'),
                _utc(advert.get('Date')), advert.get('RSSI'), info.get('manufacturer', ''), info.get('model', ''),
                info.get('serialNumber', ''), info.get('identifier', ''), info.get('batteryLevel')))

    data_headers = (
        ('First Observed', 'datetime'), ('Created', 'datetime'), ('Staged', 'datetime'),
        ('First Surfaced', 'datetime'), 'Device Address', ('Type', 'number'), ('State', 'number'), 'Surfaced',
        ('Times Staged', 'number'), ('Times Surfaced', 'number'), ('Latest Advertisement', 'datetime'),
        ('Latest RSSI', 'number'), 'Manufacturer', 'Model', 'Serial Number', 'Identifier', ('Battery Level', 'number'))
    return data_headers, data_list, '\n'.join(sources)
