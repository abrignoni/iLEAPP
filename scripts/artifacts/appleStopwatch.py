__artifacts_v2__ = {
    "stopwatch": {
        "name": "Clock - Stopwatch",
        "description": "Stopwatch start date, state and lap intervals from com.apple.mobiletimerd.plist",
        "author": "Mohammad Natiq Khan, Claude",
        "creation_date": "2024-12-22",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Stopwatch Time is the sum of the stored laps (MTStopwatchLaps) and the current interval "
                 "(MTStopwatchCurrentInterval), computed by this module. The highest numbered lap is the "
                 "stored current interval, not an entry in the stored lap list. No lap row is written when"
                 " no lap is stored and the current interval is 0. State 0 with a time of 0:00:00 is what "
                 "a new or a reset stopwatch holds, so that row does not show that the stopwatch was used."
                 " Stopwatch State is 0 for a new or reset stopwatch, 1 when paused and 2 when running. "
                 "The meaning of any other value is not established. Start Date (MTStopwatchStartDate) is "
                 "set when the stopwatch is started or resumed and when a lap is taken, and is cleared on "
                 "pause and reset, so it may be later than the first start. While the stopwatch runs, "
                 "Stopwatch Time is not the elapsed time: the record is saved when the stopwatch is "
                 "started, paused, resumed or reset or a lap is taken, not at each display update. The "
                 "interval is computed as the time since Start Date plus MTStopwatchOffset, the time the "
                 "current lap counted before the last pause. A record saved when a lap is taken may still "
                 "hold that lap's interval, and Stopwatch Time may then count it twice. These meanings "
                 "were read in a third-party decompilation of iOS 18.2 (22C152) and were not checked for "
                 "other versions: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimerSupport.framework/MobileTimerSupport.m"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTStopwatch.m."
                 " Every stopwatch record on the corpus images in the sample data holds state 0, no laps "
                 "and no start date, so the other states, laps and Start Date were not seen on those "
                 "images."),
        "paths": ('*/mobile/Library/Preferences/com.apple.mobiletimerd.plist',),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "clock",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
        }
    }
}

import datetime
from scripts.ilapfuncs import (artifact_processor, convert_plist_date_to_utc, get_file_path,
                              get_plist_file_content)

@artifact_processor
def stopwatch(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.mobiletimerd.plist")
    data_list = []

    pl = get_plist_file_content(source_path)
    if not pl or not isinstance(pl, dict):
        return (), [], source_path
    
    if 'MTStopwatches' in pl:
        if 'MTStopwatches' in pl['MTStopwatches']:
            for stop_watch in pl['MTStopwatches']['MTStopwatches']:
                stop_watches_dict = stop_watch['$MTStopwatch']
                stop_watch_time = stop_watches_dict.get('MTStopwatchCurrentInterval', 0)
                stop_watch_state = stop_watches_dict.get('MTStopwatchState', '')
                stop_watch_start_date = stop_watches_dict.get('MTStopwatchStartDate', '')
                stop_watch_lapses = list(stop_watches_dict.get('MTStopwatchLaps', []))
                # No stored laps and no interval: there is no lap to show
                if stop_watch_lapses or stop_watch_time:
                    stop_watch_lapses.append(stop_watch_time)
                stop_watch_total_time = sum(stop_watch_lapses)
                stop_watch_lap_count = len(stop_watch_lapses)

                data_list.append((
                    convert_plist_date_to_utc(stop_watch_start_date),
                    stop_watch_state, 
                    str(datetime.timedelta(seconds = stop_watch_total_time)), 
                    '', 
                    ''
                    ))

                for index, val in enumerate(stop_watch_lapses[::-1]):
                    data_list.append((
                        '', 
                        '', 
                        '', 
                        "Lap " + str(stop_watch_lap_count - index), 
                        str(datetime.timedelta(seconds = val))
                        ))

    data_headers = (
        ('Start Date', 'datetime'), 
        'Stopwatch State', 
        'Stopwatch Time', 
        'Stopwatch Lap', 
        'Stopwatch Lap Time', 
        )
    return data_headers, data_list, source_path
