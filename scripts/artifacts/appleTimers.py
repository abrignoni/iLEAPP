__artifacts_v2__ = {
    "timer": {
        "name": "Clock - Timers",
        "description": ("Timers from com.apple.mobiletimerd.plist with the title, state, duration and sound, and "
                 "the dates stored for its fire time, its last firing, its dismissal and its last change"),
        "author": "Mohammad Natiq Khan, Claude",
        "creation_date": "2024-12-22",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("When no timer is stored, the system creates a stopped one titled CURRENT_TIMER. The system sets "
                 "that title, and a timer a person starts can use the same record, so a row with it does not by "
                 "itself show whether a timer was used. On each of the 26 test images the plist holds one timer, in "
                 "state 1 with that title and no fire time date. On the four iOS 26 images the plist also holds "
                 "MTTimerStorageMigratedToCoreData set to true. On three of them (hc_ios26, hill_iphone15pro_ios26 "
                 "and wilkerson_iphone16_ios26) timers are in table ZMTCDTIMER of local.sqlite, in the Library "
                 "folder of the systemgroup.com.apple.mobiletimerd container under "
                 "/private/var/containers/Shared/SystemGroup. Clock - Timers (Database) reads that store. On those "
                 "three images it repeats the timer in this report, and on hc_ios26 it holds a second one. The "
                 "falken_ios26 archive holds no such database. Timer State is 1 for a stopped timer, 2 for a paused "
                 "one and 3 for a running one; the Stopwatch State codes are different. A timer that fires goes back "
                 "to state 1. Fire Time Date is the date stored for the fire time (MTTimerTimeDate under "
                 "MTTimerFireTime and $MTTimerDate), not the date the timer was created or first used. It is when a "
                 "running timer is due to go off. A stopped or paused timer stores an interval in its place, and "
                 "Fire Time Date is then blank. Fired Date (MTTimerFiredDate) is the time the timer was due, stored "
                 "when it fired. The firing itself can be later. Dismissed Date (MTTimerDismissedDate) is when it "
                 "was dismissed. Both are cleared when the timer is started again. Last Trigger Date (any timer) is "
                 "MTTimerLastTriggerDate, one value for the whole plist: the due time of the last timer that fired, "
                 "whichever timer it was. It is the same on every row of a plist and can be filled when Fired Date "
                 "is blank. On the 26 test images Fired Date and Dismissed Date are filled on 5, where Fired Date "
                 "equals the last trigger date, and the last trigger date is filled on 8. Dates are UTC and are cut "
                 "to the whole second. A blank date means the plist holds none, or holds one outside the range this "
                 "tool can read, which the run log then says. None of the 26 images held such a date for a timer. "
                 "Timer Duration is the stored duration (MTTimerDuration), not a clock time or the time left. On a "
                 "record the system created it is a default, so it need not be a time a person set. A record the "
                 "system creates has no Last Modified. The code sets it when a record is changed later, for example "
                 "when a timer is started, paused, stopped, fired or dismissed. It is filled on the same 5 images as "
                 "Fired Date. Blank dates on a timer do not show that no timer was used: on iphone11_ios17, "
                 "hc_ios18_7 and hc_ios26 only the last trigger date is filled. The plist can also hold when the "
                 "timer list was last saved (MTTimerModifiedDate). It is not reported, so check the source file for "
                 "it. The recent, latest and favorite timer durations in the same plist are in Clock - Timer "
                 "Durations. The default timer length (MTTimerDefaultDuration) is not reported, so check the source "
                 "file for it. The meanings above were read in a third-party decompilation of iOS 18.2 (22C152) and "
                 "were not checked for other versions: "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L169-L189, "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L552-L559 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L431-L447 "
                 "(created timer), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerManager.m#L946-L959 "
                 "(states), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerScheduler.m#L736-L751 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerScheduler.m#L885-L931 "
                 "(firing), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerScheduler.m#L1028-L1043 "
                 "(last trigger), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1134-L1150 "
                 "(dismissing), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1294-L1299 "
                 "(cleared at a new start), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L905-L924 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L1320-L1347 "
                 "(fire time), "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L932-L980 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1262-L1292 "
                 "(Last Modified) and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1519-L1539 "
                 "(list saved)."),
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
    },
    "timerDurations": {
        "name": "Clock - Timer Durations",
        "description": ("Timer lengths saved in com.apple.mobiletimerd.plist as recent, latest or favorite, with their "
                 "title, sound and stored Last Modified date. The system can save a latest entry without a timer "
                 "being started"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Rows come from three keys of com.apple.mobiletimerd.plist, and Saved Under says which: Recents "
                 "(kMTTimerDurationRecents), Latest (can be saved by the system) (kMTTimerDurationLatest) or "
                 "Favorites (kMTTimerDurationFavorites). A row is a timer length with its title and sound, not a "
                 "timer that exists now. The meanings given here were read in a third-party decompilation of iOS "
                 "18.2 (22C152) and were not checked for other versions. In that code the timer service saves the "
                 "length as Latest and adds it to Recents when a timer starts or resumes "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDurationManager.m#L515-L564), "
                 "and Last Modified is the time the saved entry was made "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDuration.m#L151-L160). "
                 "A Recents row can therefore show when a timer was started or resumed, its full length and its "
                 "title. It does not prove it alone: a separate call adds a recent duration without a timer "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1868-L1889). "
                 "Starting the same length and title again, ignoring upper and lower case, replaces the Latest entry "
                 "and leaves the Recents entry as it was, so the time and the sound on a Recents row can be those of "
                 "an earlier start "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDurationManager.m#L191-L204 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDuration.m#L201-L219). "
                 "The title is blank for a timer titled CURRENT_TIMER "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDurationManager.m#L566-L587 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimer.m#L280-L286). "
                 "Recents keeps up to 20 entries, and an entry can be removed from it "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerDurationManager.m#L167-L189), "
                 "so a timer that is not listed may still have been used. A Latest row with no Recents row of the "
                 "same length and title does not show that a person set or started a timer. A separate call also "
                 "saves a Latest entry without a timer "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1960-L1981). "
                 "When MTTimerStorageVersion in the plist is at least 1 and below 3, the service saves the length of "
                 "the existing timer as Latest when it loads its timers, and Last Modified is then the time of that "
                 "load "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L367-L369 "
                 "and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L430-L445). "
                 "Five of the 26 test images hold only such a row, all on iOS 17. On four of them (felix_ios17, "
                 "fsfull002_ios17, hc_ios17_2 and otto_ios17) the stored version is 2 and the row is 15 minutes with "
                 "no title, the same length as the one timer in the plist, which fits that load. On iphone11_ios17 "
                 "the version is 3 and the length is 5 minutes. The timer list was saved about 2 seconds after Last "
                 "Modified, and in that code saving the list also sets the version to 3 "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MobileTimer.framework/MTTimerStorage.m#L1519-L1539), "
                 "so the version may have been lower when the row was saved. What saved that row is not established. "
                 "Only hc_ios18_7 and hc_ios26 hold Recents, the same two entries on both, and Latest repeats one of "
                 "them, so do not add the rows up. The iOS 26 database holds those two entries too, in Clock - Timer "
                 "Durations (Database). The other 19 images hold none of the three keys, and no image holds "
                 "Favorites, so that key was read with synthetic records only. Dates are UTC and are cut to the "
                 "whole second. Timer Sound is the tone identifier, or the media library item number when no tone is "
                 "stored. The type, vibration and volume of the sound are not reported."),
        "paths": ('*/mobile/Library/Preferences/com.apple.mobiletimerd.plist',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 3 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        }
    },
    "timerDatabase": {
        "name": "Clock - Timers (Database)",
        "description": (
            "Timers from the Clock database (local.sqlite) that iOS 26 keeps in the "
            "com.apple.mobiletimerd system group container, with the title, state, duration, sound "
            "and stored dates"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Rows come from table ZMTCDTIMER of local.sqlite in the "
                 "systemgroup.com.apple.mobiletimerd container. Three of the four iOS 26 test images hold "
                 "that database; the falken_ios26 archive holds no such database. No row on those images "
                 "shows that a timer was used. All four are stopped timers of 15 minutes with the title "
                 "CURRENT_TIMER and no dates, which matches the record the system creates (see the notes "
                 "of Clock - Timers). Three of them repeat the row Clock - Timers gives, with the same "
                 "timer identifier. The fourth is a second record on hc_ios26 that "
                 "com.apple.mobiletimerd.plist does not hold. The two can differ. In a third-party "
                 "decompilation of iOS 26.1 (23B85), the timer service loads its timers from this database"
                 " once the plist holds MTTimerStorageMigratedToCoreData set to true "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerStorage.mm#L584-L621"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerStorage.mm#L641-L658)."
                 " Fire Time Date is when a running timer is due to go off. ZFIRETIME holds a date for a "
                 "running timer and an interval for any other, and the column is then blank "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimer.mm#L1370-L1402"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerDate.mm#L109)."
                 " Fired Date is the time the timer was due, stored when it fired. The firing itself can "
                 "be later "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerScheduler.mm#L712-L729"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerScheduler.mm#L881-L923)."
                 " Dismissed Date is when it was dismissed "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerStorage.mm#L1654-L1665)."
                 " A change to the record sets Last Modified, and starting the timer again clears Fired "
                 "Date and Dismissed Date "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerStorage.mm#L1900-L1916)."
                 " Fired Date, Dismissed Date, Fire Time Date and Last Modified are blank on every row of "
                 "the test images, so their reading was checked with synthetic records only. Fired Date, "
                 "Dismissed Date and Last Modified are read as seconds since 2001-01-01 UTC, the reading "
                 "that gives the plist's dates for the alarms and timer durations in the same database. "
                 "Fire Time Date is read from the date stored in ZFIRETIME. Dates are cut to the whole "
                 "second. Timer State uses the codes in the notes of Clock - Timers, which were read in "
                 "iOS 18.2 code: 1 stopped, 2 paused, 3 running. Timer Sound is the tone identifier, or "
                 "the media library item number when no tone is stored. Timer ID is the stored identifier, "
                 "shown as hex when it is not 16 bytes. Not reported: the stored interval, the "
                 "timer's URL (it repeats the identifier), the "
                 "Siri and timer context fields (empty on all four rows), and the type, vibration and "
                 "volume of the sound. Tables ZAKCDALARM, ZAKCDATTRIBUTES and ZAKCDAUTHORIZATION of this "
                 "database are not read by any Clock report. They held no rows on the three images, so "
                 "check them on others. Alarms and timer durations of the same database are in Clock - "
                 "Alarms (Database) and Clock - Timer Durations (Database)."),
        "paths": ('*/Shared/SystemGroup/*/Library/local.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 0 rows (database not in the archive)",
        }
    },
    "timerDurationsDatabase": {
        "name": "Clock - Timer Durations (Database)",
        "description": ("Timer durations saved in the Clock database (local.sqlite) that iOS 26 keeps in the "
                 "com.apple.mobiletimerd system group container, with their title, sound and stored Last "
                 "Modified date"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Rows come from table ZMTCDTIMERDURATION of local.sqlite in the "
                 "systemgroup.com.apple.mobiletimerd container. A row is a timer length with its title and"
                 " sound, not a timer that exists now. In a third-party decompilation of iOS 26.1 (23B85),"
                 " the timer service saves one when a timer starts or resumes "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerDurationManager.mm#L855-L904),"
                 " and Last Modified is the time it was made "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerDuration.mm#L16-L26)."
                 " A row can therefore show when a timer was started or resumed, its full length and its "
                 "title. It does not prove it alone: the same code has a separate call that adds a recent "
                 "duration without a timer "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerStorage.mm#L2582-L2598)."
                 " That code keeps one entry for a length and title in the list it holds in memory "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerDurationManager.mm#L366-L415,"
                 " "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTTimerDuration.mm#L120-L139)."
                 " Whether a second start with the same length and title renews the time in the database "
                 "is not established. Only hc_ios26 holds rows, two of them. The last trigger date in "
                 "com.apple.mobiletimerd.plist falls 120 seconds after Last Modified on the 120 second "
                 "row, to within 0.02 seconds. Both rows are also in that plist under "
                 "kMTTimerDurationRecents with the same title and the same time, and Clock - Timer "
                 "Durations reports them. The hc_ios18_7 plist holds the same two entries, so "
                 "they were saved "
                 "before the update to iOS 26. hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 hold "
                 "the table with no rows, and the falken_ios26 archive holds no such database. Last "
                 "Modified is stored as seconds since 2001-01-01 UTC. Latest, Valid Recent and Favorite "
                 "are ZLATEST, ZVALIDRECENT and ZISFAVORITE as stored, 1 or 0 on these rows. Their meaning"
                 " is taken from the column names only. Timer Sound is the tone identifier, or the media "
                 "library item number when no tone is stored. The type, vibration and volume of the sound "
                 "are not reported."),
        "paths": ('*/Shared/SystemGroup/*/Library/local.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows (database not in the archive)",
        }
    }
}

import datetime
import sqlite3
import uuid

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, convert_plist_date_to_utc,
                               does_table_exist_in_db, get_file_path, get_plist_content, get_plist_file_content,
                               get_sqlite_db_records, logfunc, null_absent_columns, sqlite_databases)

# The tone, or the media library item, a ZMTCDSOUND row names. An item number of 0 is no item.
_SOUND = """CASE WHEN s.ZTONEIDENTIFIER IS NOT NULL THEN s.ZTONEIDENTIFIER
                WHEN s.ZMEDIAITEMIDENTIFIER <> 0 THEN 'media item: ' || s.ZMEDIAITEMIDENTIFIER END"""

_TIMERS = f"""
    SELECT t.ZFIRETIME, t.ZFIREDDATE, t.ZDISMISSEDDATE, t.ZLASTMODIFIEDDATE, t.ZTITLE, t.ZSTATE, t.ZDURATION,
           {_SOUND} AS SOUND, t.ZMTID
    FROM ZMTCDTIMER t LEFT JOIN ZMTCDSOUND s ON s.Z_PK = t.ZSOUND
    ORDER BY t.Z_PK"""

_DURATIONS = f"""
    SELECT d.ZLASTMODIFIED, d.ZTITLE, d.ZDURATION, {_SOUND} AS SOUND, d.ZLATEST, d.ZVALIDRECENT, d.ZISFAVORITE
    FROM ZMTCDTIMERDURATION d LEFT JOIN ZMTCDSOUND s ON s.Z_PK = d.ZSOUND
    ORDER BY d.ZLASTMODIFIED"""

# Each key of the plist that holds saved durations as a keyed archive, and its name in the report.
_DURATION_KEYS = (('kMTTimerDurationRecents', 'Recents'),
                  ('kMTTimerDurationLatest', 'Latest (can be saved by the system)'),
                  ('kMTTimerDurationFavorites', 'Favorites'))


@artifact_processor
def timer(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.mobiletimerd.plist")
    data_list = []

    pl = get_plist_file_content(source_path)
    if not pl or not isinstance(pl, dict):
        return (), [], source_path
    
    # One value for the whole plist, whichever timer it was.
    last_trigger = pl.get('MTTimerLastTriggerDate', '')

    if 'MTTimers' in pl:
        if 'MTTimers' in pl['MTTimers']:
            for timers in pl['MTTimers']['MTTimers']:
                timers_dict = timers['$MTTimer']
                timer_title = timers_dict.get('MTTimerTitle', '')
                timer_state = timers_dict.get('MTTimerState', '')
                timer_duration = timers_dict.get('MTTimerDuration', '')
                timer_lastModified = timers_dict.get('MTTimerLastModifiedDate', '')
                timer_fired = timers_dict.get('MTTimerFiredDate', '')
                timer_dismissed = timers_dict.get('MTTimerDismissedDate', '')
                timer_fireTime = timers_dict['MTTimerFireTime'].get('$MTTimerDate', '')
                timer_fireTimeDate = ''
                
                if not timer_fireTime == '':
                    timer_fireTimeDate = timer_fireTime.get('MTTimerTimeDate', '')

                data_list.append((
                    convert_plist_date_to_utc(timer_fired),
                    convert_plist_date_to_utc(timer_dismissed),
                    convert_plist_date_to_utc(timer_fireTimeDate),
                    convert_plist_date_to_utc(last_trigger),
                    convert_plist_date_to_utc(timer_lastModified),
                    timer_title, 
                    timer_state, 
                    str(datetime.timedelta(seconds = timer_duration)), 
                    timers_dict['MTTimerSound']['$MTSound']['MTSoundToneID'] 
                    ))

    data_headers = (
            ('Fired Date', 'datetime'),
            ('Dismissed Date', 'datetime'),
            ('Fire Time Date', 'datetime'),
            ('Last Trigger Date (any timer)', 'datetime'),
            ('Last Modified', 'datetime'), 
            'Timer Title', 
            'Timer State', 
            'Timer Duration',
            'Timer Sound'
            )

    return data_headers, data_list, source_path


def _database_rows(context, table, query, make_row):
    """The rows of one table from every matched database that has it, and the databases read."""
    data_list, sources = [], []
    for database in sqlite_databases(context.get_files_found()):
        # local.sqlite is a common name, so the store is known by its table.
        if not does_table_exist_in_db(database, table):
            continue
        sources.append(database)
        try:
            for record in get_sqlite_db_records(database, null_absent_columns(database, query)):
                data_list.append(make_row(record))
        except sqlite3.Error as ex:
            logfunc(f'Clock database: {context.get_relative_path(database)}: {table} not fully read: {ex}')
    return data_list, '\n'.join(sources)


def _duration(seconds):
    return '' if seconds is None else str(datetime.timedelta(seconds=seconds))


def _identifier(value):
    """A stored 16 byte identifier as a UUID, and any other length as hex."""
    if not value:
        return ''
    return str(uuid.UUID(bytes=value)).upper() if len(value) == 16 else value.hex().upper()


def _timer_row(record):
    # The archive holds a date for a running timer and an interval for any other.
    fire_time = get_plist_content(record['ZFIRETIME']) if record['ZFIRETIME'] else {}
    fire_date = fire_time.get('MTTimerTimeDate') if isinstance(fire_time, dict) else None
    return (convert_cocoa_core_data_ts_to_utc(record['ZFIREDDATE']),
            convert_cocoa_core_data_ts_to_utc(record['ZDISMISSEDDATE']),
            convert_plist_date_to_utc(fire_date),
            convert_cocoa_core_data_ts_to_utc(record['ZLASTMODIFIEDDATE']),
            record['ZTITLE'], record['ZSTATE'], _duration(record['ZDURATION']), record['SOUND'],
            _identifier(record['ZMTID']))


def _duration_row(record):
    return (convert_cocoa_core_data_ts_to_utc(record['ZLASTMODIFIED']), record['ZTITLE'],
            _duration(record['ZDURATION']), record['SOUND'], record['ZLATEST'], record['ZVALIDRECENT'],
            record['ZISFAVORITE'])


def _saved_duration_row(entry, saved_under):
    sound = entry.get('kMTTimerDurationSound') or {}
    tone, item = sound.get('MTSoundToneID'), sound.get('MTSoundMediaItemID')
    return (convert_plist_date_to_utc(entry.get('kMTTimerDurationLastModified')), entry.get('kMTTimerDurationTitle'),
            _duration(entry.get('kMTTimerDurationInterval')), tone or (f'media item: {item}' if item else ''),
            saved_under)


@artifact_processor
def timerDurations(context):
    data_headers = (('Last Modified', 'datetime'), 'Timer Title', 'Timer Duration', 'Timer Sound', 'Saved Under')
    data_list = []
    source_path = get_file_path(context.get_files_found(), 'com.apple.mobiletimerd.plist')
    plist = get_plist_file_content(source_path)
    if not isinstance(plist, dict):
        return data_headers, data_list, source_path
    for key, saved_under in _DURATION_KEYS:
        if key not in plist:
            continue
        # Recents and Favorites are lists, Latest is one entry. An archive that cannot be read comes back empty.
        saved = get_plist_content(plist[key])
        if saved == {}:
            logfunc(f'Clock timer durations: {key} could not be read')
            continue
        for entry in saved if isinstance(saved, list) else [saved]:
            data_list.append(_saved_duration_row(entry, saved_under))
    return data_headers, data_list, source_path


@artifact_processor
def timerDatabase(context):
    data_headers = (('Fired Date', 'datetime'), ('Dismissed Date', 'datetime'), ('Fire Time Date', 'datetime'),
                    ('Last Modified', 'datetime'), 'Timer Title', 'Timer State', 'Timer Duration', 'Timer Sound',
                    'Timer ID')
    data_list, source_path = _database_rows(context, 'ZMTCDTIMER', _TIMERS, _timer_row)
    return data_headers, data_list, source_path


@artifact_processor
def timerDurationsDatabase(context):
    data_headers = (('Last Modified', 'datetime'), 'Timer Title', 'Timer Duration', 'Timer Sound',
                    'Latest (as stored)', 'Valid Recent (as stored)', 'Favorite (as stored)')
    data_list, source_path = _database_rows(context, 'ZMTCDTIMERDURATION', _DURATIONS, _duration_row)
    return data_headers, data_list, source_path
