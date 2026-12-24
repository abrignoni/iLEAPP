__artifacts_v2__ = {
    "callHistory": {
        "name": "Call History",
        "description": "Extract Call History",
        "author": "@AlexisBrignoni - @JohnHyla",
        "creation_date": "2020-04-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": 'Call Type shows \'Third-Party App\', \'Phone Call\', \'FaceTime Video\' and '
                 '\'FaceTime Audio\' for the stored values 0, 1, 8 and 16. Disconnected Cause shows '
                 '\'Ended\' for 0 and \'Rejected\' for 6, and for WhatsApp calls applies its own '
                 'rules from the cause, the duration and the direction. No source for these '
                 'mappings is cited, so treat the labels as unconfirmed; other values are reported '
                 'as stored. The \'Rejected\' label does not show how a call ended: on hc_ios18_7, '
                 '526 of the 528 rows with stored value 6 are answered calls with a nonzero '
                 'duration. Answered shows Yes for ZANSWERED 1 and No for 0; any other value is blank. On abe_ios16, '
                 'ctf2020_ios12, felix23_ios16, felix_ios17, hc_ios18_7, iphone11_ios17, '
                 'mvs2021_ios14 and otto_ios17 it is No on every outgoing call. Six of the eight '
                 '(all but felix_ios17 and mvs2021_ios14) have outgoing calls with a nonzero '
                 'duration, and those are No too, so on outgoing calls it does not show whether the '
                 'other party picked up. Call Direction shows Incoming for ZORIGINATED 0 and Outgoing '
                 'for 1; any other value is blank. Phone Number is the stored ZADDRESS, usually a '
                 'phone number but sometimes another handle (on abe_ios16, 2 FaceTime rows hold a '
                 'non-number identifier), and it is blank when ZADDRESS is empty. FaceTime Data is '
                 'ZFACE_TIME_DATA shown as a size, on the assumption that the stored integer counts '
                 'bytes; no source for that unit is cited. A stored 0 shows as 0 with no unit (11 '
                 'Phone Call rows on hc_ios18_7). ISO Country Code is ZISO_COUNTRY_CODE in upper '
                 'case. Location is ZLOCATION as stored: a place name on all 16 rows of '
                 'ctf2020_ios12 (15 of city and region shape, 1 of two words with no region) and '
                 'empty on the other seven images; what it describes is not established, so do not '
                 'read it as the position of the device. ZNAME, ZUNIQUE_ID and the remote '
                 'participant handles in ZHANDLE are not reported, so a call with more than one '
                 'remote participant shows only ZADDRESS. Ending Timestamp (calculated) is the start time plus '
                 'the stored duration; it is not a stored value and is blank when the duration is 0. '
                 'Call Duration is whole seconds, so a duration under one second shows 00:00:00 '
                 'while Ending Timestamp (calculated) is filled (1 row on hc_ios18_7). On a store in the old '
                 'call_history.db format the dates are read as Unix seconds, the Answered column is '
                 'filled from that store\'s read column, ISO Country Code holds its country_code '
                 'column, and direction and call type come from its flags column. None of the eight '
                 'images run for this change holds that store, and the path was checked only with a '
                 'constructed store built to match the query, so the column names, the unit and '
                 'what read and flags record are not established. When both '
                 'CallHistory.storedata and CallHistoryTemp.storedata hold records, rows from both '
                 'are reported with a Source File path column and the report names both stores. '
                 'That path was exercised at the function level on a constructed tree with the same '
                 'records under both names; it was not run through the report. On the eight images '
                 'run for this change the Temp store is empty on seven and absent on felix23_ios16, '
                 'so no image exercised it. When only one of the two holds records, the report names '
                 'that one. Four ZCALLRECORD columns are read when present and left blank on stores '
                 'that lack them, all reported as stored. On hc_ios18_7 (iOS 18.7.8) the store has '
                 'ZAUTOANSWEREDREASON, which is 0 on all 1003 rows, and ZBLOCKEDBYEXTENSIONNAME, '
                 'empty on all of them; the other seven images have none of the four. Communication '
                 'Trust Score and Originating Device Name were seen only on an iOS 26.5 sample that '
                 'is not in sample_data, where the trust score held values and the originating '
                 'device name was empty. What sets the Auto-Answered Reason value was not '
                 'established; the integer is reported as stored and not otherwise interpreted.',
        "paths": (
            '*/mobile/Library/CallHistoryDB/CallHistory*',
            '*/mobile/Library/CallHistoryDB/call_history.db*'),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 16 rows",
            "dexter_ios18": "iOS 18.3.2 | 11 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 14 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1003 rows",
            "iphone11_ios17": "iOS 17.3 | 36 rows",
            "iphone12_ios18": "iOS 18.7 | 28 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 41 rows",
            "abe_ios16": "iOS 16.5 | 41 rows",
            "felix23_ios16": "iOS 16.5 | 12 rows",
            "hickman_ios13": "iOS 13.3.1 | 32 rows",
            "hickman_ios14": "iOS 14.3 | 25 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "mvs2021_ios14": "iOS 14.4 | 6 rows",
        }
    }
}

# Updates: @SQLMcGee, James McGee of Metadata Forensics, LLC
# Date: 2023-03-30 Added column within callHistory for Call Ending Timestamp
# The Call Ending Timestamp provides an "at-a-glance" review of call lengths during analysis and review
# Additional details published within "Maximizing iOS Call Log Timestamps and Call Duration Effectiveness: Will You Answer the Call?" at https://sqlmcgee.wordpress.com/2022/11/30/maximizing-ios-call-log-timestamps-and-call-duration-effectiveness-will-you-answer-the-call/

from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, convert_bytes_to_unit, convert_cocoa_core_data_ts_to_utc, convert_unix_ts_to_utc, does_column_exist_in_db

# ZCALLRECORD columns that older stores lack (two of them are already on an iOS 18.7.8
# store). Selected only when present so older CallHistory.storedata schemas keep parsing.
_IOS26_CALL_COLUMNS = ('ZAUTOANSWEREDREASON', 'ZCOMMUNICATIONTRUSTSCORE',
                       'ZORIGINATINGDEVICENAME', 'ZBLOCKEDBYEXTENSIONNAME')

@artifact_processor
def callHistory(context):
    source_path = ''
    data_list = []
    files_found = context.get_files_found()
    db_path = get_file_path(files_found, "CallHistory.storedata")
    temp_db_path = get_file_path(files_found, "CallHistoryTemp.storedata")
    old_db_path = get_file_path(files_found, "call_history.db")
    records = []
    records_in_both_db = False
    # The old call_history.db stores Unix seconds; the Core Data stores use Cocoa seconds.
    convert_time = convert_cocoa_core_data_ts_to_utc

    #call_history.db schema taken from here https://avi.alkalay.net/2011/12/iphone-call-history.html 
    query = '''
    select
    ZDATE,
    CASE
        WHEN ZDATE = (ZDATE + ZDURATION) then NULL
        ELSE (ZDATE + ZDURATION)
    END, 
    ZSERVICE_PROVIDER,
    CASE ZCALLTYPE
        WHEN 0 then 'Third-Party App'
        WHEN 1 then 'Phone Call'
        WHEN 8 then 'FaceTime Video'
        WHEN 16 then 'FaceTime Audio'
        ELSE ZCALLTYPE
    END,
    CASE ZORIGINATED
        WHEN 0 then 'Incoming'
        WHEN 1 then 'Outgoing'
    END,  
    ZADDRESS,
    CASE ZANSWERED
        WHEN 0 then 'No'
        WHEN 1 then 'Yes'
    END,
    strftime('%H:%M:%S',ZDURATION, 'unixepoch'),
    ZFACE_TIME_DATA,
    CASE
		WHEN ZDISCONNECTED_CAUSE = 6 AND  ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZDURATION <> '0.0' then 'Ended'
		WHEN ZDISCONNECTED_CAUSE = 6 AND  ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZORIGINATED = 1 then 'Missed or Rejected'
		WHEN ZDISCONNECTED_CAUSE = 2 AND  ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Rejected'
		WHEN ZDISCONNECTED_CAUSE = 6 AND  ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Missed'
		WHEN ZDISCONNECTED_CAUSE = 0 then 'Ended'
        WHEN ZDISCONNECTED_CAUSE = 6 then 'Rejected'
        ELSE ZDISCONNECTED_CAUSE
    END ZDISCONNECTED_CAUSE,
    upper(ZISO_COUNTRY_CODE),
    ZLOCATION
    __IOS26_COLUMNS__
    from ZCALLRECORD
    '''

    old_query = '''
    select
    date,
    CASE
        WHEN date = (date + duration) then NULL
        ELSE (date + duration)
    END,
    NULL as ZSERVICE_PROVIDER,
    CASE
        WHEN flags&4=4 then 'Phone Call'
        When flags&16=16 then 'FaceTime Call'
    END,
    CASE 
        WHEN flags=0 then 'Incoming'
        WHEN flags&1=1 then 'Outgoing'
    END,
    address,
    CASE read
        WHEN 0 then 'No'
        WHEN 1 then 'Yes'
    END,
    strftime('%H:%M:%S', duration, 'unixepoch'),
    face_time_data,
    NULL as ZDISCONNECTED_CAUSE,
    country_code,
    NULL as ZLOCATION,
    NULL as ZAUTOANSWEREDREASON,
    NULL as ZCOMMUNICATIONTRUSTSCORE,
    NULL as ZORIGINATINGDEVICENAME,
    NULL as ZBLOCKEDBYEXTENSIONNAME
    from call
    '''

    # Build the newer-iOS column list, using NULL for any column a given schema
    # does not have, so the same query runs against old and new stores alike.
    schema_ref = db_path or temp_db_path
    extra_columns = ''
    if schema_ref:
        parts = [col if does_column_exist_in_db(schema_ref, 'ZCALLRECORD', col)
                 else f'NULL as {col}' for col in _IOS26_CALL_COLUMNS]
        extra_columns = ', ' + ', '.join(parts)
    query = query.replace('__IOS26_COLUMNS__', extra_columns)

    # NOTE: I think it could be changed for a better pattern, for the moment
    #   I'm just list()-ing everything to keep the logic working.
    #   maybe later on we can review it and improve the code quality.
    #           - bconstanzo
    db_records = list( get_sqlite_db_records(db_path, query) )
    temp_db_records = list( get_sqlite_db_records(temp_db_path, query) )
    if db_path or temp_db_path:
        if db_records and temp_db_records:
            source_path = '\n'.join([db_path, temp_db_path])
            records_in_both_db = True
            records = ([tuple(list(record) + [context.get_relative_path(db_path)]) for record in db_records]
                       + [tuple(list(record) + [context.get_relative_path(temp_db_path)])
                          for record in temp_db_records])
        else:
            records = db_records if db_records else temp_db_records
            source_path = temp_db_path if (temp_db_records and not db_records) or not db_path else db_path
    elif old_db_path:
        records = list( get_sqlite_db_records(old_db_path, old_query) )
        source_path = old_db_path if records else ''
        convert_time = convert_unix_ts_to_utc
    
    for record in records:
        starting_time = convert_time(record[0])
        ending_time = convert_time(record[1])

        an = record[5]
        if an is None:
            an = ''
        elif isinstance(an, bytes):
            # Older stores keep ZADDRESS as a BLOB of UTF-8 text.
            an = an.decode('utf-8', errors='backslashreplace')

        facetime_data = convert_bytes_to_unit(record[8])

        record_data = [starting_time, ending_time, record[2], record[3], record[4], an, record[6],
                            record[7], facetime_data, record[9], record[10], record[11],
                            record[12], record[13], record[14], record[15]]
        if records_in_both_db:
            record_data.append(record[16])
        data_list.append(tuple(record_data))

    headers = [
        ('Starting Timestamp', 'datetime'), 
        ('Ending Timestamp (calculated)', 'datetime'), 
        'Service Provider', 
        'Call Type', 
        'Call Direction', 
        ('Phone Number', 'phonenumber'), 
        'Answered', 
        'Call Duration', 
        'FaceTime Data', 
        'Disconnected Cause',
        'ISO Country Code',
        'Location',
        'Auto-Answered Reason (as stored)',
        'Communication Trust Score (as stored)',
        'Originating Device Name',
        'Blocked By Extension Name'
        ]
    if records_in_both_db:
        headers.append('Source File path')
    
    data_headers = tuple(headers)
    return data_headers, data_list, source_path
