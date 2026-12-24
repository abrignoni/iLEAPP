# pylint: disable=W0611,W0613
__artifacts_v2__ = {
    "messageRetention": {
        "name": "iOS Message Retention",
        "description": ("Message retention values stored in com.apple.MobileSMS.plist under the keys "
                 "KeepMessageForDays and SSKeepMessages. One row per key found, or one 'No value' row for "
                 "a file with neither key."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2023-10-03",
        "version": "0.5",
        "date": "2023-10-04",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Setting names the file and, when a retention key was found, the stored key the row was "
                 "read from (KeepMessageForDays or SSKeepMessages). A file can hold both keys and then "
                 "yields a row for each. Data Value reads Forever for a stored 0, 1 Year for 365 and 30 "
                 "Days for 30; any other value is reported as 'Unrecognized value:' followed by the stored"
                 " value. That mapping is published by Smarter Forensics "
                 "(https://smarterforensics.com/2024/08/ios-17-the-forever-setting-that-isnt-or-is-it/); "
                 "no Apple source for the stored numbers was found. The same page reports that on iOS 17 "
                 "the current setting is in SSKeepMessages and KeepMessageForDays can hold an older one, "
                 "so when the two rows differ do not treat KeepMessageForDays as the current setting "
                 "without other support. Which key later releases use is not established. Of the 9 listed "
                 "images on iOS 18 and 26, 8 hold SSKeepMessages, 5 of them with KeepMessageForDays as "
                 "well. wilkerson_iphone16_ios26 (iOS 26.5.2) holds KeepMessageForDays and not "
                 "SSKeepMessages. A file with neither key yields 'No value'. The same page says that on "
                 "iOS 13 and earlier a missing KeepMessageForDays meant Forever, and that on any version "
                 "the key may be missing if the default was never changed. Neither statement was tested "
                 "here. A file that could not be read also yields 'No value', and the run log records the "
                 "read error. The Preferences folder can hold com.apple.MobileSMS.plist and "
                 "com.apple.mobileSMS.plist as two different files, as on 7 of the 26 images tested, and "
                 "every found file is read. On those 7 images the lowercase-spelled file held three "
                 "IMDCKBackupController* keys and no retention key, so it is reported as 'No value'. Where"
                 " the report folder is on a case-insensitive volume, whichever of the two is copied "
                 "second is saved under a name tagged ~case-. The Path of its rows points at that copy, "
                 "Setting keeps the original file name, and the run log records the source. A folder of "
                 "extracted files on a case-insensitive volume can hold only one of the two files, so the "
                 "other may already be missing. Reference: Apple Support, 'Delete messages and "
                 "attachments', "
                 "https://support.apple.com/guide/iphone/delete-messages-and-attachments-iph2c9c4bfcb/ios"),
        "paths": ('*/mobile/Library/Preferences/com.apple.[Mm]obileSMS.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message-circle",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 3 rows; both spellings present",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 3 rows; both spellings present",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows; both spellings present",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 2 rows; both spellings present",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows; both spellings present",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 3 rows; both spellings present",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows; both spellings present",
        }
    }
}

from datetime import datetime
import os
from scripts.ilapfuncs import artifact_processor, get_plist_file_content, device_info

# Values published by Smarter Forensics, linked in the notes. Anything else is reported as stored.
_KEEP_VALUES = {0: 'Forever', 365: '1 Year', 30: '30 Days'}

# Two keys have been seen holding this preference; both are read and each row
# is labelled with the key it came from.
_KEEP_KEYS = ('KeepMessageForDays', 'SSKeepMessages')


def _describe(val):
    """Retention value as text. Anything unrecognized is reported as stored."""
    # dict.get would raise on an unhashable value, so only look up what can be a key.
    if isinstance(val, int):
        label = _KEEP_VALUES.get(val)
        if label:
            return label
    return f'Unrecognized value: {val}'


@artifact_processor
def messageRetention(context):
    seeker = context.get_seeker()
    data_headers = ('Setting', 'Data Value', 'Path')
    data_list = []

    # One bracket class in paths, never one pattern per spelling. os.path.normcase
    # folds case on Windows, so two case-variant patterns compile to the same thing.
    #
    # Both spellings can be present at once. iOS APFS is case-sensitive and 7 of the
    # 26 tested images carry com.apple.MobileSMS.plist and com.apple.mobileSMS.plist
    # here as different files. The seeker preserves case-variant copies under
    # distinct destination names, so every found file is read directly; each row
    # labels the source spelling and its path points at the copy holding the bytes
    # that produced it.
    source_paths = set()
    for source_path in sorted({str(p) for p in context.get_files_found()}):
        info = seeker.file_infos.get(source_path)
        filename = os.path.basename(info.source_path) if info else \
            os.path.basename(source_path)
        source_paths.add(source_path)
        rel_path = context.get_relative_path(source_path)
        pl = get_plist_file_content(source_path)

        found = False
        for key in _KEEP_KEYS:
            if key not in pl:
                continue
            keep_val = _describe(pl[key])
            setting = f'{filename} - Keep Messages for Days ({key})'
            data_list.append((setting, keep_val, rel_path))
            device_info('Messages Settings', setting, keep_val, source_path)
            found = True

        if not found:
            setting = f'{filename} - Keep Messages for Days'
            data_list.append((setting, 'No value', rel_path))
            device_info('Messages Settings', setting, 'No value', source_path)

    return data_headers, data_list, '\n'.join(sorted(source_paths))
