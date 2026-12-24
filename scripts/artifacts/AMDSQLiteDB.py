__artifacts_v2__ = {
    "AMDSQLiteDB_UsageEvents": {
        "name": "App Usage Events (AMDSQLiteDB)",
        "description": "App events from the AMDAppStoreUsageEvents table of AMDSQLite.db.0: install or update, uninstall and open, with the stored foreground duration",
        "author": "@stark4n6, Claude",
        "creation_date": "2025-07-21",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Each row is one stored event. The App Action labels (0 Install/Update, 1 Uninstall, 2 "
                 "Open) follow the reference below, which lists 3 as not determined; other values are "
                 "reported as stored. Timestamp is in UTC to the whole second; the store also holds "
                 "milliseconds, which are not shown. On an Open row Timestamp is the start of the "
                 "foreground period and Foreground Duration is in seconds. storeUser.db launch_events held"
                 " one launch per bundle ID on the images checked, so it covers only some Open events. On "
                 "the 17 images with a match, 518 of 9,559 Open events had the time of a launch start to "
                 "the millisecond. On 495 of them the duration was the length of that launch in whole "
                 "seconds, on 20 it was longer, and on 3 the launch had no recorded end. The agreement was"
                 " weakest on hc_ios18_7 (14 of 21). The duration does not show that the app was in use "
                 "for the whole period. Foreground Duration was blank on every other action on the 19 "
                 "images with events. App Version is the version stored with the event. On an "
                 "Install/Update row it can differ from the version in the storeUser.db current_apps row "
                 "for that app whose timestamp is within a second of the event. It differed on 35 of the "
                 "62 events with such a row on abe_ios16 and 40 of 47 on otto_ios17, so which version it "
                 "describes there is not established. App names, bundle IDs, vendors and Apple IDs are not"
                 " stored with the event. The first three are looked up by adamId in storeUser.db. Each is"
                 " taken from current_apps and, when blank there, from purchase_history_apps (the "
                 "account's purchase history). An app can still be in current_apps after its Uninstall "
                 "event. Events whose adamId appears in neither table are labeled Unknown. When "
                 "storeUser.db is missing, every event is labeled Unknown, as on falken_ios26. Apple ID is"
                 " looked up in storeUser.db account_events by the event's user ID and is blank when there"
                 " is no match. If one table holds different values for one app or account, all are shown,"
                 " separated by semicolons; this was not seen on the images checked. If the two tables "
                 "hold different values for an app, only the current_apps value is shown. Reference: Kevin"
                 " Pagano, 'iOS App & Storage Usage via AMDSQLite DB', "
                 "https://www.stark4n6.com/2025/07/ios-app-storage-usage-via-amdsqlite-db.html"),
        "paths": (
            '*/mobile/Containers/Data/PluginKitPlugin/*/Documents/AMDSQLite.db.0*',
            '*/mobile/Library/Caches/com.apple.appstored/storeUser.db*'
            ),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 1343 rows",
            "felix_ios17": "iOS 17.6.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 475 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 294 rows",
            "hc_ios18_7": "iOS 18.7.8 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 484 rows",
            "iphone11_ios17": "iOS 17.3 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 1891 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 413 rows",
            "iphone14plus_ios18": "iOS 18.0 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 21 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 3064 rows",
            "abe_ios16": "iOS 16.5 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 2694 rows",
            "felix23_ios16": "iOS 16.5 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 577 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 147 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 179 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 168 rows",
            "falken_ios26": "iOS 26.2.1 | 500 rows",
            "hc_ios17_2": "iOS 17.2.1 | 763 rows",
            "hc_ios26": "iOS 26.5.2 | 729 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 262 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 46 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 75 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
        }
    },
    "AMDSQLiteDB_StorageCapacity": {
        "name": "Device Storage Capacity",
        "description": "Readings of available and total device storage from the DeviceStorageUsage table of AMDSQLite.db.0",
        "author": "@stark4n6, Claude",
        "creation_date": "2025-07-21",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Values are whole gigabytes, as the stored columns are named; whether that means "
                 "decimal or binary gigabytes is not established. Readings are not evenly spaced: on"
                 " otto_ios17, 49 readings cover 343 days with gaps from minutes to more than 35 "
                 "days.",
        "paths": (
            '*/mobile/Containers/Data/PluginKitPlugin/*/Documents/AMDSQLite.db.0*'
            ),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 0 rows",
            "felix_ios17": "iOS 17.6.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 13 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 17 rows",
            "hc_ios18_7": "iOS 18.7.8 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 36 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 49 rows",
            "abe_ios16": "iOS 16.5 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 15 rows",
            "felix23_ios16": "iOS 16.5 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 20 rows",
            "magnet_ios16": "iOS 16.1.1 | com.apple.AppleMediaDiscovery.AMDEngagementExtension | 2 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 7 rows",
            "hc_ios17_2": "iOS 17.2.1 | 7 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 2 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, \
    does_table_exist_in_db, logfunc, convert_unix_ts_to_utc

def get_store_user_values(store_user_db, table, key, columns):
    """Map each key, as text, to the values storeUser.db holds for it, one entry per column.

    A table can hold several rows for one key (current_apps can keep a row per app
    version), so the rows are gathered here instead of joined to the events, which
    would repeat an event per row. Values that differ are all kept, separated by '; '.
    The keys are text because the event table stores its user ID as text and
    storeUser.db as a number. purchase_history_apps is absent in some older
    storeUser.db schemas, hence the existence check.
    """
    found = {}
    if not store_user_db or not does_table_exist_in_db(store_user_db, table):
        return found
    query = f'select {key}, {", ".join(columns)} from {table}'
    for row_key, *values in get_sqlite_db_records(store_user_db, query):
        if row_key is None:  # a row without an ID names no app or account
            continue
        kept = found.setdefault(str(row_key), [[] for _ in columns])
        for held, value in zip(kept, values):
            if value and value not in held:
                held.append(value)
    return {row_key: ['; '.join(map(str, held)) for held in kept] for row_key, kept in found.items()}

@artifact_processor
def AMDSQLiteDB_UsageEvents(context):
    data_list = []
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "AMDSQLite.db.0")

    storeUserDB = get_file_path(files_found, "storeUser.db")
    if not storeUserDB:
        logfunc("storeUser.db NOT found. App names, bundle IDs, vendors and Apple IDs are not resolved.")
    installed_apps = get_store_user_values(
        storeUserDB, 'current_apps', 'item_id', ('item_name', 'bundle_id', 'vendor_name'))
    purchase_history = get_store_user_values(
        storeUserDB, 'purchase_history_apps', 'store_item_id', ('title', 'bundle_id', 'developer_name'))
    accounts = get_store_user_values(storeUserDB, 'account_events', 'account_id', ('apple_id',))

    query = '''
    select
    time,
    case type
        when "0" then "Install/Update"
        when "1" then "Uninstall"
        when "2" then "Open"
        else type
    end as "App Action",
    adamId,
    appVersion,
    foregroundDuration,
    userId
    from AMDAppStoreUsageEvents
    '''
    not_found = ('', '', '')
    for time, action, adam_id, app_version, duration, user_id in get_sqlite_db_records(source_path, query):
        # Resolve name/bundle/vendor from the extraction only: current_apps
        # first, then the account's purchase history. Values recorded on the
        # device beat a live store lookup, whose listings can be renamed or
        # delisted after the fact.
        name, bundle_id, vendor = (
            installed or bought for installed, bought in zip(
                installed_apps.get(str(adam_id), not_found), purchase_history.get(str(adam_id), not_found)))
        name = name or f"Unknown ({bundle_id or adam_id})"
        apple_id = accounts.get(str(user_id), [''])[0] or None

        data_list.append((convert_unix_ts_to_utc(time), action, name, bundle_id, adam_id, app_version, vendor,
                          duration, apple_id, user_id))

    data_headers = (('Timestamp', 'datetime'),'App Action','App Name','Bundle ID','AdamID','App Version','Vendor Name','Foreground Duration (as stored)','Apple ID','User ID')
    return data_headers, data_list, source_path

@artifact_processor
def AMDSQLiteDB_StorageCapacity(context):
    data_list = []
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "AMDSQLite.db.0")
    
    query = '''
    select
    time,
    availableDeviceCapacityGB,
    totalDeviceCapacityGB
    from DeviceStorageUsage
    '''

    db_records = get_sqlite_db_records(source_path, query)
    for record in db_records:
        time = convert_unix_ts_to_utc(record[0])
        data_list.append((time, record[1], record[2]))
                            
    data_headers = (('Timestamp', 'datetime'),'Available Capacity (GB)','Total Capacity (GB)')
    return data_headers, data_list, source_path