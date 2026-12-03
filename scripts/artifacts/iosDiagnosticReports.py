__artifacts_v2__ = {
    "ips_reports": {
        "name": "iOS Diagnostic Reports - Index",
        "description": "One row for each .ips diagnostic report in the CrashReporter folders, with the "
                       "timestamp in the report's metadata, its kind, the process or app it names, and "
                       "the OS build.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the .ips files anywhere under Library/Logs/CrashReporter; on the "
                 "tested images they sat in CrashReporter and its Retired subfolder. A diagnostic report in an .ips file opens with one line of JSON metadata; "
                 "the rest of "
                 "the file is the report body, which is JSON for some kinds and text for others. "
                 "Reference: Apple, 'Interpreting the JSON format of a crash report', "
                 "https://developer.apple.com/documentation/xcode/interpreting-the-json-format-of-a-crash-report, "
                 "which documents the metadata keys name, bug_type, bundleID, build_version, "
                 "incident_id, platform and timestamp, names 309 as the crash report type and 288 "
                 "as a stackshot, and says other types exist. Report Kind is the file name before its date (written -YYYY-MM-DD-HHMMSS or -YYYY-MM-DD-HH-MM-SS); a file with no metadata line keeps its whole name less .ips; the other bug types are reported as stored and are not "
                 "interpreted here. Report Time is the metadata timestamp, which carries a UTC "
                 "offset, rendered in UTC; OS Version is the metadata os_version. Process or App is "
                 "the metadata name or app_name, and App Version and "
                 "Build Version are the metadata app_version and build_version, present only on "
                 "reports whose metadata names an app or process. Where the metadata carries no "
                 "bundleID, Bundle ID is filled from the body for two bug types: for 225 it lists "
                 "every distinct bundleId in the body, joined with commas; for 229 it is "
                 "settinglog.setting.bundleId where the body has it, and blank otherwise. First Party is the metadata is_first_party value: stored as 0 or 1 on some reports and as a JSON boolean, shown true or false, on others; Apple's page does not list "
                 "that key. Retired is True when the file sat in the Retired subfolder. The crash (bug types 309 and 109), app-usage, resource, jetsam and stackshot kinds are decoded in the sibling artifacts. This index lists every report, so a kind with no decoder is still visible, with its time where the metadata carries one (three OTAUpdate reports on the tested images carry none). The 19 ExcUserFault reports of bug type 308 on the tested images are listed here only. A file that opens without a metadata line is still "
                 "listed, with its name, size and location only: on three tested images that was "
                 "one rtcreportingd_<date>_messageLog.ips each, a text log of JSON event blocks "
                 "rather than a report. On the tested images the kinds included JetsamEvent, "
                 "SiriSearchFeedback, stacks, WiFiLQMMetrics, xp_amp_app_usage_dnu, "
                 "TransparencyTopic, KeySyncTopic, log-aggregated, LowBatteryLog, ResetCounter, "
                 "the <process>.cpu_resource, .wakeups_resource and .diskwrites_resource reports, "
                 "and reports named after the crashed app.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 161 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 26 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 31 rows",
            "ctf2020_ios12": "iOS 12.4 | 169 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 84 rows",
            "felix23_ios16": "iOS 16.5 | 120 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 20 rows",
            "hc_ios26": "iOS 26.5.2 | 37 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 99 rows",
            "hickman_ios14": "iOS 14.3 | 154 rows",
            "hickman_ios15": "iOS 15.3.1 | 133 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 51 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_app_crashes": {
        "name": "iOS Diagnostic Reports - App and Process Crashes",
        "description": "Reports of bug type 309 or 109 (crash reports, including those marked "
                       "simulated or non-fatal) for apps and system processes, with the crash time, "
                       "the process launch "
                       "time, the process and bundle, its role, the exception and the termination reason.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-09-05",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the .ips reports whose metadata bug_type is 309 (JSON body) or 109 "
                 "(text body). The JSON form is documented by Apple in 'Interpreting the JSON "
                 "format of a crash report' "
                 "(https://developer.apple.com/documentation/xcode/interpreting-the-json-format-of-a-crash-report): "
                 "Crash Time is captureTime, Launch Time is procLaunch, Process and PID are "
                 "procName and pid, Bundle ID and Version come from bundleInfo, Role is procRole, "
                 "Parent Process is parentProc with parentPid, Exception Type is the exception "
                 "type with its signal, Termination Reason is the termination namespace and code, "
                 "the code shown in hexadecimal as Apple documents, followed by the indicator "
                 "where present, Hardware Model is modelCode and Time Awake Since Boot (s) is "
                 "uptime, blank for the text form, which had no such line on the 75 tested reports. Exception Note renders "
                 "isCorpse, isNonFatal and isSimulated with the wording Apple gives for the "
                 "translated report: EXC_CORPSE_NOTIFY, NON-FATAL CONDITION (this isn't a crash) "
                 "and SIMULATED (this isn't a crash). Device Locked and Unlocked Since Boot are "
                 "the isLocked and wasUnlockedSinceBoot values of the JSON form as stored; "
                 "Apple's page does not document them, they are blank for the text form, and "
                 "isLocked was present on 4 of the 35 JSON-form reports of the tested images. "
                 "Report Form says which body the row came from: text on the iOS 12, 13 and 14 "
                 "images and JSON on iOS 15 and later, 75 and 35 reports across the tested "
                 "images. The text form carries the same facts as labelled lines: Process, "
                 "Identifier, Version, Role, Parent Process, Date/Time, Launch Time, Exception "
                 "Type, Exception Note, Termination Reason, Termination Description, Hardware "
                 "Model and OS Version, read as stored. Both forms name the process the report "
                 "applies to; a report whose Exception Note says SIMULATED or NON-FATAL is one "
                 "Apple says is not a crash, and the six ExcUserFault_<process> reports of bug type 309 or 109 on the tested images are of that kind. Nineteen more ExcUserFault reports there are bug type 308 and are not read by this artifact. Times carry a UTC offset in both forms and are "
                 "rendered in UTC. A crash report records that the process was running at Crash "
                 "Time and had been launched at Launch Time; it does not by itself show who was "
                 "using the device.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "alert-triangle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 2 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 60 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 9 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 26 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_app_usage": {
        "name": "iOS Diagnostic Reports - App Usage Ranges",
        "description": "Per-app entries with an event type (installs, launches or crashes on the "
                       "tested images), a count, a time range and, where present, a "
                       "foregroundDuration value, as stored, from the xp_amp_app_usage_dnu "
                       "diagnostic reports.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the .ips reports whose metadata bug_type is 225, named "
                 "xp_amp_app_usage_dnu on the tested images. The body is a JSON array of entries "
                 "with bundleId, eventType, count, rangeStartTime and rangeEndTime in Unix "
                 "seconds and eventTime in Unix milliseconds; foregroundDuration, "
                 "shortAppVersion and storefront are present on some entries only, "
                 "foregroundDuration only on launches entries, and cohort on 133 of the 1,735 tested entries, all on one image. Event Time fell after Range End on every tested entry, by 3.6 seconds at most (one second or less on 1,370 of 1,735), and within two seconds of the report's metadata timestamp (within one second on 1,734 of 1,735). The meaning of eventTime is not documented; on the tested entries it tracks the report's own time, so it is not shown to be the time of the app event. "
                 "The keys installType, isSystemApp, timezoneOffset, itemId, externalVersionId, "
                 "bundleVersion, appVersion, osVersion, baseVersion, eventVersion, topic, clientEventId, usageClientId, anonymous, app_sessionreporter_key, clientOnlyProperties, hardwareFamily and os were also seen and are not read. No Apple documentation of this report was found, so the columns carry the entry's values as stored: Count is the entry's count value, and Foreground Duration is the foregroundDuration number with no unit stated. Short App Version is shortAppVersion; the separate appVersion key differed from it on 1,522 of 1,727 tested entries and is not read. App (as stored) is the entry's app value, which on every tested entry was com.apple.appstored. Cohort is the "
                 "entry's cohort string as stored. Event Type was installs, launches or crashes "
                 "on "
                 "the tested images (1,589, 144 and 2 of the 1,735 entries on four images). A row "
                 "carries the entry's eventType, count and range values as stored; what the "
                 "report counted is not documented. The range spanned about twelve hours (11.6 to 12.4) on 1,646 entries, about 3.5 hours on 88 and about 20.8 hours on one.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "bar-chart-2",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 776 rows",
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
            "hc_ios26": "iOS 26.5.2 | 461 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 365 rows",
            "hickman_ios14": "iOS 14.3 | 133 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_resource_reports": {
        "name": "iOS Diagnostic Reports - Resource Exceptions",
        "description": "Reports of a process exceeding a CPU, wakeup or disk-write limit, with the "
                       "report's Date/Time and End time lines, the process, the event and the "
                       "Action taken line, as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the .ips reports named <process>.cpu_resource, .wakeups_resource, "
                 ".diskwrites_resource and .cpu_resource_fatal, whose bodies are text with "
                 "labelled lines. Start and End are the Date/Time and the first End time line, which carry a UTC offset and are rendered in UTC; a body can hold several End time lines. The bodies also hold Start time lines further down, which are not read. On the tested reports End minus Start matched the Duration line within a second (117 of 117). Report Time is the metadata timestamp. Process, PID, Event, Action "
                 "Taken and Duration are the Command, PID, Event, Action taken and Duration "
                 "lines as stored; where the body has no Command, OS Version or Incident "
                 "Identifier line, Process, OS Version and Incident ID come from the metadata instead (not exercised: all 117 tested reports carried the three lines); Detail is the line describing the limit that was exceeded (Wakeups, CPU "
                 "or Writes); Hardware Model and OS Version are the Hardware model and OS Version "
                 "lines. No Apple documentation of the layout of these "
                 "reports was found; the labels are read as they appear. A row carries the "
                 "report's "
                 "Date/Time and End time lines for the named process; what the window measures is "
                 "not documented.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 14 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 9 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 15 rows",
            "felix23_ios16": "iOS 16.5 | 10 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 11 rows",
            "hickman_ios14": "iOS 14.3 | 13 rows",
            "hickman_ios15": "iOS 15.3.1 | 38 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 2 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_snapshot_events": {
        "name": "iOS Diagnostic Reports - Jetsam Events and Stackshots",
        "description": "Each jetsam event and stackshot report, with its time, the reason and name of the first process marked with a reason, the largest process and the processes listed as frontmost.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the .ips reports whose metadata bug_type is 298 (JetsamEvent) or 288 "
                 "(stackshot, named stacks or stacks+<app> on the tested images). Both bodies are "
                 "JSON; Kind says which, and OS Build is the report's build value, one value per "
                 "device on the tested images except one that carries two. The jetsam report is "
                 "documented by Apple in 'Identifying high-memory use with jetsam event reports' "
                 "(https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports): "
                 "largestProcess names the process using the most memory pages, and only the "
                 "jettisoned process carries a reason; where a report marks more than one process, "
                 "Reason and Jettisoned Process here are those of the first one listed, and the "
                 "Processes in Jetsam Snapshots artifact has a row for each process that "
                 "carries a reason; the documented reasons "
                 "are "
                 "per-process-limit, vm-pageshortage, vnode-limit, highwater, fc-thrashing and "
                 "jettisoned; the tested images also carried sustained-memory-pressure, "
                 "vm-compressor-space-shortage, vm-compressor-thrashing and (unknown-kill), "
                 "reported as stored; Page Size is memoryStatus.pageSize. Frontmost Processes "
                 "lists the jetsam processes whose states include frontmost, or the stackshot "
                 "processes whose pids are in frontmostPids. The stackshot reason and its process "
                 "list (processByPid) are read as stored; Apple's 'Interpreting the JSON format of a "
                 "crash report' "
                 "(https://developer.apple.com/documentation/xcode/interpreting-the-json-format-of-a-crash-report) "
                 "names 288 as a stackshot "
                 "and documents nothing more of it. Time is the report's date value, which "
                 "carries a UTC offset, rendered in UTC. Processes Listed is the number of "
                 "process entries in the report. A row holds that count and the names of the "
                 "frontmost processes; Apple's page does not say the process list was captured "
                 "at Time.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "camera",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 60 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 7 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 6 rows",
            "ctf2020_ios12": "iOS 12.4 | 99 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 29 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 7 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 18 rows",
            "hickman_ios14": "iOS 14.3 | 20 rows",
            "hickman_ios15": "iOS 15.3.1 | 31 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 3 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_snapshot_processes": {
        "name": "iOS Diagnostic Reports - Processes in Jetsam Snapshots",
        "description": "The processes listed in each jetsam event report, other than daemons "
                       "that carry no reason, with the snapshot time, the process, its states and "
                       "its memory pages.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the processes array of each bug_type 298 JetsamEvent report. "
                 "Reference: Apple, 'Identifying high-memory use with jetsam event reports', "
                 "https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports, "
                 "which documents name, states (such as frontmost or suspended), rpages, lifetimeMax, "
                 "coalition, uuid and reason; pid is read as stored and is not on that page. Entries "
                 "whose states include daemon and that carry no reason are left out; the count "
                 "left out is written to the log (54,402 of 66,290 entries across the tested "
                 "images, leaving 11,888 rows, 551 of them frontmost). A daemon entry that "
                 "carries a reason is kept, so every jetsam event report on the tested images "
                 "(184 of 184) has its jettisoned process here. States are joined as stored; "
                 "Frontmost is True when they include frontmost. Resident Pages and Lifetime Max "
                 "Pages are rpages and lifetimeMax in memory pages of the Page Size the parent "
                 "report states. Jetsam Reason is set on the jettisoned process of a report and "
                 "blank on the rest; one report on the tested images marks 25 processes and the rest at most four. Age "
                 "is the entry's age value as stored, with no unit stated. Snapshot Time is the report's date, rendered in UTC; Apple's page does not say the process list was captured at that instant. Snapshot is this module's word for a report's process list; Apple's page does not use it. Apple describes the suspended state as not "
                 "actively using memory; the other state names are reported as stored.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips',),
        "output_types": "standard",
        "artifact_icon": "layers",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 5600 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 189 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 86 rows",
            "ctf2020_ios12": "iOS 12.4 | 675 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 231 rows",
            "felix23_ios16": "iOS 16.5 | 1337 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 132 rows",
            "hc_ios26": "iOS 26.5.2 | 1279 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 569 rows",
            "hickman_ios14": "iOS 14.3 | 597 rows",
            "hickman_ios15": "iOS 15.3.1 | 1072 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 121 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "ips_os_versions": {
        "name": "iOS Diagnostic Reports - OS Versions",
        "description": "Each OS version named in the metadata of the diagnostic and analytics reports, with the "
                       "earliest and latest report time that names it and the number of reports.",
        "author": "@AlexisBrignoni, Claude, @G33KF",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from the first line of JSON metadata of the .ips files under "
                 "Library/Logs/CrashReporter, including the Analytics-Journal and Analytics reports "
                 "and the .ips.ca.synced copies the index leaves out, and under "
                 "/private/var/db/analyticsd. OS Version is the metadata os_version as stored; First "
                 "and Last Report Time are the earliest and latest metadata timestamp naming it, "
                 "rendered in UTC, and Reports is the number of files naming it. The times bound the "
                 "reports that survived, not when the version was installed or replaced: reports are "
                 "rotated, so an earlier version can be missing or start later than it ran. A file "
                 "whose metadata names no os_version is left out. Idea from MVT's version_history "
                 "module, which reads the Analytics-Journal reports; no MVT code is used. Written "
                 "from the report layout the sibling artifacts read and tested on synthetic reports "
                 "only; no row count from a tested image is recorded.",
        "paths": ('*/Library/Logs/CrashReporter/*.ips*', '*/db/analyticsd/*.ips*'),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
}

import json
import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_OFFSET_TS = re.compile(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})(\.\d+)?\s*([+-]\d{2})(\d{2})$')
_KIND = re.compile(r'-\d{4}-\d{2}-\d{2}-(?:\d{6}|\d{2}-\d{2}-\d{2})(\.\d+)?\.ips$')
_PROC_PID = re.compile(r'^(.*?)\s*\[(\d+)\]\s*$')
_RESOURCE_KINDS = ('cpu_resource', 'wakeups_resource', 'diskwrites_resource', 'cpu_resource_fatal')
# Apple's wording for the translated Exception Note of each flag, from the JSON crash report page
_EXCEPTION_NOTES = (('isCorpse', 'EXC_CORPSE_NOTIFY'),
                    ('isNonFatal', "NON-FATAL CONDITION (this isn't a crash)"),
                    ('isSimulated', "SIMULATED (this isn't a crash)"))
# An .ips report, or the .ips.ca.synced copy kept beside an Analytics-Journal report
_IPS_OR_SYNCED = re.compile(r'\.ips(\.ca\.synced)?$')


def _offset_ts(text):
    """A 'YYYY-MM-DD HH:MM:SS[.frac] +HHMM' value as an aware UTC datetime, else ''."""
    m = _OFFSET_TS.match(str(text or '').strip())
    if not m:
        return ''
    try:
        base = datetime.strptime(m.group(1), '%Y-%m-%d %H:%M:%S')
        frac = (m.group(2) or '.0')[1:]
        micro = int((frac + '000000')[:6])
        sign = -1 if m.group(3).startswith('-') else 1
        offset = timedelta(hours=abs(int(m.group(3))), minutes=int(m.group(4))) * sign
        return base.replace(microsecond=micro, tzinfo=timezone(offset)).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return ''


def _epoch(value, milliseconds=False):
    """A Unix seconds (or milliseconds) value as an aware UTC datetime, else ''."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return ''
    try:
        return _EPOCH + (timedelta(milliseconds=number) if milliseconds else timedelta(seconds=number))
    except OverflowError:
        return ''


def _as_str(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'True' if value else 'False'
    if isinstance(value, (list, tuple)):
        return ', '.join(_as_str(v) for v in value)
    return str(value)


def _first_party(value):
    """is_first_party as written: 0 or 1, or a JSON boolean shown as true or false."""
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return _as_str(value)


def _kind_of(base):
    return _KIND.sub('', base)


def _split(path, log=True):
    """(metadata dict, body text) of an .ips file; ({}, '') when the first line is not JSON."""
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
    except OSError as error:
        logfunc(f'iOS Diagnostic Reports: could not read {os.path.basename(path)}: {error}')
        return {}, ''
    first, _, rest = data.partition(b'\n')
    try:
        meta = json.loads(first.decode('utf-8', errors='replace'))
    except ValueError:
        if log:
            logfunc(f'iOS Diagnostic Reports: no JSON metadata line in {os.path.basename(path)}')
        return {}, ''
    if not isinstance(meta, dict):
        return {}, ''
    return meta, rest.decode('utf-8', errors='replace')


def _json_body(body, path):
    stripped = body.lstrip()
    if not stripped[:1] in ('{', '['):
        return None
    try:
        return json.loads(stripped)
    except ValueError as error:
        logfunc(f'iOS Diagnostic Reports: the body of {os.path.basename(path)} did not parse as JSON: {error}')
        return None


def _line(body, label):
    """The value of the first 'Label: value' line in a text body, else ''."""
    m = re.search(rf'^{re.escape(label)}:[ \t]*(.*)$', body, re.M)
    return m.group(1).strip() if m else ''


def _proc_pid(text):
    m = _PROC_PID.match(text or '')
    return (m.group(1).strip(), m.group(2)) if m else ((text or '').strip(), '')


def _ips_files(context):
    """The .ips files found, skipping directories and AppleDouble twins, each path once."""
    seen = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        base = os.path.basename(file_found)
        if os.path.isdir(file_found) or base.startswith('._') or not base.endswith('.ips'):
            continue
        if file_found in seen:
            continue
        seen.add(file_found)
        yield file_found, base


def _process_names(report, bug_type):
    """(frontmost names, all entries) for a jetsam or stackshot body."""
    if bug_type == '298':
        entries = report.get('processes') if isinstance(report.get('processes'), list) else []
        front = [_as_str(e.get('name')) for e in entries if isinstance(e, dict) and 'frontmost' in (e.get('states') or [])]
        return front, entries
    by_pid = report.get('processByPid') if isinstance(report.get('processByPid'), dict) else {}
    front_pids = {str(p) for p in (report.get('frontmostPids') or [])}
    front = [_as_str(v.get('procname')) for k, v in by_pid.items() if str(k) in front_pids and isinstance(v, dict)]
    return front, list(by_pid.values())


@artifact_processor
def ips_reports(context):
    data_headers = (
        ('Report Time', 'datetime'),
        'Report Kind',
        'Bug Type',
        'Process or App',
        'Bundle ID',
        'App Version',
        'Build Version',
        'OS Version',
        'First Party',
        'Retired',
        'Incident ID',
        'Size Bytes',
        'Source File',
    )
    data_list = []
    sources = []
    for path, base in _ips_files(context):
        meta, body = _split(path)
        retired = os.path.basename(os.path.dirname(path)) == 'Retired'
        if not meta:
            # not a report: listed by name, size and location so the folder's contents stay complete
            data_list.append(('', base[:-4], '', '', '', '', '', '', '', retired, '', os.path.getsize(path),
                              context.get_relative_path(path)))
            sources.append(path)
            continue
        bug_type = _as_str(meta.get('bug_type'))
        bundle = _as_str(meta.get('bundleID'))
        if not bundle and bug_type == '225':
            report = _json_body(body, path)
            if isinstance(report, list):
                bundle = ', '.join(sorted({_as_str(e.get('bundleId')) for e in report if isinstance(e, dict) and e.get('bundleId')}))
        elif not bundle and bug_type == '229':
            report = _json_body(body, path)
            if isinstance(report, dict):
                setting = (report.get('settinglog') or {}).get('setting') if isinstance(report.get('settinglog'), dict) else None
                bundle = _as_str(setting.get('bundleId')) if isinstance(setting, dict) else ''
        data_list.append((
            _offset_ts(meta.get('timestamp')),
            _kind_of(base),
            bug_type,
            _as_str(meta.get('name') or meta.get('app_name')),
            bundle,
            _as_str(meta.get('app_version')),
            _as_str(meta.get('build_version')),
            _as_str(meta.get('os_version')),
            _first_party(meta.get('is_first_party')),
            retired,
            _as_str(meta.get('incident_id')),
            os.path.getsize(path),
            context.get_relative_path(path),
        ))
        sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


def _crash_from_json(report):
    bundle = report.get('bundleInfo') if isinstance(report.get('bundleInfo'), dict) else {}
    exc = report.get('exception') if isinstance(report.get('exception'), dict) else {}
    term = report.get('termination') if isinstance(report.get('termination'), dict) else {}
    osv = report.get('osVersion') if isinstance(report.get('osVersion'), dict) else {}
    exc_type = _as_str(exc.get('type'))
    if exc.get('signal'):
        exc_type = f"{exc_type} ({_as_str(exc.get('signal'))})".strip()
    reason = ''
    if term:
        code = term.get('code')
        try:
            code_text = f'0x{int(code):x}'
        except (TypeError, ValueError):
            code_text = _as_str(code)
        reason = f"Namespace {_as_str(term.get('namespace'))}, Code {code_text}"
        if term.get('indicator'):
            reason += f" ({_as_str(term.get('indicator'))})"
    notes = [wording for key, wording in _EXCEPTION_NOTES if report.get(key) in (True, 'true', 'True', 1, '1')]
    version = _as_str(bundle.get('CFBundleShortVersionString'))
    if bundle.get('CFBundleVersion'):
        version = f"{version} ({_as_str(bundle.get('CFBundleVersion'))})".strip()
    parent = _as_str(report.get('parentProc'))
    if report.get('parentPid') not in (None, ''):
        parent = f"{parent} [{_as_str(report.get('parentPid'))}]".strip()
    os_version = _as_str(osv.get('train'))
    if osv.get('build'):
        os_version = f"{os_version} ({_as_str(osv.get('build'))})".strip()
    return {
        'when': _offset_ts(report.get('captureTime')), 'launch': _offset_ts(report.get('procLaunch')),
        'process': _as_str(report.get('procName')), 'pid': _as_str(report.get('pid')),
        'bundle': _as_str(bundle.get('CFBundleIdentifier')), 'version': version,
        'role': _as_str(report.get('procRole')), 'parent': parent, 'exception': exc_type,
        'note': ', '.join(notes), 'reason': reason, 'description': '',
        'model': _as_str(report.get('modelCode')), 'os': os_version, 'uptime': _as_str(report.get('uptime')),
        'locked': _as_str(report.get('isLocked')), 'unlocked': _as_str(report.get('wasUnlockedSinceBoot')),
        'incident': _as_str(report.get('incident')),
    }


def _crash_from_text(body):
    process, pid = _proc_pid(_line(body, 'Process'))
    return {
        'when': _offset_ts(_line(body, 'Date/Time')), 'launch': _offset_ts(_line(body, 'Launch Time')),
        'process': process, 'pid': pid, 'bundle': _line(body, 'Identifier'), 'version': _line(body, 'Version'),
        'role': _line(body, 'Role'), 'parent': _line(body, 'Parent Process'),
        'exception': _line(body, 'Exception Type'), 'note': _line(body, 'Exception Note'),
        'reason': _line(body, 'Termination Reason'), 'description': _line(body, 'Termination Description'),
        'model': _line(body, 'Hardware Model'), 'os': _line(body, 'OS Version'), 'uptime': '',
        'locked': '', 'unlocked': '', 'incident': _line(body, 'Incident Identifier'),
    }


@artifact_processor
def ips_app_crashes(context):
    data_headers = (
        ('Crash Time', 'datetime'),
        ('Launch Time', 'datetime'),
        'Process',
        'PID',
        'Bundle ID',
        'Version',
        'Role',
        'Parent Process',
        'Exception Type',
        'Exception Note',
        'Termination Reason',
        'Termination Description',
        'Hardware Model',
        'OS Version',
        'Time Awake Since Boot (s)',
        'Device Locked (as stored)',
        'Unlocked Since Boot (as stored)',
        'Report Form',
        'Incident ID',
        'Source File',
    )
    data_list = []
    sources = []
    for path, _base in _ips_files(context):
        meta, body = _split(path, log=False)
        bug_type = _as_str(meta.get('bug_type'))
        if bug_type not in ('109', '309'):
            continue
        if bug_type == '309':
            report = _json_body(body, path)
            if not isinstance(report, dict):
                continue
            fields = _crash_from_json(report)
            form = 'JSON'
        else:
            fields = _crash_from_text(body)
            form = 'text'
        data_list.append((
            fields['when'], fields['launch'], fields['process'], fields['pid'], fields['bundle'], fields['version'],
            fields['role'], fields['parent'], fields['exception'], fields['note'], fields['reason'],
            fields['description'], fields['model'], fields['os'], fields['uptime'], fields['locked'],
            fields['unlocked'], form, fields['incident'] or _as_str(meta.get('incident_id')),
            context.get_relative_path(path),
        ))
        sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def ips_app_usage(context):
    data_headers = (
        ('Range Start', 'datetime'),
        ('Range End', 'datetime'),
        ('Event Time', 'datetime'),
        'Bundle ID',
        'Event Type',
        'Count',
        'Foreground Duration (as stored)',
        'Short App Version',
        'App (as stored)',
        'Storefront',
        'Cohort',
        'Source File',
    )
    data_list = []
    sources = []
    for path, _base in _ips_files(context):
        meta, body = _split(path, log=False)
        if _as_str(meta.get('bug_type')) != '225':
            continue
        report = _json_body(body, path)
        if not isinstance(report, list):
            continue
        for entry in report:
            if not isinstance(entry, dict):
                continue
            data_list.append((
                _epoch(entry.get('rangeStartTime')),
                _epoch(entry.get('rangeEndTime')),
                _epoch(entry.get('eventTime'), milliseconds=True),
                _as_str(entry.get('bundleId')),
                _as_str(entry.get('eventType')),
                _as_str(entry.get('count')),
                _as_str(entry.get('foregroundDuration')),
                _as_str(entry.get('shortAppVersion')),
                _as_str(entry.get('app')),
                _as_str(entry.get('storefront')),
                _as_str(entry.get('cohort')),
                context.get_relative_path(path),
            ))
        sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def ips_resource_reports(context):
    data_headers = (
        ('Start', 'datetime'),
        ('End', 'datetime'),
        ('Report Time', 'datetime'),
        'Process',
        'PID',
        'Event',
        'Action Taken',
        'Detail',
        'Duration',
        'Hardware Model',
        'OS Version',
        'Incident ID',
        'Source File',
    )
    data_list = []
    sources = []
    for path, base in _ips_files(context):
        kind = _kind_of(base)
        if not kind.endswith(_RESOURCE_KINDS):
            continue
        meta, body = _split(path, log=False)
        if not meta:
            continue
        detail = _line(body, 'Wakeups') or _line(body, 'CPU') or _line(body, 'Writes')
        data_list.append((
            _offset_ts(_line(body, 'Date/Time')),
            _offset_ts(_line(body, 'End time')),
            _offset_ts(meta.get('timestamp')),
            _line(body, 'Command') or _as_str(meta.get('app_name') or meta.get('name')),
            _line(body, 'PID'),
            _line(body, 'Event'),
            _line(body, 'Action taken'),
            detail,
            _line(body, 'Duration'),
            _line(body, 'Hardware model'),
            _line(body, 'OS Version') or _as_str(meta.get('os_version')),
            _line(body, 'Incident Identifier') or _as_str(meta.get('incident_id')),
            context.get_relative_path(path),
        ))
        sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def ips_snapshot_events(context):
    data_headers = (
        ('Time', 'datetime'),
        'Kind',
        'Reason',
        'Jettisoned Process',
        'Largest Process',
        'Frontmost Processes',
        'Processes Listed',
        'Page Size',
        'OS Build',
        'Incident ID',
        'Source File',
    )
    data_list = []
    sources = []
    for path, _base in _ips_files(context):
        meta, body = _split(path, log=False)
        bug_type = _as_str(meta.get('bug_type'))
        if bug_type not in ('298', '288'):
            continue
        report = _json_body(body, path)
        if not isinstance(report, dict):
            continue
        front, entries = _process_names(report, bug_type)
        jettisoned = ''
        reason = _as_str(report.get('reason'))
        if bug_type == '298':
            for entry in entries:
                if isinstance(entry, dict) and entry.get('reason'):
                    jettisoned = _as_str(entry.get('name'))
                    reason = _as_str(entry.get('reason'))
                    break
        memory = report.get('memoryStatus') if isinstance(report.get('memoryStatus'), dict) else {}
        data_list.append((
            _offset_ts(report.get('date')),
            'jetsam event' if bug_type == '298' else 'stackshot',
            reason,
            jettisoned,
            _as_str(report.get('largestProcess')),
            ', '.join(sorted(set(front))),
            len(entries),
            _as_str(memory.get('pageSize')),
            _as_str(report.get('build')),
            _as_str(report.get('incident') or meta.get('incident_id')),
            context.get_relative_path(path),
        ))
        sources.append(path)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def ips_snapshot_processes(context):
    data_headers = (
        ('Snapshot Time', 'datetime'),
        'Process',
        'PID',
        'States',
        'Frontmost',
        'Resident Pages',
        'Lifetime Max Pages',
        'Age (as stored)',
        'Jetsam Reason',
        'Source File',
    )
    data_list = []
    sources = []
    daemons = 0
    for path, _base in _ips_files(context):
        meta, body = _split(path, log=False)
        if _as_str(meta.get('bug_type')) != '298':
            continue
        report = _json_body(body, path)
        if not isinstance(report, dict) or not isinstance(report.get('processes'), list):
            continue
        when = _offset_ts(report.get('date'))
        for entry in report['processes']:
            if not isinstance(entry, dict):
                continue
            states = entry.get('states') if isinstance(entry.get('states'), list) else []
            # a daemon entry is kept when it carries a reason: the jettisoned process
            if 'daemon' in states and not entry.get('reason'):
                daemons += 1
                continue
            data_list.append((
                when,
                _as_str(entry.get('name')),
                _as_str(entry.get('pid')),
                ', '.join(_as_str(s) for s in states),
                'frontmost' in states,
                _as_str(entry.get('rpages')),
                _as_str(entry.get('lifetimeMax')),
                _as_str(entry.get('age')),
                _as_str(entry.get('reason')),
                context.get_relative_path(path),
            ))
        sources.append(path)
    if daemons:
        logfunc(f'iOS Diagnostic Reports: {daemons} jetsam process entries in the daemon state with no reason were left out')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def ips_os_versions(context):
    versions, sources = {}, []
    for path in sorted({str(f) for f in context.get_files_found()}):
        base = os.path.basename(path)
        if os.path.isdir(path) or base.startswith('._') or not _IPS_OR_SYNCED.search(base):
            continue
        meta, _ = _split(path, log=False)
        version = _as_str(meta.get('os_version')).strip()
        if not version:
            continue
        sources.append(path)
        when = _offset_ts(meta.get('timestamp'))
        first, last, count = versions.get(version, (None, None, 0))
        if when:
            first, last = min(first or when, when), max(last or when, when)
        versions[version] = (first, last, count + 1)
    # Versions with a report time first, oldest first; a version no report dates goes last.
    data_list = sorted(((v[0] or '', v[1] or '', k, v[2]) for k, v in versions.items()),
                       key=lambda r: (r[0] == '', str(r[0]), r[2]))
    data_headers = (('First Report Time', 'datetime'), ('Last Report Time', 'datetime'), 'OS Version', 'Reports')
    return data_headers, data_list, '\n'.join(sources)
