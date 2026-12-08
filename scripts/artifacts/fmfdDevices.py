__artifacts_v2__ = {
    "fmfd_notbackedup_devices": {
        "name": "Find My FMFD Devices",
        "description": "Parses the device list (name, two identifiers and four stored flags) from "
                       "the fmfd notbackedup preferences plist.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-04-01",
        "version": "1.0",
        "date": "2026-03-31",
        "last_update_date": "2026-11-20",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "The file is com.apple.icloud.fmfd.notbackedup.plist in Library/Preferences. The device list is "
                 "stored under kFMFDDevicesListKey inside the keyed archive held in kFMFDStoredDataKey. "
                 "idsDeviceId (as stored) and deviceId (as stored) identify the entry keys without establishing "
                 "their identifier semantics. Active?, This Device?, Companion Device? and Auto Me Capable? are "
                 "the entry's isActiveDevice, isThisDevice, isCompanionDevice and isAutoMeCapable values, reported"
                 " as stored; what each means is not established here. The artifact returned no rows on "
                 "dexter_ios18, felix_ios17, fsfull002_ios17, iphone11_ios17, iphone14plus_ios18 and otto_ios17. "
                 "On dexter_ios18 the plist is present and holds no kFMFDStoredDataKey. For the other five this "
                 "was not recorded. Original parser contribution: @ghmihkel.",
        "paths": ('*/Library/Preferences/com.apple.icloud.fmfd.notbackedup.plist',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "felix23_ios16": "iOS 16.5 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
        }
    }
}

import plistlib
from scripts.ilapfuncs import artifact_processor, logfunc


def _resolve(uid_or_val, objects):
    if isinstance(uid_or_val, plistlib.UID):
        return objects[uid_or_val.data]
    return uid_or_val


def _parse_fmfd_plist(raw_bytes):
    """
    The outer plist has a single key 'kFMFDStoredDataKey' whose value is
    a binary blob that is itself a NSKeyedArchiver plist. This function
    decodes the inner archive and returns a list of device tuples.
    """
    inner = plistlib.loads(raw_bytes)
    objects = inner.get('$objects', [])

    # Object[1] is the root NSDictionary
    root = objects[1]
    keys = [_resolve(k, objects) for k in root['NS.keys']]
    vals = root['NS.objects']
    key_to_val = dict(zip(keys, vals))

    devices_container_uid = key_to_val.get('kFMFDDevicesListKey')
    if devices_container_uid is None:
        return []

    devices_container = _resolve(devices_container_uid, objects)
    device_uids = devices_container.get('NS.objects', [])

    devices = []
    for du in device_uids:
        d = _resolve(du, objects)
        if not isinstance(d, dict):
            continue

        device_name   = _resolve(d.get('deviceName',   ''), objects)
        device_id     = _resolve(d.get('deviceId',     ''), objects)
        ids_device_id = _resolve(d.get('idsDeviceId',  ''), objects)
        is_active     = d.get('isActiveDevice',    '')
        is_this       = d.get('isThisDevice',      '')
        is_companion  = d.get('isCompanionDevice', '')
        is_auto_me    = d.get('isAutoMeCapable',   '')

        devices.append((
            device_name,
            ids_device_id,
            is_active,
            is_this,
            is_companion,
            is_auto_me,
            device_id,

        ))

    return devices


@artifact_processor
def fmfd_notbackedup_devices(context):
    files_found = context.get_files_found()
    data_headers = (
        'Device Name',
        'idsDeviceId (as stored)',
        'Active?',
        'This Device?',
        'Companion Device?',
        'Auto Me Capable?',
        'deviceId (as stored)',
    )
    data_list = []
    source_file = ''

    for file_found in files_found:
        source_file = str(file_found)
        try:
            with open(source_file, 'rb') as f:
                outer = plistlib.load(f)

            raw = outer.get('kFMFDStoredDataKey')
            if not raw:
                logfunc(f'fmfd: kFMFDStoredDataKey not found in {source_file}')
                continue

            devices = _parse_fmfd_plist(raw)
            data_list.extend(devices)

        except Exception as e:  # pylint: disable=broad-exception-caught
            logfunc(f'fmfd: Error parsing {source_file}: {e}')

    return data_headers, data_list, source_file
