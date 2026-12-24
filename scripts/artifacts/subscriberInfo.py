# pylint: disable=W0613
__artifacts_v2__ = {
    "subscriberInfo": {
        "name": "Subscriber Info",
        "description": "Subscriber records from the subscriber_info table of CellularUsage.db",
        "author": "@Johann-PLW, Claude",
        "creation_date": "2024-11-20",
        "version": "0.1",
        "date": "2024-11-19",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("The cited post reports that CellularUsage.db keeps a list of the ICCIDs of SIM cards "
                 "that have been present in the iPhone and sometimes the phone number (MSISDN), and warns "
                 "that the number may be absent and is editable on the SIM. Several rows can have the same"
                 " Slot ID, and no reported column shows which row, if any, was the SIM in the phone at "
                 "extraction. A table pictured in the post has the headings last Updated UTC, ICCID and "
                 "MSISDN, but the post does not name the database columns, so subscriber_id and "
                 "subscriber_mdn are reported as stored under their column names, here and on the Device "
                 "details tab of the HTML report. That subscriber_id holds the ICCID and subscriber_mdn "
                 "the MSISDN is not established here. Last update time is last_update_time read as seconds"
                 " since 2001-01-01 UTC. The newest one is within one second of the database file's "
                 "modified time on dexter_ios18, fsfull002_ios17, hickman_ios13 and hickman_ios14. On "
                 "abe_ios16, felix_ios17, iphone11_ios17 and otto_ios17 it is between 4 hours and 3 days "
                 "earlier. What change sets it is not established, so it is not shown to be when a SIM was"
                 " inserted or activated. Reference: pr3cur50r (Salt Forensics), 'A Few Interesting iOS "
                 "Forensic Artefacts', "
                 "https://salt4n6.com/2018/05/15/a-few-interesting-ios-forensic-artefacts/"),
        "paths": ('*/wireless/Library/Databases/CellularUsage.db*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
        }
    }
}


from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_cocoa_core_data_ts_to_utc, device_info

@artifact_processor
def subscriberInfo(context):
    data_list = []
    db_file = ''
    db_records = []

    query = '''
    SELECT
        last_update_time,
        slot_id,
        subscriber_id,
        subscriber_mdn
    FROM subscriber_info
    '''

    for file_found in context.get_files_found():
        if file_found.endswith('CellularUsage.db'):
            db_file = file_found
            db_records = get_sqlite_db_records(db_file, query)
            break

    for record in db_records:
        last_update_time = convert_cocoa_core_data_ts_to_utc(record[0])
        data_list.append((last_update_time, record[1], record[2], record[3]))
        device_info("Cellular", "SIM Cards", f"Slot {record[1]} -> subscriber_id: {record[2]} | subscriber_mdn: {record[3]} | Last Update: {last_update_time}", db_file)

    data_headers = (
        ('Last update time', 'datetime'),
        'Slot ID',
        'subscriber_id (as stored)',
        'subscriber_mdn (as stored)',
        )
    
    return data_headers, data_list, db_file
