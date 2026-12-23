# Core Accessories - AccessoryD
# Author:  John Hyla
# Version: 1.0.0
#
#   Description:
#   Parses records found in the plists located in the accessoryd database related to accessories that are connected.
#

__artifacts_v2__ = {
    "get_coreAccessories": {
        "name": "Core Accessories - AccessoryD",
        "description": "Events stored as plists in the all_events table of "
                       "acc_analytics_accessoryd_v3.db, one row per record. The records on the "
                       "tested images hold one eventType, accessoryAuthCPEvent.",
        "author": "John Hyla, Claude",
        "creation_date": "2023-08-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "The tested images are the eight listed under sample_data, with 116 records. "
                 "Each plist key becomes a column named as stored, so the columns differ between "
                 "databases, and an empty cell means the record has no such key or an empty "
                 "value. The meanings and units of the values are not established. Not every row "
                 "names an accessory: 28 have an internalModuleType and no accessory key, 16 have "
                 "neither, 1 has the accessoryManufacturer key only, and 20 have the accessory "
                 "keys with an empty name, model and manufacturer. eventTime is converted as Unix "
                 "time in UTC, with the unit taken from the size of the value, and shown to the "
                 "second. On all 116 rows the stored value read as milliseconds is within 0.35 "
                 "seconds of the row's own timestamp column read as seconds since 2001-01-01. "
                 "Which moment it marks is not established. The database schema on these images "
                 "has a trigger that keeps at most 999 records and deletes older ones. None of "
                 "them reached 999 records, but an event absent here is not shown to have not "
                 "happened. The id and timestamp columns and the success_count and Properties "
                 "tables are not reported.",
        "paths": ('*/mobile/Library/CoreAccessories/Analytics/acc_analytics_accessoryd_v3.db*',),
        "output_types": "standard",
        "artifact_icon": "plug-connected",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 50 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "hc_ios17_2": "iOS 17.2.1 | 7 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 8 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 40 rows",
        },
    }
}

from scripts.ilapfuncs import open_sqlite_db_readonly, artifact_processor, get_plist_content, convert_unix_ts_to_utc

@artifact_processor
def get_coreAccessories(context):

    for file_found in context.get_files_found():
        file_name = str(file_found)
        if file_name.endswith('acc_analytics_accessoryd_v3.db'):
            db_file = str(file_found)
            break
    

    db = open_sqlite_db_readonly(db_file)

    cursor = db.cursor()
    cursor.execute('''
        SELECT
        data from all_events
        ''')

    all_rows = cursor.fetchall()

    # Initialize the list to store dictionaries from each iteration
    temp_data = []

    # Set to store all possible keys found during iterations
    all_keys = set()
    event_time_key = 'eventTime'
    for row in all_rows:
        pl = get_plist_content(row[0])
        temp_data.append(pl)
        all_keys.update(pl.keys())

    all_keys.discard(event_time_key)  # absent when the table holds no records
    all_keys_list = [event_time_key] + sorted(all_keys)
    data_list = []
    for row in temp_data:
        row_values = []
        for key in all_keys_list:
            if key == event_time_key:
                event_time_value = row.get(event_time_key, None)
                event_time_value = convert_unix_ts_to_utc(event_time_value)
                row_values.append(event_time_value)
            else:
                row_values.append(row.get(key, None))
        data_list.append(row_values)

    all_keys_list[0] = (all_keys_list[0], 'datetime')

    return all_keys_list, data_list, db_file
