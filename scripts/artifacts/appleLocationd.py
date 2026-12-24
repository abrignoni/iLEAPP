__artifacts_v2__ = {
    "appleLocationd": {
        "name": "Location Services",
        "description": "The top-level keys and values of com.apple.locationd.plist, the preferences file of "
                       "the locationd process, including the Location Services on or off setting",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2023-10-03",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("LocationServicesEnabledIn8.0 is shown as Location Services Enabled and LastSystemVersion"
                 " as Last System Version; other keys keep their stored names. "
                 "steadinessClassificationNextClassificationTime, VO2MaxCloudKitLastForcedFetch, "
                 "kP6MWDNextEstimateTime, VO2MaxCloudKitManagerNextActivityTime, "
                 "VO2MaxRetrocomputeNextPreprocessingTime and "
                 "PlaceInferenceTimestampOfLastBestLocationRequestForFidelityLowWithPreciseLocation are "
                 "seconds since 2001-01-01 00:00:00 UTC and are shown in UTC without the fraction of a "
                 "second; a stored 0 is left as a number, not shown as a date. The unit comes from a "
                 "third-party decompile of locationd from iOS 17.6.1 "
                 "(https://github.com/SuperChaoM/iPhone15-3_17.6.1_21G101_Restore/tree/95df6b804bee0e01538eb2ddad0413609938d063/usr/libexec/locationd)."
                 " No other value is converted. lastFirmwareVersionForAllTagsSubmission and "
                 "lastTravelingWithAccessoriesMetricsSubmission also look like times, but no source for "
                 "their unit was found. In that code the keys with Next in the name schedule locationd's "
                 "own background tasks. They do not show that a task ran or any user activity, and they "
                 "can be well before or after the last write of the file. "
                 "steadinessClassificationNextClassificationTime can also hold a past time that locationd "
                 "set to look for older samples. VO2MaxCloudKitLastForcedFetch is when locationd last "
                 "recorded a forced CloudKit fetch request for its VO2 max data. It does not show that the"
                 " fetch completed. In that code the PlaceInference time is written when locationd starts "
                 "one kind of place inference request. It does not show where the device was or what made "
                 "the request."),
        "paths": ('*/mobile/Library/Preferences/com.apple.locationd.plist', ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "navigation",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 11 rows",
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "fsfull002_ios17": "iOS 17.1 | 11 rows",
            "hc_ios18_7": "iOS 18.7.8 | 10 rows",
            "iphone11_ios17": "iOS 17.3 | 12 rows",
            "iphone12_ios18": "iOS 18.7 | 10 rows",
            "iphone14plus_ios18": "iOS 18.0 | 9 rows",
            "otto_ios17": "iOS 17.5.1 | 12 rows",
            "abe_ios16": "iOS 16.5 | 11 rows",
            "felix23_ios16": "iOS 16.5 | 10 rows",
            "hickman_ios13": "iOS 13.3.1 | 7 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | 8 rows",
            "magnet_ios16": "iOS 16.1.1 | 10 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 10 rows",
            "belkactf6_tar": "iOS 16.3 | 7 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 11 rows",
            "falken_ios26": "iOS 26.2.1 | 11 rows",
            "hc_ios17_2": "iOS 17.2.1 | 10 rows",
            "hc_ios26": "iOS 26.5.2 | 12 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 10 rows",
            "hickman_ios15": "iOS 15.3.1 | 9 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 10 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 10 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 13 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_plist_file_content, device_info, convert_cocoa_core_data_ts_to_utc

# Written from, or compared with, CFAbsoluteTimeGetCurrent() in the locationd decompile linked in the notes:
# locationd_24.m:61190 with CLMobilityWalkingBoutService.m:1755-1762, CLVO2MaxCloudKitManager.m:737-738,
# CLPredictedWalkDistanceServiceCompanion.m:926 and 950, CLVO2MaxCloudKitManager.m:432 and 461,
# CLVO2MaxService.m:545 and 574, locationd_21.m:4362-4363.
COCOA_TIME_KEYS = (
    'steadinessClassificationNextClassificationTime',
    'VO2MaxCloudKitLastForcedFetch',
    'kP6MWDNextEstimateTime',
    'VO2MaxCloudKitManagerNextActivityTime',
    'VO2MaxRetrocomputeNextPreprocessingTime',
    'PlaceInferenceTimestampOfLastBestLocationRequestForFidelityLowWithPreciseLocation',
)

@artifact_processor
def appleLocationd(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.locationd.plist")
    data_list = []

    pl = get_plist_file_content(source_path)
    
    # Check if plist is valid before processing
    if not pl or not isinstance(pl, dict):
        return (), [], source_path
    
    for key, val in pl.items():
        if key == 'LocationServicesEnabledIn8.0':
            data_list.append(('Location Services Enabled', val))
            device_info("Settings", "Location Services Enabled", val, source_path)
        
        elif key == 'LastSystemVersion':
            data_list.append(('Last System Version', val))
            device_info("Settings", "Last System Version", val, source_path)
            
        elif key in COCOA_TIME_KEYS:
            val = convert_cocoa_core_data_ts_to_utc(val)
            data_list.append((key, val))
        else:
            data_list.append((key, val))
                
    data_headers = ('Property', 'Property Value')     
    return data_headers, data_list, source_path
