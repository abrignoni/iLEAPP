__artifacts_v2__ = {
    "deviceDatam": {
        "name": "Device Data",
        "description": "Lists the top-level keys of com.apple.commcenter.device_specific_nobackup.plist, with "
                       "their values shown as text: device identifiers, the reported phone number, carrier "
                       "and roaming values, times and others",
        "author": "@abrignoni, Claude",
        "creation_date": "2024-10-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("kCKUploadDate is read as days since 1970-01-01, launchTimestamps in "
                 "dataUsageBreadcrumbsSection as Unix seconds, and AccountCreationTimestamp, "
                 "kEuiccTicketPrefetchTimestamp and AddOnRemotePlanListExpiryTime as seconds since "
                 "2001-01-01 UTC, with the stored value beside each. No vendor source was found for these "
                 "units. Three agree with kLastUploadTimestamp, a plist date in the same file: a "
                 "launchTimestamps entry is less than 90 seconds before it on fsfull002_ios17 and "
                 "iphone11_ios17, and AddOnRemotePlanListExpiryTime is 15 days after it, less than a "
                 "minute short, on dexter_ios18 and hc_ios26. kCKUploadDate is the same UTC date as it on "
                 "cookbook_ios1751, falken_ios26 and felix_ios17. AccountCreationTimestamp and "
                 "kEuiccTicketPrefetchTimestamp rest on plausible dates only. What each time marks is not "
                 "established: on cookbook_ios1751 and felix_ios17 kEuiccTicketPrefetchTimestamp is later "
                 "than the file's modified time. A 1970 or 2001 date comes from a very small stored "
                 "number, such as 0 on hc_ios18_7, and should not be read as the date of an event. Values "
                 "stored as plist dates are UTC, shown without a zone. Only the first matching file is "
                 "read."),
        "paths": ('*wireless/Library/Preferences/com.apple.commcenter.device_specific_nobackup.plist',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 35 rows",
            "dexter_ios18": "iOS 18.3.2 | 44 rows",
            "felix_ios17": "iOS 17.6.1 | 39 rows",
            "fsfull002_ios17": "iOS 17.1 | 41 rows",
            "hc_ios18_7": "iOS 18.7.8 | 32 rows",
            "iphone11_ios17": "iOS 17.3 | 43 rows",
            "iphone12_ios18": "iOS 18.7 | 40 rows",
            "iphone14plus_ios18": "iOS 18.0 | 43 rows",
            "otto_ios17": "iOS 17.5.1 | 43 rows",
            "abe_ios16": "iOS 16.5 | 35 rows",
            "felix23_ios16": "iOS 16.5 | 33 rows",
            "hickman_ios13": "iOS 13.3.1 | 32 rows",
            "hickman_ios14": "iOS 14.3 | 37 rows",
            "jess_ios15": "iOS 15.0.2 | 38 rows",
            "magnet_ios16": "iOS 16.1.1 | 36 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 39 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 40 rows",
            "falken_ios26": "iOS 26.2.1 | 47 rows",
            "hc_ios17_2": "iOS 17.2.1 | 43 rows",
            "hc_ios26": "iOS 26.5.2 | 48 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 38 rows",
            "hickman_ios15": "iOS 15.3.1 | 33 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 52 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 42 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 59 rows",
        }
    }
}

import plistlib
from datetime import datetime, timedelta, timezone
from scripts.ilapfuncs import artifact_processor, device_info, webkit_timestampsconv

@artifact_processor
def deviceDatam(context):
    data_list = []
    file_found = str(context.get_files_found()[0])
    
    timestamp_keys = [
        'AccountCreationTimestamp',
        'kEuiccTicketPrefetchTimestamp',
        'AddOnRemotePlanListExpiryTime',
        'dataUsageBreadcrumbsSection',
        'kCKUploadDate'
    ]
    
    with open(file_found, "rb") as fp:
        pl = plistlib.load(fp)
        for key, val in pl.items():
            if key == 'imeis':
                device_info("Device Information", "IMEIs", val, file_found)
            elif key == 'ReportedPhoneNumber':
                device_info("Device Information", "Reported Phone Number", val, file_found)
            
            # Convert timestamps to human readable format
            if key in timestamp_keys:
                try:
                    if key == 'dataUsageBreadcrumbsSection':
                        # Any other member of the dictionary is kept as stored
                        converted_times = [f"{datetime.fromtimestamp(ts, tz=timezone.utc)} (original: {ts})" for ts in val['launchTimestamps']]
                        val = str({**val, 'launchTimestamps': converted_times})
                    elif key == 'kCKUploadDate':
                        # Convert days since Unix epoch
                        epoch = datetime(1970, 1, 1)
                        converted_time = epoch + timedelta(days=int(val))
                        val = f"{converted_time.date()} (original: {val})"
                    else:
                        # Convert from Apple epoch timestamp
                        converted_time = webkit_timestampsconv(float(val))
                        val = f"{converted_time} (original: {val})" if converted_time != '' else str(val)
                except Exception:  # pylint: disable=broad-exception-caught
                    val = str(val)
                    
            data_list.append((key, str(val)))
                
    data_headers = ('Property', 'Property Value')
    return data_headers, data_list, file_found

