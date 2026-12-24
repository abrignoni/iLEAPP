# Parses Message, Call, and Media AppIntent data from the siriremembers databases.
# The queries are the product of research by James McGee, Metadata Forensics, LLC, for
# "Siri's Memory Lane: Exploring the siriremembers Database":
# https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/
# Additional data at https://github.com/MetadataForensics/siriremembers
# The queries here differ from the published ones: Messages in the party columns, the group name
# and the rows that share a second; Calls in Direction, Duration and the party columns; Media in
# the text cut, the Entity Type column and one row per entity. siriremembers2.sqlite3 is read by
# this module's own code.
__artifacts_v2__ = {
    "siriRemembersMessages": {
        "name": "Siri Remembers - Messages",
        "description": "Message AppIntent data from the two siriremembers databases",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is the stored start time in UTC, cut to the whole second. The rows of "
                 "siriremembers.sqlite3 come first. The records that only siriremembers2.sqlite3 holds are"
                 " added after them, 93 on the tested images. A row from that second file has a blank "
                 "Intents ID, a blank Active Row and a Verb that starts with IN (the intent's class name)."
                 " A record with the same Intents UUID in both files is shown once, from the first. The "
                 "same message can still have more than one row: on abe_ios16, 5 added rows have the "
                 "Record UUID of 2 sent messages already shown from the first file. 37 of the 93 have no "
                 "Record UUID, so they cannot be compared that way. Only the first file of each name is "
                 "read. siriremembers2.sqlite3 also holds records of other kinds, such as "
                 "INCreateNoteIntent, INCreateTimerIntent and WeatherIntent. They are not reported. How "
                 "siriremembers2.sqlite3 is read comes from the 1,576 Messages records that both files "
                 "hold on eight images: on all of them the time, application, direction and handles agree "
                 "when startDate is counted from 2001, direction 1 is Sent and 0 is Received. The names "
                 "are not always the same in the two files. Names from the second file are shown as stored"
                 " and can hold capital letters. That file stores a name once for all records of a contact"
                 " or group, so the name can have been written after the message. The one added "
                 "INUnsendMessagesIntent row (abe_ios16) has another direction value and no party stored, "
                 "so those cells are blank. Direction in siriremembers.sqlite3 is Sent where "
                 "intents.direction is 1 and Received where it is 2, per the cited research. Recipient "
                 "Handle and Sender Handle are the stored recipientHandles and senderHandle values, for "
                 "every app and both directions. Several recipient handles are joined with a comma, while "
                 "Recipient shows one name. Owner is this artifact's label for the device's side: the "
                 "sender of a Sent row or the recipient of a Received row. It fills a name or handle cell "
                 "whose own value is not stored, so Owner can be the name beside a stored handle. A blank "
                 "name or handle means that the value the column reads is not stored; a group or "
                 "conversation name can still be stored. The stored recipient handle of a Received row is "
                 "not always the device's own: on some group message rows of dexter_ios18 and some "
                 "Facebook rows of otto_ios17 the same handle is the other party of other rows, and "
                 "Recipient can read Owner beside it. On every Received Telegram row of abe_ios16, "
                 "dexter_ios18, hickman_ios15, iphone11_ios17 and otto_ios17 (190 rows) the stored "
                 "recipient handle is 0. What 0 means is not established. On Snapchat rows Sender Handle "
                 "can hold the same text as the sender's name, a + followed by text with letters, or a + "
                 "followed by 6 to 11 digits, so a leading + does not show that a value is a phone number."
                 " Names from siriremembers.sqlite3 are the entities.tokens text, except on Signal rows. "
                 "They hold no capital letters on any tested image that has names. On Signal rows the "
                 "other party's name repeats the handle. Group or Conversation Name is the stored "
                 "speakableGroupName, for every app. The same text also fills Recipient on Sent Snapchat "
                 "and Instagram rows and Sender on Received Instagram rows. It does not show whether a "
                 "conversation is a group. In siriremembers2.sqlite3 isGroup is false even on two "
                 "conversations with several senders (Signal on abe_ios16, Viber on otto_ios17). On 540 of"
                 " the 1,390 rows with a name it is the other party's own stored name, case, accents and "
                 "punctuation aside. Active Row is computed from siriremembers.sqlite3, not stored. The "
                 "cited research found that a message sent with Siri can be stored as two rows with the "
                 "same time. Inactive marks a row not donated by Siri next to a Siri-donated row with the "
                 "same start_date, and that Siri-donated row is shown with its neighbour's Record UUID. "
                 "Both are reported, so a Siri-sent message can take two rows. The rule compares only the "
                 "time and the Siri flag, so an unrelated message in the same second is also marked. No "
                 "tested image has a Siri-donated message, so every row of that file reads Active. Record "
                 "UUID is the part of intents.dkevent_uuid after the first colon, or the whole value where"
                 " there is no colon (hickman_ios14). It is not always a UUID (hickman_ios15, "
                 "falken_ios26). On the added rows it is the sentMessages identifier, blank when none is "
                 "stored: on the 242 records where both files hold one the two are equal. On Messages app "
                 "rows it is the message's identifier in sms.db (347 of 347 rows on ten images), but on "
                 "hickman_ios14 none of the 18 is. The query is adapted from the one James McGee "
                 "published. His also leaves out the rows marked Inactive and any two neighbouring rows "
                 "with the same time when neither is donated by Siri, and it fills the party columns "
                 "differently "
                 "(https://github.com/MetadataForensics/siriremembers/tree/aa8fcd5e9a8dfaff9dba8b0c51ae596f3007e798)."
                 " Research: James McGee, 'Siri's Memory Lane: Exploring the siriremembers Database', "
                 "https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/"),
        "paths": ('*/mobile/Library/com.apple.siri.inference/siriremembers*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 253 rows",
            "felix_ios17": "iOS 17.6.1 | 7 rows",
            "fsfull002_ios17": "iOS 17.1 | 54 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 70 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 717 rows",
            "abe_ios16": "iOS 16.5 | 411 rows",
            "felix23_ios16": "iOS 16.5 | 20 rows",
            "hickman_ios14": "iOS 14.3 | 65 rows",
            "jess_ios15": "iOS 15.0.2 | 11 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 16 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 213 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        }
    },
    "siriRemembersCalls": {
        "name": "Siri Remembers - Calls",
        "description": "Call AppIntent data from the two siriremembers databases",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is the stored start time in UTC, cut to the whole second. The rows of "
                 "siriremembers.sqlite3 come first. A call that only siriremembers2.sqlite3 holds is added"
                 " after them. It has a blank Intents ID, a blank Record UUID and a Verb that starts with "
                 "IN (the intent's class name). No tested image has one. Only the first file of each name "
                 "is read. On the 41 calls that both files hold (six images) the time, application, "
                 "direction, duration and handles agree when startDate of siriremembers2.sqlite3 is "
                 "counted from 2001 and its direction 1 is Outgoing and 0 Incoming. On an added call with "
                 "another direction value Direction is blank, because its meaning in that file is not "
                 "established for calls, and the party columns follow the rule for direction 0 below. "
                 "Duration is duration_seconds shown as HH:MM:SS. The cited research reports that it can "
                 "exceed the length of the call, because it starts when the user opens the Phone "
                 "application or dialer. What a stored 0 means about the call is not established. In "
                 "siriremembers.sqlite3 Direction is Outgoing for stored direction 1 and Incoming for 2, "
                 "and any other value is shown as stored. Owner is this artifact's label for the device's "
                 "side: the sender of an Outgoing row or the recipient of an Incoming row. The other "
                 "party's name or handle is blank when it is not stored. On a Siri-donated row whose "
                 "stored direction is 0 the contact is placed in the Recipient columns and the sender "
                 "reads Owner; what direction 0 means is not established. No tested image has a "
                 "Siri-donated call. On a direction 0 row not donated by Siri all four party columns are "
                 "blank even when a contact is stored. On the 1 such row (hickman_ios15) a contact handle "
                 "is stored, and it appears only inside Record UUID. Names in siriremembers.sqlite3 are "
                 "the entities.tokens text. They hold no capital letters on any tested image that has "
                 "names. One row is kept per intent: the query groups by intents.uuid. Record UUID is the "
                 "part of intents.dkevent_uuid after the first colon, or the whole value where there is no"
                 " colon (hickman_ios14). It is not always a UUID. Research: James McGee, 'Siri's Memory "
                 "Lane: Exploring the siriremembers Database', "
                 "https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/"),
        "paths": ('*/mobile/Library/com.apple.siri.inference/siriremembers*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 8 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 8 rows",
            "abe_ios16": "iOS 16.5 | 18 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 7 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 5 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 38 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        }
    },
    "siriRemembersMedia": {
        "name": "Siri Remembers - Media",
        "description": "Media AppIntent data from the two siriremembers databases",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is the stored start time in UTC, cut to the whole second. The rows of "
                 "siriremembers.sqlite3 come first. The records that only siriremembers2.sqlite3 holds are"
                 " added after them, 10 on the tested images. A row from that second file has a blank "
                 "Intents ID, a blank Record UUID and a Verb that starts with IN (the intent's class "
                 "name). Only the first file of each name is read. On those rows Media is the stored title"
                 " followed by the artist when there is one. The title can be that of a playlist. Two of "
                 "those 10 rows, both INAddMediaIntent, have no entity stored. One row per intent and "
                 "entity in the intent's group, so an intent whose group holds several entities has "
                 "several rows, and an intent with no entity has one row with Media blank. On the rows of "
                 "siriremembers.sqlite3, Media is the entity's tokens text and Entity Type is the entity's"
                 " type name as stored. A MediaSearchItem entity whose text contains 'mediatype' is cut "
                 "before it, and an INMediaItem entity whose text contains ' zzz' is cut before it; any "
                 "other text is shown whole. Record UUID is the part of intents.dkevent_uuid after the "
                 "first colon, or the whole value where there is no colon (hickman_ios14). It is not "
                 "always a UUID (hickman_ios15). Research: James McGee, 'Siri's Memory Lane: Exploring the"
                 " siriremembers Database', "
                 "https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/"),
        "paths": ('*/mobile/Library/com.apple.siri.inference/siriremembers*',),
        "output_types": "standard",
        "artifact_icon": "music",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 10 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        }
    }
}

import json
import os
import sqlite3

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_MESSAGES_QUERY = '''
SELECT
    datetime(intents.start_date, 'UNIXEPOCH') as "Timestamp",
    CASE
        WHEN intents.direction = '2' THEN COALESCE((
            SELECT entities.tokens
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = 'recipients'
        ), 'Owner')
        WHEN intents.direction = '1' THEN COALESCE((
            SELECT CASE
                WHEN apps.bundle_id = 'org.whispersystems.signal' THEN entities.uuid
                ELSE entities.tokens
            END
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = CASE
                    WHEN apps.bundle_id IN ('com.toyopagroup.picaboo', 'com.burbn.instagram') THEN 'speakableGroupName'
                    WHEN apps.bundle_id = 'org.whispersystems.signal' THEN 'recipientHandles'
                    ELSE 'recipients'
                END
        ), '')
    END as "Recipient",
    COALESCE((
        SELECT GROUP_CONCAT(handle, ', ')
        FROM (
            SELECT entities.uuid as handle
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = 'recipientHandles'
            ORDER BY intent_entities.rowid
        )
    ), CASE WHEN intents.direction = '2' THEN 'Owner' ELSE '' END) as "Recipient Handle",
    CASE
        WHEN intents.direction = '1' THEN COALESCE((
            SELECT entities.tokens
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = 'sender'
        ), 'Owner')
        WHEN intents.direction = '2' THEN COALESCE((
            SELECT CASE
                WHEN apps.bundle_id = 'org.whispersystems.signal' THEN entities.uuid
                ELSE entities.tokens
            END
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = CASE
                    WHEN apps.bundle_id = 'com.burbn.instagram' THEN 'speakableGroupName'
                    WHEN apps.bundle_id = 'org.whispersystems.signal' THEN 'senderHandle'
                    ELSE 'sender'
                END
        ), '')
    END as "Sender",
    COALESCE((
        SELECT GROUP_CONCAT(handle, ', ')
        FROM (
            SELECT entities.uuid as handle
            FROM intent_entities
            JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
            JOIN entities ON entities.id = intent_entities.entity_id
            WHERE
                intent_entities.intent_id = intents.id
                AND parameter_names.name = 'senderHandle'
            ORDER BY intent_entities.rowid
        )
    ), CASE WHEN intents.direction = '1' THEN 'Owner' ELSE '' END) as "Sender Handle",
    COALESCE((
        SELECT entities.tokens
        FROM intent_entities
        JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
        JOIN entities ON entities.id = intent_entities.entity_id
        WHERE
            intent_entities.intent_id = intents.id
            AND parameter_names.name = 'speakableGroupName'
    ), '') as "Group or Conversation Name",
    CASE
        WHEN intents.direction = '1' THEN 'Sent'
        WHEN intents.direction = '2' THEN 'Received'
    END as "Direction",
    CASE
        WHEN intents.donated_by_siri = '0' THEN 'No'
        WHEN intents.donated_by_siri = '1' THEN 'Yes'
    END as "Donated by Siri",
    apps.bundle_id as "Application Bundle ID",
    CASE
        WHEN intents.donated_by_siri = '1' AND
             intents.start_date = LEAD(intents.start_date) OVER (ORDER BY intents.id) THEN
            LEAD(SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1)) OVER (ORDER BY intents.id)
        WHEN intents.donated_by_siri = '1' AND
             intents.start_date = LAG(intents.start_date) OVER (ORDER BY intents.id) THEN
            LAG(SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1)) OVER (ORDER BY intents.id)
        ELSE
            SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1)
    END as "Record UUID",
    domains.name as "Domain",
    verbs.name as "Verb",
    intents.id as "Intents ID",
    intents.uuid as "Intents UUID",
        CASE
            WHEN intents.donated_by_siri = '0' AND intents.start_date = LEAD(intents.start_date) OVER (ORDER BY intents.id)
                AND LEAD(intents.donated_by_siri) OVER (ORDER BY intents.id) = 1 THEN 'Inactive'
            WHEN intents.donated_by_siri = '0' AND intents.start_date = LAG(intents.start_date) OVER (ORDER BY intents.id)
                AND LAG(intents.donated_by_siri) OVER (ORDER BY intents.id) = 1 THEN 'Inactive'
            ELSE 'Active'
        END as "is_active_flag"
    FROM intents
    LEFT OUTER JOIN domains ON domains.id = intents.domain_id
    LEFT OUTER JOIN verbs ON verbs.id = intents.verb_id
    LEFT OUTER JOIN apps ON apps.id = intents.app_id
    LEFT OUTER JOIN groups ON groups.id = intents.group_id
    WHERE domains.name = 'Messages';
'''

_CALLS_QUERY = '''
SELECT
datetime(intents.start_date, 'UNIXEPOCH') as "Timestamp",
CASE
    WHEN intents.direction = '2' THEN 'Owner'
    WHEN intents.direction = '1' OR (intents.direction = '0' AND intents.donated_by_siri = '1') THEN COALESCE((
        SELECT entities.tokens
        FROM intent_entities
        JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
        JOIN entities ON entities.id = intent_entities.entity_id
        WHERE
            intent_entities.intent_id = intents.id
            AND parameter_names.name = 'contacts'
    ), '')
    ELSE ''
END as "Recipient",
CASE
    WHEN intents.direction = '2' THEN 'Owner'
    WHEN intents.direction = '1' OR (intents.direction = '0' AND intents.donated_by_siri = '1') THEN COALESCE((
        SELECT entities.uuid
        FROM intent_entities
        JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
        JOIN entities ON entities.id = intent_entities.entity_id
        WHERE
            intent_entities.intent_id = intents.id
            AND parameter_names.name = 'contactHandles'
    ), '')
    ELSE ''
END as "Recipient Handle",
CASE
    WHEN intents.direction = '1' OR (intents.direction = '0' AND intents.donated_by_siri = '1') THEN 'Owner'
    WHEN intents.direction = '2' THEN COALESCE((
        SELECT entities.tokens
        FROM intent_entities
        JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
        JOIN entities ON entities.id = intent_entities.entity_id
        WHERE
            intent_entities.intent_id = intents.id
            AND parameter_names.name = 'contacts'
    ), '')
    ELSE ''
END as "Sender",
CASE
    WHEN intents.direction = '1' OR (intents.direction = '0' AND intents.donated_by_siri = '1') THEN 'Owner'
    WHEN intents.direction = '2' THEN COALESCE((
        SELECT entities.uuid
        FROM intent_entities
        JOIN parameter_names ON parameter_names.id = intent_entities.parameter_name_id
        JOIN entities ON entities.id = intent_entities.entity_id
        WHERE
            intent_entities.intent_id = intents.id
            AND parameter_names.name = 'contactHandles'
    ), '')
    ELSE ''
END as "Sender Handle",
CASE
    WHEN intents.direction = '1' THEN 'Outgoing'
    WHEN intents.direction = '2' THEN 'Incoming'
    ELSE intents.direction
END as "Direction",
strftime('%H:%M:%S', intents.duration_seconds, 'unixepoch') as "Duration",
CASE
    WHEN intents.donated_by_siri = '0' THEN 'No'
    WHEN intents.donated_by_siri = '1' THEN 'Yes'
END as "Donated by Siri",
apps.bundle_id as "Application Bundle ID",
SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1) as "Record UUID",
domains.name as "Domain",
verbs.name as "Verb",
intents.id as "Intents ID",
intents.uuid as "Intents UUID"
FROM intents
LEFT OUTER JOIN domains ON domains.id = intents.domain_id
LEFT OUTER JOIN verbs ON verbs.id = intents.verb_id
LEFT OUTER JOIN apps ON apps.id = intents.app_id
LEFT OUTER JOIN groups ON groups.id = intents.group_id
WHERE domains.name = "Calls"
GROUP BY intents.uuid;
'''

_MEDIA_QUERY = '''
SELECT
datetime(intents.start_date, 'UNIXEPOCH') as "Timestamp",
CASE
    WHEN entity_types.name = 'MediaSearchItem' AND INSTR(LOWER(entities.tokens), 'mediatype') > 0
        THEN SUBSTR(entities.tokens, 1, INSTR(LOWER(entities.tokens), 'mediatype') - 1)
    WHEN entity_types.name = 'INMediaItem' AND INSTR(LOWER(entities.tokens), ' zzz') > 0
        THEN SUBSTR(entities.tokens, 1, INSTR(LOWER(entities.tokens), ' zzz') - 1)
    ELSE entities.tokens
END AS "Media",
entity_types.name as "Entity Type",
apps.bundle_id as "Application Bundle ID",
CASE
    WHEN intents.donated_by_siri = '0' THEN 'No'
    WHEN intents.donated_by_siri = '1' THEN 'Yes'
END as "Donated by Siri",
SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1) as "Record UUID",
domains.name as "Domain",
verbs.name as "Verb",
intents.id as "Intents ID",
intents.uuid as "Intents UUID"
FROM intents
LEFT OUTER JOIN domains ON domains.id = intents.domain_id
LEFT OUTER JOIN verbs ON verbs.id = intents.verb_id
LEFT OUTER JOIN apps ON apps.id = intents.app_id
LEFT OUTER JOIN group_entities on group_entities.group_id = intents.group_id
LEFT OUTER JOIN entities on entities.id = group_entities.entity_id
LEFT OUTER JOIN entity_types on entity_types.id = entities.type_id
WHERE domains.name = 'Media'
GROUP BY intents.id, entities.id
ORDER BY intents.id, entities.id;
'''


# siriremembers2.sqlite3. Its direction codes are not those of siriremembers.sqlite3, and its
# startDate counts from 2001. Both readings come from the records the two files share (see the notes).
_SENT, _RECEIVED = 1, 0

_INTERACTIONS_QUERY = '''
SELECT
    rowid AS number,
    id,
    type,
    bundleId,
    direction,
    datetime(CAST(startDate + 978307200 AS INTEGER), 'unixepoch') AS started,
    strftime('%H:%M:%S', durationSeconds, 'unixepoch') AS duration,
    CASE isDonatedBySiri WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' END AS by_siri,
    domain
FROM interactions
WHERE domain = '{domain}'
ORDER BY rowid
'''

_INTERACTION_ENTITIES_QUERY = '''
SELECT
    interactionEntities.interactionRowid AS number,
    interactionEntities.parameter,
    entities.type,
    entities.id,
    entities.fields
FROM interactionEntities
JOIN entities ON entities.rowid = interactionEntities.entityRowid
ORDER BY interactionEntities.rowid
'''


class _Interaction:
    """One record of siriremembers2.sqlite3 and the entities linked to it."""

    def __init__(self, row, entities):
        self.row = row
        self.entities = entities    # [(parameter, type, id, fields), ...]

    def handles(self, parameter):
        return ', '.join(entity_id for name, _, entity_id, _ in self.entities if name == parameter)

    def name(self, parameter):
        for name, _, _, fields in self.entities:
            if name == parameter:
                return fields.get('name') or ''
        return ''


def _message_row(item):
    """The columns of _MESSAGES_QUERY, by the same rules, for one interaction."""
    sent, received = item.row['direction'] == _SENT, item.row['direction'] == _RECEIVED
    app = item.row['bundleId'].lower()
    signal, instagram, snapchat = (app == bundle_id for bundle_id in (
        'org.whispersystems.signal', 'com.burbn.instagram', 'com.toyopagroup.picaboo'))
    group = item.name('speakableGroupName')
    recipient, sender = item.name('recipients'), item.name('sender')
    if sent:
        sender = sender or 'Owner'
        if signal:
            recipient = item.handles('recipientHandles')
        elif instagram or snapchat:
            recipient = group
    elif received:
        recipient = recipient or 'Owner'
        if signal:
            sender = item.handles('senderHandle')
        elif instagram:
            sender = group
    return (
        item.row['started'],
        recipient,
        item.handles('recipientHandles') or ('Owner' if received else ''),
        sender,
        item.handles('senderHandle') or ('Owner' if sent else ''),
        group,
        'Sent' if sent else 'Received' if received else '',
        item.row['by_siri'],
        item.row['bundleId'],
        item.handles('sentMessages'),
        item.row['domain'],
        item.row['type'],
        '',
        item.row['id'],
        '')


def _call_row(item):
    """The columns of _CALLS_QUERY, by the same rules, for one interaction."""
    party, device = (item.name('contacts'), item.handles('contactHandles')), ('Owner', 'Owner')
    direction = item.row['direction']
    if direction == _RECEIVED:
        parties = device + party
    elif direction == _SENT or item.row['by_siri'] == 'Yes':
        parties = party + device
    else:
        parties = ('',) * 4
    direction = {_SENT: 'Outgoing', _RECEIVED: 'Incoming'}.get(direction, '')
    return (item.row['started'], *parties, direction, item.row['duration'], item.row['by_siri'],
            item.row['bundleId'], '', item.row['domain'], item.row['type'], '', item.row['id'])


def _media_rows(item):
    """The columns of _MEDIA_QUERY for one interaction, one row per entity."""
    for _, entity_type, _, fields in item.entities or [('', '', '', {})]:
        text = ' '.join(fields[key] for key in ('title', 'artist') if fields.get(key))
        yield (item.row['started'], text, entity_type, item.row['bundleId'], item.row['by_siri'], '',
               item.row['domain'], item.row['type'], '', item.row['id'])


def _find_db(context, file_name):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(file_name):
            return file_found
    return ''


def _read(path, query):
    """The rows that can be read, so that damage in one file or table does not cost the rest."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(row)
    except sqlite3.Error as ex:
        logfunc(f'Siri Remembers: {os.path.basename(path)} could not be read in full: {ex}')
    return rows


def _fields(text):
    """The text values of an entity's JSON. A name or title of another type is not reported."""
    try:
        fields = json.loads(text)
    except ValueError:
        logfunc('Siri Remembers: an entity of siriremembers2.sqlite3 holds no readable fields')
        return {}
    return {key: value for key, value in fields.items() if isinstance(value, str)} if isinstance(fields, dict) else {}


def _interactions(path, domain):
    entities = {}
    for row in _read(path, _INTERACTION_ENTITIES_QUERY):
        entities.setdefault(row['number'], []).append(
            (row['parameter'], row['type'], row['id'], _fields(row['fields'])))
    return [_Interaction(row, entities.get(row['number'], []))
            for row in _read(path, _INTERACTIONS_QUERY.format(domain=domain))]


def _run(context, query, headers, domain, build):
    """The rows of siriremembers.sqlite3, then those only siriremembers2.sqlite3 holds.

    build gives the rows of one interaction."""
    data_list = []
    sources = []
    first, second = _find_db(context, 'siriremembers.sqlite3'), _find_db(context, 'siriremembers2.sqlite3')
    if first:
        sources.append(context.get_relative_path(first))
        if does_table_exist_in_db(first, 'intents'):
            data_list.extend(tuple(row) for row in _read(first, query))
    if second:
        sources.append(context.get_relative_path(second))
        if does_table_exist_in_db(second, 'interactions'):
            reported = {row[headers.index('Intents UUID')] for row in data_list}
            for item in _interactions(second, domain):
                if item.row['id'] not in reported:
                    data_list.extend(build(item))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def siriRemembersMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Recipient', 'Recipient Handle', 'Sender', 'Sender Handle',
        'Group or Conversation Name', 'Direction', 'Donated by Siri', 'Application Bundle ID',
        'Record UUID', 'Domain', 'Verb', 'Intents ID', 'Intents UUID', 'Active Row')
    return _run(context, _MESSAGES_QUERY, data_headers, 'Messages', lambda item: [_message_row(item)])


@artifact_processor
def siriRemembersCalls(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Recipient', 'Recipient Handle', 'Sender', 'Sender Handle',
        'Direction', 'Duration', 'Donated by Siri', 'Application Bundle ID', 'Record UUID',
        'Domain', 'Verb', 'Intents ID', 'Intents UUID')
    return _run(context, _CALLS_QUERY, data_headers, 'Calls', lambda item: [_call_row(item)])


@artifact_processor
def siriRemembersMedia(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Media', 'Entity Type', 'Application Bundle ID', 'Donated by Siri',
        'Record UUID', 'Domain', 'Verb', 'Intents ID', 'Intents UUID')
    return _run(context, _MEDIA_QUERY, data_headers, 'Media', _media_rows)
