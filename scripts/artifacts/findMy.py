__artifacts_v2__ = {
    "findMy": {
        "name": "Find My iPhone Settings",
        "description": "Keys and values of the Find My iPhone FMIPAccounts.plist",
        "author": "@abrignoni",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-06-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The addTime value is shown under the key name 'Find My iPhone Add Time', read as "
                 "Unix seconds in UTC; what the time marks is not established. Other keys are "
                 "shown as stored.",
        "paths": ('*/mobile/Library/Preferences/com.apple.icloud.findmydeviced.FMIPAccounts.plist',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 6 rows",
            "fsfull002_ios17": "iOS 17.1 | 6 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "iphone11_ios17": "iOS 17.3 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 5 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 6 rows",
            "abe_ios16": "iOS 16.5 | 6 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios13": "iOS 13.3.1 | 5 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | 5 rows",
        }
    }
}

import plistlib
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor


@artifact_processor
def findMy(context):
    data_headers = ('Key', 'Value')
    data_list = []

    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('FMIPAccounts.plist'):
            source_path = file_found
            break
    if not source_path:
        return data_headers, data_list, ''

    with open(source_path, 'rb') as fp:
        pl = plistlib.load(fp)

    for key, val in pl.items():
        if key == 'addTime':
            try:
                val = datetime.fromtimestamp(val, tz=timezone.utc)
                key = 'Find My iPhone Add Time'
            except (TypeError, ValueError, OSError):
                pass
        data_list.append((key, val))

    return data_headers, data_list, context.get_relative_path(source_path)
