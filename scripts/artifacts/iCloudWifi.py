__artifacts_v2__ = {
    "iCloudWifi": {
        "name": "iCloud Wifi Networks",
        "description": "Entries in the values dictionary of "
                       "Library/SyncedPreferences/com.apple.wifid.plist, including Wi-Fi "
                       "networks",
        "author": "@ydkhatri, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("Each row is one entry of the values dictionary, and an entry is not always a network. "
                 "Entry Name is the entry's key in that dictionary, as stored. The tested iOS 13.3.1 and "
                 "14.3 images held one and two networks, and Entry Name was the same as SSID on each of "
                 "those network entries. Each also held one entry named "
                 "WiFiCloudSyncEngineNonSSIDKeyPrefix_NonNetworkContainer, which holds none of the other "
                 "five values shown. The tested iOS 14.4 image held that entry and no network. Do not "
                 "count it as a network, and do not read it as a network whose details are missing. The "
                 "tested iOS 12.4 image held an empty values dictionary. Every matching plist is read; one"
                 " that cannot be read is named in the run log and gives no rows.\nadded_at is a text date "
                 "with no zone recorded; it is reported as stored text and its zone is not established. "
                 "Added By is reported as stored, and Enabled is a stored true or false value shown as "
                 "text. A blank cell means the entry does not hold that key or holds it empty.\nEach entry "
                 "on the tested iOS 13.3.1 and 14.3 images also held an integer timestamp, and a network "
                 "entry can hold added_by_os_ver and keys named GUESSED_2ghzBSSID1 to GUESSED_2ghzBSSID4. "
                 "None of these is reported, and what the timestamp records is not established; review the"
                 " source plist for them. Whether these entries were synced through iCloud is not "
                 "established by the file.\nThe values, SSID_STR and added_at keys read here are the ones "
                 "cheeky4n6monkey's sysdiagnose-wifi-icloud.py reads from the sysdiagnose file "
                 "WiFi/ICLOUD_com.apple.wifid.plist. Reference: cheeky4n6monkey (based on research by M. "
                 "Epifani, H. Mahalik), 'iOS_sysdiagnose_forensic_scripts', "
                 "https://github.com/cheeky4n6monkey/iOS_sysdiagnose_forensic_scripts/blob/f8ca96d4a3a6cdb57f920d8200812487d25003ec/sysdiagnose-wifi-icloud.py#L34-L70"),
        "paths": ('*/SyncedPreferences/com.apple.wifid.plist',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows (plist present, values dictionary empty)",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "mvs2021_ios14": "iOS 14.4 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 0 rows (file not present)",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows (file not present)",
            "hc_ios26": "iOS 26.5.2 | 0 rows (file not present)",
        }
    }
}

import plistlib
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, logfunc


@artifact_processor
def iCloudWifi(context):
    data_headers = ('added_at (as stored, no zone)', 'Entry Name', 'BSSID', 'SSID', 'Added By', 'Enabled')
    data_list = []

    sources = []
    for file_found in context.get_files_found():
        source_path = str(file_found)
        if not source_path.endswith('com.apple.wifid.plist'):
            continue
        relative_path = context.get_relative_path(source_path)
        try:
            with open(source_path, 'rb') as fp:
                pl = plistlib.load(fp)
            entries = pl.get('values', {}).items()
        except (OSError, ValueError, TypeError, OverflowError, AttributeError, LookupError, ExpatError,
                plistlib.InvalidFileException) as ex:
            # plistlib raises AttributeError on a date it cannot read, and so does a plist
            # whose root or values entry is not a dictionary.
            logfunc(f'iCloud Wifi Networks: could not read {relative_path}: {type(ex).__name__}')
            continue
        sources.append(relative_path)

        for name, val in entries:
            if not isinstance(val, dict):
                continue
            info = val.get('value')
            if not isinstance(info, dict):
                continue
            added_at = str(info.get('added_at') or '')
            data_list.append((added_at, name, str(info.get('BSSID', '')),
                              str(info.get('SSID_STR', '')),
                              str(info.get('added_by', '')),
                              str(info.get('enabled', ''))))

    return data_headers, data_list, '\n'.join(sources)
