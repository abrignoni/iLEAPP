__artifacts_v2__ = {
    "deviceName": {
        "name": "Device Name and Lockdown Data Ark",
        "description": "The device name and the keys and values of root/Library/Lockdown/data_ark.plist, "
                       "except six keys named in the notes",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2023-10-02",
        "last_update_date": "2026-12-24",
        "version": "1.1",
        "date": "2024-10-29",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Every key of private/var/root/Library/Lockdown/data_ark.plist is a row, sorted by key, "
                 "with the key as stored, except -ActivationStateAcknowledged, -BootSessionID, -HasSiDP, "
                 "-PairRecordProtectionClass, -ProtocolVersion and -UseRaptorCerts, which are left out: "
                 "what lockdownd uses them for is not established here. The keys vary by image, and a "
                 "missing key does not mean no. They can include the name and type of the last backup "
                 "computer (a completed backup to it is not verified), the time zone and language (when "
                 "Lockdown recorded them is not established), the iOS version (-DarkProductVersion, equal "
                 "to ProductVersion in LastBuildInfo.plist on belkactf6_tar and iphone11_ios17), the "
                 "sources and account names recorded for syncing bookmarks, calendars, contacts and notes "
                 "(the lists can be empty), the app install and app delete restriction flags, the setup or"
                 " restore state, and flags named for an iTunes connection, Wi-Fi connections and Wi-Fi "
                 "debugging. -DeviceName is a row and also goes to the device information. Data is shown "
                 "as hex, dictionaries and lists as JSON, native plist dates in UTC and other values as "
                 "text. JSON uses strings for NaN, Infinity and -Infinity. If a value was read but cannot "
                 "be rendered, its row shows [unreadable] and the source and key are logged. A binary "
                 "plist date outside the supported range is shown blank, or as null inside a list or "
                 "dictionary, and the log gives the file and the number of such dates. "
                 "-TimeIntervalSince1970, -FirstPurpleBuddyCompletion and "
                 "com.apple.mobile.backup-LastCloudBackupDate are numbers shown as stored and not "
                 "converted: what they record is not established here. A file that cannot be read, is "
                 "empty or is not a plist dictionary is logged and gives no row."),
        "paths": ('*/root/Library/Lockdown/data_ark.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "belkactf6_tar": "iOS 16.3 | 18 rows",
            "magnet_ios16": "iOS 16.1.1 | 9 rows",
            "abe_ios16": "iOS 16.5 | 24 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 11 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 14 rows",
            "ctf2020_ios12": "iOS 12.4 | 17 rows",
            "dexter_ios18": "iOS 18.3.2 | 10 rows",
            "falken_ios26": "iOS 26.2.1 | 16 rows",
            "felix23_ios16": "iOS 16.5 | 12 rows",
            "felix_ios17": "iOS 17.6.1 | 22 rows",
            "fsfull002_ios17": "iOS 17.1 | 17 rows",
            "hc_ios17_2": "iOS 17.2.1 | 16 rows",
            "hc_ios18_7": "iOS 18.7.8 | 15 rows",
            "hc_ios26": "iOS 26.5.2 | 18 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 11 rows",
            "hickman_ios13": "iOS 13.3.1 | 18 rows",
            "hickman_ios14": "iOS 14.3 | 18 rows",
            "hickman_ios15": "iOS 15.3.1 | 9 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 9 rows",
            "iphone12_ios18": "iOS 18.7 | 9 rows",
            "iphone14plus_ios18": "iOS 18.0 | 9 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 9 rows",
            "jess_ios15": "iOS 15.0.2 | 14 rows",
            "otto_ios17": "iOS 17.5.1 | 21 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 13 rows",
        },
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "device-mobile"
    }
}

import datetime
import json
import math

from scripts.ilapfuncs import artifact_processor, device_info, get_plist_file_content, logfunc

BOOKKEEPING = {'-ActivationStateAcknowledged', '-BootSessionID', '-HasSiDP', '-PairRecordProtectionClass',
               '-ProtocolVersion', '-UseRaptorCerts'}


def _recorded_value(value, ancestors=frozenset()):
    if isinstance(value, datetime.datetime):
        # plistlib reads dates as naive UTC by default.
        if value.tzinfo is None:
            value = value.replace(tzinfo=datetime.timezone.utc)
        return value.astimezone(datetime.timezone.utc).isoformat()
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex()
    if isinstance(value, (dict, list)):
        # A shared list can appear more than once without referring back to itself.
        if id(value) in ancestors:
            raise ValueError('Circular reference')
        path = ancestors | {id(value)}
        if isinstance(value, dict):
            return {key: _recorded_value(item, path) for key, item in value.items()}
        return [_recorded_value(item, path) for item in value]
    if ancestors and isinstance(value, float) and not math.isfinite(value):
        if math.isnan(value):
            return 'NaN'
        return 'Infinity' if value > 0 else '-Infinity'
    return value


def _text(value):
    value = _recorded_value(value)
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=str, sort_keys=True, allow_nan=False)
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
                try:
                    recorded = _text(value)
                except (TypeError, ValueError, RecursionError, OverflowError) as exc:
                    logfunc(f'Device Name: {context.get_relative_path(found)} key {key!r} '
                            f'could not be rendered ({type(exc).__name__})')
                    recorded = '[unreadable]'
                data_list.append((str(key), recorded))
    return data_headers, data_list, '\n'.join(sources)
