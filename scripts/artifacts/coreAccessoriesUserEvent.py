# Core Accessories - UserEventAgent
# Author:  John Hyla
# Version: 1.0.0
#
#   Description:
#   Parses records found in the plists located in the UserEventAgent database found in CoreAccessories
#

__artifacts_v2__ = {
    "get_coreAccessoriesUserEvent": {
        "name": "Core Accessories - UserEventAgent",
        "description": "Parses records found in the plists located in the UserEventAgent database "
                       "found in CoreAccessories",
        "author": "John Hyla",
        "creation_date": "2023-08-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "One row per all_events record; each data plist's keys become the columns, named "
                 "as stored. eventTime is converted as Unix time in UTC by magnitude (it is "
                 "stored in milliseconds) and shown to the second; the table's own id and "
                 "timestamp columns are not read. On abe_ios16 the table, read with its write-ahead log, holds 999 rows with ids 1,190 to 2,188. The database file without the log holds 999 rows with ids 1,143 to 2,141, so the lowest ids were removed as newer rows arrived. The earliest row is not the first accessory event, and an event absent from the table is not shown to have not happened. timeSinceLastLock, timeSinceLastUnlock, lightningCableType and "
                 "lightningPrimaryPortNumber are reported as stored; no source consulted here gives "
                 "their units or meanings. lightningDigitalID is reported as stored, with no label. "
                 "The cited page lists accessory IDs read from the Lightning ID line. It does not name "
                 "lightningDigitalID, and no label from it is applied. No ID is evidence here that "
                 "a cable was Apple made or MFi certified. "
                 "Reference: "
                 "nyansatan, 'Lightning connector reverse engineering', "
                 "https://nyansatan.github.io/lightning/",
        "paths": ('*/mobile/Library/CoreAccessories/Analytics/acc_analytics_UserEventAgent_v3.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 156 rows",
            "abe_ios16": "iOS 16.5 | 999 rows",
            "hickman_ios13": "iOS 13.3.1 | 25 rows",
            "hickman_ios14": "iOS 14.3 | 45 rows",
            "jess_ios15": "iOS 15.0.2 | 13 rows",
        },
    }
}

from scripts.ilapfuncs import open_sqlite_db_readonly, artifact_processor, get_plist_content, convert_unix_ts_to_utc

@artifact_processor
def get_coreAccessoriesUserEvent(context):

    for file_found in context.get_files_found():
        file_name = str(file_found)
        if file_name.endswith('acc_analytics_UserEventAgent_v3.db'):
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
