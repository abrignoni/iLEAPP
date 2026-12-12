__artifacts_v2__ = {
    "deviceName": {
        "name": "Device Name and Lockdown Data Ark",
        "description": "The device name and the keys and values of root/Library/Lockdown/data_ark.plist",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2023-10-02",
        "last_update_date": "2026-12-12",
        "version": "1.1",
        "date": "2024-10-29",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Reports the name and type of the backup computer that Lockdown recorded (a completed "
                 "backup to it is not verified), the device's time zone and language, "
                 "its iOS version (-DarkProductVersion, equal to the image's on the three checked), what it "
                 "syncs, which restrictions and setup steps are set, whether it was connected to "
                 "iTunes and whether Wi-Fi connections or debugging are enabled. -DeviceName goes to the device "
                 "information, as before. Every key of private/var/root/Library/Lockdown/data_ark.plist is a "
                 "row, sorted by key, except "
                 "-ActivationStateAcknowledged, -BootSessionID, -HasSiDP, -PairRecordProtectionClass, "
                 "-ProtocolVersion and -UseRaptorCerts, lockdownd bookkeeping that answers none of these "
                 "questions. Keys are shown as stored. Data is shown as hex, dictionaries and lists as JSON, "
                 "other values as text. -TimeIntervalSince1970 is shown as stored and not converted, so it is "
                 "not on the timeline: what lockdownd records there is not established. A file that cannot be "
                 "read, is empty or is not a plist dictionary is logged and gives no row. Checked on "
                 "iphone11_ios17; also seen on a private sample.",
        "paths": ('*/root/Library/Lockdown/data_ark.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "belkactf6_tar": "iOS 16.3 | 18 rows",
            "magnet_ios16": "iOS 16.1.1 | 9 rows"
        },
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "device-mobile"
    }
}

import json

from scripts.ilapfuncs import artifact_processor, device_info, get_plist_file_content, logfunc

BOOKKEEPING = {'-ActivationStateAcknowledged', '-BootSessionID', '-HasSiDP', '-PairRecordProtectionClass',
               '-ProtocolVersion', '-UseRaptorCerts'}


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex()
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v), sort_keys=True)
    return '' if value is None else str(value)


@artifact_processor
def deviceName(context):
    data_headers = ('Plist Key', 'Recorded Value')
    data_list, sources = [], []
    for found in sorted(str(path) for path in context.get_files_found()):
        content = get_plist_file_content(found)
        if not content or not isinstance(content, dict):
            logfunc(f'Device Name: {context.get_relative_path(found)} could not be read, is empty or is not a '
                    'plist dictionary; not read')
            continue
        sources.append(found)
        if '-DeviceName' in content:
            device_info("Device Information", "Device Name", content['-DeviceName'], found)
        for key, value in sorted(content.items(), key=lambda item: str(item[0])):
            if str(key) not in BOOKKEEPING:
                data_list.append((str(key), _text(value)))
    return data_headers, data_list, '\n'.join(sources)
