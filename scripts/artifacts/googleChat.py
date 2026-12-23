__artifacts_v2__ = {
    "google_chat": {  # This should match the function name exactly
        "name": "Google Chat",
        "description": ("Messages from the first Google Chat dynamite.db matched, including Google Meet call "
                 "entries, rows left for deleted messages, and messages and earlier message text another "
                 "state in its write-ahead log holds and the current state does not"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2023-09-03",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Only the first dynamite.db matched is read, so a database of a second account or a "
                 "second app is not reported. Links to googlechat.proto are to the reverse-engineered file"
                 " of the purple-googlechat project, which is not a definition published by Google. That "
                 "the database stores the message types in that file is taken from matching names and "
                 "layout. Record Origin: Live is a row of the current topic_messages table that holds no "
                 "delete_time. Deleted is a current row that holds a delete_time, a field the proto gives "
                 "a message "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1106)."
                 " Its message-deleted event also carries a message named tombstone_message "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1947-L1954)."
                 " All 7 Deleted rows on hc_ios17_2 and iphone11_ios17 had is_tombstone 1, no text, and "
                 "the word tombstone in place of the sender's ID. For such a row Message, Message Author "
                 "and Is Sent are blank, so the LAVA conversation view shows it as received whoever sent "
                 "it. Who deleted the message is not established, and the row's tombstone_metadata column "
                 "is not reported. A message can have both a Deleted row and an Earlier version row, with "
                 "the same Group ID and Message ID: 4 of the 7 did, and the Earlier version row holds the "
                 "text and the sender. The other 3 held no text in any state read. Recovered is a message "
                 "another state in the database's write-ahead log holds and the current table does not. "
                 "Only its newest version is shown. Why it is absent is not established. Earlier version "
                 "is a non-empty text_body another state held for a message whose current text_body "
                 "differs, one row per distinct text. Its sender and conversation come from the same state"
                 " as its text, and so do those of a Recovered row. A message is identified by group_id, "
                 "topic_id and id, not row_id, which changed between states for some messages. A Live row "
                 "with no Earlier version row does not show that the message was never edited. Timestamp, "
                 "Edit Time and Delete Time read create_time, edit_time and delete_time as Unix "
                 "microseconds in UTC, to the whole second. The purple-googlechat client reads create_time"
                 " in that unit "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat_events.c#L639);"
                 " the same unit is assumed for the other two, and on the tested images each falls after "
                 "create_time. Edit Time was set on 10 Live rows, 8 on iphone11_ios17 and 2 on "
                 "hickman_ios15, none with a Message or a Filename. Each is a Google Meet call entry, "
                 "described below. On the 8, Edit Time falls 2 or 3 seconds after Call End Time, compared "
                 "in whole seconds; the other 2 have no Call End Time. Those 10 rows held no text in any "
                 "state read, so Edit Time on them does not show an edit of text. Which change it dates is"
                 " not established. On the tested images no row with text held an edit_time. These were "
                 "the only Live rows with both Message and Filename blank. Call End Time, Call Status and "
                 "Meeting Link are filled only on a row whose annotation holds call_data, which the proto "
                 "describes with its status names "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L2580-L2622)"
                 " and its Timestamp in seconds "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L2295-L2299)."
                 " Call Status was CALL_ENDED on all 10 call rows of the tested images; the other status "
                 "names were not seen, and a value the proto does not name is reported as stored. Call End"
                 " Time is shown in UTC, to the whole second, and is blank on the 2 of hickman_ios15, "
                 "which hold none. On all call rows Timestamp and Message Author are those of the call "
                 "entry. Only the first call in an annotation is reported; no tested row held more than "
                 "one. The image publisher's iOS 17 document "
                 "(https://digitalcorpora.s3.amazonaws.com/corpora/mobile/iOS17/iOS17-ImageCreation.pdf) "
                 "lists 8 Google Chat calls that match the 8 on iphone11_ios17 to the minute of Timestamp,"
                 " once its times (UTC -0500) are converted to UTC, with Is Sent 1 on the 4 it lists as "
                 "outgoing and 0 on the 4 incoming. On those 8 the time from Timestamp to Call End Time is"
                 " 94 to 115 seconds, and that document gives approximate lengths of 90 to 100 seconds, "
                 "each below the figure for its entry. What the difference covers is not established, so "
                 "it should not be read as the length of the call. It lists 4 of the 8 as audio and 4 as "
                 "video. The stored status, client type and meeting type are the same on all 8, and "
                 "nothing found in the entries tells the two kinds apart. The conference name and meeting "
                 "type stored on the 8, and the meeting code stored on the 2, are not reported. "
                 "Conversation Name is not unique: on hc_ios17_2 two conversations with different Group "
                 "IDs have the same name. The conversation view separates them by Group ID. Message Author"
                 " and Conversation Name are blank where the users or Groups table has no matching row. Is"
                 " Sent is 1 when the message's creator_id equals the name of the account directory "
                 "holding the database; it is not a stored flag. Group Type shows Group Message where the "
                 "stored group_type is 1 and 1-to-1 Message where it is 2, which the proto names ROOM and "
                 "HUMAN_DM "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1481-L1487);"
                 " any other value is reported as stored. The proto does not say that a HUMAN_DM has only "
                 "two people. All 7 conversations with value 2 on hc_ios17_2, hickman_ios15, "
                 "iphone11_ios17 and magnet_ios16 had two rows in the members table. So did 5 of the 10 "
                 "conversations with value 1, so two members rows do not tell the types apart. Reaction is"
                 " every emoji the message's reactions column holds and Reaction User ID every user ID "
                 "stored beside one, joined with a comma; for a Live row the Google Chat - Reactions "
                 "artifact gives the time of each, and its notes give the source. The user ID is often not"
                 " stored. The run log names a message whose reactions could not be read. Filename is "
                 "field 10.3 of each entry of the message's annotation column, which the proto names "
                 "upload_metadata "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1327)"
                 " and content_name "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1267)."
                 " Annotation entries that hold neither that field nor call_data are not reported. Where a"
                 " message holds several file names, the names are joined with a comma and Media holds one"
                 " item per file found. Media shows the file of that name in the app container's tmp "
                 "folder when the extraction holds it, so a Filename with a blank Media means no file of "
                 "that name was found there. The container is the GUID-named folder in the database's path"
                 " inside the extraction; where the path holds none, as in an iTunes backup, no attachment"
                 " is looked for and Media is blank. Recovery Method and Recovery Location are filled in "
                 "only on Recovered and Earlier version rows. States are read by scripts/sqlite_wal.py: "
                 "the earlier committed states of the log's current generation (state n is the database "
                 "after the first n committed transactions, state 0 the database file without its log), "
                 "the previous generation's left-over frames, and the frames after the last commit. States"
                 " that cannot be rebuilt exactly are skipped and counted in the run log. Each row is "
                 "shown as the newest committed state holding it stored it, else as the previous "
                 "generation did, else as the frames after the last commit do. Recovery Location gives the"
                 " first and last state the message or the earlier text was read in. It does not show that"
                 " every state between them held it. Every Recovered and Earlier version row on the tested"
                 " images came from committed states of the current generation. The other two paths were "
                 "not exercised on the tested images or by the Google Chat unit tests."),
        "paths": ('*/Documents/user_accounts/*/dynamite.db*',
                  '*/Documents/user_accounts/*/tmp/*'),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "data_views": {
            "conversation": {
                "directionSentValue": 1,
                "conversationDiscriminatorColumn": "Group ID",
                "conversationLabelColumn": "Conversation Name",
                "textColumn": "Message",
                "directionColumn": "Is Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Message Author",
                "mediaColumn": "Media"
            }
        },
        "artifact_icon": "message-circle",
        "sample_data": {
            "hc_ios17_2": "iOS 17.2.1 | 50 rows (3 Deleted, 2 Earlier version)",
            "hickman_ios15": "iOS 15 | 56 rows",
            "iphone11_ios17": "iOS 17.3 | Google Chat 0.390 | 110 rows (4 Deleted, 8 Recovered, 2 Earlier version)",
            "magnet_ios16": "iOS 16.1.1 | Gmail - Email by Google 6.0.221127 | 5 rows",
        }
    },
    "google_chat_reactions": {
        "name": "Google Chat - Reactions",
        "description": "Reactions to Google Chat messages from the topic_messages table of "
                       "dynamite.db, with the time stored for each emoji",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-23",
        "requirements": "blackboxprotobuf",
        "category": "Messaging",
        "notes": ("Which emoji is stored on which message, the time stored with it, and the user ID stored "
                 "beside it when there is one. One row is one emoji on one message, as the reactions "
                 "column of topic_messages holds it. Field 1 of each stored entry holds a message, and "
                 "Reaction, Count, Current User Participated and Reaction Timestamp are read from fields 1"
                 " to 4 of that message. They are named after the Reaction message (emoji, count, "
                 "current_user_participated, create_timestamp) in the reverse-engineered googlechat.proto "
                 "of the purple-googlechat project "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat.proto#L1023-L1028),"
                 " which is not a definition published by Google. That the database stores that message is"
                 " taken from the matching layout. Reaction Timestamp is read as Unix microseconds; the "
                 "proto does not name its unit, and on all 8 rows of the tested images it falls 40 to 539 "
                 "seconds after Message Timestamp, which reads create_time as Unix microseconds as the "
                 "purple-googlechat client does "
                 "(https://github.com/EionRobb/purple-googlechat/blob/ed160654c8f3d57cc88d65fd62ae1fd1e8cda91a/googlechat_events.c#L639)."
                 " Both are shown to the whole second. Where Count is above 1, which of the reactions it "
                 "dates is not established. Reaction User ID is the user ID in field 2 of the entry. That "
                 "position is not in the cited proto; it was read from the data. iphone11_ios17 and "
                 "pixel7a_a14 hold the same reaction with the same time: the ID beside it on the first is "
                 "the pixel7a_a14 account's, and on pixel7a_a14 Current User Participated is Yes. On "
                 "hickman_ios15 and iphone11_ios17, 2 of the 8 rows hold an ID, one on each. Both are "
                 "another user's, and Current User Participated is blank on the first and No on the "
                 "second. That the ID is the person who reacted is not sourced. The ID is often not "
                 "stored, so a blank does not mean that nobody is known to have reacted. Reaction User is "
                 "that ID's name in the users table. A blank Current User Participated means the field is "
                 "not stored. For a custom emoji Reaction is the field the same proto names shortcode "
                 "(lines 163 to 183); none was seen on the tested images, so that path ran only in the "
                 "unit test. No tested message held more than one emoji. The write-ahead log's earlier "
                 "states are not read here, and the Google Chat artifact does not report a reaction that "
                 "changed while the message text did not. On iphone11_ios17 an earlier state held the "
                 "account's own ID beside an emoji on one message. The current state holds the same emoji "
                 "on that message with no ID and a stored time about 0.17 seconds later. A blank Reaction "
                 "User ID does not show that none was ever stored. Account is the name of the folder "
                 "holding the database. Count held 1 on every row of the tested images."),
        "paths": ('*/Documents/user_accounts/*/dynamite.db*',),
        "output_types": "standard",
        "artifact_icon": "smile",
        "sample_data": {
            "hickman_ios15": "iOS 15 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | Google Chat 0.390 | 5 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Gmail - Email by Google 6.0.221127 | 0 rows",
        },
    },
}

import os
from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
import re
import sqlite3
import struct
from io import BytesIO

from scripts.ilapfuncs import (
    artifact_processor,
    open_sqlite_db_readonly,
    check_in_media,
    convert_ts_human_to_utc,
    convert_unix_ts_to_utc,
    does_column_exist_in_db,
    logfunc,
)
from scripts.sqlite_wal import (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED,
                                rows_not_in_current)

_DECODE_ERRORS = (DecodeError, KeyError, ValueError, TypeError, IndexError, AttributeError,
                  struct.error)


GUID_RE = re.compile(
    r"[0-9A-F]{8}-[0-9A-F]{4}-4[0-9A-F]{3}-[89AB][0-9A-F]{3}-[0-9A-F]{12}",
    re.IGNORECASE)


def _container_guid(evidence_path):
    """The app container GUID in a path inside the extraction, or '' when there is none.

    The container as iOS lays it out, .../Application/<GUID>/. Taking the first match
    anywhere in the path meant an output directory or case folder whose name looks like a
    GUID could be picked instead, and the media lookup would then search a directory that
    does not exist and quietly find nothing. The caller passes the path inside the
    extraction, without the examiner's folders, so the fallback cannot take a GUID from
    the output or case folder either: an iTunes backup stages app files under
    .../Application/<bundle id>/, with no GUID in the path at all.
    """
    parts = os.path.normpath(evidence_path).split(os.sep)
    for index in range(len(parts) - 1, 0, -1):
        if GUID_RE.fullmatch(parts[index]) and parts[index - 1] == 'Application':
            return parts[index]
    for part in reversed(parts):
        if GUID_RE.fullmatch(part):
            return part
    return ''


def _attachment_names(annotations):
    """The attachment file names in a decoded annotation field, in stored order.

    The name is read from field 10.3 of each annotation (upload_metadata, content_name; the
    notes cite the source). Annotations without it are skipped.
    """
    if not isinstance(annotations, list):
        annotations = [annotations]
    names = []
    for annotation in annotations:
        attachment = annotation.get('10') if isinstance(annotation, dict) else None
        name = attachment.get('3') if isinstance(attachment, dict) else None
        if isinstance(name, bytes):
            names.append(name.decode('utf-8', 'replace'))
    return names


# The reactions column: field 1 repeats, one entry per emoji. In an entry, field 1 is the
# Reaction message of googlechat.proto (see the notes) and field 2 a message whose field 1 is
# a user ID. Naming the types stops the decoder guessing them value by value.
_REACTIONS_TYPE = {'1': {'type': 'message', 'name': '', 'message_typedef': {
    '1': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'message', 'name': '', 'message_typedef': {
            '1': {'type': 'bytes', 'name': ''},
            '2': {'type': 'message', 'name': '', 'message_typedef': {
                '3': {'type': 'bytes', 'name': ''}}}}},
        '2': {'type': 'int', 'name': ''},
        '3': {'type': 'int', 'name': ''},
        '4': {'type': 'int', 'name': ''}}},
    '2': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'bytes', 'name': ''}}}}}}


# The call a Google Meet entry of the annotation column holds: field 1 repeats, field 16 is
# gsuite_integration_metadata and its field 6 call_data in googlechat.proto (see the notes).
_CALL_TYPE = {'1': {'type': 'message', 'name': '', 'message_typedef': {
    '16': {'type': 'message', 'name': '', 'message_typedef': {
        '6': {'type': 'message', 'name': '', 'message_typedef': {
            '1': {'type': 'message', 'name': '', 'message_typedef': {
                '1': {'type': 'message', 'name': '', 'message_typedef': {
                    '2': {'type': 'bytes', 'name': ''}}}}},
            '2': {'type': 'int', 'name': ''},
            '3': {'type': 'message', 'name': '', 'message_typedef': {
                '1': {'type': 'int', 'name': ''}}}}}}}}}}
_CALL_STATUS = {0: 'CALL_STATUS_UNSPECIFIED', 1: 'CALL_STARTED', 2: 'CALL_MISSED', 3: 'CALL_ENDED'}


def _as_list(value):
    """A decoded field as a list: the decoder returns a list only when the field repeats."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _reactions(blob):
    """[(emoji, count, current user participated, Unix microseconds, [user IDs])] in stored order.

    A field that is not stored comes back as None. Raises one of _DECODE_ERRORS when the value
    is not the message described above.
    """
    if not blob or blob[:3] == b'\xfe\xff\x00':
        return []
    decoded, _types = blackboxprotobuf.decode_message(blob, _REACTIONS_TYPE)
    found = []
    for entry in _as_list(decoded.get('1')):
        reaction = entry.get('1', {})
        emoji = reaction.get('1', {})
        text = emoji.get('1') or emoji.get('2', {}).get('3') or b''
        found.append((text.decode('utf-8', 'replace'), reaction.get('2'), reaction.get('3'),
                      reaction.get('4'),
                      [user['1'].decode('utf-8', 'replace') for user in _as_list(entry.get('2'))
                       if user.get('1')]))
    return found


def _call(blob):
    """(end time, status, meeting link) of the first call in an annotation value, '' where not stored.

    Raises one of _DECODE_ERRORS when the value is not the message described above.
    """
    if not blob or blob[:3] == b'\xfe\xff\x00':
        return '', '', ''
    decoded, _types = blackboxprotobuf.decode_message(blob, _CALL_TYPE)
    for entry in _as_list(decoded.get('1')):
        call = entry.get('16', {}).get('6')
        if call:
            ended = call.get('3', {}).get('1')
            status = call.get('2', '')
            link = call.get('1', {}).get('1', {}).get('2', b'')
            return (convert_unix_ts_to_utc(ended) if ended else '',
                    _CALL_STATUS.get(status, status), link.decode('utf-8', 'replace'))
    return '', '', ''


# topic_messages is unique on (group_id, topic_id, id) (its IDXU_ index); row_id is not the
# message, because a rewritten row takes a new row_id. The message query ends with those three.
_KEY = slice(-3, None)
_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)
_ORIGIN_LIVE = 'Live'
_ORIGIN_DELETED = 'Deleted'
_ORIGIN_RECOVERED = 'Recovered'
_ORIGIN_EARLIER = 'Earlier version'
_METHOD_WAL_STATES = 'WAL committed states'
_METHOD_WAL_UNCOMMITTED = 'WAL uncommitted frames'


def _recovery_location(name, spans):
    """(method, location) for a row read in the states spans names."""
    parts = []
    committed, earlier = spans['committed'], spans['earlier']
    if committed:
        first, last = committed
        if last == 0:
            parts.append(f'{name} without its log, state 0')
        elif first == 0:
            parts.append(f'{name} and {name}-wal, committed states 0 to {last}')
        else:
            states = f'state {first}' if first == last else f'states {first} to {last}'
            parts.append(f'{name}-wal, committed {states}')
    if earlier:
        first, last = earlier
        commits = f'commit {first}' if first == last else f'commits {first} to {last}'
        parts.append(f'{name}-wal, previous log generation, left-over {commits}')
    if not parts:
        return _METHOD_WAL_UNCOMMITTED, f'{name}-wal, frames after the last commit'
    return _METHOD_WAL_STATES, '; '.join(parts)


def _current_texts(db_file):
    """{(group_id, topic_id, id): text_body} for every row topic_messages holds now."""
    db = open_sqlite_db_readonly(db_file)
    try:
        return {tuple(row[:3]): row[3] for row in db.execute(
            'SELECT group_id, topic_id, id, text_body FROM topic_messages')}
    except sqlite3.Error:
        return {}
    finally:
        db.close()


def _rows_in_log(db_file, query, text_index, live_texts):
    """Rows of query that another state in the write-ahead log holds, read through
    scripts/sqlite_wal.py with each state's own joins: a message whose key the current state
    does not hold (Recovered), and a non-empty text of a message whose current text differs
    (Earlier version).

    live_texts maps each key topic_messages holds now to its current text. Returns
    [(row, origin, method, location)], one per Recovered key and one per distinct earlier text,
    each as the newest state holding it stored it (a committed state before the previous log
    generation before the frames after the last commit).
    """
    try:
        _columns, found, wal = rows_not_in_current(str(db_file), query, include=_WAL_KINDS)
    except (sqlite3.Error, OSError) as ex:
        logfunc(f'Google Chat: write-ahead log not read: {ex}')
        return []
    if wal.log:
        logfunc(f'Google Chat: {wal.summary()}')
    entries = {}
    for item in found:
        key = tuple(item.values[_KEY])
        text = item.values[text_index]
        if key in live_texts:
            if not text or text == live_texts[key]:
                continue
            slot, origin = (key, text), _ORIGIN_EARLIER
        else:
            slot, origin = (key,), _ORIGIN_RECOVERED
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = entries.setdefault(slot, {'row': item.values, 'origin': origin, 'rank': rank,
                                          'committed': None, 'earlier': None})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for part, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[part]
                entry[part] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
    name = os.path.basename(str(db_file))
    return [(entry['row'], entry['origin'], *_recovery_location(name, entry))
            for entry in entries.values()]


@artifact_processor
def google_chat(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        ('Edit Time', 'datetime'),
        ('Delete Time', 'datetime'),
        ('Call End Time', 'datetime'),
        'Is Sent',
        'Message Author',
        'Conversation Name',
        'Message',
        ('Media', 'media'),
        'Call Status',
        'Meeting Link',
        'Group Type',
        'Group ID',
        'Message ID',
        'Filename',
        'Reaction',
        'Reaction User ID',
        'Account ID',
        'Record Origin',
        'Recovery Method',
        'Recovery Location',
    )
    data_list = []
    source_path = ''

    for file_found in context.get_files_found():
        file_found = str(file_found)

        if not file_found.endswith('dynamite.db'):
            continue

        source_path = file_found
        evidence_path = context.get_relative_path(file_found)
        guid = _container_guid(evidence_path)
        if not guid:
            logfunc(f'Google Chat: no app container GUID in {evidence_path}; '
                    'attachments cannot be matched for this database')
        account_id = os.path.basename(os.path.dirname(file_found))
        edit_time, delete_time = (
            f'topic_messages.{column}' if does_column_exist_in_db(file_found, 'topic_messages', column)
            else 'NULL' for column in ('edit_time', 'delete_time'))

        query = f'''
        SELECT
            datetime(topic_messages.create_time/1000000,'unixepoch') AS "Message Time",
            CASE
            WHEN group_type=1 THEN "Group Message"
            WHEN group_type=2 THEN "1-to-1 Message"
            ELSE group_type
            END AS "Group Type",
            Groups.name AS "Conversation Name",
            users.name AS "Message Author",
            topic_messages.text_body AS "Message",
            topic_messages.reactions AS "Message Reactions",
            topic_messages.annotation AS "Message Annotation (Possible Attachment Information)",
            CASE
                WHEN topic_messages.creator_id = '{account_id}' THEN 1
                WHEN topic_messages.creator_id = 'tombstone' THEN ''
                ELSE 0
            END is_sent,
            {edit_time},
            {delete_time},
            topic_messages.group_id,
            topic_messages.topic_id,
            topic_messages.id
        FROM
        topic_messages
        LEFT JOIN users ON users.user_id=topic_messages.creator_id
        LEFT JOIN Groups ON Groups.group_id=topic_messages.group_id
        ORDER BY "Message Time" ASC
        '''
        db = open_sqlite_db_readonly(file_found)
        live = db.execute(query).fetchall()
        db.close()
        records = [(row, _ORIGIN_DELETED if row[9] else _ORIGIN_LIVE, '', '') for row in live]
        records.extend(_rows_in_log(file_found, query, 4, _current_texts(file_found)))

        for row, origin, method, location in records:
            media_ref_id = ''
            try:
                reactions = _reactions(row[5])
            except _DECODE_ERRORS as ex:
                logfunc(f'Google Chat: could not decode reactions for message '
                        f'{row[12]}: {ex}')
                reactions = []
            reaction = ', '.join(emoji for emoji, *_ in reactions)
            reactionuser = ', '.join(user for *_, users in reactions for user in users)

            try:
                call_ended, call_status, meeting_link = _call(row[6])
            except _DECODE_ERRORS as ex:
                logfunc(f'Google Chat: could not decode a call for message {row[12]}: {ex}')
                call_ended = call_status = meeting_link = ''

            protobufmedia = row[6]
            checkforempty = BytesIO(protobufmedia)
            check = checkforempty.read(3)

            if check == b'\xfe\xff\x00':
                mediafilename = ''
            else:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(protobufmedia)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Google Chat: could not decode media reference for message '
                            f'{row[12]}: {ex}')
                    protostuff = {'1': {}}
                # Field 1 holds one annotation, or a list of them when there are several.
                # Each list entry is read the same way as a single annotation. A list used to
                # be labelled 'Group List', with every string in it put in the Media column,
                # where nothing could show it, and an attachment in it was never looked for.
                names = _attachment_names(protostuff.get('1'))
                mediafilename = ', '.join(names)
                media_refs = []
                for name in names:
                    pattern_name = re.sub(r'([*?[])', r'[\1]', name)
                    attachment = guid and context.get_seeker().search(
                        f'*/{guid}/tmp/{pattern_name}', return_on_first_hit=True)
                    media_ref = check_in_media(attachment, name=name) if attachment else None
                    if media_ref:
                        media_refs.append(media_ref)
                if len(media_refs) == 1:
                    media_ref_id = media_refs[0]
                elif media_refs:
                    media_ref_id = media_refs

            timestamp = convert_ts_human_to_utc(row[0]) if row[0] else row[0]

            data_list.append((
                timestamp,
                *(convert_unix_ts_to_utc(value // 1_000_000) if value else ''
                  for value in row[8:10]),
                call_ended,
                row[7],
                row[3],
                row[2],
                row[4],
                media_ref_id,
                call_status,
                meeting_link,
                row[1],
                row[10],
                row[12],
                mediafilename,
                reaction,
                reactionuser,
                account_id,
                origin,
                method,
                location,
            ))

        break

    return data_headers, data_list, source_path


@artifact_processor
def google_chat_reactions(context):
    data_headers = (
        ('Reaction Timestamp', 'datetime'),
        ('Message Timestamp', 'datetime'),
        'Reaction',
        'Reaction User',
        'Reaction User ID',
        'Current User Participated',
        'Count',
        'Message Author',
        'Message',
        'Conversation Name',
        'Group ID',
        'Message ID',
        'Account',
    )
    data_list = []
    sources = []

    for db_file in sorted(str(path) for path in context.get_files_found()
                          if str(path).endswith('dynamite.db')):
        db = open_sqlite_db_readonly(db_file)
        if db is None:
            continue
        try:
            records = db.execute('''
        SELECT topic_messages.reactions, topic_messages.create_time, creator.name,
               topic_messages.text_body, Groups.name, topic_messages.group_id,
               topic_messages.id
        FROM topic_messages
        LEFT JOIN Groups ON Groups.group_id = topic_messages.group_id
        LEFT JOIN users AS creator ON creator.user_id = topic_messages.creator_id
        ORDER BY topic_messages.create_time
        ''').fetchall()
            names = dict(db.execute('SELECT user_id, name FROM users'))
        except sqlite3.Error as ex:
            logfunc(f'Google Chat: reactions not read from {context.get_relative_path(db_file)}: {ex}')
            continue
        finally:
            db.close()
        sources.append(db_file)
        account = os.path.basename(os.path.dirname(db_file))
        for blob, sent, author, text, group_name, group_id, message_id in records:
            try:
                found = _reactions(blob)
            except _DECODE_ERRORS as ex:
                logfunc(f'Google Chat: could not decode reactions for message {message_id}: {ex}')
                continue
            for emoji, count, participated, reacted, users in found:
                data_list.append((
                    convert_unix_ts_to_utc(reacted // 1_000_000) if reacted else '',
                    convert_unix_ts_to_utc(sent // 1_000_000) if sent else '',
                    emoji,
                    ', '.join(names.get(user) or '' for user in users),
                    ', '.join(users),
                    '' if participated is None else 'Yes' if participated else 'No',
                    '' if count is None else count,
                    author,
                    text,
                    group_name,
                    group_id,
                    message_id,
                    account,
                ))

    return data_headers, data_list, '\n'.join(sources)
