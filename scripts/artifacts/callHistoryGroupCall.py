__artifacts_v2__ = {
    "callHistoryGroupCall": {
        "name": "Call History - Group Call",
        "description": "Calls from CallHistory.storedata (ZCALLRECORD joined to its remote "
                       "participant handles through the Z_2REMOTEPARTICIPANTHANDLES table), with "
                       "start and end, service, type, direction, participant "
                       "handles, duration, FaceTime data, disconnect cause, country and location.",
        "author": "@SQLMcGee, Claude",
        "creation_date": "2025-02-05",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("Read only when the store has a Z_2REMOTEPARTICIPANTHANDLES table with a "
                 "Z_3REMOTEPARTICIPANTHANDLES or Z_4REMOTEPARTICIPANTHANDLES column; a store that numbers "
                 "that table differently gives no rows. CallHistoryTemp.storedata is not read. Call "
                 "Date/Time is ZDATE read as seconds from 2001-01-01 UTC. Which moment of the call it "
                 "marks is not established. It can be later than the start interactionC.db records for the"
                 " same call, matched by direction and by ending within half a second. On outgoing calls "
                 "with a nonzero duration it is later by 1.3 to 59.7 seconds on 15 calls on abe_ios16 and "
                 "by 3.0 to 9.7 seconds on 150 calls on hc_ios18_7. On 307 outgoing calls with a duration "
                 "of 0 on hc_ios18_7 it is later by 0.9 to 32.9 seconds, and on answered incoming calls "
                 "there by up to 12.6 seconds. Do not read it as the time the call was placed or received."
                 " Call End Date/Time is Call Date/Time plus the stored duration and is blank when the "
                 "duration is 0. Call Duration is in whole seconds: a stored 0 is shown as No Call "
                 "Duration, and a duration under one second as 00:00:00 (1 row each on adams_iphone12mini,"
                 " hc_ios18_7, hc_ios26 and wilkerson_iphone16_ios26). Participant Handles lists the "
                 "stored handle of each participant joined to the call, usually a phone number but "
                 "sometimes another identifier (for example 2 rows on abe_ios16 and 3 on iphone12_ios18). "
                 "Call Description is set by this module from the number of different values among those "
                 "handles: one is shown as Direct Call and more as Group Call with a number of other "
                 "parties. A joined handle with no stored value is counted separately and is not listed in"
                 " Participant Handles; no image in sample_data has one. The values are compared as "
                 "stored, so one phone number written two ways counts as two. The count is of different "
                 "handles, not people. A call with no participant handle has a blank Participant Handles "
                 "and Call Description (1 row on abe_ios16). The images in sample_data hold one Group Call"
                 " row, on abe_ios16. It joins a phone number and an identifier that is not a phone "
                 "number, and is not shown to be a call with two other people. On 8 Direct Call rows on "
                 "adams_iphone12mini two handles hold the same phone number, and Participant Handles shows"
                 " it twice. Call Direction shows Incoming for a stored 0 and Outgoing for 1, and Answered"
                 " shows No for 0 and Yes for 1. Any other value in those two columns is blank; the images"
                 " in sample_data hold none. Answered is No on every outgoing call on abe_ios16 (24 rows) "
                 "and hc_ios18_7 (471 rows), including the 18 and 160 of them with a nonzero duration, so "
                 "on outgoing calls it does not show whether the other party picked up. Call Type shows "
                 "'Third-Party App', 'Phone Call', 'FaceTime Video' and 'FaceTime Audio' for the stored "
                 "values 0, 1, 8 and 16. Disconnected Cause shows 'Ended' for 0 and 41, 'No Answer' for 2 "
                 "and 49 and 'Rejected' for 6, and for WhatsApp calls applies its own rules from the "
                 "cause, the duration and the direction. Other values of these two are reported as stored."
                 " No source for these mappings is cited, so treat the labels as unconfirmed. 'Rejected' "
                 "does not show how a call ended: on hc_ios18_7, 526 of the 528 rows with stored value 6 "
                 "are answered calls with a nonzero duration. 'Ended' does not show that a call connected:"
                 " on hc_ios18_7, 273 of the 275 rows with stored value 41 have a duration of 0. The Call "
                 "History artifact reports 41 and 49 as stored, and 2 as stored except on WhatsApp calls. "
                 "FaceTime Data is the ZFACE_TIME_DATA integer as stored; its unit is not established. It "
                 "is empty on most rows, and on hc_ios18_7 it is 0 on 11 Phone Call rows. ISO Country Code"
                 " is ZISO_COUNTRY_CODE in upper case and Location is ZLOCATION as stored. What each "
                 "describes is not established, so do not read either as the position of the device. Of "
                 "the images in sample_data, only ctf2020_ios12, hickman_ios13, falken_ios26, hc_ios26, "
                 "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 have a Location."),
        "paths": ('*/mobile/Library/CallHistoryDB/CallHistory*'),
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
            "adams_iphone12mini": "iOS 17.1.1 | 39 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 11 rows",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "hc_ios17_2": "iOS 17.2.1 | 25 rows",
            "hc_ios26": "iOS 26.5.2 | 1015 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 4 rows",
            "hickman_ios15": "iOS 15.3.1 | 22 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 11 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 13 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 17 rows",
        }
    },
    "callHistoryInteractionC": {
        "name": "interactionC Call History - Group Call",
        "description": "Interactions from CoreDuet's interactionC.db (ZINTERACTIONS with their "
                       "recipients or sender) whose bundle id is com.apple.InCallService, "
                       "com.apple.facetime or com.apple.mobilephone, with start and end, app "
                       "bundle id, direction, display "
                       "name, number and duration.",
        "author": "@SQLMcGee, Claude",
        "creation_date": "2025-02-05",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("Only those three bundle ids are read, so calls made through other apps are not listed. "
                 "Each interaction is one row. Not every row is shown to be a call: on abe_ios16, 5 "
                 "outgoing rows have a stored target that is an app share extension or AirDrop; the target"
                 " is not reported here. Interaction Start and Interaction End are the stored start and "
                 "end of the interaction. Both are read as seconds from 2001-01-01 UTC. The start can be "
                 "earlier than the Call Date/Time that Call History - Group Call shows for the same call. "
                 "Display Name and Phone Number are the stored recipients or, on an incoming interaction "
                 "with no recipient, the stored sender. On the images in sample_data an incoming "
                 "interaction has one recipient and no sender on iOS 12 to 14, and a sender and no "
                 "recipient on iOS 15 and later. On 769 of the 782 sender rows the interaction ends within"
                 " half a second of an incoming call in CallHistory.storedata, and on all 769 the sender "
                 "is a participant handle of that call. An incoming interaction with both a sender and "
                 "recipients would show only the recipients and leave out the caller; no image in "
                 "sample_data has one. An outgoing interaction with no recipient has a blank name and "
                 "number (2 rows on abe_ios16). One more outgoing row there has a recipient with a name "
                 "and no stored identifier, so its Phone Number is blank. Phone Number is an identifier as"
                 " stored and need not be a phone number. Call Direction shows Outgoing for a stored 1 and"
                 " Incoming for 0. Call Description is set by this module: the stored recipient count "
                 "picks the label, and the number in a Group Call label is the count of recipient rows "
                 "joined. No image in sample_data has a count above 1. No source for the direction or "
                 "count reading is cited. Direct Call means only that the count is 1. A count of 0 is "
                 "shown as 0, as on the rows that show a sender. Interaction Duration is the end time "
                 "minus the start time, in whole seconds. It is not the call duration and does not show "
                 "that a call was answered: on hc_ios18_7, 305 of the 307 outgoing interactions that end "
                 "within half a second of an outgoing call stored with a duration of 0 show a nonzero "
                 "Interaction Duration. The other 2 last under one second and show 00:00:00."),
        "paths": (
            '*/mobile/Library/CoreDuet/People/interactionC.db*'),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 8 rows",
            "dexter_ios18": "iOS 18.3.2 | 10 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 988 rows",
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "iphone12_ios18": "iOS 18.7 | 25 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 17 rows",
            "abe_ios16": "iOS 16.5 | 36 rows",
            "felix23_ios16": "iOS 16.5 | 11 rows",
            "hickman_ios13": "iOS 13.3.1 | 32 rows",
            "hickman_ios14": "iOS 14.3 | 16 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 39 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 10 rows",
            "falken_ios26": "iOS 26.2.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 22 rows",
            "hc_ios26": "iOS 26.5.2 | 121 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 3 rows",
            "hickman_ios15": "iOS 15.3.1 | 17 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 10 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 14 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 11 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, convert_cocoa_core_data_ts_to_utc, get_file_path

@artifact_processor
def callHistoryGroupCall(context):
    data_list = []
    files_found = context.get_files_found()
    CallHistory = get_file_path(files_found, 'CallHistory.storedata')

    with open_sqlite_db_readonly(CallHistory) as db:
        cursor = db.cursor()

        # Check if Z_4REMOTEPARTICIPANTHANDLES column exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Z_2REMOTEPARTICIPANTHANDLES';")
        table_exists = cursor.fetchone()

        column_exists_4 = False
        column_exists_3 = False

        if table_exists:
            # Check if 'Z_4REMOTEPARTICIPANTHANDLES' exists
            cursor.execute("PRAGMA table_info(Z_2REMOTEPARTICIPANTHANDLES);")
            columns = cursor.fetchall()
            for column in columns:
                if column[1] == 'Z_4REMOTEPARTICIPANTHANDLES':
                    column_exists_4 = True
                if column[1] == 'Z_3REMOTEPARTICIPANTHANDLES':
                    column_exists_3 = True

        # Now decide which SQL query to use based on the columns present
        if column_exists_3:

            cursor.execute('''
            Select 
            "ZCALLRECORD"."ZDATE" As "Call Date/Time", 
            Case 
                When "ZCALLRECORD"."ZDATE" = ("ZCALLRECORD"."ZDATE" + "ZCALLRECORD"."ZDURATION") Then NULL
                Else ("ZCALLRECORD"."ZDATE" + "ZCALLRECORD"."ZDURATION") End As "Call End Date/Time", 
            ZSERVICE_PROVIDER AS "Service Provider",
            CASE ZCALLTYPE
                WHEN 0 then 'Third-Party App'
                WHEN 1 then 'Phone Call'
                WHEN 8 then 'FaceTime Video'
                WHEN 16 then 'FaceTime Audio'
                ELSE ZCALLTYPE
            END AS "Call Type", 
            CASE ZORIGINATED
                WHEN 0 then 'Incoming'
                WHEN 1 then 'Outgoing'
            END AS "Call Direction", 
            GROUP_CONCAT(ZHANDLE.ZVALUE, ', ') AS "Participant Handles",
            CASE 
               WHEN COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_3REMOTEPARTICIPANTHANDLES)) = 1 
               THEN 'Direct Call' 
               WHEN COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_3REMOTEPARTICIPANTHANDLES)) > 1 
               THEN 'Group Call - ' || COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_3REMOTEPARTICIPANTHANDLES)) || ' other parties'
            END AS "Call Description",
            CASE ZANSWERED
                WHEN 0 then 'No'
                WHEN 1 then 'Yes'
            END AS "Answered",
            CASE
                WHEN ZDURATION IS '0.0'
                THEN "No Call Duration" 
                WHEN ZDURATION > 0 THEN strftime('%H:%M:%S',(ZDURATION), 'unixepoch')  
            END AS "Call Duration",
            ZFACE_TIME_DATA AS "FaceTime Data",
            CASE
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZDURATION <> '0.0' then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZORIGINATED = 1 then 'Missed or Rejected'
                WHEN ZDISCONNECTED_CAUSE = 2 AND ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Rejected'
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Missed'
                WHEN ZDISCONNECTED_CAUSE = 0 then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 2 then 'No Answer'
                WHEN ZDISCONNECTED_CAUSE = 6 then 'Rejected'
                WHEN ZDISCONNECTED_CAUSE = 41 then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 49 then 'No Answer'
                ELSE ZDISCONNECTED_CAUSE
            END AS "Disconnected Cause",
            UPPER(ZISO_COUNTRY_CODE),
            ZLOCATION
            From ZCALLRECORD
            LEFT OUTER JOIN Z_2REMOTEPARTICIPANTHANDLES ON Z_2REMOTEPARTICIPANTHANDLES.Z_2REMOTEPARTICIPANTCALLS IS ZCALLRECORD.Z_PK
            LEFT OUTER JOIN ZHANDLE ON Z_2REMOTEPARTICIPANTHANDLES.Z_3REMOTEPARTICIPANTHANDLES IS ZHANDLE.Z_PK
            GROUP BY ZCALLRECORD.Z_PK
            ''')

        # Now decide which SQL query to use based on the columns present
        if column_exists_4:

            cursor.execute('''
            Select 
            "ZCALLRECORD"."ZDATE" As "Call Date/Time", 
            Case 
                When "ZCALLRECORD"."ZDATE" = ("ZCALLRECORD"."ZDATE" + "ZCALLRECORD"."ZDURATION") Then NULL
                Else ("ZCALLRECORD"."ZDATE" + "ZCALLRECORD"."ZDURATION") End As "Call End Date/Time", 
            ZSERVICE_PROVIDER AS "Service Provider",
            CASE ZCALLTYPE
                WHEN 0 then 'Third-Party App'
                WHEN 1 then 'Phone Call'
                WHEN 8 then 'FaceTime Video'
                WHEN 16 then 'FaceTime Audio'
                ELSE ZCALLTYPE
            END AS "Call Type", 
            CASE ZORIGINATED
                WHEN 0 then 'Incoming'
                WHEN 1 then 'Outgoing'
            END AS "Call Direction", 
            GROUP_CONCAT(ZHANDLE.ZVALUE, ', ') AS "Participant Handles",
            CASE 
               WHEN COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_4REMOTEPARTICIPANTHANDLES)) = 1 
               THEN 'Direct Call' 
               WHEN COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_4REMOTEPARTICIPANTHANDLES)) > 1 
               THEN 'Group Call - ' || COUNT(DISTINCT IFNULL(ZHANDLE.ZVALUE, Z_2REMOTEPARTICIPANTHANDLES.Z_4REMOTEPARTICIPANTHANDLES)) || ' other parties'
            END AS "Call Description",
            CASE ZANSWERED
                WHEN 0 then 'No'
                WHEN 1 then 'Yes'
            END AS "Answered",
            CASE
                WHEN ZDURATION IS '0.0'
                THEN "No Call Duration" 
                WHEN ZDURATION > 0 THEN strftime('%H:%M:%S',(ZDURATION), 'unixepoch')  
            END AS "Call Duration",
            ZFACE_TIME_DATA AS "FaceTime Data",
            CASE
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZDURATION <> '0.0' then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' AND ZORIGINATED = 1 then 'Missed or Rejected'
                WHEN ZDISCONNECTED_CAUSE = 2 AND ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Rejected'
                WHEN ZDISCONNECTED_CAUSE = 6 AND ZSERVICE_PROVIDER LIKE '%whatsapp' then 'Missed'
                WHEN ZDISCONNECTED_CAUSE = 0 then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 2 then 'No Answer'
                WHEN ZDISCONNECTED_CAUSE = 6 then 'Rejected'
                WHEN ZDISCONNECTED_CAUSE = 41 then 'Ended'
                WHEN ZDISCONNECTED_CAUSE = 49 then 'No Answer'
                ELSE ZDISCONNECTED_CAUSE
            END AS "Disconnected Cause",
            UPPER(ZISO_COUNTRY_CODE),
            ZLOCATION
            From ZCALLRECORD
            LEFT OUTER JOIN Z_2REMOTEPARTICIPANTHANDLES ON Z_2REMOTEPARTICIPANTHANDLES.Z_2REMOTEPARTICIPANTCALLS IS ZCALLRECORD.Z_PK
            LEFT OUTER JOIN ZHANDLE ON Z_2REMOTEPARTICIPANTHANDLES.Z_4REMOTEPARTICIPANTHANDLES IS ZHANDLE.Z_PK
            GROUP BY ZCALLRECORD.Z_PK
            ''')

        all_rows = cursor.fetchall()

        for row in all_rows:
            start_timestamp = convert_cocoa_core_data_ts_to_utc(row[0])
            end_timestamp = convert_cocoa_core_data_ts_to_utc(row[1])
            data_list.append(
                (start_timestamp, end_timestamp, row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9], row[10], row[11], row[12]))
        
    data_headers = (
        ('Call Date/Time', 'datetime'), ('Call End Date/Time', 'datetime'), 'Service Provider', 
        'Call Type', 'Call Direction', ('Participant Handles', 'phonenumber'), 'Call Description', 
        'Answered', 'Call Duration', 'FaceTime Data', 'Disconnected Cause', 'ISO Country Code', 'Location')
    return data_headers, data_list, CallHistory

@artifact_processor
def callHistoryInteractionC(context):
    data_list = []
    files_found = context.get_files_found()
    interactionC = get_file_path(files_found, 'interactionC.db')
    
    with open_sqlite_db_readonly(interactionC) as db:
        cursor = db.cursor()

        cursor.execute('''
            SELECT
            ZINTERACTIONS.ZSTARTDATE AS "Interaction Start",
            ZINTERACTIONS.ZENDDATE AS "Interaction End",
            ZBUNDLEID AS "Application Bundle ID",
            CASE
                WHEN ZDIRECTION IS 1 THEN "Outgoing"
                WHEN ZDIRECTION IS 0 THEN "Incoming"
            END AS "Direction",
            CASE
                WHEN ZDIRECTION IS 0 AND COUNT(Z_2INTERACTIONRECIPIENT.Z_2RECIPIENTS) = 0 THEN SENDER.ZDISPLAYNAME
                ELSE GROUP_CONCAT(RECIPIENT.ZDISPLAYNAME, ', ')
            END AS "Display Name",
            CASE
                WHEN ZDIRECTION IS 0 AND COUNT(Z_2INTERACTIONRECIPIENT.Z_2RECIPIENTS) = 0 THEN SENDER.ZIDENTIFIER
                ELSE GROUP_CONCAT(RECIPIENT.ZIDENTIFIER, ', ')
            END AS "Phone Number",
            CASE
                WHEN ZRECIPIENTCOUNT IS 1 THEN "Direct Call"
                WHEN ZRECIPIENTCOUNT > 1 THEN 'Group Call - ' || COUNT(ZRECIPIENTCOUNT) || ' other parties'
                ELSE ZRECIPIENTCOUNT
            END AS "Call Description",
            strftime('%H:%M:%S',(ZENDDATE-ZSTARTDATE), 'unixepoch')  AS "Interaction Duration"
            FROM ZINTERACTIONS
            LEFT OUTER JOIN Z_2INTERACTIONRECIPIENT on Z_2INTERACTIONRECIPIENT.Z_3INTERACTIONRECIPIENT is ZINTERACTIONS.Z_PK
            LEFT OUTER JOIN ZCONTACTS AS RECIPIENT on Z_2INTERACTIONRECIPIENT.Z_2RECIPIENTS is RECIPIENT.Z_PK
            LEFT OUTER JOIN ZCONTACTS AS SENDER on ZINTERACTIONS.ZSENDER is SENDER.Z_PK
            WHERE ZBUNDLEID like "com.apple.InCallService" or ZBUNDLEID like "com.apple.facetime" or ZBUNDLEID like "com.apple.mobilephone"
            GROUP BY ZINTERACTIONS.Z_PK
        ''')

        all_rows = cursor.fetchall()

        for row in all_rows:
            start_timestamp = convert_cocoa_core_data_ts_to_utc(row[0])
            end_timestamp = convert_cocoa_core_data_ts_to_utc(row[1])
            data_list.append(
                (start_timestamp, end_timestamp, row[2], row[3], row[4], row[5], row[6], row[7]))
        
    data_headers = (
        ('Interaction Start', 'datetime'), ('Interaction End', 'datetime'), 'Application Bundle ID',
        'Call Direction', 'Display Name', ('Phone Number', 'phonenumber'), 'Call Description', 'Interaction Duration')
    return data_headers, data_list, interactionC
