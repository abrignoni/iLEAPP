__artifacts_v2__ = {
    "timer": {
        "name": "Clock - Timers",
        "description": "Timers from com.apple.mobiletimerd.plist with the title, state, duration and sound, and "
                       "the fire time date and last modified date when they are stored",
        "author": "Mohammad Natiq Khan, Claude",
        "creation_date": "2024-12-22",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "When no timer is stored, the system creates a stopped one titled CURRENT_TIMER. The "
            "system sets that title, and a timer a person starts can use the same record, so a row "
            "with it does not by itself show whether a timer was used. On each of the 26 test images "
            "the plist holds one timer, in state 1 with that title and no fire time date. On the four "
            "iOS 26 images the plist also holds MTTimerStorageMigratedToCoreData set to true. On "
            "three of them (hc_ios26, hill_iphone15pro_ios26 and wilkerson_iphone16_ios26) timers are "
            "in table ZMTCDTIMER of local.sqlite, in the Library folder of the "
            "systemgroup.com.apple.mobiletimerd container under "
            "/private/var/containers/Shared/SystemGroup. This report does not read that store, so "
            "check it: on hc_ios26 it holds two timers and the plist one. The falken_ios26 archive "
            "does not hold that container. Timer State is 1 for a stopped timer, 2 for a paused one "
            "and 3 for a running one; the Stopwatch State codes are different. A timer that fires "
            "goes back to state 1. First Date is the date stored for the fire time (MTTimerTimeDate "
            "under MTTimerFireTime and $MTTimerDate), not the date the timer was created or first "
            "used. It is stored for a running timer. A stopped or paused timer stores an interval in "
            "its place, and First Date is then blank. Timer Time is the stored duration "
            "(MTTimerDuration), not a clock time or the time left. On a record the system created it "
            "is a default, so it need not be a time a person set. A record the system creates has no "
            "Last Modified. The code sets it when a record is changed later, for example when a timer "
            "is started, paused, stopped, fired or dismissed. It is filled on 5 of the 26 test "
            "images, and on each of those the record also holds a fired date and a dismissed date. A "
            "blank Last Modified does not show that no timer was used: on iphone11_ios17, hc_ios18_7 "
            "and hc_ios26 it is blank and the plist holds MTTimerLastTriggerDate. The plist can also "
            "hold when a timer fired or was dismissed (MTTimerFiredDate, MTTimerDismissedDate), when "
            "a timer last fired (MTTimerLastTriggerDate), when the timer list was last saved "
            "(MTTimerModifiedDate) and recent timer durations (kMTTimerDurationRecents, "
            "kMTTimerDurationLatest). These are not reported here, so check the source file for them. "
            "The meanings above were read in a third-party decompilation of iOS 18.2 (22C152) and "
            "were not checked for other versions: "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L169-L189, "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L552-L559 "
            "and "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L431-L447 "
            "(created timer), "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerManager.m#L946-L959 "
            "(states), "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerScheduler.m#L736-L751 "
            "(firing), "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L905-L924 "
            "and "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L1320-L1347 "
            "(fire time), "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L932-L980 "
            "and "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1262-L1292 "
            "(Last Modified) and "
            "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1519-L1539 "
            "(list saved)."
        ),
        "paths": ('*/mobile/Library/Preferences/com.apple.mobiletimerd.plist',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
        }
    }
}

import datetime
from scripts.ilapfuncs import artifact_processor, get_file_path, get_plist_file_content

@artifact_processor
def timer(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.mobiletimerd.plist")
    data_list = []

    pl = get_plist_file_content(source_path)
    if not pl or not isinstance(pl, dict):
        return (), [], source_path
    
    if 'MTTimers' in pl:
        if 'MTTimers' in pl['MTTimers']:
            for timers in pl['MTTimers']['MTTimers']:
                timers_dict = timers['$MTTimer']
                timer_title = timers_dict.get('MTTimerTitle', '')
                timer_state = timers_dict.get('MTTimerState', '')
                timer_duration = timers_dict.get('MTTimerDuration', '')
                timer_lastModified = timers_dict.get('MTTimerLastModifiedDate', '')
                timer_fireTime = timers_dict['MTTimerFireTime'].get('$MTTimerDate', '')
                timer_firstDate = ''
                
                if not timer_fireTime == '':
                    timer_firstDate = timer_fireTime.get('MTTimerTimeDate', '')

                data_list.append((
                    timer_firstDate, 
                    timer_lastModified, 
                    timer_title, 
                    timer_state, 
                    str(datetime.timedelta(seconds = timer_duration)), 
                    timers_dict['MTTimerSound']['$MTSound']['MTSoundToneID'] 
                    ))

    data_headers = (
            ('First Date', 'datetime'), 
            ('Last Modified', 'datetime'), 
            'Timer Title', 
            'Timer State', 
            'Timer Time', 
            'Timer Sound'
            )

    return data_headers, data_list, source_path
