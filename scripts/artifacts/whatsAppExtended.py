"""WhatsApp iOS add-on artifacts: message reactions, channel reaction tallies,
group events and group membership changes from ChatStorage.sqlite.

Reactions on iOS are not stored in their own table. They live inside the
ZWAMESSAGEINFO.ZRECEIPTINFO protobuf blob (one row per message, linked from
ZWAMESSAGE.ZMESSAGEINFO). Field meanings here were established by decoding
every populated blob across 13 test images (iOS 12.4 through iOS 26) and
cross-checking the decoded values against the columns beside them; see each
artifact's notes and sample_data.

This is the iOS counterpart of ALEAPP's whatsAppExtended.py (PR #1118). The
Android feature map came from WAInsight by Akhil Dara
(https://github.com/akhil-dara/WAInsight, MIT); WAInsight has no iOS support,
so the structures here were derived from the test images directly.
"""

__artifacts_v2__ = {
    "whatsAppReactions": {
        "name": "WhatsApp - Message Reactions",
        "description": "WhatsApp emoji reactions decoded from the ZRECEIPTINFO blob (ChatStorage.sqlite)",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reactions are stored inside ZWAMESSAGEINFO.ZRECEIPTINFO, a protobuf blob. Two record "
                 "shapes were observed under field 7 across the tested images. No source that documents "
                 "this blob was found, so the fields are reported as stored and the Record Shape column "
                 "states which shape each row came from. Shape one (field 7.1) carries a key id, a JID, "
                 "the emoji, and a millisecond timestamp. The JID is reported in the JID (field 7.1) "
                 "column; whose JID it is has not been established. Measured on the 12 shape one rows of "
                 "abe_ios16, dexter_ios18, hc_ios18_7, hc_ios26, iphone11_ios17 and otto_ios17: on the 8 "
                 "rows whose message is outgoing in a one to one chat the JID equals the Chat JID, and on "
                 "the 4 rows whose message is incoming in a group chat it ends in @lid and equals neither "
                 "the Chat JID nor the message's ZFROMJID. Shape two (field 7.2) carries a key id, the "
                 "emoji, and a millisecond timestamp but no JID, so the JID (field 7.1) column is empty "
                 "there and which party reacted is not established for that shape; all 25 shape two rows "
                 "on those six images sit on incoming messages. The Key ID (as stored) column holds the "
                 "key id of the field 7 entry; on all 37 rows of those six images it differs from the "
                 "ZSTANZAID of the message the blob is linked to. The row counted on hickman_ios15 was "
                 "not part of these measurements. Decoded with the bundled blackboxprotobuf. A blob the "
                 "decoder cannot read produces no row and one line in the run log naming the "
                 "ZWAMESSAGEINFO row; none of the 215 populated blobs on those six images failed to "
                 "decode. Message Direction is Outgoing where the linked message's ZISFROMME is 1, "
                 "Incoming where it is 0, and blank where no message row is linked to the blob or "
                 "ZISFROMME holds another value; every populated blob on those six images had a linked "
                 "message. Message is the linked message's ZTEXT. On a row of ZMESSAGETYPE 19 with no ZTEXT it is field 24 -> 1, field 6 of the "
                 "ZWAMEDIAITEM.ZMETADATA of the media item the message points to, decoded by the reader WhatsApp - "
                 "Messages uses. That field held the template body on a private sample and has no vendor source. No "
                 "reaction on those six images needed it. Buttons are not shown here. Every ChatStorage.sqlite found under an app group container that has the "
                 "ZWAMESSAGE table is read, except one under a container's Message folder, which this "
                 "artifact skips (no test image holds one). So where WhatsApp and WhatsApp Business each "
                 "keep one in their own app group container, both are read. Before 2026-12-20 only the "
                 "first one found was read. App Group ID is the MCMMetadataIdentifier of the metadata "
                 "plist in the app group container the database is in or, where that gives none, the "
                 "container folder's name if it starts with group. and is not a UUID, as WhatsApp - "
                 "Messages reads it. The folder name was not needed on any test image. It is blank where "
                 "neither is found. No test image here holds both apps, so reading two is exercised by "
                 "constructed input only.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
                  '*/mobile/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "thumb-up",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | WhatsApp Messenger 23.11.80 | 3 rows",
            "ctf2020_ios12": "iOS 12.4 | net.whatsapp.WhatsApp | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 9 rows",
            "felix23_ios16": "iOS 16.5 | WhatsApp Messenger 23.12.76 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | WhatsApp Messenger 23.8.78 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 0 rows",
            "hickman_ios14": "iOS 14.3 | WhatsApp Messenger 2.21.20 | 0 rows",
            "hickman_ios15": "iOS 15 | 1 row",
            "iphone11_ios17": "iOS 17.3 | WhatsApp Messenger 24.15.1 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 21 rows",
        },
    },
    "whatsAppChannelReactionTallies": {
        "name": "WhatsApp - Channel Reaction Tallies",
        "description": "Emoji and count pairs from field 7.3 of the ZRECEIPTINFO blob "
                       "(ChatStorage.sqlite), reported as stored",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Field 7.3 of the ZWAMESSAGEINFO.ZRECEIPTINFO protobuf holds repeated (emoji, count) "
                 "pairs. Every such pair is reported, whatever the chat. Only one tested image held any "
                 "(iOS 17.5.1); there all 1,324 rows are on messages in @newsletter chats and 58 counts "
                 "are 1,000 or more, consistent with channel-wide totals rather than per-contact "
                 "reactions; that reading is an observation from the tested data, not a documented "
                 "meaning. One row per emoji per message, count reported as stored. Message is the linked message's "
                 "ZTEXT. On a row of ZMESSAGETYPE 19 with no ZTEXT it is field 24 -> 1, field 6 of the "
                 "ZWAMEDIAITEM.ZMETADATA of the media item the message points to, decoded by the reader WhatsApp - "
                 "Messages uses. That field held the template body on a private sample and has no vendor source. No "
                 "tally on that image needed it. Buttons are not shown here. A blob the decoder "
                 "cannot read produces no row and one line in the run log. Every ChatStorage.sqlite found "
                 "under an app group container that has the ZWAMESSAGE table is read, except one under a "
                 "container's Message folder, which this artifact skips (no test image holds one). So "
                 "where WhatsApp and WhatsApp Business each keep one in their own app group container, "
                 "both are read. Before 2026-12-20 only the first one found was read. App Group ID is the "
                 "MCMMetadataIdentifier of the metadata plist in the app group container the database is "
                 "in or, where that gives none, the container folder's name if it starts with group. and "
                 "is not a UUID, as WhatsApp - Messages reads it. The folder name was not needed on any "
                 "test image. It is blank where neither is found. No test image here holds both apps, so "
                 "reading two is exercised by constructed input only.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
                  '*/mobile/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "chart-bar",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | WhatsApp Messenger 23.11.80 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | net.whatsapp.WhatsApp | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 0 rows",
            "felix23_ios16": "iOS 16.5 | WhatsApp Messenger 23.12.76 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | WhatsApp Messenger 23.8.78 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 0 rows",
            "hickman_ios14": "iOS 14.3 | WhatsApp Messenger 2.21.20 | 0 rows",
            "hickman_ios15": "iOS 15 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | WhatsApp Messenger 24.15.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1324 rows",
        },
    },
    "whatsAppGroupEvents": {
        "name": "WhatsApp - Group Events",
        "description": "WhatsApp message rows whose ZGROUPEVENTTYPE is non-zero (ChatStorage.sqlite ZWAMESSAGE)",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows in ZWAMESSAGE whose ZGROUPEVENTTYPE is set and non-zero. The value is an integer, "
                 "reported as stored; no lookup table for it is cited. System Event is filled for the two "
                 "combinations of ZMESSAGETYPE and ZGROUPEVENTTYPE that WhatsApp - Messages names, from "
                 "the same list of labels in the code: 10 with 2 reads End-to-end encryption notice, the "
                 "event another tool showed for such rows on a private sample, and 10 with 121 reads "
                 "Message scheduled (observed), seen on a private sample when a message was scheduled on "
                 "the device. There is no vendor source for either. System Event is blank on every other "
                 "row; on such rows of ZMESSAGETYPE 10 or 28, WhatsApp - Messages shows the two stored "
                 "values in its System Event column instead, so the two columns differ there. Text is "
                 "ZTEXT as stored where present. On a row of ZMESSAGETYPE 19 with no ZTEXT it is field 24 -> 1, field 6 of the "
                 "ZWAMEDIAITEM.ZMETADATA of the media item the message points to, decoded by the reader WhatsApp - "
                 "Messages uses. That field held the template body on a private sample and has no vendor source. One "
                 "row each on abe_ios16, fsfull002_ios17 and otto_ios17 and 2 rows on hill_iphone15pro_ios26 took Text "
                 "this way, all with ZGROUPEVENTTYPE 2. Buttons stored on those rows are not shown here; WhatsApp - "
                 "Messages shows them. Every ChatStorage.sqlite found under an "
                 "app group container that has the ZWAMESSAGE table is read, except one under a "
                 "container's Message folder, which this artifact skips (no test image holds one). So "
                 "where WhatsApp and WhatsApp Business each keep one in their own app group container, "
                 "both are read. Before 2026-12-20 only the first one found was read. App Group ID is the "
                 "MCMMetadataIdentifier of the metadata plist in the app group container the database is "
                 "in or, where that gives none, the container folder's name if it starts with group. and "
                 "is not a UUID, as WhatsApp - Messages reads it. The folder name was not needed on any "
                 "test image. It is blank where neither is found. No test image here holds both apps, so "
                 "reading two is exercised by constructed input only.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
                  '*/mobile/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | WhatsApp Messenger 23.11.80 | 42 rows",
            "ctf2020_ios12": "iOS 12.4 | net.whatsapp.WhatsApp | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 46 rows",
            "felix23_ios16": "iOS 16.5 | WhatsApp Messenger 23.12.76 | 6 rows",
            "felix_ios17": "iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | WhatsApp Messenger 23.8.78 | 25 rows",
            "hc_ios18_7": "iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 13 rows",
            "hc_ios26": "iOS 26.5.2 | 13 rows",
            "hickman_ios13": "iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 5 rows",
            "hickman_ios14": "iOS 14.3 | WhatsApp Messenger 2.21.20 | 11 rows",
            "hickman_ios15": "iOS 15 | 21 rows",
            "iphone11_ios17": "iOS 17.3 | WhatsApp Messenger 24.15.1 | 33 rows",
            "otto_ios17": "iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1684 rows",
        },
    },
    "whatsAppGroupMembershipChanges": {
        "name": "WhatsApp - Group Membership Changes",
        "description": "WhatsApp group membership change log (ChatStorage.sqlite ZWAGROUPMEMBERSCHANGE)",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per entry in ZWAGROUPMEMBERSCHANGE: change timestamp, an integer change type "
                 "(no lookup table in the database; reported as stored), the group JID and the affected "
                 "member JIDs as stored. Of the 13 tested images only one (iOS 17.5.1) had rows. Every "
                 "ChatStorage.sqlite found under an app group container that has the ZWAMESSAGE table is "
                 "read, except one under a container's Message folder, which this artifact skips (no test "
                 "image holds one). So where WhatsApp and WhatsApp Business each keep one in their own "
                 "app group container, both are read. Before 2026-12-20 only the first one found was "
                 "read. App Group ID is the MCMMetadataIdentifier of the metadata plist in the app group "
                 "container the database is in or, where that gives none, the container folder's name if "
                 "it starts with group. and is not a UUID, as WhatsApp - Messages reads it. The folder "
                 "name was not needed on any test image. It is blank where neither is found. No test "
                 "image here holds both apps, so reading two is exercised by constructed input only.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
                  '*/mobile/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | WhatsApp Messenger 23.11.80 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | net.whatsapp.WhatsApp | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 0 rows",
            "felix23_ios16": "iOS 16.5 | WhatsApp Messenger 23.12.76 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | WhatsApp Messenger 23.8.78 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 0 rows",
            "hickman_ios14": "iOS 14.3 | WhatsApp Messenger 2.21.20 | 0 rows",
            "hickman_ios15": "iOS 15 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | WhatsApp Messenger 24.15.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1856 rows",
        },
    },
}

import datetime
import os
import re

from scripts import blackboxprotobuf
from scripts.ilapfuncs import (artifact_processor,
                               convert_cocoa_core_data_ts_to_utc,
                               does_table_exist_in_db, get_plist_file_content,
                               get_sqlite_db_records, logfunc)
from scripts.whatsapp_template import template_bodies


# System Event labels of WhatsApp - Messages and WhatsApp - Group Events, keyed by
# (ZMESSAGETYPE, ZGROUPEVENTTYPE). The 10/2 label is the one another tool showed for the
# same rows (matched by ZSTANZAID) on a private sample. No vendor source.
_SYSTEM_EVENTS = {(10, 2): 'End-to-end encryption notice',
                  # one row per message scheduled on the device, at the time it was written, in
                  # testing (see _SCHEDULED_FIELD in whatsApp.py); also left by one deleted before
                  # it was due
                  (10, 121): 'Message scheduled (observed)'}


_MCM_PLIST = '.com.apple.mobile_container_manager.metadata.plist'
_UUID_NAME = re.compile(r'^[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$')
# the app group container folder a file sits in, in a path within the evidence
_CONTAINER = re.compile(r'((?:.*?/)?Containers/Shared/AppGroup/[^/]+)/')


def _norm(path):
    """A path compared by its parts: '/' and '\\' read alike, '.' segments dropped, case kept, as an
    iOS file system tells two names apart by case."""
    return os.path.normpath(str(path)).replace('\\', '/')


def _evidence_path(context, path):
    """The path of a file within the evidence, with '/'. The folders of the run are not in it, so a
    folder of the examiner's named like an app group container is never taken for one."""
    return _norm(context.get_relative_path(str(path)))


def _container(context, path):
    """The app group container folder a file sits in (the folder right under AppGroup, which the file may
    sit further below), as a path within the evidence; '' where it is in none."""
    match = _CONTAINER.match(_evidence_path(context, path))
    return match.group(1) if match else ''


def _database_container(context, chat_db):
    """_container of a ChatStorage.sqlite, or its own folder where its path within the evidence has no
    AppGroup folder, as when the input is that folder itself, so its messages are still read."""
    return _container(context, chat_db) or os.path.dirname(_evidence_path(context, chat_db))


def _app_group(context, files_found, container):
    """(identifier, source) of the app group container. The identifier is MCMMetadataIdentifier
    of the container's metadata plist, which is then the source. Where that gives none, a container
    folder name that starts with 'group.' and is not a UUID is taken, with no source of its own: an
    iTunes backup names the folder by its app group (from the AppDomainGroup domain), while a full file
    system names it by UUID. ('', '') where neither is found."""
    plist = next((f for f in files_found if os.path.basename(f) == _MCM_PLIST
                  and _evidence_path(context, f) == _norm(os.path.join(container, _MCM_PLIST))), '')
    if plist:
        content = get_plist_file_content(plist)
        identifier = content.get('MCMMetadataIdentifier') if isinstance(content, dict) else None
        if isinstance(identifier, str) and identifier:
            return identifier, plist
    folder = os.path.basename(container)
    if folder.startswith('group.') and not _UUID_NAME.match(folder):
        return folder, ''
    return '', ''


def _beside(files_found, path, name):
    """The file called name found in path's own folder (its app group container), else ''."""
    if not path:
        return ''
    folder = os.path.dirname(str(path))
    return next((str(f) for f in files_found
                 if os.path.basename(str(f)) == name and os.path.dirname(str(f)) == folder), '')


def _stores(context, files_found, name, table):
    """Every database called name, sorted by path. A file of that name in a container's Message folder
    (a received document) or without the table (another app) is not read."""
    return sorted(f for f in files_found if os.path.basename(f) == name
                  and not _evidence_path(context, f).startswith(f'{_database_container(context, f)}/Message/')
                  and does_table_exist_in_db(f, table))


def _each_store(context, name, table):
    """(database, app group identifier, sources) of every database of _stores: the database is a source,
    and the metadata plist where it gave the identifier."""
    files_found = [str(f) for f in context.get_files_found()]
    for database in _stores(context, files_found, name, table):
        app_group, plist = _app_group(context, files_found, _database_container(context, database))
        yield database, app_group, [database, plist] if plist else [database]


def _source_paths(sources):
    """The sources of every database, each once, as the artifact's source path."""
    return '\n'.join(dict.fromkeys(sources))


def _entries(value):
    """A repeated protobuf field decodes as a list only when it has more than
    one entry; normalize to a list."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    return '' if value is None else str(value)


def _ts_ms(value):
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000,
                                               tz=datetime.timezone.utc)
    except (TypeError, ValueError, OSError, OverflowError):
        return ''


_INFO_QUERY = '''
SELECT i.Z_PK, i.ZRECEIPTINFO, m.Z_PK AS MESSAGE_PK, m.ZISFROMME, m.ZTEXT, m.ZFROMJID, m.ZTOJID,
       m.ZMESSAGEDATE, cs.ZCONTACTJID, cs.ZPARTNERNAME
FROM ZWAMESSAGEINFO i
LEFT JOIN ZWAMESSAGE m ON m.ZMESSAGEINFO = i.Z_PK
LEFT JOIN ZWACHATSESSION cs ON cs.Z_PK = m.ZCHATSESSION
'''


def _iter_field7(source_path):
    """Yield (subrecord dict, parent-row record) for every field-7 entry in
    every populated ZRECEIPTINFO blob."""
    for record in get_sqlite_db_records(source_path, _INFO_QUERY):
        blob = record['ZRECEIPTINFO']
        if not blob:
            continue
        try:
            decoded, _ = blackboxprotobuf.decode_message(blob)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            # blackboxprotobuf raises library-internal types; an undecodable
            # blob produces no row and is named in the run log
            logfunc(f'WhatsApp ZRECEIPTINFO blob of ZWAMESSAGEINFO row '
                    f'{record["Z_PK"]} could not be decoded '
                    f'({type(ex).__name__}); no row reported for it')
            continue
        for sub in _entries(decoded.get('7')):
            if isinstance(sub, dict):
                yield sub, record


@artifact_processor
def whatsAppReactions(context):
    data_list = []
    sources = []
    for source_path, app_group, used in _each_store(context, 'ChatStorage.sqlite', 'ZWAMESSAGE'):
        sources.extend(used)
        templates = template_bodies(source_path)
        for sub, record in _iter_field7(source_path):
            direction = {1: 'Outgoing', 0: 'Incoming'}.get(record['ZISFROMME'], '')
            common = (record['ZCONTACTJID'], record['ZPARTNERNAME'], direction,
                      convert_cocoa_core_data_ts_to_utc(record['ZMESSAGEDATE']),
                      record['ZTEXT'] or templates.get(record['MESSAGE_PK'], record['ZTEXT']))
            for entry in _entries(sub.get('1')):
                if not isinstance(entry, dict):
                    continue
                data_list.append((_ts_ms(entry.get('4')), _text(entry.get('3')),
                                  _text(entry.get('2')), 'field 7.1',
                                  *common, _text(entry.get('1')), app_group))
            for entry in _entries(sub.get('2')):
                if not isinstance(entry, dict):
                    continue
                data_list.append((_ts_ms(entry.get('3')), _text(entry.get('2')),
                                  '', 'field 7.2',
                                  *common, _text(entry.get('1')), app_group))

    data_headers = (('Reaction Timestamp', 'datetime'), 'Reaction', 'JID (field 7.1)',
                    'Record Shape', 'Chat JID', 'Chat Name',
                    'Message Direction', ('Message Timestamp', 'datetime'),
                    'Message', 'Key ID (as stored)', 'App Group ID')
    return data_headers, data_list, _source_paths(sources)


@artifact_processor
def whatsAppChannelReactionTallies(context):
    data_list = []
    sources = []
    for source_path, app_group, used in _each_store(context, 'ChatStorage.sqlite', 'ZWAMESSAGE'):
        sources.extend(used)
        templates = template_bodies(source_path)
        for sub, record in _iter_field7(source_path):
            for group in _entries(sub.get('3')):
                if not isinstance(group, dict):
                    continue
                for entry in _entries(group.get('1')):
                    if not isinstance(entry, dict):
                        continue
                    data_list.append((
                        convert_cocoa_core_data_ts_to_utc(record['ZMESSAGEDATE']),
                        _text(entry.get('1')), entry.get('2'),
                        record['ZCONTACTJID'], record['ZPARTNERNAME'],
                        record['ZTEXT'] or templates.get(record['MESSAGE_PK'], record['ZTEXT']), app_group))

    data_headers = (('Message Timestamp', 'datetime'), 'Reaction',
                    'Count (as stored)', 'Chat JID', 'Chat Name', 'Message',
                    'App Group ID')
    return data_headers, data_list, _source_paths(sources)


@artifact_processor
def whatsAppGroupEvents(context):
    data_list = []
    sources = []
    for source_path, app_group, used in _each_store(context, 'ChatStorage.sqlite', 'ZWAMESSAGE'):
        sources.extend(used)
        query = '''
        SELECT m.Z_PK, m.ZMESSAGEDATE, m.ZGROUPEVENTTYPE, m.ZMESSAGETYPE, m.ZTEXT,
               m.ZFROMJID, cs.ZCONTACTJID, cs.ZPARTNERNAME
        FROM ZWAMESSAGE m
        LEFT JOIN ZWACHATSESSION cs ON cs.Z_PK = m.ZCHATSESSION
        WHERE m.ZGROUPEVENTTYPE IS NOT NULL AND m.ZGROUPEVENTTYPE != 0
        ORDER BY m.ZMESSAGEDATE, m.rowid, cs.rowid
        '''
        templates = template_bodies(source_path)
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(record['ZMESSAGEDATE']),
                record['ZGROUPEVENTTYPE'], record['ZMESSAGETYPE'],
                _SYSTEM_EVENTS.get((record['ZMESSAGETYPE'], record['ZGROUPEVENTTYPE']), ''),
                record['ZTEXT'] or templates.get(record['Z_PK'], record['ZTEXT']), record['ZFROMJID'],
                record['ZCONTACTJID'], record['ZPARTNERNAME'], app_group))

    data_headers = (('Event Timestamp', 'datetime'),
                    'Group Event Type (as stored)', 'Message Type (as stored)',
                    'System Event', 'Text', 'From JID', 'Chat JID', 'Chat Name',
                    'App Group ID')
    return data_headers, data_list, _source_paths(sources)


@artifact_processor
def whatsAppGroupMembershipChanges(context):
    data_list = []
    sources = []
    for source_path, app_group, used in _each_store(context, 'ChatStorage.sqlite', 'ZWAMESSAGE'):
        sources.extend(used)
        query = '''
        SELECT ZCHANGEDATE, ZCHANGETYPE, ZGROUPJID, ZMEMBERJIDS
        FROM ZWAGROUPMEMBERSCHANGE
        ORDER BY ZCHANGEDATE, ZWAGROUPMEMBERSCHANGE.rowid
        '''
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(record['ZCHANGEDATE']),
                record['ZCHANGETYPE'], record['ZGROUPJID'],
                record['ZMEMBERJIDS'], app_group))

    data_headers = (('Change Timestamp', 'datetime'),
                    'Change Type (as stored)', 'Group JID', 'Member JIDs', 'App Group ID')
    return data_headers, data_list, _source_paths(sources)
