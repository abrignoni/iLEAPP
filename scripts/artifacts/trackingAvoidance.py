__artifacts_v2__ = {
    "trackingAvoidanceVisitDevices": {
        "name": "Tracking Avoidance - Devices Seen at Visits",
        "description": "Bluetooth devices locationd recorded during each visit in its tracking avoidance store, with the "
                       "visit's arrival, departure and coordinates and the times each device was first and last heard "
                       "there",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found, and the code that writes it is not in the "
            "corpora: TrackingAvoidance.framework is present only as a folder, its binary being in the dyld shared cache, "
            "which the extractions do not hold. Column names follow the stored keys, and a field's meaning beyond its key "
            "name is not established unless stated here. The folder and framework names suggest Apple's unwanted tracking "
            "alerts, which is not established either. Times are stored dates shown in UTC; a date in year 4000 or later "
            "is a placeholder and is left blank. Device Address is the stored 6-byte address in hex; whether an address "
            "is fixed or changes over time is not established. A coordinate pair of 0, 0 would be left blank with its "
            "accuracy; no row on the corpora held one. One row per address recorded in a visit of VisitState VisitBuffer. "
            "Earliest Advertisement and Earliest RSSI come from the visit's EarliestAdv entry for the address, and Latest "
            "Advertisement and Latest RSSI from its LatestAdv entry. Visit Arrival, Visit Departure, Latitude, Longitude "
            "and Horizontal Accuracy are the visit's RepVisit; Visit Departure held a year-4001 placeholder, shown blank, "
            "on 199 of 547 rows. Visit Closed is the visit's Closed flag. On wilkerson_iphone16_ios26 all 4 rows came "
            "from one visit, so Visit Arrival, Visit Departure, Latitude, Longitude, Horizontal Accuracy and Visit Closed "
            "held one value there. 542 distinct addresses appeared in the 547 rows. RSSI is reported as stored; it held "
            "127 on 1 earliest and 3 latest values. Not reported: the visit's LOI index, LatestLoc, display events and "
            "counts (numDisplay, numUnique, maxNSigma), LRUAdv, and the advertisement Data, UUID, Status and Reserved "
            "fields. Not reported from the same store: the locations of interest under VisitState LOIs, the scan schedule "
            "(ScanReq), the stored settings, and separationalerts.bin in the same folder, which on the corpora held only "
            "monitoring session identifiers and integer codes, with no times or locations."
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
        "description": "Bluetooth devices locationd recorded between visits in its tracking avoidance store, with the "
                       "first and last location at which each was associated and the stored duration and distance",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found, and the code that writes it is not in the "
            "corpora: TrackingAvoidance.framework is present only as a folder, its binary being in the dyld shared cache, "
            "which the extractions do not hold. Column names follow the stored keys, and a field's meaning beyond its key "
            "name is not established unless stated here. The folder and framework names suggest Apple's unwanted tracking "
            "alerts, which is not established either. Times are stored dates shown in UTC; a date in year 4000 or later "
            "is a placeholder and is left blank. Device Address is the stored 6-byte address in hex; whether an address "
            "is fixed or changes over time is not established. A coordinate pair of 0, 0 would be left blank with its "
            "accuracy; no row on the corpora held one. One row per address in the accumMetrics of each segment in "
            "VisitState InterVisitBuffer, plus the open segment in InterBackup; Segment says which, and held Inter-visit "
            "buffer on all 205 rows of wilkerson_iphone16_ios26. First Location Time, Latitude, Longitude and Horizontal "
            "Accuracy come from the segment's firstLoc entry for the address, and the Last columns from its lastLoc "
            "entry; 67 of 487 rows had neither. Segment Start and Segment Last Update are the segment's InitTime and "
            "LastUpdateTime. Duration and Distance are accumMetrics Duration and Distance as stored, and their units are "
            "not established: Duration was negative on 61 rows, was never more than the segment's span in seconds (to "
            "within a second), and equalled the sum of the stored DurationPerMotionState values on every row; Distance "
            "was 0 on 467 of 487 rows. Associated Locations is NumOfAssociatedLocs. Latest Advertisement and Latest RSSI "
            "come from LatestAdvertisement; RSSI is reported as stored and held 127 on 1 row. 484 distinct addresses "
            "appeared in the 487 rows. Not reported: SampledObservedLocations, DurationPerMotionState, the accumulation "
            "settings, and the advertisement Data, UUID, Status and Reserved fields. Not reported from the same store: "
            "the locations of interest under VisitState LOIs, the scan schedule (ScanReq), the stored settings, and "
            "separationalerts.bin in the same folder, which on the corpora held only monitoring session identifiers and "
            "integer codes, with no times or locations."
        ),
        "paths": ('*/Library/Caches/locationd/TrackingAvoidance/trackingavoidance.bin',),
        "output_types": "all",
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
        "description": "Per-device records in locationd's tracking avoidance store: when each device was first "
                       "observed, staged and surfaced, counts of those steps, and any accessory information read from "
                       "it",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from trackingavoidance.bin under /private/var/root/Library/Caches/locationd/TrackingAvoidance, an "
            "NSKeyedArchiver plist. No Apple documentation of it was found, and the code that writes it is not in the "
            "corpora: TrackingAvoidance.framework is present only as a folder, its binary being in the dyld shared cache, "
            "which the extractions do not hold. Column names follow the stored keys, and a field's meaning beyond its key "
            "name is not established unless stated here. The folder and framework names suggest Apple's unwanted tracking "
            "alerts, which is not established either. Times are stored dates shown in UTC; a date in year 4000 or later "
            "is a placeholder and is left blank. Device Address is the stored 6-byte address in hex; whether an address "
            "is fixed or changes over time is not established. A coordinate pair of 0, 0 would be left blank with its "
            "accuracy; no row on the corpora held one. One row per entry of DeviceRecord; only wilkerson_iphone16_ios26 "
            "holds any (3). First Observed is firstObsDate, Created CreationDate, Staged stagedDate and First Surfaced "
            "firstSurfaceDate. First Surfaced held a year-4001 placeholder, shown blank, on all 3, and Staged on 2. "
            "Surfaced held False on all 3 rows, and Times Surfaced held 0 on all 3 rows; Times Staged is nStaged. The names "
            "staged and surfaced "
            "suggest steps toward an alert, which is not established. Type and State are reported as stored integers; "
            "their codes are not established. Latest Advertisement and Latest RSSI come from LatestAdvert. Manufacturer, "
            "Model, Serial Number, Identifier and Battery Level come from AISInfo, present on 1 record, where "
            "Manufacturer and Model were identical, both holding unknown, and Serial Number was empty, as it was on all 3 "
            "rows. Not reported: the other counters (nBOM, nPSF, nPSS, nPotentialSurfaced, AISCount, AISState, fsat), the "
            "beepOnMove and fBOM dates, KeepAliveInterval, and the lsad, lpsad and laisad values. Not reported from the "
            "same store: the locations of interest under VisitState LOIs, the scan schedule (ScanReq), the stored "
            "settings, and separationalerts.bin in the same folder, which on the corpora held only monitoring session "
            "identifiers and integer codes, with no times or locations."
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
        segments = [('Inter-visit buffer', s) for s in (buffer if isinstance(buffer, list) else [])]
        segments.append(('Current segment', state.get('InterBackup')))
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
                    f_time, f_lat, f_lon, f_acc, l_time, l_lat, l_lon, l_acc,
                    _address(advert.get('Address')), _utc(advert.get('Date')), advert.get('RSSI'),
                    metrics.get('Duration'), metrics.get('Distance'), metrics.get('NumOfAssociatedLocs'),
                    _utc(segment.get('InitTime')), _utc(segment.get('LastUpdateTime')), origin))

    data_headers = (
        ('First Location Time', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        ('Horizontal Accuracy', 'number'), ('Last Location Time', 'datetime'), ('Last Latitude', 'latitude'),
        ('Last Longitude', 'longitude'), ('Last Horizontal Accuracy', 'number'), 'Device Address',
        ('Latest Advertisement', 'datetime'), ('Latest RSSI', 'number'), ('Duration', 'number'),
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
