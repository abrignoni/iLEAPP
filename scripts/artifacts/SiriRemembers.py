# Parses Message, Call, and Media AppIntent data from the siriremembers.sqlite3 database.
# The queries are the product of research by James McGee, Metadata Forensics, LLC, for
# "Siri's Memory Lane: Exploring the siriremembers Database":
# https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/
# Additional data at https://github.com/MetadataForensics/siriremembers
# The queries here differ from the published ones: Messages in the party columns; Calls in
# Direction, Duration and the party columns; Media in the text cut, the Entity Type column and
# one row per entity.
__artifacts_v2__ = {
    "siriRemembersMessages": {
        "name": "Siri Remembers - Messages",
        "description": "Message AppIntent data from the siriremembers database",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is intents.start_date read as Unix seconds and shown in UTC. Only the first "
                 "file whose name ends in siriremembers.sqlite3 is read. siriremembers2.sqlite3 is not: it"
                 " holds Messages records that are not in the file read on otto_ios17 (14), abe_ios16 "
                 "(12), hickman_ios15 (10), dexter_ios18 (2), cookbook_ios1751 (1) and fsfull002_ios17 "
                 "(54, where this report has no rows). Direction is Sent where intents.direction is 1 and "
                 "Received where it is 2, per the cited research. Recipient Handle and Sender Handle are "
                 "the stored recipientHandles and senderHandle values, for every app and both directions. "
                 "Several recipient handles are joined with a comma, while Recipient shows one name. Owner"
                 " is this artifact's label for the device's side: the sender of a Sent row or the "
                 "recipient of a Received row. It fills a name or handle cell whose own value is not "
                 "stored, so Owner can be the name beside a stored handle. A blank name or handle means "
                 "that the value the column reads is not stored; a group or conversation name can still be"
                 " stored. The stored recipient handle of a Received row is not always the device's own: "
                 "on 10 group message rows of dexter_ios18 and 30 Facebook rows of otto_ios17 the same "
                 "handle is the other party of other rows, and on 37 of those 40 rows Recipient reads "
                 "Owner. On every Received Telegram row of abe_ios16, dexter_ios18, hickman_ios15, "
                 "iphone11_ios17 and otto_ios17 (183 rows) the stored recipient handle is 0. What 0 means "
                 "is not established. On Snapchat rows Sender Handle can hold the same text as the "
                 "sender's name, a + followed by text with letters, or a + followed by 6 to 11 digits, so "
                 "a leading + does not show that a value is a phone number. Names are the entities.tokens "
                 "text, except on Signal rows. They hold no capital letters on any tested image that has "
                 "names (abe_ios16, dexter_ios18, felix23_ios16, hickman_ios14, hickman_ios15, "
                 "iphone11_ios17 and otto_ios17). On Signal rows the other party's name repeats the "
                 "handle. The stored group or conversation name fills Recipient on Sent Snapchat and "
                 "Instagram rows and Sender on Received Instagram rows, and is not shown elsewhere. No "
                 "tested image has a Siri-donated row. Where two rows that follow each other by intents.id"
                 " share a start_date, a row not donated by Siri is left out and a Siri-donated row is "
                 "shown with the neighbouring row's Application UUID, following the cited research. When "
                 "neither is donated by Siri both are left out: 6 of 399 rows on abe_ios16 and 2 of 203 on"
                 " hickman_ios15. Active Row is a flag the query computes, following the cited research. "
                 "It is not a stored value, and only rows flagged Active are reported. Application UUID is"
                 " the part of intents.dkevent_uuid after the first colon, or the whole value where there "
                 "is no colon (hickman_ios14). It does not identify the application, and it is not always "
                 "a UUID (hickman_ios15, falken_ios26). Domain ID and Verb ID hold names. The query is the"
                 " one James McGee published, except for the party columns: his takes some handles from "
                 "recipientHandles or the group name instead of the stored sender or handle, shows one "
                 "recipient handle, writes Owner or Sender where the other party is not stored, and, "
                 "except on Sent Signal rows, shows Owner for the device's side even where a value is "
                 "stored "
                 "(https://github.com/MetadataForensics/siriremembers/tree/aa8fcd5e9a8dfaff9dba8b0c51ae596f3007e798)."
                 " Research: James McGee, 'Siri's Memory Lane: Exploring the siriremembers Database', "
                 "https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/"),
        "paths": ('*/mobile/Library/com.apple.siri.inference/siriremembers*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 251 rows",
            "felix_ios17": "iOS 17.6.1 | 7 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 70 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 703 rows",
            "abe_ios16": "iOS 16.5 | 393 rows",
            "felix23_ios16": "iOS 16.5 | 20 rows",
            "hickman_ios14": "iOS 14.3 | 65 rows",
            "jess_ios15": "iOS 15.0.2 | 11 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 15 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 201 rows",
        }
    },
    "siriRemembersCalls": {
        "name": "Siri Remembers - Calls",
        "description": "Call AppIntent data from the siriremembers database",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is intents.start_date read as Unix seconds and shown in UTC. Only the first "
                 "file whose name ends in siriremembers.sqlite3 is read. Duration is duration_seconds "
                 "shown as HH:MM:SS. The cited research reports that it can exceed the length of the call,"
                 " because it starts when the user opens the Phone application or dialer. What a stored 0 "
                 "means about the call is not established. Direction is Outgoing for stored direction 1 "
                 "and Incoming for 2, and any other value is shown as stored. Owner is this artifact's "
                 "label for the device's side: the sender of an Outgoing row or the recipient of an "
                 "Incoming row. The other party's name or handle is blank when it is not stored. On a "
                 "Siri-donated row whose stored direction is 0 the contact is placed in the Recipient "
                 "columns and the sender reads Owner; what direction 0 means is not established. No tested"
                 " image has a Siri-donated row. On a direction 0 row not donated by Siri all four party "
                 "columns are blank even when a contact is stored. On the 1 such row (hickman_ios15) a "
                 "contact handle is stored, and it appears only inside Application UUID. Names are the "
                 "entities.tokens text. They hold no capital letters on any tested image that has names "
                 "(abe_ios16, dexter_ios18, felix23_ios16, hickman_ios14, hickman_ios15, iphone11_ios17 "
                 "and otto_ios17). One row is kept per intent: the query groups by intents.uuid. "
                 "Application UUID is the part of intents.dkevent_uuid after the first colon, or the whole"
                 " value where there is no colon (hickman_ios14). It does not identify the application, "
                 "and it is not always a UUID. Domain ID and Verb ID hold names. Research: James McGee, "
                 "'Siri's Memory Lane: Exploring the siriremembers Database', "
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
        }
    },
    "siriRemembersMedia": {
        "name": "Siri Remembers - Media",
        "description": "Media AppIntent data from the siriremembers database",
        "author": "@SQL_McGee (James McGee, Metadata Forensics, LLC), Claude",
        "creation_date": "2024-01-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Timestamp is intents.start_date read as Unix seconds and shown in UTC. Only the first "
                 "file whose name ends in siriremembers.sqlite3 is read. siriremembers2.sqlite3 is not: it"
                 " holds Media records that are not in the file read on dexter_ios18 (8), hickman_ios15 "
                 "(1) and iphone11_ios17 (1, where this artifact has no rows). One row per intent and "
                 "entity in the intent's group, so an intent whose group holds several entities has "
                 "several rows, and an intent with no entity has one row with Media blank. Media is the "
                 "entity's tokens text and Entity Type is the entity's type name as stored. A "
                 "MediaSearchItem entity whose text contains 'mediatype' is cut before it, and an "
                 "INMediaItem entity whose text contains ' zzz' is cut before it; any other text is shown "
                 "whole. Application UUID is the part of intents.dkevent_uuid after the first colon, or "
                 "the whole value where there is no colon (hickman_ios14). It does not identify the "
                 "application, and it is not always a UUID (hickman_ios15). Domain ID and Verb ID hold "
                 "names. Research: James McGee, 'Siri's Memory Lane: Exploring the siriremembers "
                 "Database', "
                 "https://metadataperspective.com/2024/01/29/siris-memory-lane-exploring-the-siriremembers-database/"),
        "paths": ('*/mobile/Library/com.apple.siri.inference/siriremembers*',),
        "output_types": "standard",
        "artifact_icon": "music",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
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
            "hickman_ios15": "iOS 15.3.1 | 2 rows",
        }
    }
}

import sqlite3

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_MESSAGES_QUERY = '''
SELECT *
FROM (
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
    END as "Application UUID",
    domains.name as "Domain ID",
    verbs.name as "Verb ID",
    intents.id as "Intents ID",
    intents.uuid as "Intents UUID",
        CASE
            WHEN intents.donated_by_siri = '1' AND intents.start_date = LEAD(intents.start_date) OVER (ORDER BY intents.id) THEN 'Active'
            WHEN intents.donated_by_siri = '1' AND intents.start_date = LAG(intents.start_date) OVER (ORDER BY intents.id) THEN 'Active'
            WHEN intents.donated_by_siri = '0' AND intents.start_date = LEAD(intents.start_date) OVER (ORDER BY intents.id) THEN 'Inactive'
            WHEN intents.donated_by_siri = '0' AND intents.start_date = LAG(intents.start_date) OVER (ORDER BY intents.id) THEN 'Inactive'
            ELSE 'Active'
        END as "is_active_flag"
    FROM intents
    LEFT OUTER JOIN domains ON domains.id = intents.domain_id
    LEFT OUTER JOIN verbs ON verbs.id = intents.verb_id
    LEFT OUTER JOIN apps ON apps.id = intents.app_id
    LEFT OUTER JOIN groups ON groups.id = intents.group_id
    WHERE domains.name = 'Messages'
    ) AS subquery
    WHERE "is_active_flag" = 'Active';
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
SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1) as "Application UUID",
domains.name as "Domain ID",
verbs.name as "Verb ID",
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
SUBSTR(intents.dkevent_uuid, INSTR(intents.dkevent_uuid, ':') + 1) as "Application UUID",
domains.name as "Domain ID",
verbs.name as "Verb ID",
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


def _find_db(context):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('siriremembers.sqlite3'):
            return file_found
    return ''


def _run(context, query, headers):
    data_list = []
    source_path = _find_db(context)
    if not source_path:
        return headers, data_list, ''
    rel = context.get_relative_path(source_path)
    if not does_table_exist_in_db(source_path, 'intents'):
        return headers, data_list, rel
    try:
        rows = get_sqlite_db_records(source_path, query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Siri Remembers data: {ex}')
        return headers, data_list, rel
    for row in rows:
        data_list.append(tuple(row))
    return headers, data_list, rel


@artifact_processor
def siriRemembersMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Recipient', 'Recipient Handle', 'Sender', 'Sender Handle',
        'Direction', 'Donated by Siri', 'Application Bundle ID', 'Application UUID', 'Domain ID',
        'Verb ID', 'Intents ID', 'Intents UUID', 'Active Row')
    return _run(context, _MESSAGES_QUERY, data_headers)


@artifact_processor
def siriRemembersCalls(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Recipient', 'Recipient Handle', 'Sender', 'Sender Handle',
        'Direction', 'Duration', 'Donated by Siri', 'Application Bundle ID', 'Application UUID',
        'Domain ID', 'Verb ID', 'Intents ID', 'Intents UUID')
    return _run(context, _CALLS_QUERY, data_headers)


@artifact_processor
def siriRemembersMedia(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Media', 'Entity Type', 'Application Bundle ID', 'Donated by Siri',
        'Application UUID', 'Domain ID', 'Verb ID', 'Intents ID', 'Intents UUID')
    return _run(context, _MEDIA_QUERY, data_headers)
