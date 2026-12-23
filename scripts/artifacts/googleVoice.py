__artifacts_v2__ = {
    'googleVoiceMessages': {
        'name': 'Google Voice - Messages',
        'description': ("Message items (itemType SmsIn, SmsOut) from the Google Voice threading store"),
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-23',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': ("Attachment Count is the number of MMSAttachmentInfo records for the message. The "
                 "attachments themselves are not shown. A message with an attachment can have no text: "
                 "Message is blank on all 10 such messages on iphone11_ios17. Timestamp is "
                 "ThreadItem.timestamp read as Unix seconds in UTC and cut to whole seconds; which event "
                 "it marks, such as sending or receipt, is not established. Every threadingStore.sqlite "
                 "found is read, and Account Folder is the name of the folder holding it, a 21-digit "
                 "number on the tested images. That it identifies an account is not established. "
                 "Conversation Key is Account Folder and Thread Key joined with a slash; the conversation "
                 "view groups by it, so a Thread Key held by two stores shows as one conversation per "
                 "Account Folder. Each tested image holds one store, so Account Folder held one value on "
                 "every row."),
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/threadingStore.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'message',
        'sample_data': {
            'hickman_ios15': 'iOS 15.3.1 | Josh Hickman image | 88 rows (46 in, 42 out)',
            'iphone11_ios17': 'iOS 17.3 | Josh Hickman image | 118 rows (60 in, 58 out)',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Conversation Key',
                'conversationLabelColumn': 'Conversation',
                'textColumn': 'Message',
                'directionColumn': 'From Me',
                'directionSentValue': 1,
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender',
            }
        }
    },
    'googleVoiceCalls': {
        'name': 'Google Voice - Calls',
        'description': 'Call items (itemType IncomingCall, OutgoingCall, MissedCall) from the '
                       'Google Voice threading store',
        'author': '@AlexisBrignoni, Codex, Claude',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-23',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': ("Thread Participants is every number the ThreadParticipant table lists for the call's "
                 "thread, joined with a comma. senderPhoneNumber (as stored) is "
                 "ThreadItem.senderPhoneNumber. On iphone11_ios17 the two differ on all 6 outgoing calls, "
                 "so senderPhoneNumber should not be read as the number called, and are the same on all 23"
                 " incoming and missed calls. Every call on hickman_ios15 is also on iphone11_ios17. "
                 "duration (as stored) is ThreadItem.duration. No source in the app's own code was found "
                 "for its unit. The image publisher's iOS 15 and iOS 17 documents give a length for 4 of "
                 "the calls on iphone11_ios17, and the stored number matches each one in seconds to within"
                 " 1 second. A missed call can have a duration above 0 (13 of 20 on iphone11_ios17), which"
                 " does not show that the call was answered. MissedCall does not show that a call went "
                 "unanswered either: the iOS 15 document lists one incoming call with a length of 20 "
                 "seconds that is stored as MissedCall with duration 0. Timestamp is ThreadItem.timestamp "
                 "read as Unix seconds in UTC and cut to whole seconds; which event it marks, such as the "
                 "start or end of the call, is not established. Every threadingStore.sqlite found is read,"
                 " and Account Folder is the name of the folder holding it, a 21-digit number on the "
                 "tested images. That it identifies an account is not established. Each tested image holds"
                 " one store, so Account Folder held one value on every row. Original parser contribution:"
                 " @AlexisBrignoni."),
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/threadingStore.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'phone',
        'sample_data': {
            'hickman_ios15': 'iOS 15.3.1 | Josh Hickman image | 26 rows (2 incoming, 4 outgoing, 20 missed)',
            'iphone11_ios17': 'iOS 17.3 | Josh Hickman image | 29 rows (3 incoming, 6 outgoing, 20 missed)',
        },
    },
    'googleVoiceVoicemails': {
        'name': 'Google Voice - Voicemails',
        'description': 'Voicemail items (itemType Voicemail) from the Google Voice threading store, '
                       'with the transcript text when one is stored',
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-23',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': 'senderPhoneNumber (as stored) is ThreadItem.senderPhoneNumber. The number that received '
                 'the voicemail is not reported. duration (as stored) is ThreadItem.duration; its unit is '
                 'not established. Transcript and Transcript Confidence are blank when the store holds no '
                 'transcript for the voicemail. Timestamp is ThreadItem.timestamp read as Unix seconds in '
                 'UTC and cut to whole seconds; which event it marks is not established. Every '
                 'threadingStore.sqlite found is read, and Account Folder is the name of the folder '
                 'holding it, a 21-digit number on the tested images. That it identifies an account is not '
                 'established. Each tested image holds one store, so Account Folder held one value on '
                 'every row.',
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/threadingStore.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'voicemail',
        'sample_data': {
            'hickman_ios15': 'iOS 15.3.1 | Josh Hickman image | 3 rows, 3 with a transcript',
            'iphone11_ios17': 'iOS 17.3 | Josh Hickman image | 5 rows, 4 with a transcript',
        },
    },
    'googleVoiceContacts': {
        'name': 'Google Voice - Contacts',
        'description': 'Phone numbers stored in the Participant table of the Google Voice '
                       'threading database, with a count and the latest timestamp of the thread '
                       'items that name that number as sender',
        'author': '@AlexisBrignoni, Codex, Claude',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-23',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': ("The count and the time cover only items whose senderPhoneNumber is this number. On "
                 "iphone11_ios17 no outgoing message or call has a listed number as sender, so none is "
                 "counted. 3 of the 24 numbers have a later item in their thread than the time shown, and "
                 "1 has a blank time although its thread holds items. A count of 0 or a blank time does "
                 "not mean there was no contact. Times are ThreadItem.timestamp read as Unix seconds in "
                 "UTC and cut to whole seconds. Every threadingStore.sqlite found is read, and Account "
                 "Folder is the name of the folder holding it, a 21-digit number on the tested images. "
                 "That it identifies an account is not established. Each tested image holds one store, so "
                 "Account Folder held one value on every row."),
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/threadingStore.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'address-book',
        'sample_data': {
            'hickman_ios15': 'iOS 15.3.1 | Josh Hickman image | 22 rows',
            'iphone11_ios17': 'iOS 17.3 | Josh Hickman image | 24 rows',
        },
    },
}

from pathlib import Path

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_unix_ts_to_utc

# ThreadItem.itemType values seen in the Google Voice threading store. The app
# stores direction in the item type itself rather than in a separate column.
OUTGOING_ITEM_TYPES = ('SmsOut', 'OutgoingCall')

CALL_DIRECTIONS = {
    'IncomingCall': 'Incoming',
    'OutgoingCall': 'Outgoing',
    'MissedCall': 'Missed',
}


# The numbers ThreadParticipant lists for the item's thread, joined with a comma.
THREAD_PARTICIPANTS_SQL = '''
        (SELECT GROUP_CONCAT(phoneNumberE164, ', ')
           FROM (SELECT tp.phoneNumberE164
                   FROM ThreadParticipant tp
                  WHERE tp.threadKey = ti.threadKey AND tp.threadType = ti.threadType
                  ORDER BY tp.phoneNumberE164))
'''

# Names the conversation a thread belongs to. senderPhoneNumber is not usable
# here: on outgoing items it holds the local Google Voice number, so labelling
# from it splits a single conversation in two. Group threads carry a groupName;
# everything else is named after the thread's participants.
THREAD_LABEL_SQL = f'''
    COALESCE(
        th.groupName,
        {THREAD_PARTICIPANTS_SQL},
        ti.threadKey
    ) AS conversation
'''


def _threading_stores(context):
    """The path of every threadingStore.sqlite found and the name of the folder it sits in."""
    paths = [Path(file_found) for file_found in context.get_files_found()]
    return [(str(path), path.parent.name) for path in paths if path.name == 'threadingStore.sqlite']


@artifact_processor
def googleVoiceMessages(context):
    stores = _threading_stores(context)
    data_list = []

    query = f'''
    SELECT
        ti.timestamp,
        ti.itemType,
        ti.messageText,
        ti.senderPhoneNumber,
        ti.isUnread,
        ti.isDeleted,
        ti.isSystemMessage,
        ti.threadKey,
        {THREAD_LABEL_SQL},
        (SELECT COUNT(*) FROM MMSAttachmentInfo ma
          WHERE ma.threadItemKey = ti.threadItemKey
            AND ma.threadItemType = ti.threadItemType) AS attachmentCount
    FROM ThreadItem ti
    LEFT JOIN Thread th
        ON th.threadKey = ti.threadKey AND th.threadType = ti.threadType
    WHERE ti.itemType IN ('SmsIn', 'SmsOut')
    ORDER BY ti.sortID
    '''

    for source_path, account_folder in stores:
        for record in get_sqlite_db_records(source_path, query):
            from_me = 1 if record['itemType'] in OUTGOING_ITEM_TYPES else 0
            data_list.append((
                convert_unix_ts_to_utc(record['timestamp']),
                from_me,
                record['senderPhoneNumber'],
                record['conversation'],
                record['messageText'],
                record['threadKey'],
                'Outgoing' if from_me else 'Incoming',
                record['attachmentCount'],
                record['isUnread'],
                record['isDeleted'],
                record['isSystemMessage'],
                account_folder,
                f"{account_folder}/{record['threadKey'] or ''}",
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'From Me',
        ('Sender', 'phonenumber'),
        'Conversation',
        'Message',
        'Thread Key',
        'Direction',
        'Attachment Count',
        'Unread',
        'Deleted',
        'System Message',
        'Account Folder',
        'Conversation Key',
    )

    return data_headers, data_list, '\n'.join(path for path, _ in stores)


@artifact_processor
def googleVoiceCalls(context):
    stores = _threading_stores(context)
    data_list = []

    query = f'''
    SELECT
        ti.timestamp,
        ti.itemType,
        {THREAD_PARTICIPANTS_SQL} AS participants,
        ti.senderPhoneNumber,
        ti.duration,
        ti.ringGroupName,
        ti.ringGroupPhoneNumber,
        ti.transferredFromE164,
        ti.transferredToE164,
        ti.isDeleted,
        ti.threadKey
    FROM ThreadItem ti
    WHERE ti.itemType IN ('IncomingCall', 'OutgoingCall', 'MissedCall')
    ORDER BY ti.sortID
    '''

    for source_path, account_folder in stores:
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_unix_ts_to_utc(record['timestamp']),
                CALL_DIRECTIONS.get(record['itemType'], record['itemType']),
                record['participants'],
                record['senderPhoneNumber'],
                record['duration'],
                record['ringGroupName'],
                record['ringGroupPhoneNumber'],
                record['transferredFromE164'],
                record['transferredToE164'],
                record['isDeleted'],
                record['threadKey'],
                account_folder,
            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'Direction', ('Thread Participants', 'phonenumber'),
        ('senderPhoneNumber (as stored)', 'phonenumber'),
        'duration (as stored)', 'Ring Group Name', 'Ring Group Number',
        'Transferred From', 'Transferred To', 'Deleted', 'Thread Key', 'Account Folder')

    return data_headers, data_list, '\n'.join(path for path, _ in stores)


@artifact_processor
def googleVoiceVoicemails(context):
    stores = _threading_stores(context)
    data_list = []

    query = '''
    SELECT
        ti.timestamp,
        ti.senderPhoneNumber,
        ti.duration,
        ti.isUnread,
        ti.isDeleted,
        ti.threadKey,
        tr.text AS transcript,
        tr.confidence
    FROM ThreadItem ti
    LEFT JOIN Transcript tr
        ON tr.threadItemKey = ti.threadItemKey
       AND tr.threadItemType = ti.threadItemType
    WHERE ti.itemType = 'Voicemail'
    ORDER BY ti.sortID
    '''

    for source_path, account_folder in stores:
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_unix_ts_to_utc(record['timestamp']),
                record['senderPhoneNumber'],
                record['duration'],
                record['transcript'],
                record['confidence'],
                record['isUnread'],
                record['isDeleted'],
                record['threadKey'],
                account_folder,
            ))

    data_headers = (
        ('Timestamp', 'datetime'), ('senderPhoneNumber (as stored)', 'phonenumber'),
        'duration (as stored)', 'Transcript', 'Transcript Confidence', 'Unread', 'Deleted',
        'Thread Key', 'Account Folder')

    return data_headers, data_list, '\n'.join(path for path, _ in stores)


@artifact_processor
def googleVoiceContacts(context):
    stores = _threading_stores(context)
    data_list = []

    query = '''
    SELECT
        p.phoneNumberE164,
        p.isBlocked,
        COUNT(DISTINCT tp.threadKey) AS threadCount,
        (SELECT COUNT(*) FROM ThreadItem ti
          WHERE ti.senderPhoneNumber = p.phoneNumberE164) AS itemCount,
        (SELECT MAX(ti.timestamp) FROM ThreadItem ti
          WHERE ti.senderPhoneNumber = p.phoneNumberE164) AS lastSeen
    FROM Participant p
    LEFT JOIN ThreadParticipant tp
        ON tp.phoneNumberE164 = p.phoneNumberE164
    GROUP BY p.phoneNumberE164
    ORDER BY p.phoneNumberE164
    '''

    for source_path, account_folder in stores:
        for record in get_sqlite_db_records(source_path, query):
            last_seen = record['lastSeen']
            data_list.append((
                convert_unix_ts_to_utc(last_seen) if last_seen else '',
                record['phoneNumberE164'],
                record['isBlocked'],
                record['threadCount'],
                record['itemCount'],
                account_folder,
            ))

    data_headers = (
        ('Latest Sender-Matched Item Timestamp', 'datetime'), ('Phone Number', 'phonenumber'), 'Blocked',
        'Thread Count', 'Sender-Matched Item Count', 'Account Folder')

    return data_headers, data_list, '\n'.join(path for path, _ in stores)
