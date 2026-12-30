__artifacts_v2__ = {
    "life360Locations": {
        "name": "Life360 - Locations",
        "description": "Location fixes Life360 wrote into the X-UserContext header value it logged in its main "
                       "and sidecar-lpse logs, with the fix time, coordinates, altitude, speed, heading, "
                       "accuracy, the device activity and location mode, and, where stored, two values shaped "
                       "like a Wi-Fi BSSID and a network name.",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-01-15",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Read from the X-UserContext values in the com.life360.safetymap logs: the main logs "
                 "print the value as JSON on X-UserContext header set lines, and the sidecar-lpse logs "
                 "hold it in base64 on HTTP header lines. Main and sidecar-lpse are told apart by file "
                 "name. On iphone11_ios17 and otto_ios17 some main logs are in the SidecarLPSE folder. Log"
                 " Kind says which of the two a row came from. The JSON has flags, device, geolocation and"
                 " geolocation_meta objects. The figures here come from the nine tested images with "
                 "Life360 logs (abe_ios16, dexter_ios18, felix_ios17, fsfull002_ios17, hc_ios17_2, "
                 "hc_ios18_7, hc_ios26, iphone11_ios17 and otto_ios17): 9,999 rows from the main logs and "
                 "4,587 from the sidecar-lpse logs (298 to 1,358 per image), of which 4 have the time and "
                 "position of a main log row. One row is reported per log line, so a header kept in two "
                 "log files gives two identical rows: on iphone11_ios17 the 1,722 main log rows hold 898 "
                 "distinct ones. No sidecar-lpse row repeats another. Timestamp is geolocation.timestamp, "
                 "Unix seconds, rendered in UTC; Latitude, Longitude, Altitude, Speed, Heading, Accuracy, "
                 "Vertical Accuracy and Age are the geolocation keys lat, lon, alt, speed, heading, "
                 "accuracy, vertical_accuracy and age as stored. The units in the Speed and Accuracy "
                 "headers come from the main logs, which also print Apple's CLLocation description of a "
                 "fix (<lat,lon> +/- Nm (speed N mps / course N)): 9,990 of the main log rows had such a "
                 "description in the same log at the same coordinates to 4 decimal places. Taking the one "
                 "on the nearest line, the JSON speed agreed with its mps value on 9,987 and the heading "
                 "with its course on 9,987 (both on 9,986), and the accuracy was within 0.51 of its metres"
                 " value on 9,985. The sidecar-lpse logs print no such description; the sample lines of "
                 "the same log (see Location Samples) had the position within one second, and the accuracy"
                 " within 0.51, on 4,577 of their rows. The sidecar-lpse speed unit was checked by "
                 "distance: hc_ios18_7 had 69 pairs of consecutive sidecar-lpse fixes 5 to 60 seconds "
                 "apart with both speeds above 8 and within 2 of each other, and the distance in metres "
                 "divided by the seconds had a median ratio of 1.00 to the stored speed. The other eight "
                 "images had no such pair. Age is in seconds: on every row it matched the time from the "
                 "fix to the log line that printed the header, to within 2 seconds. Apple's "
                 "CLLocationEssentials.h (_LocationEssentials framework, iOS 27.3 SDK) says a negative "
                 "speed, course or vertical accuracy means that the speed, course or altitude is invalid, "
                 "so a negative Speed (657 main log rows and 3,186 sidecar-lpse rows) or Heading (757 and "
                 "3,240) is not a measurement. Vertical Accuracy is negative on 25 rows, where the "
                 "altitude is invalid. Activity Type is device.userActivity as stored (vehicle, "
                 "potentialFlyer, unknown, os_walking, os_biking, flying and walking were seen) and "
                 "Location Precision is flags.preciseLocation as stored (fullAccuracy on every row). "
                 "Location Mode is geolocation_meta.lmode as stored: drive, move, gh, push, geo and fore "
                 "were seen only on main log rows, and heartbeat and srt only on sidecar-lpse rows. "
                 "geolocation_meta.wssid and geolocation_meta.reqssid hold values shaped like a Wi-Fi "
                 "BSSID and a network name, filled together on 156 main log rows and 2,397 sidecar-lpse "
                 "rows. Whether the device was joined to that network is not established. 907 of the 2,553"
                 " BSSID values drop a leading zero in at least one octet, so compare them by value, not "
                 "as text. Life360 is closed source, so the key names are the only labels. Not reported: "
                 "device.build, driveSDKStatus, wifi_state and platform, geolocation_meta.fence_violation,"
                 " the other flags keys (deliveryPath, rtsPeriod, rtsWindowCount, rtsWindowIndex, "
                 "clientPlaceBreachAlert, clientLowBatteryAlert and locationBaseUrlDisabled), and "
                 "device.battery and device.charge, which the Device Battery artifact reports. A row "
                 "records a fix the app logged in an X-UserContext header value; whether that header was "
                 "sent is not established here, and a row does not by itself say who carried the device."),
        "paths": ('*/com.life360.safetymap *.log', '*/com.life360.safetymap.sidecar-lpse *.log',),
        "output_types": ["html", "tsv", "timeline", "lava", "kml"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 1151 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Life360: Stay Connected & Safe 25.37.0 | 1087 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 722 rows",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 1358 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360: Family Safety & GPS 26.22.0 | 2092 rows",
            "hc_ios26": "iOS 26.5.2 | 1785 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 2066 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 2707 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 1618 rows",
        },
    },
    "life360DeviceBattery": {
        "name": "Life360 - Device Battery",
        "description": ("The device.battery and device.charge values in the X-UserContext header values Life360 "
                 "wrote in its main and sidecar-lpse logs, with the time of the fix each value carried."),
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-01-15",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Read from the same X-UserContext values as the Locations artifact, in the main and "
                 "sidecar-lpse logs; Log Kind says which, from the file name. The figures here come from "
                 "the nine images with rows: 9,999 rows from the main logs and 4,587 from the sidecar-lpse"
                 " logs. Counting UTC hours of Timestamp on each image, 1,928 hours have a row only in the"
                 " sidecar-lpse logs, 173 only in the main logs and 128 in both. Timestamp is "
                 "geolocation.timestamp, the time of the location fix in the same value, rendered in UTC. "
                 "The line was logged up to 121 seconds after that time in the sidecar-lpse logs and up to"
                 " 41 in the main logs. When the battery value was read is not established. On "
                 "fsfull002_ios17 a sidecar-lpse line and a main line logged about 2 seconds apart hold "
                 "device.battery values 8 apart. One row is reported per log line, so a header kept in two"
                 " log files gives two identical rows (824 headers on iphone11_ios17), and the number of "
                 "rows is not the number of battery readings. device.battery (as stored) and device.charge"
                 " (as stored) report the parsed JSON values without a percent unit or charging-state "
                 "mapping. device.battery ran from 0 to 100 except on 249 main log rows of hc_ios18_7 and "
                 "hc_ios26, which hold -1; device.charge held 0 or 1. What -1 means is not established. A "
                 "missing key and a stored empty string both give an empty cell. The key names alone do "
                 "not establish units or device charging state. Original artifact contribution: "
                 "@KevinPagano3."),
        "paths": ('*/com.life360.safetymap *.log', '*/com.life360.safetymap.sidecar-lpse *.log',),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 1151 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Life360: Stay Connected & Safe 25.37.0 | 1087 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 722 rows",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 1358 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360: Family Safety & GPS 26.22.0 | 2092 rows",
            "hc_ios26": "iOS 26.5.2 | 1785 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 2066 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 2707 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 1618 rows",
        },
    },
    "life360LocationSamples": {
        "name": "Life360 - Location Samples",
        "description": "The location samples Life360 wrote to its own logs, with the sample "
                       "time, coordinates and accuracy, from the main app logs and the "
                       "sidecar-lpse logs.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Read from the lines of the logs matching com.life360.safetymap*.log that end in four "
                 "comma-separated values, a time of day, a number, a latitude and a longitude, sometimes "
                 "followed by a fifth word (Strategy). A sample printed in the middle of a line is not "
                 "read. The app writes these under its Sample Points listing and beside other messages, "
                 "among them Filtered, Filter out, Filtered out, Found sendable quality sample, Sending "
                 "sample, Transport success, Adding cached timeout sample, and Sending sample failed, but "
                 "treating as success. Log Contexts joins the distinct message prefixes a sample appeared "
                 "under, each cut to 60 characters. Sample Points is a label this artifact adds to listing"
                 " lines that carry no prefix; listing lines in some logs carry NGL or [CoreLocation "
                 "Transport] - instead. Occurrences counts the lines within one log file, and a sample "
                 "that appears in two files is reported once per file. Life360 is closed source and the "
                 "four fields carry no labels in the log. The labels come from comparing them with the "
                 "X-UserContext JSON fixes in the main logs of nine tested images (abe_ios16, "
                 "dexter_ios18, felix_ios17, fsfull002_ios17, hc_ios17_2, hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and otto_ios17): all 9,175 distinct fixes had a sample at the same "
                 "latitude and longitude to 4 decimal places within one second, with the second value "
                 "within 0.51 of the fix accuracy. That is why it is reported as Accuracy (as stored), in "
                 "the unit the JSON key carries (metres by the check described in the Locations notes). "
                 "Sample Time is the time of day read in the zone the log line itself carries, attached to"
                 " the line's date, rendered in UTC; a sample time later than its log line by more than an"
                 " hour is taken as the previous day. The line gives no date for the sample. When lines "
                 "from different days carry the same time of day, coordinates and accuracy, the earliest "
                 "of their dates is used; this changed the date of one row, on hc_ios18_7. A sample first "
                 "logged a day or more after it was taken gets a date that is too late, and nothing in the"
                 " row shows it, so a Sample Time hours before First Logged could belong to an earlier "
                 "day. First Logged is the time of the earliest line in that log file that carried the "
                 "sample. Strategy is the fifth word on the line; when the lines for one sample carry "
                 "different words they are sorted and joined with a comma (2 rows on the nine images). The"
                 " words seen were drive, bluetooth, movement, push, foreGround, geofence and "
                 "geofenceHeartbeat in the main logs and heartbeat and smartRealTime in the sidecar-lpse "
                 "logs; most samples have none. Log Kind is main, sidecar or sidecar-lpse from the file "
                 "name; no sidecar log on the nine images held a sample line. All nine images gave rows. "
                 "On dexter_ios18, hc_ios18_7 and hc_ios26 nearly all log lines join the date and time "
                 "with the letter T, and on dexter_ios18 the sidecar-lpse messages are in double quotes, "
                 "which are removed. An empty result does not show that the app logged no samples. A row "
                 "records that the app logged a sample carrying that time and those coordinates; it does "
                 "not say who carried the device. Twenty or 21 samples, with a Wi-Fi BSSID field, are kept"
                 " in location_state.data, read by the Location State Samples artifact."),
        "paths": ('*/com.life360.safetymap*.log',),
        "output_types": "all",
        "artifact_icon": "map",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 20421 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 8328 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 8626 rows",
            "fsfull002_ios17": "iOS 17.1 | 9783 rows",
            "hc_ios18_7": "iOS 18.7.8 | 30071 rows",
            "hc_ios26": "iOS 26.5.2 | 55185 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 46678 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 33962 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 19445 rows",
        },
    },
    "life360MotionActivity": {
        "name": "Life360 - Motion Activity",
        "description": "The CoreMotion activity states Life360 logged in its own log, with the "
                       "start time of each state and its stationary, walking, running, automotive, "
                       "cycling and unknown flags and its confidence value.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Read from the log lines that print a CMMotionActivity object (ActivityQueryProvider "
                 "latest activity), which Apple's CoreMotion framework describes with its own property "
                 "names: startDate, confidence, unknown, stationary, walking, running, automotive and "
                 "cycling. Reference: Apple, CoreMotion CMMotionActivity.h (iOS 27.3 SDK), which declares "
                 "those properties and the confidence enum CMMotionActivityConfidenceLow = 0, Medium = 1, "
                 "High = 2; Confidence Level applies that enum to the stored value. The header also says "
                 "the motion properties are not mutually exclusive, so more than one can be 1 at once. All"
                 " of them can also be 0 (622 of 4,024 rows on abe_ios16): the same header gives this as "
                 "the state of a device that is in motion but not walking or in a vehicle, so a row of "
                 "zeros does not mean the device was still. Start Date is the startDate value, which the "
                 "log prints with a +0000 offset, rendered in UTC. The app can log the same activity on "
                 "more than one line, so one row is reported per distinct start date, confidence value and"
                 " flag set within one log file, with Occurrences counting the lines and First Logged the "
                 "earliest one in that file (on abe_ios16, 4,344 lines became 4,024 rows, 3,895 of them "
                 "from a single line). These lines appeared on abe_ios16 only of the nine tested images "
                 "holding Life360 logs, so an empty result on a device says nothing about its motion. "
                 "Newer logs hold other motion lines (movementAnalyzer on hc_ios18_7 and hc_ios26) that "
                 "are not read. A row records the motion state iOS reported to the app from Start Date on;"
                 " it does not by itself say who carried the device."),
        "paths": ('*/com.life360.safetymap*.log',),
        "output_types": "standard",
        "artifact_icon": "navigation",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 4024 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 0 rows",
        },
    },
    "life360ChatMessages": {
        "name": "Life360 - Chat Messages",
        "description": "Parses Life360 chat messages with the photo URL, the cached picture where one was found, "
                       "and the earliest delivered and read dates where stored, including messages another state "
                       "in the database's write-ahead log holds and the current state does not",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-01-15",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Direction is derived: Outgoing when the sender's member row has ZISLOGGEDINUSER set to 1 and "
                 "Incoming when it is set to 0. Direction is blank when ZSENDER matches no ZCHATMEMBER row or "
                 "that row holds neither value, so a blank does not say who sent the message. All 13 Live "
                 "messages on felix_ios17 and otto_ios17 and all 46 Recovered messages on felix_ios17, "
                 "iphone11_ios17 and otto_ios17 matched a member row holding 1 or 0. Timestamp reads ZDATE as "
                 "seconds since 2001 in UTC. Which event ZDATE marks is not established; on 21 outgoing "
                 "messages on those three images the stored value moved by less than a second between states "
                 "of the log. Message Seen, Message Deleted (Locally) and Message Liked show Yes for a stored "
                 "1 in ZISREAD, ZISLOCALLYDELETED and ZISLIKED; what sets those flags is not established. A "
                 "blank means the stored value was 0, missing or another value; only 0 and 1 were seen. Sent "
                 "Status is ZSENTSTATUSASINTEGER as stored, and what the numbers mean is not established: 2 "
                 "was on 27 incoming and 31 outgoing messages, and 3 on one outgoing message on otto_ios17. "
                 "Earliest Delivered Date and Earliest Read Date are the lowest ZDELIVEREDDATE and ZREADDATE "
                 "among the message's ZCHATMESSAGERECEIVERSTATUS rows, one row per ZRECEIVER value, read as "
                 "seconds since 2001 in UTC. The recipient is not named. Delivered and read are the column "
                 "names; what sets these dates is not established. They were filled on 5 outgoing messages on "
                 "iphone11_ios17, each with one recipient: three have both dates, one only a delivered date "
                 "and one only a read date. A blank does not show that a message was not delivered or not "
                 "read. Photo URL is ZREMOTEURL in the message's ZCHATMESSAGEPHOTO row (4 messages, on "
                 "iphone11_ios17). Photo is the file in Library/Caches/com.hackemist.SDImageCache of the same "
                 "app container whose name starts with the MD5 of that URL. The SDWebImage library names a "
                 "cached picture by that MD5 followed by the URL's file extension when the app sets no key of "
                 "its own "
                 "(https://github.com/SDWebImage/SDWebImage/blob/73b9397cfbd902f606572964055464903b1d84c6/SDWebImage/Core/SDDiskCache.m#L314-L331 "
                 "and "
                 "https://github.com/SDWebImage/SDWebImage/blob/73b9397cfbd902f606572964055464903b1d84c6/SDWebImage/Core/SDWebImageManager.m#L99-L114). "
                 "Two of the 4 messages had such a file, and its width and height were the ones stored in the "
                 "photo row. A Photo URL with no Photo means no file of that name was found. Thread Row Number "
                 "is ZCHATMESSAGE.ZTHREAD, the thread's row number in this database only. App Thread ID is the "
                 "ZTHREADID that ZCHATMESSAGETHREAD holds for it, filled on all 59 messages. It can change: on "
                 "5 of the 14 threads an earlier state of the log held a different ID for the same thread row. "
                 "The one shown is from the state the row was read from. Location Name, Latitude and Longitude "
                 "come from the ZCHATMESSAGELOCATION row linked to the message, and Action is ZACTION as "
                 "stored. They were filled together on 7 messages. They describe the location attached to the "
                 "message and do not show where this device was. Not reported: ZSHOULDSHOWMAP, "
                 "ZACTIVITYACTION, ZACTIVITYTYPE, ZCLIENTMESSAGEID, ZDIRECTOBJECT, ZMESSAGETYPE, ZINTERFACES "
                 "and ZMESSAGEOBJECTS of the message, the recipient of each delivered and read date, the size, "
                 "type, state and new-thread flag (ZISNEWMESSAGETHREAD) of the photo, the accuracy, time, "
                 "address and place type of the location, and the thread's other columns. Record Origin. Live "
                 "rows come from a normal read of the query. Recovered rows do not: their message, the "
                 "ZCHATMESSAGE primary key Z_PK, is held by another state in the database's write-ahead log "
                 "and absent from the current one. A row whose message the current state still holds is not "
                 "reported, whatever its older versions held. The whole query is run in each state, so a "
                 "Recovered row's sender, location, dates, photo URL and thread ID come from the same state as "
                 "its message. The picture in Photo does not: it is read from the cache folder as extracted. "
                 "Recovery Method and Recovery Location are filled in only on Recovered rows. Why a Recovered "
                 "row is absent is not established here. Message Deleted (Locally) on a Recovered row shows "
                 "the flag held by the state the row was read from, mapped the same way as on Live rows. "
                 "States are read by scripts/sqlite_wal.py: each readable earlier committed state of the log's "
                 "current generation (state n is the database after the first n committed transactions, and "
                 "state 0 the database file without its log; a state a partial checkpoint has made unreadable "
                 "is skipped and counted in the run log), the previous generation's left-over frames where its "
                 "checks pass, and frames after the last commit where SQLite's quick_check passes. A Recovered "
                 "row is reported once per message and location row, as the newest committed state holding it "
                 "stored it, else the previous generation's newest left-over commit, else the frames after the "
                 "last commit. Recovery Location names the committed states the message was read in, with "
                 "their first and last numbers, and the previous log generation with the first and last "
                 "numbers of its left-over commits; for a message read only after the last commit it names the "
                 "log's frames after the last commit. Recovery Method is WAL committed states, or WAL "
                 "uncommitted frames for a message read only after the last commit. The previous-generation "
                 "and uncommitted-frame paths were not exercised on these images or by the unit test. "
                 "Recovered rows were returned on felix_ios17 (3), iphone11_ios17 (32, where the current state "
                 "holds no message) and otto_ios17 (11), every one from committed states of the current "
                 "generation and with Message text; 7 on otto_ios17 were read in the database file and the "
                 "first two committed states. Message Deleted (Locally) was Yes on 2 of the 32 on "
                 "iphone11_ios17. abe_ios16, fsfull002_ios17 and hc_ios17_2 returned no rows; fsfull002_ios17 "
                 "has no log beside the database. dexter_ios18, hc_ios18_7 and hc_ios26 have no "
                 "Messaging.sqlite. On felix_ios17, iphone11_ios17 and otto_ios17 Message Liked was empty on "
                 "every row; Sent Status held 2 on every row on felix_ios17 and iphone11_ios17, and Message "
                 "Seen held Yes on every row on felix_ios17. On iphone11_ios17 Record Origin held Recovered "
                 "and Recovery Method held WAL committed states on every row."),
        "paths": ('*/Library/Application Support/Messaging.sqlite*',),
        "output_types": "all",
        "artifact_icon": "message-circle",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 11 rows (3 Recovered)",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 32 rows (32 Recovered)",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 16 rows (11 Recovered)",
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Life360 25.37.0 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360 26.22.0 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Life360 26.26.0 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread Row Number",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender First Name",
                "mediaColumn": "Photo"
            }
        },
    },
    "life360Members": {
        "name": "Life360 - Members",
        "description": ("Life360 circle members with name, email, phone, member ID and circle name, the avatar "
                 "URL, and the cached avatar picture where one was found"),
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-01-15",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Read from ZCHATMEMBER in Messaging.sqlite, with the circle name from ZCHATCIRCLE. A "
                 "person in two circles has a row for each circle, so the number of rows is not the number"
                 " of people (10 rows for 8 member IDs on felix_ios17 and on otto_ios17, and 4 rows for 3 "
                 "on iphone11_ios17). Local User shows Yes when ZISLOGGEDINUSER is 1 and Admin when "
                 "ZISADMIN is 1; a blank means the stored value was not 1. ZISDELETEDFROMCIRCLE and "
                 "ZPENDINGINVITE are not reported, so a row alone does not show that the person was a "
                 "current member. Neither was set on any row of these images. Avatar URL is ZAVATARURL as "
                 "stored. Avatar is the picture found for that URL in one of two cache folders. The first "
                 "is Library/Caches/com.hackemist.SDImageCache of the same app container, where the file "
                 "name starts with the MD5 of the URL, the rule the Chat Messages notes give for Photo. If"
                 " it has none, the picture comes from Library/Caches/com.life360.datakit.cache in the app"
                 " group container, which holds one JSON file per picture, named by the percent-encoded "
                 "URL, with the picture in base64 under data. The name with the full URL is tried first, "
                 "then the name without the query part (from the question mark on). All 25 rows with an "
                 "Avatar URL have a file there, named without the query part of the URL on 24 rows and "
                 "with it on the abe_ios16 row. One of the 24, the Local User on hc_ios17_2, was filled "
                 "from the first folder. The other 23 show a picture matched without the query part, so it"
                 " may not be the picture the full URL named. The com.life360.datakit.cache pictures of "
                 "these rows are 134 pixels wide. On the one row with a file in both folders the first "
                 "folder's picture is 570 by 531 pixels and the second's is 134 by 144. An Avatar URL with"
                 " no Avatar means neither lookup returned a picture. It does not show that the member had"
                 " none. Who set the picture, and whether it shows that member, is not established. Only "
                 "the current state of the database is read. dexter_ios18, hc_ios18_7 and hc_ios26 have no"
                 " Messaging.sqlite. Life360 - Cached Pictures lists every file of "
                 "com.life360.datakit.cache with its stored time, whether or not a member row names it."),
        "paths": ('*/Library/Application Support/Messaging.sqlite*',
                  '*/Library/Caches/com.life360.datakit.cache/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 10 rows",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 4 rows",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 10 rows",
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | Life360 25.37.0 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360 26.22.0 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Life360 26.26.0 | 0 rows",
        }
    },
    "life360CachedPictures": {
        "name": "Life360 - Cached Pictures",
        "description": ("Pictures Life360 kept in its own picture cache, with the picture URL, the stored "
                        "lastRetrieved time and, where one was found, the account, member or pet entry of the "
                        "app's preferences that holds the same URL or ID"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-26",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("One row per file in Library/Caches/com.life360.datakit.cache of the app group container, a JSON "
                 "file per picture. Picture URL is the file name with its percent-encoding removed. On most images "
                 "the name leaves out the query part (from the question mark on), so it may not be the full URL. "
                 "Picture is the base64 under data. Last Retrieved is the stored lastRetrieved, read as seconds "
                 "since 2001 in UTC. On each of the seven images with files, at least one of these times is within "
                 "35 seconds of a date the app's preferences store in another form. What sets lastRetrieved is not "
                 "established, and it does not show that anyone viewed the picture. A file that could not be read "
                 "keeps its row, with Picture and Last Retrieved blank. ID in URL is the first ID that is a folder "
                 "in the URL. On the 25 Life360 - Members rows with an Avatar URL (abe_ios16, felix_ios17, "
                 "hc_ios17_2, iphone11_ios17 and otto_ios17) that ID was the row's Member ID. That is what these "
                 "images show, not a documented rule. Linked Entry is the first entry of "
                 "com.life360.safetymap.plist found to hold the URL or the ID. The whole URL is tried first, then "
                 "the URL without the query part, then the ID. Within each, the order is CurrentUser, "
                 "pet-profiles-client and active_circle_member_list, so the same ID can also be in a later one. "
                 "With only the ID, the first entry that has a name is used, or the first entry when none has a "
                 "name. CurrentUser is com.life360.datakit.CurrentUser.Type, the account. The other two, for pets "
                 "and circle members, are under kL360UserDefaultsStorebrazeCache. Linked Entry Name is the name "
                 "stored in that entry, first and last name joined for a person. It is not a statement of who is "
                 "in the picture. When entries with that ID hold different names, Linked Entry Name is blank. "
                 "Matched On says what the two share. With only the ID, the entry does not name this picture. For "
                 "a pet, the ID compared is the one in the stored pet_photo URL, and what that ID stands for is "
                 "not established. Who set a picture, and who or what it shows, is not established. The link "
                 "columns are blank when none of these keys holds the URL or the ID (16 of the 31 rows). Compare "
                 "ID in URL with Member ID in Life360 - Members, or in Life360 - Active Circle Members, where that "
                 "report has rows. dexter_ios18 (2 rows) and hc_ios18_7 (9 rows) have no Messaging.sqlite, so "
                 "Life360 - Members has no rows there. On the other five images with files, Life360 - Members has "
                 "a row for each of the 20 URLs, matched without the query part. Pictures in Life360's "
                 "com.hackemist.SDImageCache folder are not listed here."),
        "paths": ('*/Library/Caches/com.life360.datakit.cache/*',
                  '*/Library/Preferences/com.life360.safetymap.plist',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 7 rows",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 7 rows",
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | Life360 25.37.0 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360 26.22.0 | 9 rows",
            "hc_ios26": "iOS 26.5.2 | Life360 26.26.0 | 0 rows",
        },
    },
    "life360ActiveCircleMembers": {
        "name": "Life360 - Active Circle Members",
        "description": ("Members of the active Life360 circle as listed in the app's preferences, with name, role, "
                        "admin and local user flags, member ID and circle, and any cached picture whose URL has the "
                        "member's ID"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-26",
        "last_update_date": "2026-12-26",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("One row per member in active_circle_member_list, an array under kL360UserDefaultsStorebrazeCache "
                 "in com.life360.safetymap.plist. By its key name it holds the members of the active circle, as "
                 "last written to the file. The list itself holds no circle ID. It is not a history: it does not "
                 "show when a person joined, who left, or the members of another circle. Only hc_ios18_7 and "
                 "hc_ios26 (deviceRegistrationInfo in the file has app versions 26.22.0 and 26.24.0) have the "
                 "array, 4 members each. Both also have no Messaging.sqlite, so Life360 - Members has no rows "
                 "there. The other seven tested images with this file have no such array, and no rows here does not "
                 "mean the circle had no members. First Name, Last Name, Role and Member ID (user_id) are as "
                 "stored. A Member ID that is not text is left blank. Role was friend on all 8 rows, and what it "
                 "means is not established. Local User is is_self and Admin is is_admin, Yes for true and No for "
                 "false. Blank means the field was missing or held another value. On both images the one Local User "
                 "row had the ID stored in CurrentUser. Circle Name and Circle ID are active-circle-name and "
                 "active-circle-id of the same dictionary, and the circle ID was also the value of "
                 "kL360UserDefaultsStoreselectedCircleID. Life360 - Circles has a row for that ID on both images. "
                 "Circle Entry Last Updated is last_updated in the member_count_by_circle entry for that circle, a "
                 "plist date in UTC. It is a time of that entry, not of the list: no time is stored with the "
                 "members. On hc_ios26 other dates in the same file are up to 15 days later. On both images the "
                 "entry's time was within 2 seconds of the lastRetrieved time of CurrentUser, and the entry's "
                 "member count was the number of members listed. What sets it is not established. The entry also "
                 "stores circle_created, which Life360 - Circles shows as Created At when the file has no "
                 "Circle.Type object for the circle, as on both images. Picture is each picture in "
                 "com.life360.datakit.cache whose URL has the Member ID as its first folder ID. That is a match by "
                 "ID only: it does not show that the picture is the member's current one or who is in it. All 4 "
                 "members on hc_ios18_7 have one, and on hc_ios26 that cache folder is empty. The URL and time of "
                 "each picture are in Life360 - Cached Pictures. The list holds no email, phone or avatar URL. Pets "
                 "(pet-profiles-client) are not reported here."),
        "paths": ('*/Library/Preferences/com.life360.safetymap.plist',
                  '*/Library/Caches/com.life360.datakit.cache/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Life360: Find Family & Friends 24.34.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Life360: Find Friends & Family 23.43.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Life360: Find Friends & Family 24.28.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Life360: Find Friends & Family 24.31.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | Life360: Find Friends & Family 23.19.0 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Life360 25.37.0 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Life360 23.43.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Life360 26.22.0 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | Life360 26.26.0 | 4 rows",
        },
    },
}

import base64
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote

from scripts.ilapfuncs import (artifact_processor, check_in_embedded_media, check_in_media,
                               does_table_exist_in_db, get_plist_file_content, get_sqlite_db_records, logfunc)
from scripts.life360_common import seconds_to_utc
from scripts.sqlite_wal import (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED,
                                rows_not_in_current)

# 'date time+zone ' in some logs and 'dateTtime+zone ' in newer ones
_LINE = re.compile(r'^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2}\.\d{3})([+-])(\d{2})(\d{2}) ')
# 'Life360[pid:tid] I | NGL | ', 'Life360[pid:tid] I LOCATION | ', 'Sidecar-LPSE[pid:tid] I Sidecar-LPSE | '
_HEADER = re.compile(r'^[\w.-]+\[[^\]]*\] \w+ (?:\| )?(?:[\w-]+ \| )?')
# a time of day, a number, a latitude and a longitude, then an optional word, ending the line
_SAMPLE = re.compile(r'(\d{2}:\d{2}:\d{2}\.\d+),\s*(-?\d+\.\d+),\s*(-?\d{1,3}\.\d+),\s*(-?\d{1,3}\.\d+)(?:,\s*([A-Za-z_-]+))?\s*$')
_MOTION = re.compile(r'CMMotionActivity @ [\d.]+,<startDate,(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) ([+-]\d{4}),'
                     r'confidence,(\d+),unknown,(\d+),stationary,(\d+),walking,(\d+),running,(\d+),automotive,(\d+)'
                     r'(?:,cycling,(\d+))?>')
# the sidecar-lpse logs list the headers of an HTTP request, this one's value in base64
_HTTP_USERCONTEXT = re.compile(r'"X-UserContext": "([A-Za-z0-9+/=]+)"')
# CoreMotion CMMotionActivity.h: CMMotionActivityConfidenceLow = 0, Medium, High
_CONFIDENCE = {'0': 'Low', '1': 'Medium', '2': 'High'}
_UUID_FOLDER = re.compile(r'/([0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12})/')


def _zone(sign, hours, minutes):
    delta = timedelta(hours=int(hours), minutes=int(minutes))
    return timezone(-delta if sign == '-' else delta)


def _log_kind(path):
    base = os.path.basename(path)
    return 'sidecar-lpse' if '.sidecar-lpse ' in base else 'sidecar' if '.sidecar ' in base else 'main'


def _log_lines(context):
    """(path, date, line time as aware datetime, message) for every timestamped line of every log found."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isdir(file_found) or not file_found.endswith('.log'):
            continue
        try:
            with open(file_found, encoding='utf-8', errors='replace') as fh:
                lines = fh.readlines()
        except OSError as ex:
            logfunc(f'Failed to read Life360 log {file_found}: {ex}')
            continue
        for line in lines:
            m = _LINE.match(line)
            if not m:
                continue
            zone = _zone(m.group(3), m.group(4), m.group(5))
            try:
                when = datetime.strptime(f'{m.group(1)} {m.group(2)}', '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=zone)
            except ValueError:
                continue
            message = _HEADER.sub('', line[m.end():].rstrip(), count=1)
            # some sidecar-lpse logs put the whole message in double quotes
            if len(message) > 1 and message[0] == message[-1] == '"':
                message = message[1:-1]
            yield file_found, m.group(1), when, message


def _iter_usercontext(context):
    """(location-timestamp UTC, parsed JSON, log kind) for each X-UserContext log line, and the logs read."""
    items = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.log'):
            continue
        try:
            with open(file_found, encoding='utf-8', errors='replace') as fh:
                lines = fh.readlines()
        except OSError as ex:
            logfunc(f'Failed to read Life360 log {file_found}: {ex}')
            continue
        unread = 0
        for line in lines:
            encoded = _HTTP_USERCONTEXT.search(line)
            if not encoded and 'X-UserContext header set: ' not in line:
                continue
            try:
                json_load = json.loads(base64.b64decode(encoded.group(1)) if encoded else
                                       line.split('X-UserContext header set: ')[1].strip())
            except ValueError:
                unread += 1
                continue
            ts = json_load.get('geolocation', {}).get('timestamp')
            try:
                time_create = datetime.fromtimestamp(float(ts), tz=timezone.utc) if ts else ''
            except (ValueError, TypeError, OSError, OverflowError):
                time_create = ''
            items.append((time_create, json_load, _log_kind(file_found)))
        if unread:
            logfunc(f'Life360: {unread} X-UserContext value(s) could not be read as JSON in '
                    f'{os.path.basename(file_found)}')
        sources.append(context.get_relative_path(file_found))
    return items, '\n'.join(dict.fromkeys(sources))


def _find_db(context):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('Messaging.sqlite'):
            return file_found
    return ''


@artifact_processor
def life360Locations(context):
    data_headers = ('Timestamp', 'Latitude', 'Longitude', 'Altitude', 'Speed (mps)', 'Heading',
                    'Activity Type', 'Location Mode', 'Location Precision', 'Accuracy (+/- m)',
                    'Vertical Accuracy (as stored)', 'Age', 'geolocation_meta.wssid (as stored)',
                    'geolocation_meta.reqssid (as stored)', 'Log Kind')
    data_headers = (('Timestamp', 'datetime'),) + data_headers[1:]
    data_list = []
    items, source_path = _iter_usercontext(context)
    for time_create, jl, log_kind in items:
        geo = jl.get('geolocation', {})
        activity = jl.get('device', {}).get('userActivity', '')
        meta = jl.get('geolocation_meta', {})
        precise = jl.get('flags', {}).get('preciseLocation', '')
        data_list.append((time_create, geo.get('lat', ''), geo.get('lon', ''), geo.get('alt', ''),
                          geo.get('speed', ''), geo.get('heading', ''), activity, meta.get('lmode', ''), precise,
                          geo.get('accuracy', ''), geo.get('vertical_accuracy', ''), geo.get('age', ''),
                          meta.get('wssid', ''), meta.get('reqssid', ''), log_kind))
    return data_headers, data_list, source_path


@artifact_processor
def life360DeviceBattery(context):
    data_headers = (('Timestamp', 'datetime'), 'device.battery (as stored)', 'device.charge (as stored)',
                    'Log Kind')
    data_list = []
    items, source_path = _iter_usercontext(context)
    for time_create, jl, log_kind in items:
        device = jl.get('device', {})
        charge = device.get('charge', '')
        data_list.append((time_create, device.get('battery', ''), charge, log_kind))
    return data_headers, data_list, source_path


@artifact_processor
def life360LocationSamples(context):
    data_headers = (
        ('Sample Time', 'datetime'),
        'Latitude',
        'Longitude',
        'Accuracy (as stored)',
        'Strategy (as stored)',
        'Log Contexts (as stored)',
        'Occurrences',
        ('First Logged', 'datetime'),
        'Log Kind',
        'Source File',
    )
    fixes = {}
    samples = {}
    sources = []
    listing = None
    for path, day, when, message in _log_lines(context):
        m = _SAMPLE.search(message)
        if not m:
            # the bare samples that follow a 'Sample Points ----' header belong to that listing
            listing = path if message.startswith('Sample Points') else None
            continue
        try:
            sample = datetime.strptime(f'{day} {m.group(1)[:12]}', '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=when.tzinfo)
        except ValueError:
            continue
        if sample - when > timedelta(hours=1):
            sample -= timedelta(days=1)
        sample = sample.astimezone(timezone.utc)
        prefix = message[:m.start()].strip(' |')
        if not prefix and listing == path:
            prefix = 'Sample Points'
        fix = (sample.time(), m.group(3), m.group(4), m.group(2))
        entry = fixes.setdefault(fix + (path,), {'strategy': set(), 'contexts': set(), 'count': 0,
                                                 'first': when.astimezone(timezone.utc)})
        # The line prints no date for the sample, so one repeated days later would get the later day:
        # the earliest date found for the identical sample is used.
        samples[fix] = min(samples.get(fix, sample), sample)
        entry['count'] += 1
        entry['first'] = min(entry['first'], when.astimezone(timezone.utc))
        if m.group(5):
            entry['strategy'].add(m.group(5))
        if prefix:
            entry['contexts'].add(prefix[:60])
        if path not in sources:
            sources.append(path)
    data_list = []
    for fix, entry in sorted(fixes.items(), key=lambda item: (samples[item[0][:4]], item[0][4])):
        _time, lat, lon, accuracy, path = fix
        data_list.append((
            samples[fix[:4]], lat, lon, accuracy, ', '.join(sorted(entry['strategy'])), '; '.join(sorted(entry['contexts'])),
            entry['count'], entry['first'], _log_kind(path), context.get_relative_path(path),
        ))
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)


@artifact_processor
def life360MotionActivity(context):
    data_headers = (
        ('Start Date', 'datetime'),
        'Confidence (as stored)',
        'Confidence Level',
        'Stationary',
        'Walking',
        'Running',
        'Automotive',
        'Cycling',
        'Unknown',
        'Occurrences',
        ('First Logged', 'datetime'),
        'Log Kind',
        'Source File',
    )
    states = {}
    sources = []
    for path, _day, when, message in _log_lines(context):
        m = _MOTION.search(message)
        if not m:
            continue
        sign, hours, minutes = m.group(2)[0], m.group(2)[1:3], m.group(2)[3:5]
        try:
            start = datetime.strptime(m.group(1), '%Y-%m-%d %H:%M:%S').replace(tzinfo=_zone(sign, hours, minutes)).astimezone(timezone.utc)
        except ValueError:
            continue
        key = (start,) + m.groups()[2:] + (path,)
        entry = states.setdefault(key, {'count': 0, 'first': when.astimezone(timezone.utc)})
        entry['count'] += 1
        entry['first'] = min(entry['first'], when.astimezone(timezone.utc))
        if path not in sources:
            sources.append(path)
    data_list = []
    for key, entry in sorted(states.items(), key=lambda item: (item[0][0], item[0][-1])):
        start, confidence, unknown, stationary, walking, running, automotive, cycling, path = key
        data_list.append((
            start, confidence, _CONFIDENCE.get(confidence, ''), stationary, walking, running, automotive,
            cycling if cycling is not None else '', unknown, entry['count'], entry['first'], _log_kind(path),
            context.get_relative_path(path),
        ))
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)


# A chat message is one ZCHATMESSAGE row (Z_PK); the query's last two columns are that key and
# the joined ZCHATMESSAGELOCATION Z_PK, so a message with several location rows keeps each.
_MESSAGE_PK = -2
_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)
_ORIGIN_LIVE = 'Live'
_ORIGIN_RECOVERED = 'Recovered'
_METHOD_WAL_STATES = 'WAL committed states'
_METHOD_WAL_UNCOMMITTED = 'WAL uncommitted frames'


def _recovery_location(name, spans):
    """(method, location) for a key read in the states spans names."""
    parts = []
    committed, earlier = spans['committed'], spans['earlier']
    if committed:
        first, last = committed
        if last == 0:
            parts.append(f'{name} without its log, state 0')
        elif first == 0:
            parts.append(f'{name} and {name}-wal, committed states 0 to {last}')
        else:
            states = f'state {first}' if first == last else f'states {first} to {last}'
            parts.append(f'{name}-wal, committed {states}')
    if earlier:
        first, last = earlier
        commits = f'commit {first}' if first == last else f'commits {first} to {last}'
        parts.append(f'{name}-wal, previous log generation, left-over {commits}')
    if not parts:
        return _METHOD_WAL_UNCOMMITTED, f'{name}-wal, frames after the last commit'
    return _METHOD_WAL_STATES, '; '.join(parts)


def _removed_messages(db_file, query, live_messages):
    """Rows of query whose message key another state in the write-ahead log holds and the
    current state does not, read through scripts/sqlite_wal.py, with each state's own joins.

    Returns [(row, method, location)], one per (message, location row): the row as the newest
    state holding it stored it (a committed state before the previous log generation before
    the frames after the last commit).
    """
    try:
        columns, found, wal = rows_not_in_current(str(db_file), query, include=_WAL_KINDS)
    except (sqlite3.Error, OSError) as ex:
        logfunc(f'Life360 - Chat Messages: write-ahead log not read: {ex}')
        return []
    if wal.log:
        logfunc(f'Life360 - Chat Messages: {wal.summary()}')
    width = len(columns)
    by_key = {}
    for item in found:
        if item.values[width + _MESSAGE_PK] in live_messages:
            continue
        key = item.values[width + _MESSAGE_PK:]
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = by_key.setdefault(key, {'row': item.values, 'rank': rank, 'committed': None,
                                        'earlier': None})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for slot, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[slot]
                entry[slot] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
    name = os.path.basename(str(db_file))
    return [(entry['row'], *_recovery_location(name, entry)) for entry in by_key.values()]


def _cached_photo(context, db_file, url):
    """The picture SDWebImage cached for url in the database's own container, or ''.

    SDWebImage names a cached file by the MD5 of its cache key, which is the URL unless the
    app sets another (SDDiskCache.m and SDWebImageManager.m, see the artifact notes).

    The folder is searched here and not declared in paths. Many apps have a folder of this
    name and only the container ID in the path tells them apart, so a pattern would copy every
    app's pictures into the report (12 containers and 717 files on iphone11_ios17). Recorded
    test cases therefore do not hold this folder.
    """
    if not url:
        return ''
    container = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(db_file))))
    name = hashlib.md5(url.encode('utf-8'), usedforsecurity=False).hexdigest()
    found = str(context.get_seeker().search(
        f'*/{container}/Library/Caches/com.hackemist.SDImageCache/*/{name}*', return_on_first_hit=True))
    # nothing found, or the stand-in seeker of a recorded test case, gives no file
    return check_in_media(found) or '' if os.path.isfile(found) else ''


def _picture_files(context):
    """The files found in Life360's own picture cache, one JSON file per picture."""
    return [path for path in map(str, context.get_files_found())
            if os.path.basename(os.path.dirname(path)) == 'com.life360.datakit.cache' and os.path.isfile(path)]


def _read_picture_file(path):
    """(picture bytes, stored lastRetrieved) of one file of Life360's picture cache."""
    try:
        with open(path, encoding='utf-8') as fh:
            entry = json.load(fh)
        return base64.b64decode(entry['data']), entry.get('lastRetrieved')
    except (OSError, ValueError, KeyError, TypeError) as ex:
        logfunc(f'Life360: a file of com.life360.datakit.cache was not read: {type(ex).__name__}')
        return b'', None


def _cached_avatar(context, db_file, url, picture_files):
    """The picture for a member's avatar URL from SDWebImage's cache, else from Life360's own, or ''.

    Life360 names a file by the URL with every character but letters and digits
    percent-encoded, on most images without the query.
    """
    picture = _cached_photo(context, db_file, url)
    if picture or not url:
        return picture
    for key in dict.fromkeys((url, url.split('?')[0])):
        name = re.sub(rb'[^A-Za-z0-9]', lambda m: b'%%%02X' % ord(m.group()), key.encode()).decode()
        if name in picture_files:
            data = _read_picture_file(picture_files[name])[0]
            if data:
                return check_in_embedded_media(picture_files[name], data) or ''
    return ''


@artifact_processor
def life360ChatMessages(context):
    data_headers = (('Timestamp', 'datetime'), ('Earliest Delivered Date', 'datetime'),
                    ('Earliest Read Date', 'datetime'), 'Direction', 'Sender First Name', 'Message',
                    ('Photo', 'media'), 'Photo URL', 'Message ID', 'Sender Last Name', 'Sent Status',
                    'Message Seen', 'Message Deleted (Locally)', 'Message Liked', 'Action',
                    'Location Name', 'Latitude', 'Longitude', 'Thread Row Number', 'App Thread ID',
                    'Record Origin', 'Recovery Method', 'Recovery Location')
    data_list = []
    source_path = _find_db(context)
    if not source_path:
        return data_headers, data_list, ''

    # a store without one of these tables still gives its messages
    delivered = read = photo_url = thread_id = 'NULL'
    photo_join = thread_join = ''
    if does_table_exist_in_db(source_path, 'ZCHATMESSAGERECEIVERSTATUS'):
        delivered, read = (f'''(SELECT MIN({column}) FROM ZCHATMESSAGERECEIVERSTATUS
            WHERE ZMESSAGE = ZCHATMESSAGE.Z_PK)''' for column in ('ZDELIVEREDDATE', 'ZREADDATE'))
    if does_table_exist_in_db(source_path, 'ZCHATMESSAGEPHOTO'):
        photo_url = 'ZCHATMESSAGEPHOTO.ZREMOTEURL'
        photo_join = 'LEFT JOIN ZCHATMESSAGEPHOTO ON ZCHATMESSAGEPHOTO.Z_PK = ZCHATMESSAGE.ZPHOTO'
    if does_table_exist_in_db(source_path, 'ZCHATMESSAGETHREAD'):
        thread_id = 'ZCHATMESSAGETHREAD.ZTHREADID'
        thread_join = 'LEFT JOIN ZCHATMESSAGETHREAD ON ZCHATMESSAGETHREAD.Z_PK = ZCHATMESSAGE.ZTHREAD'
    query = f'''
    SELECT
        ZCHATMESSAGE.ZDATE,
        {delivered},
        {read},
        CASE ZCHATMEMBER.ZISLOGGEDINUSER WHEN 1 THEN 'Outgoing' WHEN 0 THEN 'Incoming'
            ELSE '' END,
        ZCHATMEMBER.ZFIRSTNAME,
        ZCHATMESSAGE.ZMESSAGETEXT,
        {photo_url},
        ZCHATMESSAGE.ZMESSAGEID,
        ZCHATMEMBER.ZLASTNAME,
        ZCHATMESSAGE.ZSENTSTATUSASINTEGER,
        CASE ZCHATMESSAGE.ZISREAD WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        CASE ZCHATMESSAGE.ZISLOCALLYDELETED WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        CASE ZCHATMESSAGE.ZISLIKED WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        ZCHATMESSAGE.ZACTION,
        ZCHATMESSAGELOCATION.ZNAME,
        ZCHATMESSAGELOCATION.ZLATITUDE,
        ZCHATMESSAGELOCATION.ZLONGITUDE,
        ZCHATMESSAGE.ZTHREAD,
        {thread_id},
        ZCHATMESSAGE.Z_PK,
        ZCHATMESSAGELOCATION.Z_PK
    FROM ZCHATMESSAGE
    LEFT JOIN ZCHATMEMBER ON ZCHATMEMBER.Z_PK = ZCHATMESSAGE.ZSENDER
    LEFT JOIN ZCHATMESSAGELOCATION ON ZCHATMESSAGELOCATION.ZMESSAGE = ZCHATMESSAGE.Z_PK
    {photo_join}
    {thread_join}
    '''
    try:
        rows = [tuple(row) for row in get_sqlite_db_records(source_path, query)]
    except sqlite3.Error as ex:
        logfunc(f'Error reading Life360 chat messages: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    records = [(row, _ORIGIN_LIVE, '', '') for row in rows]
    records.extend((row, _ORIGIN_RECOVERED, method, location) for row, method, location
                   in _removed_messages(source_path, query, {row[_MESSAGE_PK] for row in rows}))
    for row, origin, method, location in records:
        times = tuple(seconds_to_utc(value, 2001) for value in row[:3])
        data_list.append(times + tuple(row[3:6]) + (_cached_photo(context, source_path, row[6]),)
                         + tuple(row[6:_MESSAGE_PK]) + (origin, method, location))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def life360Members(context):
    data_headers = ('First Name', 'Last Name', 'Email', ('Phone', 'phonenumber'), 'Member ID',
                    ('Avatar', 'media'), 'Avatar URL', 'Local User', 'Admin', 'Circle Name')
    data_list = []
    source_path = _find_db(context)
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        ZCHATMEMBER.ZFIRSTNAME,
        ZCHATMEMBER.ZLASTNAME,
        ZCHATMEMBER.ZEMAIL,
        ZCHATMEMBER.ZPHONE,
        ZCHATMEMBER.ZMEMBERID,
        ZCHATMEMBER.ZAVATARURL,
        CASE ZCHATMEMBER.ZISLOGGEDINUSER WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        CASE ZCHATMEMBER.ZISADMIN WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        ZCHATCIRCLE.ZNAME
    FROM ZCHATMEMBER
    LEFT JOIN ZCHATCIRCLE ON ZCHATCIRCLE.Z_PK = ZCHATMEMBER.ZCIRCLE
    '''
    try:
        rows = get_sqlite_db_records(source_path, query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Life360 members: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    picture_files = {os.path.basename(path): path for path in _picture_files(context)}
    for row in rows:
        data_list.append(tuple(row[:5]) + (_cached_avatar(context, source_path, row[5], picture_files),)
                         + tuple(row[5:]))

    return data_headers, data_list, context.get_relative_path(source_path)


def _stored_objects(value, label):
    """The objects of a preferences array, which some keys hold as JSON bytes."""
    if isinstance(value, (bytes, str)):
        try:
            value = json.loads(value)
        except ValueError:
            logfunc(f'Life360: {label} did not hold JSON and was skipped')
            return []
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _url_id(url):
    """The first ID that is a folder name in a picture URL, or ''."""
    found = _UUID_FOLDER.search(url)
    return found.group(1) if found else ''


def _text(value):
    """The stored value where it is text, else ''."""
    return value if isinstance(value, str) else ''


def _braze_cache(plist):
    """The preferences dictionary that holds the pets, the active circle and its members."""
    braze = plist.get('kL360UserDefaultsStorebrazeCache')
    return braze if isinstance(braze, dict) else {}


def _preference_entries(plist):
    """(name, preferences key, picture URL, ID) of each user, pet and member the preferences hold."""
    def full_name(item, *keys):
        return ' '.join(str(item[key]) for key in keys if item.get(key))

    entries = [(full_name(user, 'firstName', 'lastName'), 'CurrentUser', _text(user.get('avatar')), user.get('id'))
               for user in _stored_objects(plist.get('com.life360.datakit.CurrentUser.Type'), 'CurrentUser')]
    braze = _braze_cache(plist)
    for pet in _stored_objects(braze.get('pet-profiles-client'), 'pet-profiles-client'):
        photo = _text(pet.get('pet_photo'))
        entries.append((full_name(pet, 'pet_name'), 'pet-profiles-client', photo, _url_id(photo)))
    entries.extend((full_name(member, 'first_name', 'last_name'), 'active_circle_member_list', '',
                    member.get('user_id'))
                   for member in _stored_objects(braze.get('active_circle_member_list'), 'active_circle_member_list'))
    return entries


def _picture_link(url, entries):
    """(name, preferences key, what matched) of the entry recorded for a picture URL, else blanks.

    With only the ID matched, the first entry that has a name is used, and the name is blank
    when the entries with that ID hold different names.
    """
    bare, url_id = url.split('?')[0], _url_id(url)
    for matched_on, matches in (('URL', lambda stored: stored == url),
                                ('URL without query', lambda stored: stored.split('?')[0] == bare)):
        for name, key, stored, _ in entries:
            if matches(stored):
                return name, key, matched_on
    same_id = [(name, key) for name, key, _, stored_id in entries if url_id and stored_id == url_id]
    if not same_id:
        return '', '', ''
    named = [entry for entry in same_id if entry[0]]
    name, key = (named or same_id)[0]
    return name if len({entry[0] for entry in named}) == 1 else '', key, 'ID in URL'


@artifact_processor
def life360CachedPictures(context):
    data_headers = (('Last Retrieved', 'datetime'), ('Picture', 'media'), 'Linked Entry Name', 'Linked Entry',
                    'Matched On', 'ID in URL', 'Picture URL')
    data_list = []
    entries = []
    pictures = _picture_files(context)
    if not pictures:
        return data_headers, data_list, ''
    sources = list(pictures)
    for path in map(str, context.get_files_found()):
        if os.path.basename(path) == 'com.life360.safetymap.plist':
            plist = get_plist_file_content(path)
            if isinstance(plist, dict):
                entries.extend(_preference_entries(plist))
                sources.append(path)
    for path in pictures:
        data, retrieved = _read_picture_file(path)
        url = unquote(os.path.basename(path))
        data_list.append((seconds_to_utc(retrieved, 2001), check_in_embedded_media(path, data) or '',
                          *_picture_link(url, entries), _url_id(url), url))
    return data_headers, data_list, '\n'.join(context.get_relative_path(path) for path in sources)


@artifact_processor
def life360ActiveCircleMembers(context):
    data_headers = ('First Name', 'Last Name', 'Local User', 'Admin', 'Role (as stored)', 'Member ID',
                    ('Picture', 'media'), 'Circle Name', 'Circle ID', ('Circle Entry Last Updated', 'datetime'))
    data_list = []
    sources = []
    pictures = {}
    for path in _picture_files(context):
        pictures.setdefault(_url_id(unquote(os.path.basename(path))), []).append(path)
    for path in map(str, context.get_files_found()):
        if os.path.basename(path) != 'com.life360.safetymap.plist':
            continue
        plist = get_plist_file_content(path)
        braze = _braze_cache(plist) if isinstance(plist, dict) else {}
        members = _stored_objects(braze.get('active_circle_member_list'), 'active_circle_member_list')
        if not members:
            continue
        sources.append(path)
        circle_id = braze.get('active-circle-id', '')
        updated = next((circle.get('last_updated') for circle
                        in _stored_objects(braze.get('member_count_by_circle'), 'member_count_by_circle')
                        if circle.get('circle_id') == circle_id), '')
        updated = updated.replace(tzinfo=updated.tzinfo or timezone.utc) if isinstance(updated, datetime) else ''
        for member in members:
            member_id = _text(member.get('user_id'))
            found = pictures.get(member_id, []) if member_id else []
            shown = [check_in_embedded_media(picture, _read_picture_file(picture)[0]) for picture in found]
            sources.extend(found)
            flags = ['Yes' if member.get(flag) is True else 'No' if member.get(flag) is False else ''
                     for flag in ('is_self', 'is_admin')]
            data_list.append((member.get('first_name', ''), member.get('last_name', ''), *flags,
                              member.get('role', ''), member_id, [ref for ref in shown if ref] or '',
                              braze.get('active-circle-name', ''), circle_id, updated))
    return data_headers, data_list, '\n'.join(context.get_relative_path(path) for path in dict.fromkeys(sources))
