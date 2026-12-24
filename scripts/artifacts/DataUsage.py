__artifacts_v2__ = {
    "get_DataUsage": {
        "name": "Data Usage",
        "description": "Per-process network usage records from DataUsage.sqlite, with mobile "
                       "(WWAN) byte counts and, where the store has them, Wi-Fi byte counts",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2023-10-10",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("One row per ZLIVEUSAGE record, with its process from ZPROCESS. Do not add the rows with "
                 "ZKIND 255 to the other rows. On 21 of the images listed in this module's sample_data "
                 "they repeat the bytes of the rows with ZKIND 0 or a blank ZKIND. Their process name is "
                 "CumulativeUsageTracker and they have no bundle name; a store can hold more than one, as "
                 "magnet_ios16 (2) and felix_ios17 (3) do. Added together, their In plus Out bytes were "
                 "within 0.003 percent of the In plus Out bytes of the rows with ZKIND 0 or a blank ZKIND "
                 "on those 21 images, and 16, 28 and 33 percent lower on hc_ios17_2, hc_ios18_7 and "
                 "hc_ios26. Compare In plus Out, because the two columns do not match separately. Rows "
                 "with ZKIND 1, 257, 513 or 769 were all for the process _personalhotspot_, and rows with "
                 "ZKIND 2 were all for _wifiassist_. They are not part of the ZKIND 255 total. Do not add "
                 "them to the ZKIND 0 rows either: on dexter_ios18, falken_ios26 and abe_ios16 the "
                 "_personalhotspot_ bytes in the ZKIND 1 or 513 row are already in the ZKIND 0 rows of "
                 "that process. On the other images it is not established whether they repeat. ZKIND is "
                 "shown as stored and the meaning of its values is not established. It is blank on 13394 "
                 "of the 14544 rows on hill_iphone15pro_ios26 and 5037 of the 7359 on "
                 "wilkerson_iphone16_ios26; those rows have no Usage Entry Timestamp, and most of them "
                 "hold 0 bytes. The same process can have many of these rows (13394 rows for 433 processes"
                 " on hill_iphone15pro_ios26), and the timeline places them at Process Timestamp, which "
                 "belongs to the process record and not to the row. Rows with ZKIND 257 are left out of "
                 "this report, and the reason is not established. The two found, on otto_ios17 and "
                 "iphone14plus_ios18_mvs2025, were for _personalhotspot_. The one on otto_ios17 holds "
                 "mobile bytes; the other holds 0 and is the only record of that process in its store. "
                 "Wifi In and Wifi Out were 0 on every row of the images whose store has those columns "
                 "(iOS 17 and earlier), so a 0 does not show that a process used no Wi-Fi. The two columns"
                 " are not shown when the store does not have them, as on the iOS 18 and 26 images. "
                 "Process Name is the part of ZPROCNAME before the first '/'; the rest was the same as "
                 "Bundle Name on every process record that has a '/', on all the images listed in "
                 "sample_data. Process Timestamp, Process First Timestamp and Usage Entry Timestamp are "
                 "ZPROCESS.ZTIMESTAMP, ZPROCESS.ZFIRSTTIMESTAMP and ZLIVEUSAGE.ZTIMESTAMP, read as Cocoa "
                 "seconds and shown in UTC. The event each one marks is not established, so do not read "
                 "them as the time the bytes in the row were sent or received."),
        "paths": ('*/wireless/Library/Databases/DataUsage.sqlite*',),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "chart-bar",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 480 rows",
            "dexter_ios18": "iOS 18.3.2 | 689 rows",
            "felix_ios17": "iOS 17.6.1 | 781 rows",
            "fsfull002_ios17": "iOS 17.1 | 436 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1918 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1691 rows",
            "hc_ios26": "iOS 26.5.2 | 2687 rows",
            "iphone11_ios17": "iOS 17.3 | 2402 rows",
            "iphone12_ios18": "iOS 18.7 | 510 rows",
            "iphone14plus_ios18": "iOS 18.0 | 228 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 591 rows",
            "otto_ios17": "iOS 17.5.1 | 2074 rows",
            "abe_ios16": "iOS 16.5 | 1463 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 375 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 392 rows",
            "falken_ios26": "iOS 26.2.1 | 257 rows",
            "felix23_ios16": "iOS 16.5 | 349 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1109 rows",
            "hickman_ios13": "iOS 13.3.1 | 624 rows",
            "hickman_ios14": "iOS 14.3 | 683 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 14544 rows",
            "jess_ios15": "iOS 15.0.2 | 633 rows",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 7359 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor
from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, does_column_exist_in_db, convert_cocoa_core_data_ts_to_utc

@artifact_processor
def get_DataUsage(context):
    data_list = []
    
    for file_found in context.get_files_found():
        file_found = str(file_found)
        
        if file_found.endswith('.sqlite'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            if does_column_exist_in_db(file_found,'ZLIVEUSAGE','ZWIFIIN'):
                cursor.execute('''
                select
                ZLIVEUSAGE.ZTIMESTAMP,
                ZPROCESS.ZFIRSTTIMESTAMP,
                ZPROCESS.ZTIMESTAMP,
                ZPROCESS.ZBUNDLENAME,
                ZPROCESS.ZPROCNAME,
                ZLIVEUSAGE.ZKIND,
                ZLIVEUSAGE.ZWIFIIN,
                ZLIVEUSAGE.ZWIFIOUT,
                ZLIVEUSAGE.ZWWANIN,
                ZLIVEUSAGE.ZWWANOUT
                from ZLIVEUSAGE
                left join ZPROCESS on ZPROCESS.Z_PK = ZLIVEUSAGE.ZHASPROCESS
                where ZLIVEUSAGE.ZKIND is not 257
                ''')

                all_rows = cursor.fetchall()
                
                for row in all_rows:
                    usage_entry_ts = convert_cocoa_core_data_ts_to_utc(row[0])
                    process_first_ts = convert_cocoa_core_data_ts_to_utc(row[1])
                    process_ts = convert_cocoa_core_data_ts_to_utc(row[2])

                    process_split = row[4].split('/')
                    data_list.append((process_ts,process_first_ts,usage_entry_ts,row[3],process_split[0],row[5],row[6],row[7],row[8],row[9]))

                db.close()

                data_headers = (('Process Timestamp','datetime'), ('Process First Timestamp','datetime'), ('Usage Entry Timestamp','datetime'),
                                'Bundle Name', 'Process Name', 'ZKIND (as stored)', 'Wifi In (Bytes)', 'Wifi Out (Bytes)', 'Mobile/WWAN In (Bytes)',
                                'Mobile/WWAN Out (Bytes)')
                return data_headers, data_list, file_found
                 
            else:
                cursor.execute('''
                select
                ZLIVEUSAGE.ZTIMESTAMP,
                ZPROCESS.ZFIRSTTIMESTAMP,
                ZPROCESS.ZTIMESTAMP,
                ZPROCESS.ZBUNDLENAME,
                ZPROCESS.ZPROCNAME,
                ZLIVEUSAGE.ZKIND,
                ZLIVEUSAGE.ZWWANIN,
                ZLIVEUSAGE.ZWWANOUT
                from ZLIVEUSAGE
                left join ZPROCESS on ZPROCESS.Z_PK = ZLIVEUSAGE.ZHASPROCESS
                where ZLIVEUSAGE.ZKIND is not 257
                ''')

                all_rows = cursor.fetchall()
                
                for row in all_rows:
                    usage_entry_ts = convert_cocoa_core_data_ts_to_utc(row[0])
                    process_first_ts = convert_cocoa_core_data_ts_to_utc(row[1])
                    process_ts = convert_cocoa_core_data_ts_to_utc(row[2])

                    process_split = row[4].split('/')
                    data_list.append((process_ts,process_first_ts,usage_entry_ts,row[3],process_split[0],row[5],row[6],row[7]))

                db.close()

                data_headers = (('Process Timestamp','datetime'), ('Process First Timestamp','datetime'), ('Usage Entry Timestamp','datetime'),
                                'Bundle Name', 'Process Name', 'ZKIND (as stored)', 'Mobile/WWAN In (Bytes)', 'Mobile/WWAN Out (Bytes)')
                return data_headers, data_list, file_found
            
    if not data_list:
        logfunc('No Network Usage (DataUsage) - App Data available')
        return (), [], ''