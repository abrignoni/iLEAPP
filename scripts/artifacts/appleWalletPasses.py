__artifacts_v2__ = {
    "get_appleWalletPKPasses": {
        "name": "Apple Wallet - PK Passes",
        "description": "Top-level fields of each pass.json inside the .pkpass folders of Apple Wallet, one row "
                       "per field",
        "author": "@any333",
        "creation_date": "2021-02-17",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row is one top-level key of a pass.json file and its value, so one pass gives many "
                 "rows; Source File tells the passes apart. Pass Field is the key name as stored. Field "
                 "Value is the value as text: a nested object or list is shown in Python notation, not as "
                 "the JSON in the file, and JSON true, false and null read True, False and None. Dates in "
                 "the file (for example relevantDate, expirationDate, "
                 "expiryDate and originalProvisioningDate) are shown as the stored text, not converted.",
        "paths": ('*/Cards/*.pkpass/pass.json'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "credit-card",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 107 rows",
            "dexter_ios18": "iOS 18.3.2 | 92 rows",
            "felix_ios17": "iOS 17.6.1 | 45 rows",
            "fsfull002_ios17": "iOS 17.1 | 24 rows",
            "hc_ios18_7": "iOS 18.7.8 | 25 rows",
            "iphone11_ios17": "iOS 17.3 | 24 rows",
            "iphone12_ios18": "iOS 18.7 | 25 rows",
            "iphone14plus_ios18": "iOS 18.0 | 25 rows",
            "otto_ios17": "iOS 17.5.1 | 35 rows",
            "abe_ios16": "iOS 16.5 | 32 rows",
            "hickman_ios13": "iOS 13.3.1 | 24 rows",
            "hickman_ios14": "iOS 14.3 | 24 rows",
            "jess_ios15": "iOS 15.0.2 | 25 rows",
            "magnet_ios16": "iOS 16.1.1 | 25 rows",
        }
    },
    "get_appleWalletNanoPasses": {
        "name": "Apple Wallet - Nano Passes",
        "description": "Rows of the PASS table in nanopasses.sqlite3, with the ingested date, organization, "
                       "type ID, localized description and the text of the stored field and pass plists",
        "author": "@any333",
        "creation_date": "2021-02-17",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The Ingested Date column holds INGESTED_DATE read as Cocoa time (seconds since "
                 "2001-01-01 UTC). Neither that unit nor what sets the date is sourced here, and no "
                 "sample image has a row to check it against. Type ID is TYPE_ID as stored. The three "
                 "content columns hold the FRONT_FIELD_BUCKETS, BACK_FIELD_BUCKETS and ENCODED_PASS "
                 "plists as text, with <br> between items; an empty column, a plist that cannot be read, "
                 "or one that holds an empty or false value gives no text (at most a lone <br>). One whose top "
                 "level is a dictionary gives each key with its value as text. A nested dictionary, list or data "
                 "value is shown in Python notation. An NSKeyedArchiver plist is unarchived first. None of the "
                 "three images in sample_data has a row in PASS, so the shape of the stored plists is not known. "
                 "The dictionary, list and single-value handling was exercised on made-up data only.",
        "paths": ('*/nanopasses.sqlite3*',),
        "output_types": "standard",
        "artifact_icon": "device-watch",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
        }
    }
}

import json
import os
from scripts.ilapfuncs import open_sqlite_db_readonly, artifact_processor, convert_cocoa_core_data_ts_to_utc, \
    get_plist_content

@artifact_processor
def get_appleWalletPKPasses(context):
    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        if file_found.endswith('pass.json'):
            source_dirs.add(os.path.dirname(file_found))
            with open(file_found, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for x, y in data.items():
                    data_list.append((x,str(y), context.get_relative_path(file_found)))
    
    data_headers = ['Pass Field', 'Field Value', 'Source File']
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
                    
def _plist_items(blob):
    """The items of a stored plist. One whose top level is not a list is a single item."""
    content = get_plist_content(blob) or []
    return content if isinstance(content, list) else [content]


@artifact_processor
def get_appleWalletNanoPasses(context):
    data_list = []
    source_files = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        if file_found.endswith('.sqlite3'):
            source_files.add(file_found)
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            cursor.execute('''SELECT 
                            UNIQUE_ID, 
                            ORGANIZATION_NAME, 
                            TYPE_ID, 
                            LOCALIZED_DESCRIPTION, 
                            INGESTED_DATE,
                            DELETE_PENDING,
                            ENCODED_PASS, 
                            FRONT_FIELD_BUCKETS,
                            BACK_FIELD_BUCKETS
                            FROM PASS
                            ''')

            all_rows = cursor.fetchall()
    
            for row in all_rows:
                #typeID = row[2]
                
                agg = ''
                encoded_pass = _plist_items(row[6])
                for x in encoded_pass:
                    if isinstance(x, list):
                        for a in x:
                            agg = agg + f'{a}<br><br>'
                    elif isinstance(x, dict):
                        for y,z in x.items():
                            agg = agg + f'{y}: {z}<br><br>'
                    else:
                        agg = agg + f'{x}<br>'
                encoded_pass = agg + '<br>'
                
                agg = ''
                front_field = _plist_items(row[7])
                for x in front_field:
                    if isinstance(x, list):
                        for a in x:
                            agg = agg + f'{a}<br><br>'
                    elif isinstance(x, dict):
                        for y,z in x.items():
                            agg = agg + f'{y}: {z}<br><br>'
                    else:
                        agg = agg + f'{x}<br>'
                front_field = agg + '<br>'
                
                agg = ''
                back_field = _plist_items(row[8])
                for x in back_field:
                    if isinstance(x, list):
                        for a in x:
                            agg = agg + f'{a}<br><br>'
                    elif isinstance(x, dict):
                        for y,z in x.items():
                            agg = agg + f'{y}: {z}<br>'
                    else:
                        agg = agg + f'{x}<br>'
                        
                back_field = agg
                
                timestamp = convert_cocoa_core_data_ts_to_utc(row[4])
                
                data_list.append((timestamp, row[0], row[1], row[2], row[3], row[5], front_field, back_field, encoded_pass, context.get_relative_path(file_found)))
    
    data_headers = [('Ingested Date', 'datetime'),'Unique ID', 'Organization Name', 'Type ID', 'Localized Description',
        'Pending Delete', 'Front Fields Content', 'Back Fields Content', 'Encoded Pass Content', 'Source File']
            
    return data_headers, data_list, '\n'.join(sorted(source_files))
