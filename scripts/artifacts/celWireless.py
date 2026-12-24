__artifacts_v2__ = {
    "celWireless": {
        "name": "Cellular Wireless",
        "description": "Lists the top-level keys of com.apple.commcenter.plist and "
                       "com.apple.commcenter.device_specific_nobackup.plist, with their values shown as text",
        "author": "@abrignoni, Claude",
        "creation_date": "2024-10-22",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Values stored as plist dates are UTC and are shown without a zone. Numbers are shown as "
                 "stored, including those under a key named as a time; Device Data shows some of "
                 "them converted. What each time marks is not established.",
        "paths": ('*wireless/Library/Preferences/com.apple.commcenter.plist', 
                  '*wireless/Library/Preferences/com.apple.commcenter.device_specific_nobackup.plist'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "antenna",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 53 rows",
            "dexter_ios18": "iOS 18.3.2 | 65 rows",
            "felix_ios17": "iOS 17.6.1 | 60 rows",
            "fsfull002_ios17": "iOS 17.1 | 60 rows",
            "hc_ios18_7": "iOS 18.7.8 | 48 rows",
            "iphone11_ios17": "iOS 17.3 | 62 rows",
            "iphone12_ios18": "iOS 18.7 | 56 rows",
            "iphone14plus_ios18": "iOS 18.0 | 63 rows",
            "otto_ios17": "iOS 17.5.1 | 62 rows",
            "abe_ios16": "iOS 16.5 | 53 rows",
            "felix23_ios16": "iOS 16.5 | 52 rows",
            "hickman_ios13": "iOS 13.3.1 | 52 rows",
            "hickman_ios14": "iOS 14.3 | 58 rows",
            "jess_ios15": "iOS 15.0.2 | 58 rows",
            "magnet_ios16": "iOS 16.1.1 | 55 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 58 rows",
            "belkactf6_tar": "iOS 16.3 | 10 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 60 rows",
            "falken_ios26": "iOS 26.2.1 | 66 rows",
            "hc_ios17_2": "iOS 17.2.1 | 63 rows",
            "hc_ios26": "iOS 26.5.2 | 70 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 57 rows",
            "hickman_ios15": "iOS 15.3.1 | 50 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 74 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 64 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 84 rows",
        }
    }
}

import os
from scripts.ilapfuncs import device_info, artifact_processor, get_plist_file_content

@artifact_processor
def celWireless(context):
    data_list = []
    source_files = set()
    for filepath in context.get_files_found():
        basename = os.path.basename(filepath)
        if basename in ["com.apple.commcenter.device_specific_nobackup.plist", "com.apple.commcenter.plist"]:
            source_files.add(str(filepath))
            plist = get_plist_file_content(filepath)
            for key, val in plist.items():
                data_list.append((key, str(val), context.get_relative_path(filepath)))
                if key == "ReportedPhoneNumber":
                    device_info("Cellular", "Reported Phone Number", val, filepath)
                elif key == "CDMANetworkPhoneNumberICCID":
                    device_info("Cellular", "CDMA Network Phone Number ICCID", val, filepath)
                elif key == "imei":
                    device_info("Cellular", "IMEI", val, filepath)
                elif key == "LastKnownICCID":
                    device_info("Cellular", "Last Known ICCID", val, filepath)
                elif key == "meid":
                    device_info("Cellular", "MEID", val, filepath)
    
    data_headers = ('Data Key', 'Data Value', 'Source File')
    
    return data_headers, data_list, '\n'.join(sorted(source_files))
