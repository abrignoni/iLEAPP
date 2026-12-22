__artifacts_v2__ = {
    "biomeDbAppOpenings": {
        "name": "Biome DB - App Openings",
        "description": "Application events (event time, bundle ID, starting value and launch type) from "
                       "the AppOpeningsRawMatView table of the ApplePay.Security.Features Biome "
                       "database, one row per stored event.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. A table that is absent "
                 "is skipped with a log message. The four iOS 17 images in sample_data store the "
                 "table names in lower case and the four iOS 18 images store them in mixed case. "
                 "Both are read. On dexter_ios18 and iphone12_ios18 the "
                 "appopeningsmatview_keyedFirstMatchingRecord table gives BMAppInFocus as the "
                 "event class name on every row. The name refers to an app in focus. The rows "
                 "are not shown to be process launches. Starting is 1 on about half the rows and "
                 "0 on the rest, and within each bundle ID the two values alternate in time "
                 "order on 4,473 of 4,478 transitions across the eight images. This is "
                 "consistent with one row at the start and one at the end of a period in focus. "
                 "It has not been checked against known data. The meaning of the Launch Type "
                 "values is not established here. The stored event time has a fraction of a "
                 "second, and the report shows whole seconds. On the eight images in sample_data "
                 "the database has seven other MatView tables that this module does not report. "
                 "LocationHashedCoordinatesMatView held daily counts of the records in Biome - "
                 "Location Hashed Coordinates, with the same days, hashes and counts, so that "
                 "artifact lists each record instead. On a phone without that stream these "
                 "tables are a second place to look: the one named keyedFirstMatchingRecord held "
                 "the first record of each UTC day and group of three hashes, and the MatView "
                 "the count. LastCallMatView held at most two rows, and each was the time of an "
                 "App Openings row with the bundle ID com.apple.InCallService, so it repeats "
                 "this artifact. Of the 13 rows on the eight images, 6 were during a call in the "
                 "call history or within 60 seconds of one, and 7 were not, so a row does not by "
                 "itself show a call. BacklightMatView held one count per day, equal to the "
                 "number of Backlight Events rows of that day. PluginMatView held one count per "
                 "day, equal to the number of Plugged In Events rows with Starting 1. "
                 "AlarmActivitiesMatView had rows on hc_ios18_7 and iphone11_ios17, and its "
                 "counts add up to the written records in Biome - Clock Alarm (8 and 5). "
                 "LastScreenShareMatView and ScreenShareMatView were empty. The companion "
                 "bookmark and keyed tables of all seven are not reported either.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 1499 rows",
            "felix_ios17": "iOS 17.6.1 | 156 rows",
            "fsfull002_ios17": "iOS 17.1 | 23 rows",
            "hc_ios18_7": "iOS 18.7.8 | 407 rows",
            "iphone11_ios17": "iOS 17.3 | 767 rows",
            "iphone12_ios18": "iOS 18.7 | 1412 rows",
            "iphone14plus_ios18": "iOS 18.0 | 171 rows",
            "otto_ios17": "iOS 17.5.1 | 311 rows",
        },
    },
    "biomeDbAppOpeningsHourly": {
        "name": "Biome DB - App Openings (Hourly)",
        "description": "Counts per hour, bundle ID and launch type, as stored in the "
                       "appOpenAcount column of the AppOpeningsMatView table of the "
                       "ApplePay.Security.Features Biome database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. Times are stored as the "
                 "start of the hour, in UTC. On the eight images in sample_data App Open Count "
                 "equals the number of App Openings rows with Starting 1 in that hour for the "
                 "same bundle ID and launch type. On dexter_ios18 and iphone12_ios18 the "
                 "appopeningsmatview_keyedFirstMatchingRecord table gives BMAppInFocus as the "
                 "event class name on every row. The count is not shown to be a count of "
                 "launches. The meaning of the Launch Type values is not established here.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 323 rows",
            "felix_ios17": "iOS 17.6.1 | 50 rows",
            "fsfull002_ios17": "iOS 17.1 | 9 rows",
            "hc_ios18_7": "iOS 18.7.8 | 86 rows",
            "iphone11_ios17": "iOS 17.3 | 172 rows",
            "iphone12_ios18": "iOS 18.7 | 242 rows",
            "iphone14plus_ios18": "iOS 18.0 | 57 rows",
            "otto_ios17": "iOS 17.5.1 | 89 rows",
        },
    },
    "biomeDbCablePlugEvents": {
        "name": "Biome DB - Plugged In Events",
        "description": "Device plugged-in events (event time and starting value) from the "
                       "PluginRawMatView table of the ApplePay.Security.Features Biome database, "
                       "one row per stored event.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. That post describes the "
                 "table as cable connection and disconnection events. On dexter_ios18 and "
                 "iphone12_ios18 the pluginmatview_keyedFirstMatchingRecord table gives "
                 "BMDevicePluggedIn as the event class name. That table has columns named "
                 "wireless and adaptertype. PluginRawMatView has neither, so a row does not show "
                 "that a cable was used. Rows with Starting 1 far outnumber rows with Starting 0 "
                 "on both images, so a row with Starting 1 is not necessarily a new connection. "
                 "The stored event time has a fraction of a second, and the report shows whole "
                 "seconds.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 488 rows",
            "felix_ios17": "iOS 17.6.1 | 194 rows",
            "fsfull002_ios17": "iOS 17.1 | 14 rows",
            "hc_ios18_7": "iOS 18.7.8 | 409 rows",
            "iphone11_ios17": "iOS 17.3 | 175 rows",
            "iphone12_ios18": "iOS 18.7 | 737 rows",
            "iphone14plus_ios18": "iOS 18.0 | 29 rows",
            "otto_ios17": "iOS 17.5.1 | 87 rows",
        },
    },
    "biomeDbBacklightEvents": {
        "name": "Biome DB - Backlight Events",
        "description": "Backlight events (event time and stored backlight level) from the "
                       "BacklightRawMatView table of the ApplePay.Security.Features Biome "
                       "database, one row per stored event.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. On the eight images in "
                 "sample_data the stored level is only 0 or 1. The meaning of each value is not "
                 "established here. The stored event time has a fraction of a second, and the "
                 "report shows whole seconds.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 1906 rows",
            "felix_ios17": "iOS 17.6.1 | 281 rows",
            "fsfull002_ios17": "iOS 17.1 | 54 rows",
            "hc_ios18_7": "iOS 18.7.8 | 574 rows",
            "iphone11_ios17": "iOS 17.3 | 801 rows",
            "iphone12_ios18": "iOS 18.7 | 1288 rows",
            "iphone14plus_ios18": "iOS 18.0 | 266 rows",
            "otto_ios17": "iOS 17.5.1 | 2266 rows",
        },
    },
    "biomeDbButtonClicks": {
        "name": "Biome DB - Button Clicks (Daily)",
        "description": "Counts per day and reason, as stored in the ButtonClickMatView table of "
                       "the ApplePay.Security.Features Biome database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. Dates are stored as the "
                 "start of the day, in UTC. A date can have more than one row, one per Reason. "
                 "The meaning of Button Click Count and of the Reason values is not established "
                 "here. On six of the eight images in sample_data the "
                 "buttonclickmatview_keyedFirstMatchingRecord table gives "
                 "BMOSAnalyticsReliability as the event class name.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 28 rows",
            "felix_ios17": "iOS 17.6.1 | 14 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 17 rows",
            "iphone11_ios17": "iOS 17.3 | 38 rows",
            "iphone12_ios18": "iOS 18.7 | 34 rows",
            "iphone14plus_ios18": "iOS 18.0 | 10 rows",
            "otto_ios17": "iOS 17.5.1 | 1 row",
        },
    },
    "biomeDbMinBattery": {
        "name": "Biome DB - Minimum Battery (Daily)",
        "description": "Per-day minimum battery percentage, as stored in the MinBatteryMatView "
                       "table of the ApplePay.Security.Features Biome database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: https://northloopconsulting.com/blog/f/ready-sets-go. "
                 "Dates are stored as the start of the day, in UTC.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 28 rows",
            "felix_ios17": "iOS 17.6.1 | 18 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 15 rows",
            "iphone11_ios17": "iOS 17.3 | 28 rows",
            "iphone12_ios18": "iOS 18.7 | 24 rows",
            "iphone14plus_ios18": "iOS 18.0 | 20 rows",
            "otto_ios17": "iOS 17.5.1 | 16 rows",
        },
    },
    "biomeDbCarPlay": {
        "name": "Biome DB - CarPlay Activity (Daily)",
        "description": "Per-day CarPlay activity counts, as stored in the CarPlayMatView table "
                       "of the ApplePay.Security.Features Biome database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Based on research by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. Dates are stored as the "
                 "start of the day, in UTC. What one count stands for is not established here.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 6 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
    "biomeDbAudioRoute": {
        "name": "Biome DB - Audio Route (Daily)",
        "description": "Counts per day, type, external value and route change reason, as stored "
                       "in the AudioRouteMatView table of the ApplePay.Security.Features Biome "
                       "database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "The database is described by North Loop Consulting: "
                 "https://northloopconsulting.com/blog/f/ready-sets-go. That post does not cover "
                 "the AudioRouteMatView table; its type, external, route change reason "
                 "and count columns are reported as stored, and their meaning is not established "
                 "here. The date is converted from Unix seconds to UTC. "
                 "Dates are stored as the start of the day, in UTC.",
        "paths": ('*/Biome/databases/ApplePay.Security.Features/ApplePay.Security.Features.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "headphones",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 43 rows",
            "felix_ios17": "iOS 17.6.1 | 5 rows",
            "fsfull002_ios17": "iOS 17.1 | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | 7 rows",
            "iphone11_ios17": "iOS 17.3 | 29 rows",
            "iphone12_ios18": "iOS 18.7 | 20 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 12 rows",
        },
    },
}

from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records, convert_unix_ts_to_utc,
                               logfunc)

DB_BASENAME = 'ApplePay.Security.Features.sqlite3'


def _find_db(context):
    """Returns the main ApplePay.Security.Features.sqlite3 path, skipping the
    -fullRebuild variant and journal files."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(DB_BASENAME) and not file_found.endswith('-fullRebuild.sqlite3'):
            return file_found
    return ''


def _table_rows(context, table, query):
    """Runs the query when the source db and table exist; returns (rows, path)."""
    source_path = _find_db(context)
    if not source_path:
        return [], ''
    # iOS 17 stores these table names in lower case, iOS 18 in mixed case.
    if not list(get_sqlite_db_records(source_path, "SELECT name FROM sqlite_master WHERE type = 'table' "
                                                   f"AND name = '{table}' COLLATE NOCASE")):
        logfunc(f'No {table} table in {source_path}')
        return [], source_path
    return get_sqlite_db_records(source_path, query), source_path


@artifact_processor
def biomeDbAppOpenings(context):
    data_headers = (('Event Timestamp', 'datetime'), 'Bundle ID', 'Starting', 'Launch Type')
    data_list = []
    rows, source_path = _table_rows(context, 'AppOpeningsRawMatView', '''
        SELECT eventTimestamp, bundleID, starting, launchType
        FROM AppOpeningsRawMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1], row[2], row[3]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbAppOpeningsHourly(context):
    data_headers = (('Hour (UTC)', 'datetime'), 'Bundle ID', 'Launch Type', 'App Open Count')
    data_list = []
    rows, source_path = _table_rows(context, 'AppOpeningsMatView', '''
        SELECT date_hour, bundleID, launchType, appOpenAcount
        FROM AppOpeningsMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1], row[2], row[3]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbCablePlugEvents(context):
    data_headers = (('Event Timestamp', 'datetime'), 'Starting')
    data_list = []
    rows, source_path = _table_rows(context, 'PluginRawMatView', '''
        SELECT eventTimestamp, starting FROM PluginRawMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbBacklightEvents(context):
    data_headers = (('Event Timestamp', 'datetime'), 'Backlight Level')
    data_list = []
    rows, source_path = _table_rows(context, 'BacklightRawMatView', '''
        SELECT eventTimestamp, backlightLevel FROM BacklightRawMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbButtonClicks(context):
    data_headers = (('Date (UTC)', 'datetime'), 'Button Click Count', 'Reason')
    data_list = []
    rows, source_path = _table_rows(context, 'ButtonClickMatView', '''
        SELECT date, buttonClickCount, reason FROM ButtonClickMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1], row[2]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbMinBattery(context):
    data_headers = (('Date (UTC)', 'datetime'), 'Minimum Battery Percentage')
    data_list = []
    rows, source_path = _table_rows(context, 'MinBatteryMatView', '''
        SELECT date, minBatteryPerc FROM MinBatteryMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbCarPlay(context):
    data_headers = (('Date (UTC)', 'datetime'), 'CarPlay Activity Count')
    data_list = []
    rows, source_path = _table_rows(context, 'CarPlayMatView', '''
        SELECT date, carPlayActivityCount FROM CarPlayMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1]))
    return data_headers, data_list, source_path


@artifact_processor
def biomeDbAudioRoute(context):
    data_headers = (('Date (UTC)', 'datetime'), 'Route Type', 'External', 'Route Change Reason',
                    'Audio Route Count')
    data_list = []
    rows, source_path = _table_rows(context, 'AudioRouteMatView', '''
        SELECT date, type, external, routeChangeReason, audioRouteCount FROM AudioRouteMatView''')
    for row in rows:
        data_list.append((convert_unix_ts_to_utc(row[0]), row[1], row[2], row[3], row[4]))
    return data_headers, data_list, source_path
