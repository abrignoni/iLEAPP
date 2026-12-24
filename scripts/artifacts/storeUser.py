__artifacts_v2__ = {
    "storeUser_ca": {  # This should match the function name exactly
        "name": "Installed Apps (storeUser)",
        "description": "App records in the current_apps table of storeUser.db, with app name, "
                       "developer, version, App Store ID and a stored time",
        "author": '@stark4n6, @AlexisBrignoni, Codex, Claude',
        "creation_date": "2025-04-11",
        "last_update_date": '2026-12-24',
        "requirements": "none",
        "category": "Installed Apps",
        "notes": ("Each row is a record of the current_apps table. Timestamp is the timestamp column, read "
                 "as seconds since 2001-01-01 UTC. The event it marks is not established. The cited post "
                 "reads it as the install time and reports one app whose date agreed with the test image's"
                 " documentation. That does not hold for every row, so do not read it as the time the app "
                 "was first installed: on 15 of the 22 images with rows, launch_events in the same file "
                 "holds an earlier launch time for at least one app that is not marked as a system app, "
                 "and many rows can share one second (87 of 161 on abe_ios16). deletion_date is shown as "
                 "text, without conversion. It was empty on all 1,445 rows of those images, so what the "
                 "store writes there is not known and a blank does not show that the app was never "
                 "deleted. System App is Yes where the store holds 1. No image held a 0, so a blank is not"
                 " a No. The cited post reports that the table can hold a row for each version of an app, "
                 "so one app can appear more than once; that was seen on abe_ios16, felix23_ios16 and "
                 "magnet_ios16. hickman_ios13 and hickman_ios14 have no current_apps table and give no "
                 "rows. Reference: Kevin Pagano, 'Tracking iOS App Installs and Purchase History with "
                 "StoreUser DB', "
                 "https://www.stark4n6.com/2025/04/tracking-ios-app-installs-and-purchase.html"),
        "paths": ('*/mobile/Library/Caches/com.apple.appstored/storeUser.db*',),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "package",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 161 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 58 rows",
            "belkactf6_tar": "iOS 16.3 | 44 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 48 rows",
            "dexter_ios18": "iOS 18.3.2 | 50 rows",
            "felix23_ios16": "iOS 16.5 | 87 rows",
            "felix_ios17": "iOS 17.6.1 | 71 rows",
            "fsfull002_ios17": "iOS 17.1 | 62 rows",
            "hc_ios17_2": "iOS 17.2.1 | 68 rows",
            "hc_ios18_7": "iOS 18.7.8 | 30 rows",
            "hc_ios26": "iOS 26.5.2 | 76 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 50 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 54 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 61 rows",
            "iphone11_ios17": "iOS 17.3 | 96 rows",
            "iphone12_ios18": "iOS 18.7 | 84 rows",
            "iphone14plus_ios18": "iOS 18.0 | 51 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 49 rows",
            "jess_ios15": "iOS 15.0.2 | 13 rows",
            "magnet_ios16": "iOS 16.1.1 | 75 rows",
            "otto_ios17": "iOS 17.5.1 | 84 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 73 rows",
        },
    },
    "storeUser_pha": {  # This should match the function name exactly
        "name": "Purchased Apps History (storeUser)",
        "description": "Parses the purchase_history_apps table of storeUser.db for App Store purchased app records",
        "author": "@stark4n6, @AlexisBrignoni, Codex, Claude",
        "last_update_date": "2026-12-24",
        "creation_date": "2025-04-11",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "A row shows the purchase_history_apps table holds the app with the account id "
                 "in Purchaser ID. It does not establish that the app was installed on this "
                 "device. Purchaser Apple ID comes from account_events joined on the purchaser id"
                 " using distinct account_id and apple_id pairs. Repeated events with the same "
                 "pair do not add rows; differing Apple IDs remain separate matches. Individual "
                 "purchase records and purchases without a matching account are retained. "
                 "Required Capabilities lists the entries of the stored required_capabilities "
                 "list; the semicolon and line break between them are added here. Reference: "
                 "Kevin Pagano, 'Tracking iOS App Installs and Purchase History with StoreUser "
                 "DB', "
                 "https://www.stark4n6.com/2025/04/tracking-ios-app-installs-and-purchase.html",
        "paths": ('*/mobile/Library/Caches/com.apple.appstored/storeUser.db*',),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "shopping-cart",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 57 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 22 rows",
            "belkactf6_tar": "iOS 16.3 | 8 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 9 rows",
            "dexter_ios18": "iOS 18.3.2 | 53 rows",
            "felix23_ios16": "iOS 16.5 | 26 rows",
            "felix_ios17": "iOS 17.6.1 | 35 rows",
            "fsfull002_ios17": "iOS 17.1 | 25 rows",
            "hc_ios17_2": "iOS 17.2.1 | 29 rows",
            "hc_ios18_7": "iOS 18.7.8 | 31 rows",
            "hc_ios26": "iOS 26.5.2 | 35 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 18 rows",
            "hickman_ios13": "iOS 13.3.1 | 39 rows",
            "hickman_ios14": "iOS 14.3 | 49 rows",
            "hickman_ios15": "iOS 15.3.1 | 69 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 16 rows",
            "iphone11_ios17": "iOS 17.3 | 73 rows",
            "iphone12_ios18": "iOS 18.7 | 49 rows",
            "iphone14plus_ios18": "iOS 18.0 | 18 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 17 rows",
            "jess_ios15": "iOS 15.0.2 | 13 rows",
            "magnet_ios16": "iOS 16.1.1 | 33 rows",
            "otto_ios17": "iOS 17.5.1 | 52 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 30 rows",
        },
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, does_table_exist_in_db, does_column_exist_in_db

@artifact_processor
def storeUser_ca(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "storeUser.db")
    data_list = []
    
    current_app_query = '''
    select
    datetime(timestamp+978307200, 'unixepoch'),
    bundle_id,
    item_name,
    vendor_name,
    short_version,
    bundle_version,
    item_id,
    case is_system_app
        when 1 then 'Yes'
        when 0 then 'No'
    end as "system_app",
    deletion_date
    from current_apps
    '''
    
    current_app_prev_query = '''
    select
    datetime(timestamp+978307200, 'unixepoch'),
    bundle_id,
    item_name,
    vendor_name,
    short_version,
    bundle_version,
    item_id,
    deletion_date
    from current_apps
    '''

    data_headers = (('Timestamp', 'datetime'),'deletion_date (as stored)','Bundle ID','App Name','Developer Name','App Version','App Bundle Version','App Store ID','System App')

    # current_apps is absent on older iOS App Store cache schemas
    if does_table_exist_in_db(source_path, "current_apps"):
        if does_column_exist_in_db(source_path, "current_apps", "is_system_app"):
            db_records = get_sqlite_db_records(source_path, current_app_query)
            for record in db_records:
                data_list.append((record[0], str(record[8]) if record[8] is not None else '', record[1], record[2], record[3], record[4], record[5], record[6], record[7]))

        else:
            db_records = get_sqlite_db_records(source_path, current_app_prev_query)
            for record in db_records:
                # schema has no is_system_app column, so System App is left blank
                data_list.append((record[0], str(record[7]) if record[7] is not None else '', record[1], record[2], record[3], record[4], record[5], record[6], ''))

    return data_headers, data_list, source_path

@artifact_processor  
def storeUser_pha(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "storeUser.db")
    data_list = []

    purchased_app_query = '''
    select
    datetime(purchase_history_apps.date_purchased+978307200, 'unixepoch') as "purchase_date",
    purchase_history_apps.title,
    purchase_history_apps.long_title,
    purchase_history_apps.bundle_id,
    purchase_history_apps.developer_name,
    purchase_history_apps.product_url,
    purchase_history_apps.store_item_id,
    case purchase_history_apps.hidden_from_springboard
        when 0 then 'No'
        when 1 then 'Yes'
    end as "hidden_from_springboard",
    purchase_history_apps.genre_name,
    purchase_history_apps.required_capabilities,
    account_events.apple_id,
    purchase_history_apps.purchaser_dsid,
    purchase_history_apps.purchase_token
    from purchase_history_apps
    left join (select distinct account_id, apple_id from account_events) as account_events
        on account_events.account_id = purchase_history_apps.purchaser_dsid
    '''

    data_headers = (('Purchased Timestamp', 'datetime'),'App Name','App Name (Long)','Bundle ID','Developer Name','App Store URL','App ID','Hidden from Springboard','App Category','Required Capabilities','Purchaser Apple ID','Purchaser ID','Purchase Token')

    db_records = get_sqlite_db_records(source_path, purchased_app_query)
    for record in db_records:
        capabilities = caps = ''
        concat_cap = []
        if record[9] != None:
            capabilities = record[9].decode('utf-8').strip("[]").split(",")
            for item in capabilities:
                cleaned_item = item.strip().strip('"')
                concat_cap.append(cleaned_item)
            caps = ";\n".join(concat_cap)
        
        data_list.append((record[0], record[1], record[2], record[3], record[4], record[5], record[6], record[7], record[8], caps, record[10], record[11], record[12]))

    return data_headers, data_list, source_path