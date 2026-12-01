__artifacts_v2__ = {
    "screenTimeActivitySegments": {
        "name": "Screen Time - Activity Segments",
        "description": "Hourly, daily and weekly Screen Time activity segments kept by the DeviceActivity store: the segment's "
                       "time window, total activity time, first pickup, longest activity session and pickups without app use, "
                       "from the store's Local and Cloud folders",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "Read from the plain plists under Library/com.apple.DeviceActivity in a system group container: "
            "Local/<Hourly, Daily or Weekly>/ActivitySegments for this device, and Cloud/<account folder>/<device "
            "folder>/<interval>/ActivitySegments. On the corpora in sample_data the account folder equals the "
            "altDSID and the device folder equals the device identifier in the Metadata.plist below them, and that "
            "device is the one named by LocalDeviceIdentifier.plist. Each file holds one segment. The keys match "
            "the ActivitySegment fields in Apple's DeviceActivity framework documentation "
            "(developer.apple.com/documentation/deviceactivity, read 2026-11-30): dateInterval, "
            "totalActivityDuration, firstPickup, longestActivity and totalPickupsWithoutApplicationActivity. Apple "
            "declares these durations as TimeInterval, which Foundation defines as seconds. The on-disk store is "
            "not documented. The stored values fit seconds: no segment, category, app or web domain total exceeded "
            "its segment's length on the corpora in sample_data, and Hourly totals reach 3600. Segment End is the "
            "stored start plus the stored duration. Longest Activity started before its segment on Hourly rows of "
            "felix_ios17 (16), otto_ios17 (1) and cookbook_ios1751 (2), and was longer than its segment on "
            "felix_ios17 (16) and otto_ios17 (1). Neither was seen on hill_iphone15pro_ios26 or "
            "wilkerson_iphone16_ios26. It is not clipped to the segment. Longest Activity End is the stored start "
            "plus the stored duration. Sub-second parts of times are dropped. A segment total often differs from "
            "the sum of its category totals, so read each total as stored, not as a sum. When a Local and a Cloud "
            "copy of one segment both exist, both are reported and Storage names the copy. Both existed for 53 "
            "segments (hill_iphone15pro_ios26 3, wilkerson_iphone16_ios26 50) and the stored content differed in "
            "all of them. In 21 the difference is only inside the category, app or web domain entries, so the two "
            "rows here match except for Storage. Storage held Local on every row of felix_ios17 and Cloud on every "
            "row of cookbook_ios1751. Device Name and Device Identifier come from the Metadata.plist in the same "
            "interval folder, and Screen Time - Activity Devices gives the Apple ID and person for that identifier. "
            "Device names need not be unique, so match rows to a device by Device Identifier. Device Name and "
            "Device Identifier each held one value on every row of each image with rows in sample_data, because "
            "each holds one device's segments; "
            "segments of another device were not exercised there. Web Domains held 0 on every row of felix_ios17. "
            "On felix_ios17, otto_ios17, hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 every Local Daily and "
            "Weekly segment started at midnight in the time zone named by LocalTimeZone.plist at the store root. "
            "Not reported: isTrusted (True on every app and web domain entry of the corpora in sample_data, and "
            "not in Apple's documentation), recordSystemFields (a keyed archive holding CloudKit record "
            "identifiers, present on some segments), recordZoneName (the device identifier plus the interval "
            "name), LocalStartDate.plist (meaning not established), LocalFirstWeekday.plist and the two SyncState "
            "plists under Cloud. A SysSharedContainerDomain-systemgroup.com.apple.DeviceActivity database under "
            "Library/Caches/Backup/snapshots on the iOS 18.7 and iOS 26 images in sample_data is not read; its "
            "tables (FileMetadata, SymlinkTargets, Assets, Properties) describe files, not activity."
        ),
        "paths": (
            '*/Library/com.apple.DeviceActivity/*/ActivitySegments/*.plist',
            '*/Library/com.apple.DeviceActivity/*/Metadata.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 42 rows",
            "otto_ios17": "iOS 17.5.1 | 267 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 413 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 243 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 588 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    },
    "screenTimeAppWebActivity": {
        "name": "Screen Time - App and Web Activity",
        "description": "Per-app activity time, pickups and notifications, and per-web-domain activity time, inside "
                       "each Screen Time activity segment of the DeviceActivity store, grouped by category",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "One row per app or web domain inside each category of each segment in Screen Time - Activity "
            "Segments, read from the same plists. The keys match Apple's DeviceActivity framework documentation "
            "(developer.apple.com/documentation/deviceactivity, read 2026-11-30): ApplicationActivity carries "
            "totalActivityDuration, numberOfPickups and numberOfNotifications, and a web domain entry has no "
            "pickup or notification count, so Pickups and Notifications are blank on Web Domain rows. Durations "
            "are reported as seconds on the same basis as the segments artifact. A category total equals the sum "
            "of its app and web domain rows on four of the corpora. On hill_iphone15pro_ios26 it was lower than "
            "that sum in 15 of 456 categories. Read each total as stored. Category Identifier is reported as "
            "stored; its mapping to the category names Screen Time shows is not established. A category with no "
            "app or web domain entry gives one row of Type \"Category only\"; that case was not exercised on the "
            "corpora in sample_data. Segments with no category appear only in the segments artifact. Storage held "
            "Local on every row of felix_ios17 and Cloud on every row of cookbook_ios1751. Device Name and Device "
            "Identifier each held one value on every row of each image with rows in sample_data. On felix_ios17, "
            "Category Identifier held one value, Type held App and Notifications held 0 on every row."
        ),
        "paths": (
            '*/Library/com.apple.DeviceActivity/*/ActivitySegments/*.plist',
            '*/Library/com.apple.DeviceActivity/*/Metadata.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "apps",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "otto_ios17": "iOS 17.5.1 | 336 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 105 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 787 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1613 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    },
    "screenTimeActivityDevices": {
        "name": "Screen Time - Activity Devices",
        "description": "The device and person each set of Screen Time activity segments in the DeviceActivity store belongs "
                       "to: device name, model, identifier, Apple ID, name, family role and when the data was last updated",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "Read from the Metadata.plist in each interval folder of the DeviceActivity store and from "
            "LocalDeviceIdentifier.plist at the store root. The keys name, model, appleID, nameComponents, role "
            "and lastUpdatedDate match Apple's DeviceActivity framework documentation "
            "(developer.apple.com/documentation/deviceactivity, read 2026-11-30), where Device.Model lists iPhone, "
            "iPad, iPod and mac and User.role is a FamilyRole (individual or child). The keys identifier and "
            "coreDuetIdentifier are not in it; Device Identifier and Core Duet Identifier are labelled from the "
            "key names. Apple does not document the integers stored for model and role, so Device Model and Family "
            "Role are reported as stored. Device Model held 1 and Family Role held 0 on every row of the corpora "
            "in sample_data. Rows from the Hourly, Daily and Weekly folders of one storage location are merged "
            "when every reported field agrees: Last Updated is the latest lastUpdatedDate among them and Intervals "
            "lists the folders merged. Intervals held Hourly, Daily, Weekly on every row of the corpora in "
            "sample_data. Matches LocalDeviceIdentifier is Yes when Device Identifier equals the identifier in "
            "LocalDeviceIdentifier.plist, and blank when that file is absent or cannot be read. It held Yes on "
            "every row of the corpora in sample_data. A No was not exercised there, so what it indicates is not "
            "established. Not reported: user.altDSID (the same value names the Cloud account folder), "
            "segmentInterval (0, 1 and 2 beside the Hourly, Daily and Weekly folders), recordName and "
            "recordSystemFields."
        ),
        "paths": (
            '*/Library/com.apple.DeviceActivity/*/Metadata.plist',
            '*/Library/com.apple.DeviceActivity/LocalDeviceIdentifier.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "devices",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    },
}

import os
from datetime import timedelta

from scripts.ilapfuncs import artifact_processor, convert_plist_date_to_utc, get_plist_file_content, logfunc

STORE = 'com.apple.DeviceActivity'


def _norm(path):
    return str(path).replace('\\', '/')


def _store_root(path):
    """The staged path up to and including com.apple.DeviceActivity, or None."""
    p = _norm(path)
    idx = p.find('/' + STORE + '/')
    return p[:idx + len(STORE) + 1] if idx >= 0 else None


def _storage(path):
    root = _store_root(path)
    rel = _norm(path)[len(root) + 1:] if root else ''
    first = rel.split('/', 1)[0]
    return first if first in ('Local', 'Cloud') else ''


def _value(path):
    pl = get_plist_file_content(path)
    if isinstance(pl, dict) and 'value' in pl:
        return pl['value']
    logfunc(f'Screen Time activity: no value in {path}')
    return None


def _utc(value):
    return convert_plist_date_to_utc(value) if value else ''


def _end(interval):
    if not isinstance(interval, dict) or not interval.get('start'):
        return ''
    return convert_plist_date_to_utc(interval['start'] + timedelta(seconds=interval.get('duration', 0) or 0))


def _read_store(files_found):
    """Read the metadata, local identifiers and segments under every DeviceActivity root found.

    Metadata is keyed by the full staged path of its interval folder, the folder that also holds the
    ActivitySegments folder, so a segment takes its device from the Metadata.plist beside it and never
    from a folder name.
    """
    meta, local_ids, segments, unread = {}, {}, [], []
    for f in sorted(str(x) for x in files_found):
        n = _norm(f)
        if _store_root(f) is None:
            continue
        name = os.path.basename(n)
        if name == 'LocalDeviceIdentifier.plist':
            v = _value(f)
            if isinstance(v, str):
                local_ids[_store_root(f)] = (v, f)
        elif name == 'Metadata.plist':
            v = _value(f)
            if isinstance(v, dict):
                meta[os.path.dirname(n)] = (v, f)
        elif '/ActivitySegments/' in n and name.endswith('.plist'):
            v = _value(f)
            if isinstance(v, dict) and isinstance(v.get('dateInterval'), dict):
                folder = n.rsplit('/ActivitySegments/', 1)[0]
                segments.append((folder, v, f))
            else:
                unread.append(f)
    if unread:
        logfunc(f'Screen Time activity: {len(unread)} segment file(s) could not be read')
    return meta, local_ids, segments


def _device(meta, folder):
    entry = meta.get(folder)
    dev = entry[0].get('device', {}) if entry else {}
    return dev.get('name', '') or '', dev.get('identifier', '') or ''


def _interval_name(folder):
    return folder.rsplit('/', 1)[-1]


INTERVAL_ORDER = {'Hourly': 0, 'Daily': 1, 'Weekly': 2}


@artifact_processor
def screenTimeActivitySegments(context):
    meta, _, segments = _read_store(context.get_files_found())
    data_list, sources = [], []
    for folder, v, f in segments:
        di = v['dateInterval']
        longest = v.get('longestActivity') if isinstance(v.get('longestActivity'), dict) else {}
        cats = v.get('categoryActivities') or []
        apps = sum(len(c.get('applicationActivities') or []) for c in cats)
        webs = sum(len(c.get('webDomainActivities') or []) for c in cats)
        dev_name, dev_id = _device(meta, folder)
        data_list.append((
            _utc(di.get('start')), _end(di), _utc(v.get('firstPickup')),
            _utc(longest.get('start')), _end(longest) if longest else '',
            _interval_name(folder), _storage(f), dev_name, dev_id,
            v.get('totalActivityDuration'), v.get('totalPickupsWithoutApplicationActivity'),
            len(cats), apps, webs,
        ))
        sources.append(f)
    data_headers = (
        ('Segment Start', 'datetime'), ('Segment End', 'datetime'), ('First Pickup', 'datetime'),
        ('Longest Activity Start', 'datetime'), ('Longest Activity End', 'datetime'),
        'Interval', 'Storage', 'Device Name', 'Device Identifier',
        ('Total Activity (Seconds)', 'number'), ('Pickups Without App Activity', 'number'),
        ('Categories', 'number'), ('Apps', 'number'), ('Web Domains', 'number'),
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def screenTimeAppWebActivity(context):
    meta, _, segments = _read_store(context.get_files_found())
    data_list, sources = [], []
    for folder, v, f in segments:
        di = v['dateInterval']
        start, end = _utc(di.get('start')), _end(di)
        interval, storage = _interval_name(folder), _storage(f)
        dev_name, dev_id = _device(meta, folder)
        added = False
        for c in v.get('categoryActivities') or []:
            cat_id, cat_total = c.get('identifier', ''), c.get('totalActivityDuration')
            items = [('App', a.get('bundleIdentifier', ''), a.get('totalActivityDuration'),
                      a.get('numberOfPickups'), a.get('numberOfNotifications'))
                     for a in c.get('applicationActivities') or []]
            items += [('Web Domain', w.get('domain', ''), w.get('totalActivityDuration'), '', '')
                      for w in c.get('webDomainActivities') or []]
            if not items:
                items = [('Category only', '', '', '', '')]
            for kind, item, secs, pickups, notifications in items:
                data_list.append((start, end, interval, storage, dev_name, dev_id, cat_id, cat_total,
                                  kind, item, secs, pickups, notifications))
                added = True
        if added:
            sources.append(f)
    data_headers = (
        ('Segment Start', 'datetime'), ('Segment End', 'datetime'), 'Interval', 'Storage', 'Device Name',
        'Device Identifier', 'Category Identifier', ('Category Activity (Seconds)', 'number'), 'Type', 'Bundle ID or Domain',
        ('Activity (Seconds)', 'number'), ('Pickups', 'number'), ('Notifications', 'number'),
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def screenTimeActivityDevices(context):
    """One row per device, person and storage location.

    Each interval folder (Hourly, Daily, Weekly) carries its own Metadata.plist. Rows whose reported fields
    agree are merged: Last Updated is the latest of their lastUpdatedDate values and Intervals lists the
    folders merged. A field that differs between the folders keeps them on separate rows.
    """
    meta, local_ids, _ = _read_store(context.get_files_found())
    groups = {}
    for folder in sorted(meta):
        v, f = meta[folder]
        dev = v.get('device') or {}
        user = v.get('user') or {}
        names = user.get('nameComponents') or {}
        local = local_ids.get(_store_root(f))
        if local is None:
            matches = ''
        else:
            matches = 'Yes' if dev.get('identifier') == local[0] else 'No'
        key = (
            _store_root(f), _storage(f), dev.get('name', ''), dev.get('model', ''), dev.get('identifier', ''),
            matches, dev.get('coreDuetIdentifier', ''), user.get('appleID', ''), names.get('givenName', ''),
            names.get('familyName', ''), user.get('role', ''),
        )
        g = groups.setdefault(key, {'updated': [], 'intervals': [], 'sources': []})
        if v.get('lastUpdatedDate'):
            g['updated'].append(v['lastUpdatedDate'])
        g['intervals'].append(_interval_name(folder))
        g['sources'].append(f)
        if local is not None:
            g['sources'].append(local[1])
    data_list, sources = [], []
    for key, g in groups.items():
        intervals = sorted(set(g['intervals']), key=lambda x: (INTERVAL_ORDER.get(x, 9), x))
        data_list.append((
            _utc(max(g['updated'])) if g['updated'] else '', *key[2:], ', '.join(intervals), key[1],
        ))
        sources.extend(x for x in g['sources'] if x not in sources)
    data_headers = (
        ('Last Updated', 'datetime'), 'Device Name', 'Device Model (as stored)', 'Device Identifier',
        'Matches LocalDeviceIdentifier', 'Core Duet Identifier', 'Apple ID', 'Given Name', 'Family Name',
        'Family Role (as stored)', 'Intervals', 'Storage',
    )
    return data_headers, data_list, '\n'.join(sources)
