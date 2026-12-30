__artifacts_v2__ = {
    "locServicesConfigClients": {
        "name": "LSC - clients.plist",
        "description": ("Five keys of the Routine.bundle entry in locationd's clients.plist, and of the further "
                 "entries whose key starts with the newer form of that entry's key"),
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Reports FenceTimeStarted, ConsumptionPeriodBegin, "
                 "ReceivingLocationInformationTimeStopped, Authorization and LocationTimeStopped from the "
                 "com.apple.locationd.bundle-/System/Library/LocationBundles/Routine.bundle entry, or from"
                 " the entry keyed p/System/Library/LocationBundles/Routine.bundle: that newer files use "
                 "in its place. On the 26 corpus images checked, the older key was the only one of the two"
                 " on iOS 12.4 to 16.5.1 and the newer key on iOS 17.1 to 26.5.2. The 16 images with the "
                 "newer key also hold two further entries whose key is the newer key followed by a second "
                 "bundle path. Their rows follow those of the main entry above, with only the keys they "
                 "hold, and Client Entry is the stored key of the entry each row was read from. The "
                 "further entries can hold a time the main entry lacks: on the seven iOS 17 images "
                 "checked, the one that repeats the Routine.bundle path held a FenceTimeStarted that was "
                 "later than the main entry's, or present when the main entry had none. The one that ends "
                 "in FedMobility.bundle, on the nine iOS 18 and 26 images checked, held none of the five "
                 "keys and has no row. Other keys of these entries are not "
                 "reported here. The start and stop times of every entry in the file are in LSC - Client "
                 "Location Times. The four time keys are read as seconds since 2001"
                 " and shown in UTC. No other recorded time was found to check that reading for "
                 "ConsumptionPeriodBegin. Authorization is shown as stored. ConsumptionPeriodBegin can be "
                 "later than the extraction. On hill_iphone15pro_ios26 and iphone14plus_ios18_mvs2025 it "
                 "is about a year after the latest time stored under any other key name in the file, so do"
                 " not read it as the time of a past event. All five rows of the main entry are written "
                 "whenever it exists, so a blank Value can mean the key was not present; on five of the "
                 "seven iOS 17 images all five are blank. No meaning is assigned to these keys here."),
        "paths": ('*/Library/Caches/locationd/clients.plist',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 5 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 8 rows",
            "belkactf6_tar": "iOS 16.3 | 5 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 9 rows",
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 7 rows",
            "falken_ios26": "iOS 26.2.1 | 7 rows",
            "felix23_ios16": "iOS 16.5 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 8 rows",
            "fsfull002_ios17": "iOS 17.1 | 8 rows",
            "hc_ios17_2": "iOS 17.2.1 | 9 rows",
            "hc_ios18_7": "iOS 18.7.8 | 7 rows",
            "hc_ios26": "iOS 26.5.2 | 7 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 5 rows",
            "hickman_ios13": "iOS 13.3.1 | 5 rows",
            "hickman_ios14": "iOS 14.3 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 5 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 7 rows",
            "iphone11_ios17": "iOS 17.3 | 9 rows",
            "iphone12_ios18": "iOS 18.7 | 7 rows",
            "iphone14plus_ios18": "iOS 18.0 | 7 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 7 rows",
            "jess_ios15": "iOS 15.0.2 | 5 rows",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 9 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 7 rows",
        }
    },
    "locServicesClientTimes": {
        "name": "LSC - Client Location Times",
        "description": ("Start and stop times stored in locationd's clients.plist for apps and system "
                        "services, one row per stored time"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("One row for every key of an entry whose name ends in TimeStarted or TimeStopped, read as "
                 "seconds since 2001 and shown in UTC to the whole second. Eight entries on hickman_ios13 and "
                 "hickman_ios14 also hold such times inside a RemoteUsage dictionary. Those rows have "
                 "RemoteUsage before the key name, and what the dictionary refers to was not established. Each "
                 "entry keeps one value per key, so the rows are not a history. A client can have more than one "
                 "entry, and so more than one row for the same key. In one test on the iOS 27.2 simulator, Maps "
                 "was opened with While Using permission and later closed with Apple's simctl tool. "
                 "LocationTimeStarted and ReceivingLocationInformationTimeStarted held a time a few seconds "
                 "after the opening. Eight seconds after the closing the file still held them. About 18 seconds "
                 "later they were gone, and LocationTimeStopped and ReceivingLocationInformationTimeStopped held "
                 "times within a few seconds of the closing. A started time therefore does not show that the "
                 "client was still using location. The other kinds (Significant, Visit, Fence, Push and so on) "
                 "are read the same way and shown under their stored names, and what sets them was not tested. "
                 "Three times, one on belkactf6_tar and two on ctf2020_ios12, hold the same whole number, which "
                 "reads as a date in 2001. Why was not established. Do not read them as event times. Client is "
                 "the bundle ID of the entry, or its bundle path, or else its key. Some keys name two bundle "
                 "paths: Client shows the second, Client Entry shows both, and what the first means was not "
                 "established. Entries for system services are included. Authorization is explained in LSC - "
                 "Client Permissions and is blank when the entry has none. It is the value stored in the file, "
                 "not the permission at the time of the row. Other time values in the file are not reported "
                 "here: ConsumptionPeriodBegin, which can be later than the extraction, VisitMonitoring "
                 "startDate, TimeMissing, VisitHistoryAccessAllowedTime and ProvisionalMonitoringBegin. Their "
                 "meanings were not established."),
        "paths": ('*/Library/Caches/locationd/clients.plist',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 157 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 74 rows",
            "belkactf6_tar": "iOS 16.3 | 51 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 76 rows",
            "ctf2020_ios12": "iOS 12.4 | 75 rows",
            "dexter_ios18": "iOS 18.3.2 | 134 rows",
            "falken_ios26": "iOS 26.2.1 | 88 rows",
            "felix23_ios16": "iOS 16.5 | 79 rows",
            "felix_ios17": "iOS 17.6.1 | 131 rows",
            "fsfull002_ios17": "iOS 17.1 | 61 rows",
            "hc_ios17_2": "iOS 17.2.1 | 98 rows",
            "hc_ios18_7": "iOS 18.7.8 | 84 rows",
            "hc_ios26": "iOS 26.5.2 | 99 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 63 rows",
            "hickman_ios13": "iOS 13.3.1 | 102 rows",
            "hickman_ios14": "iOS 14.3 | 116 rows",
            "hickman_ios15": "iOS 15.3.1 | 131 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 101 rows",
            "iphone11_ios17": "iOS 17.3 | 173 rows",
            "iphone12_ios18": "iOS 18.7 | 76 rows",
            "iphone14plus_ios18": "iOS 18.0 | 69 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 73 rows",
            "jess_ios15": "iOS 15.0.2 | 59 rows",
            "magnet_ios16": "iOS 16.1.1 | 71 rows",
            "otto_ios17": "iOS 17.5.1 | 207 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 132 rows",
        }
    },
    "locServicesClientPermissions": {
        "name": "LSC - Client Permissions",
        "description": ("The location permission locationd keeps in clients.plist for each app and system "
                        "service that has one"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("One row per entry with an Authorization value. Values 1, 2 and 4 get a label, with the stored "
                 "number in brackets. Any other number is shown as stored. One entry on wilkerson_iphone16_ios26 "
                 "holds 0. The labels come from a test on the iOS 27.2 simulator with two Apple apps, using "
                 "Apple's simctl tool: granting location while in use stored 2, granting it at all times stored "
                 "4, revoking it stored 1 and resetting it removed the key. These numbers are not those of "
                 "Apple's public CLAuthorizationStatus, where 2 is denied and 4 is while in use. Entries for "
                 "system services, earlier iOS versions and Allow Once were not tested. An app with no "
                 "Authorization value has no row here, so a missing app does not mean its access was denied. No "
                 "key that gives the time of the permission was identified, so the report shows none. Supported "
                 "Authorization Mask is shown as stored, and its meaning is not established here. Client is the "
                 "bundle ID of the entry, or its bundle path, or else its key."),
        "paths": ('*/Library/Caches/locationd/clients.plist',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 67 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 8 rows",
            "belkactf6_tar": "iOS 16.3 | 16 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 6 rows",
            "ctf2020_ios12": "iOS 12.4 | 47 rows",
            "dexter_ios18": "iOS 18.3.2 | 21 rows",
            "falken_ios26": "iOS 26.2.1 | 20 rows",
            "felix23_ios16": "iOS 16.5 | 40 rows",
            "felix_ios17": "iOS 17.6.1 | 21 rows",
            "fsfull002_ios17": "iOS 17.1 | 9 rows",
            "hc_ios17_2": "iOS 17.2.1 | 22 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 14 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 9 rows",
            "hickman_ios13": "iOS 13.3.1 | 54 rows",
            "hickman_ios14": "iOS 14.3 | 63 rows",
            "hickman_ios15": "iOS 15.3.1 | 65 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 18 rows",
            "iphone11_ios17": "iOS 17.3 | 46 rows",
            "iphone12_ios18": "iOS 18.7 | 9 rows",
            "iphone14plus_ios18": "iOS 18.0 | 6 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 13 rows",
            "jess_ios15": "iOS 15.0.2 | 40 rows",
            "magnet_ios16": "iOS 16.1.1 | 11 rows",
            "otto_ios17": "iOS 17.5.1 | 44 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 35 rows",
        }
    },
    "locServicesConfigLocationd": {
        "name": "LSC - com.apple.locationd.plist",
        "description": "Top-level keys and values of the com.apple.locationd.plist files in the "
                       "Library/Preferences folders",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Every matching file is read, the one under mobile first and then the one under "
                 "root. The report does not name the file of each row, so tell them apart by key: on "
                 "the 23 corpus images checked that have a root file, it held only "
                 "CloudKitAccountInfoCache, CKPerBootTasks and CKStartupTime, and no key was in "
                 "both files. Numbers are shown as stored and are not converted, including those "
                 "whose key name contains Time. Dictionaries and lists are shown as JSON text, "
                 "with byte values as hex. No meaning is assigned to these keys here.",
        "paths": ('*/Library/Preferences/com.apple.locationd.plist',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 14 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 13 rows",
            "belkactf6_tar": "iOS 16.3 | 10 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 14 rows",
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 14 rows",
            "falken_ios26": "iOS 26.2.1 | 14 rows",
            "felix23_ios16": "iOS 16.5 | 13 rows",
            "felix_ios17": "iOS 17.6.1 | 13 rows",
            "fsfull002_ios17": "iOS 17.1 | 14 rows",
            "hc_ios17_2": "iOS 17.2.1 | 13 rows",
            "hc_ios18_7": "iOS 18.7.8 | 12 rows",
            "hc_ios26": "iOS 26.5.2 | 15 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 13 rows",
            "hickman_ios13": "iOS 13.3.1 | 7 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 12 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 13 rows",
            "iphone11_ios17": "iOS 17.3 | 15 rows",
            "iphone12_ios18": "iOS 18.7 | 13 rows",
            "iphone14plus_ios18": "iOS 18.0 | 12 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 13 rows",
            "jess_ios15": "iOS 15.0.2 | 11 rows",
            "magnet_ios16": "iOS 16.1.1 | 13 rows",
            "otto_ios17": "iOS 17.5.1 | 15 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 16 rows",
        }
    },
    "locServicesConfigRoutined": {
        "name": "LSC - com.apple.routined.plist",
        "description": "Key/values from com.apple.routined.plist, except the "
                       "CloudKitAccountInfoCache key, which is not reported",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Dates are shown in UTC. A date that is a row's own value is shown to the whole second, "
                 "and a date inside a dictionary keeps its fraction of a second. A date Python cannot hold"
                 " is left blank. On cookbook_ios1751 and wilkerson_iphone16_ios26 the one blank date is "
                 "Apple's distant past placeholder. Byte values are shown as hex, and dictionaries and "
                 "lists as JSON text. A date of 4001-01-01 matches Apple's distant future placeholder and "
                 "is not a recorded event time. No meaning is assigned to these keys here."),
        "paths": ('*/Library/Preferences/com.apple.routined.plist',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 86 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 87 rows",
            "belkactf6_tar": "iOS 16.3 | 63 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 100 rows",
            "ctf2020_ios12": "iOS 12.4 | 17 rows",
            "dexter_ios18": "iOS 18.3.2 | 108 rows",
            "falken_ios26": "iOS 26.2.1 | 175 rows",
            "felix23_ios16": "iOS 16.5 | 78 rows",
            "felix_ios17": "iOS 17.6.1 | 97 rows",
            "fsfull002_ios17": "iOS 17.1 | 94 rows",
            "hc_ios17_2": "iOS 17.2.1 | 96 rows",
            "hc_ios18_7": "iOS 18.7.8 | 55 rows",
            "hc_ios26": "iOS 26.5.2 | 161 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 43 rows",
            "hickman_ios13": "iOS 13.3.1 | 24 rows",
            "hickman_ios14": "iOS 14.3 | 29 rows",
            "hickman_ios15": "iOS 15.3.1 | 33 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 167 rows",
            "iphone11_ios17": "iOS 17.3 | 107 rows",
            "iphone12_ios18": "iOS 18.7 | 52 rows",
            "iphone14plus_ios18": "iOS 18.0 | 99 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 109 rows",
            "jess_ios15": "iOS 15.0.2 | 27 rows",
            "magnet_ios16": "iOS 16.1.1 | 67 rows",
            "otto_ios17": "iOS 17.5.1 | 117 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 184 rows",
        }
    }
}

import json
from datetime import datetime

from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    get_plist_file_content,
)


def _lava_safe(value):
    """Make a raw plist value safe for LAVA's generic-column json serialization."""
    if isinstance(value, datetime):
        return value.strftime('%Y-%m-%d %H:%M:%S')   # plist <date> is UTC
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v))
    return value


def _load_plist(context, filename):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(filename):
            return get_plist_file_content(file_found), context.get_relative_path(file_found)
    return None, ''


# The Routine.bundle entry is keyed 'com.apple.locationd.bundle-<path>' in the older files and
# 'p<path>:' in the iOS 17.1 and later files checked.
ROUTINE_KEYS = ('com.apple.locationd.bundle-/System/Library/LocationBundles/Routine.bundle',
                'p/System/Library/LocationBundles/Routine.bundle:')
CLIENT_KEYS = ('FenceTimeStarted', 'ConsumptionPeriodBegin', 'ReceivingLocationInformationTimeStopped',
               'Authorization', 'LocationTimeStopped')


def _cocoa_utc_str(value):
    """Convert a Cocoa (seconds-since-2001) timestamp to a UTC string; pass empties through."""
    if value in ('', None):
        return ''
    dt = convert_cocoa_core_data_ts_to_utc(value)
    return dt.strftime('%Y-%m-%d %H:%M:%S') if hasattr(dt, 'strftime') else str(dt)


def _client_value(entry, key):
    value = entry.get(key, '')
    return value if key == 'Authorization' else _cocoa_utc_str(value)


@artifact_processor
def locServicesConfigClients(context):
    data_headers = ('Value', 'Key', 'Client Entry')
    data_list = []
    plist, source_path = _load_plist(context, 'clients.plist')
    if not plist:
        return data_headers, data_list, source_path

    main_key = next((key for key in ROUTINE_KEYS if isinstance(plist.get(key), dict)), None)
    if main_key:
        for key in CLIENT_KEYS:
            data_list.append((_client_value(plist[main_key], key), key, main_key))
    # The newer files also hold entries keyed by the newer key followed by a second bundle path.
    for entry_key, entry in plist.items():
        if entry_key != ROUTINE_KEYS[1] and entry_key.startswith(ROUTINE_KEYS[1]) and isinstance(entry, dict):
            for key in CLIENT_KEYS:
                if key in entry:
                    data_list.append((_client_value(entry, key), key, entry_key))

    return data_headers, data_list, source_path


# Stored Authorization values, as the iOS 27.2 simulator wrote them for each permission.
AUTHORIZATIONS = {1: 'Denied (1)', 2: 'While Using (2)', 4: 'Always (4)'}


def _client_entries(context):
    """The entries of clients.plist as (key, client, authorization, entry), and the file's path."""
    plist, source_path = _load_plist(context, 'clients.plist')
    entries = []
    for key, entry in (plist or {}).items():
        if isinstance(entry, dict):
            stored = entry.get('Authorization', '')
            entries.append((key, entry.get('BundleId') or entry.get('BundlePath') or key,
                            AUTHORIZATIONS.get(stored, stored), entry))
    return entries, source_path


def _start_stop_times(entry):
    """The start and stop times of an entry, then those of its RemoteUsage dictionary."""
    times = list(entry.items())
    remote = entry.get('RemoteUsage')
    if isinstance(remote, dict):
        times += [(f'RemoteUsage {name}', value) for name, value in remote.items()]
    return [(name, value) for name, value in times if name.endswith(('TimeStarted', 'TimeStopped'))]


@artifact_processor
def locServicesClientTimes(context):
    data_headers = (('Timestamp', 'datetime'), 'Time Key', 'Client', 'Authorization', 'Client Entry')
    entries, source_path = _client_entries(context)
    data_list = [(convert_cocoa_core_data_ts_to_utc(value), name, client, authorization, key)
                 for key, client, authorization, entry in entries
                 for name, value in _start_stop_times(entry)]
    return data_headers, data_list, source_path


@artifact_processor
def locServicesClientPermissions(context):
    data_headers = ('Client', 'Authorization', 'Supported Authorization Mask (as stored)')
    entries, source_path = _client_entries(context)
    data_list = [(client, authorization, entry.get('SupportedAuthorizationMask', ''))
                 for _, client, authorization, entry in entries if 'Authorization' in entry]
    return data_headers, data_list, source_path


@artifact_processor
def locServicesConfigLocationd(context):
    data_headers = ('Value', 'Key')
    data_list = []
    source_paths = []
    files = [(str(path), context.get_relative_path(str(path)).replace('\\', '/'))
             for path in context.get_files_found()]
    # The mobile file first. Archives do not list the two files in a fixed order.
    for file_found, _ in sorted(files, key=lambda f: '/root/' in f'/{f[1]}'):
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict) or not plist:
            continue
        source_paths.append(file_found)
        for key, value in plist.items():
            data_list.append((_lava_safe(value), key))

    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def locServicesConfigRoutined(context):
    data_headers = ('Value', 'Key')
    data_list = []
    plist, source_path = _load_plist(context, 'com.apple.routined.plist')
    if not plist:
        return data_headers, data_list, source_path

    for key, value in plist.items():
        if key != 'CloudKitAccountInfoCache':
            data_list.append((_lava_safe(value), key))

    return data_headers, data_list, source_path
