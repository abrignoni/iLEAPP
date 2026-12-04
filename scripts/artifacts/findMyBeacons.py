__artifacts_v2__ = {
    "findMyBeaconNames": {
        "name": "Find My - Beacon Names",
        "description": "The BeaconNamingRecord records of searchpartyd, decrypted with findMySearchpartyd's reader: "
                       "the name, emoji and role ID given to a beacon",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per BeaconNamingRecord/*.record file of com.apple.icloud.searchpartyd, opened with "
                 "findMySearchpartyd's reader (the BeaconStore / BeaconStoreKey item of the keychain in use). "
                 "Without a keychain (--keychain) no row is produced, which does not mean no naming record "
                 "exists; each record not read is logged and stays in the source list. Find My Owned Beacons "
                 "shows a naming record's name beside the owned beacon it names; this artifact lists the naming "
                 "records read, those matching no OwnedBeacons or SharedBeacons identifier of the same "
                 "searchpartyd folder included, with the emoji and roleId it does not show. Beacon Record says "
                 "which of the two record types the associatedBeacon matched, empty when neither. Role ID is "
                 "reported as stored, its meaning not established. A name records what a beacon was called, not "
                 "where it was. Checked on a public iOS 17.3 full file system image with its keychain (12 naming "
                 "records read); the keys read are the ones findMySearchpartyd's notes name (name, emoji, roleId, "
                 "associatedBeacon, identifier), and the test uses synthetic records.",
        "paths": ('*/mobile/Library/com.apple.icloud.searchpartyd/BeaconNamingRecord/*.record',
                  '*/mobile/Library/com.apple.icloud.searchpartyd/OwnedBeacons/*.record',
                  '*/mobile/Library/com.apple.icloud.searchpartyd/SharedBeacons/*.record'),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | searchpartyd BeaconNamingRecord | 12 rows"
        },
        "output_types": "standard",
        "artifact_icon": "tag"
    },
}

from scripts.artifacts.findMySearchpartyd import _identifiers, _read_store, _record_type, _store_root, _text, _value
from scripts.ilapfuncs import artifact_processor


@artifact_processor
def findMyBeaconNames(context):
    data_headers = ('Name', 'Emoji', 'Role ID (as stored)', 'Associated Beacon', 'Beacon Record', 'Identifier',
                    'Source File')
    data_list, sources = [], []
    files_found = sorted(str(path) for path in context.get_files_found())
    for file_found in files_found:  # every naming record found, read or not
        root = _store_root(file_found)
        if file_found.endswith('.record') and root is not None and \
                _record_type(file_found, root) == 'BeaconNamingRecord':
            sources.append(file_found)
    for _root, records in _read_store(files_found).items():
        owned = _identifiers(records, 'OwnedBeacons')
        shared = _identifiers(records, 'SharedBeacons')
        for file_found, record in records.get('BeaconNamingRecord', []):
            beacon = _text(record.get('associatedBeacon'))
            kind = '' if not beacon else 'OwnedBeacons' if beacon.upper() in owned else \
                'SharedBeacons' if beacon.upper() in shared else ''
            data_list.append((_text(record.get('name')), _text(record.get('emoji')), _value(record.get('roleId')),
                              beacon, kind, _text(record.get('identifier')), context.get_relative_path(file_found)))
    return data_headers, data_list, '\n'.join(sources)
