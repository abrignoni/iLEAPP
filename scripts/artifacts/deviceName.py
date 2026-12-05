__artifacts_v2__ = {
    "deviceName": {
        "name": "Device Name and Lockdown Data Ark",
        "description": "The device name and the keys and values of lockdownd's data_ark.plist",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2023-10-02",
        "last_update_date": "2026-12-04",
        "version": "1.1",
        "date": "2024-10-29",
        "requirements": "none",
        "category": "Device Information",
        "notes": "-DeviceName goes to the device information, as before. Every key of "
                 "root/Library/Lockdown/data_ark.plist is also a row, sorted by key, the key as stored (a "
                 "domain, a dash and a name, or a dash and a name for the global keys). Data is shown as hex, "
                 "dictionaries and lists as JSON, other values as text. Time is filled only for keys ending in "
                 "TimeIntervalSince1970, read as a Unix time in UTC; what lockdownd records there is not "
                 "established. Each row names its Source File, since the pattern can match more than one copy. "
                 "A file that cannot be read or is not a plist dictionary is logged and gives no row. Checked on a "
                 "public iOS 17.3 full file system image (23 keys); also seen on a private sample.",
        "paths": ('*/root/Library/Lockdown/data_ark.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | data_ark.plist | 23 rows"
        },
        "output_types": "standard",
        "artifact_icon": "device-mobile"
    }
}

import json
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, device_info, get_plist_file_content, logfunc


def _unix(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ''
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex()
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v), sort_keys=True)
    return '' if value is None else str(value)


@artifact_processor
def deviceName(context):
    data_headers = (('Time', 'datetime'), 'Key', 'Value', 'Source File')
    data_list, sources = [], []
    for found in sorted(str(path) for path in context.get_files_found()):
        content = get_plist_file_content(found)
        relative = context.get_relative_path(found)
        if not isinstance(content, dict):
            logfunc(f'Device Name: {relative} is not a plist dictionary; not read')
            continue
        sources.append(found)
        if '-DeviceName' in content:
            device_info("Device Information", "Device Name", content['-DeviceName'], found)
        for key, value in sorted(content.items(), key=lambda item: str(item[0])):
            when = _unix(value) if str(key).endswith('TimeIntervalSince1970') else ''
            data_list.append((when, str(key), _text(value), relative))
    return data_headers, data_list, '\n'.join(sources)
