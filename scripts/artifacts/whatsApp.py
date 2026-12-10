__artifacts_v2__ = {
    'whatsAppCallHistory': {
        'name': 'WhatsApp - Call History',
        'description': 'Extract call history from WhatsApp',
        'author': '@Vinceckert',
        'creation_date': '2024-05-31',
        'last_update_date': '2026-09-11',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "The ZOUTCOME values 0, 1 and 4 are labelled Ended, Missed and Rejected; that "
                 "mapping has no vendor source and no recorded count, and unrecognized values are "
                 "reported as stored. Incoming (as stored), Video Call, Missed and Missed Reason "
                 "come from the ZWAAGGREGATECALLEVENT row this call belongs to, joined on the "
                 "call's own Z1CALLEVENTS, which the artifact also reports as Aggregate Event ID. "
                 "That row is per group of calls rather than per call: 2 aggregates across the "
                 "tested images covered more than one call, so where two rows share an Aggregate "
                 "Event ID those four columns describe the group and not the individual call. "
                 "Video Call and Missed are the ZVIDEO and ZMISSED booleans rendered Yes and No; "
                 "across the 20 rows of the 5 tested images that hold any, Video Call was Yes on "
                 "12 and Missed was Yes on 4. Missed Reason is reported as stored: the only value "
                 "held is 1, and nothing available defines it. Incoming (as stored) is the app's "
                 "own ZINCOMING flag and Direction beside it is set by this module: Incoming when "
                 "the stored group call creator JID equals the row's participant JID, Outgoing "
                 "when both are present and differ, blank where no creator is stored, and the "
                 "stored creator value where the participant JID is absent. So the two are "
                 "independent readings of the same thing: they agreed on all 16 rows where both "
                 "are present and disagreed on none. On the iOS 14.3 image Direction is blank on "
                 "every row because that release has no group call creator column, and the stored "
                 "flag fills in there. Bytes Sent and Bytes Received are the call's own byte "
                 "counts. Call ID is the call's ZCALLIDSTRING and was present on 14 of the 20 "
                 "rows; the column is absent from the database on the iOS 17.1 and 14.3 images. "
                 "Group JID held no value on any row of any tested image; the column is kept "
                 "because the database declares it. The file also holds ZWAJOINABLECALLEVENT, "
                 "present and empty on every tested image, and ZWAUPCOMINGCALLEVENT, present and "
                 "empty on all but the iOS 14.3 image, which does not have it; neither is read. "
                 "Ending Timestamp is the start plus the stored duration, so it equals Starting "
                 "Timestamp on a call of no duration: 7 of the 20 rows have a duration of "
                 "00:00:00 and those are exactly the rows where the two timestamps are equal, and "
                 "exactly the rows whose Disconnected cause reads Missed. Contact Fullname and "
                 "Phone Number come from the separate address book database and were filled on 12 "
                 "of the 20 rows, blank where the participant has no entry there. Contact ID is "
                 "the ZJIDSTRING of a participant record paired with the call where the call's "
                 "Z1CALLEVENTS equals the participant's Z1PARTICIPANTS. Which records those two "
                 "keys point at was not read from the Core Data model, so where one aggregate "
                 "covers more than one call a row is not shown to be one call with one party. The "
                 "same value can repeat across rows: it held a single value on the 2 rows of the "
                 "iOS 17.1 image and on the 4 rows of the iOS 14.3 image.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/CallHistory.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',
        ),
        'output_types': 'standard',
        'artifact_icon': 'user',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 1 row',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 0 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 2 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 8 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 5 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 0 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 0 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 0 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 4 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
        },
    },
    'whatsAppMessages': {
        'name': 'WhatsApp - Messages',
        'description': 'Extract WhatsApp messages',
        'author': '@AlexisBrignoni, Codex, @G33KF, Claude',
        'creation_date': '2021-03-26',
        'last_update_date': '2026-12-07',
        'requirements': '',
        'category': 'Messaging',
        'notes': "Metadata Field 17, Metadata Field 21 and field 5 (see Quoted Message below) are read "
                 "off the ZMETADATA protobuf wire "
                 "format by a reader that decodes those fields and skips every other field by the "
                 "length its wire type gives, so a blob it cannot walk yields what was read before that "
                 "point and does not stop the artifact. A ZMETADATA value stored as text or a number, "
                 "which SQLite permits, yields blank Metadata columns for that row; no tested image "
                 "holds one, so that branch is exercised by constructed input. Field 17 is taken as a "
                 "varint and Fields 21 and 5 as UTF-8 strings; the forward count and forwarder labels are "
                 "observed and have no vendor source. On 9 of the tested images, 1,354 media item rows "
                 "carry a metadata blob; Field 17 was present on 2 of them, both on the iOS 17.5.1 "
                 "image, and Field 21 on none of them, so the forwarder column is exercised by "
                 "constructed input and not by any tested image. Its ContactsV2 lookup is not exercised. "
                 "Where Field 21 is present, the ContactsV2 address book is read once per run and the "
                 "matching contact's full name and phone number are shown beside the ID. Coordinates are "
                 "emitted only for rows whose ZMESSAGETYPE is 5; the ZMESSAGETYPE value mapping is not "
                 "sourced. Local User or Chat Name is the literal Local User where ZISFROMME is 1 and "
                 "otherwise the chat's ZPARTNERNAME, the same value shown as Chat Name, so on an "
                 "Incoming row of a group chat it is the name of the chat and not the member who sent "
                 "the message. From ID is the stored ZFROMJID, including NULL. On the tested images From "
                 "ID on an Incoming row of a group chat was a JID ending in @g.us. It equalled Chat ID "
                 "on 1,445 of 1,454 such rows and was a different @g.us JID on 9 rows of otto_ios17. "
                 "Sender ID is the ZMEMBERJID of the ZWAGROUPMEMBER row whose Z_PK equals the message's "
                 "ZGROUPMEMBER, and From ID where there is no such row or it holds no JID. That join was "
                 "not read from the Core Data model. On all 1,416 linked rows of the tested images the "
                 "member row's ZCHATSESSION equals the message's. That the linked member is the sender "
                 "has no vendor source. On the tested images every linked row is Incoming and in a group "
                 "chat. Sender ID is the conversation view's sender column. On otto_ios17 1,414 of the "
                 "1,440 Incoming rows of its 11 group chats point to a member, all with a JID ending in "
                 "@s.whatsapp.net, and on abe_ios16 2 of 4 do. None of the 10 Incoming group rows on "
                 "iphone11_ios17 points to a member, so Sender ID shows the group's JID there. Sender ID "
                 "and From ID are identical on all rows of dexter_ios18, felix23_ios16, felix_ios17, "
                 "fsfull002_ios17, hc_ios18_7, hickman_ios13, hickman_ios14 and iphone11_ios17, where "
                 "ZGROUPMEMBER is NULL on every message. Group Sender Push Name is the ZPUSHNAME stored "
                 "for the member's JID in ZWAPROFILEPUSHNAME, and Group Sender Address Book Name is the "
                 "ContactsV2 ZFULLNAME whose ZWHATSAPPID equals that JID. Where several contacts share "
                 "that ID the first one read is used. On the tested images that did not change a value. "
                 "Whose names these are is not established. On otto_ios17 Group Sender Push Name had a "
                 "value on 1,381 rows and Group Sender Address Book Name on 4, and on abe_ios16 both had "
                 "a value on 2 rows. Group Sender Push Name and Group Sender Address Book Name have no "
                 "value on any row of the other images. A member JID ending in @lid would be shown as "
                 "stored, without resolving it (see WhatsApp - LID Phone Numbers), and none occurred as "
                 "a sender on the tested images. Apart from the Sender ID fallback to From ID and the "
                 "Local User literal described above, no name or ownership is inferred. Direction is "
                 "Outgoing where ZISFROMME is 1 and Incoming for every other value; on otto_ios17 and "
                 "dexter_ios18 ZISFROMME held only 0 or 1. "
                 "Message Type (as stored) is ZMESSAGETYPE; no source for its values is cited here. Local "
                 "Path To Media is ZMEDIALOCALPATH as stored, written whether or not the file was found in "
                 "the extraction, so a message whose attachment is missing still names it. Call ID is the "
                 "message's ZSTANZAID where it equals the ZCALLIDSTRING of a call in WhatsApp's "
                 "CallHistory.sqlite. Call Result reads that call as Outgoing or Incoming (the message's "
                 "ZISFROMME), voice or video call (ZVIDEO of the call's ZWAAGGREGATECALLEVENT row, which "
                 "may cover more than one call), its ZOUTCOME and its duration. ZOUTCOME 1 is labelled Not "
                 "answered on an outgoing call and Missed on an incoming one, 0 Ended and 4 Rejected, "
                 "beside the stored value; there is no vendor source for these labels. WhatsApp - Call "
                 "History labels ZOUTCOME 1 Missed whatever the direction, so Not answered is a label of "
                 "this artifact only. The call match, its direction, ZVIDEO and outcome agreed with "
                 "another tool's reading of the same messages on a private sample. The CallHistory.sqlite "
                 "read is the one in ChatStorage.sqlite's own folder, and it is listed as a source where "
                 "a message matched one of its calls. Call ID is blank where that file is absent or has "
                 "no ZCALLIDSTRING column (fsfull002_ios17 and hickman_ios14). System Event is filled on "
                 "rows of ZMESSAGETYPE 10 and 28, which hold no ZTEXT: ZMESSAGETYPE 10 with "
                 "ZGROUPEVENTTYPE 2 reads End-to-end encryption notice, the event another tool showed for "
                 "such rows on a private sample. There is no vendor source for that label, and other "
                 "combinations are reported as stored. ZGROUPEVENTTYPE alone is not an event marker "
                 "(seen on a private sample). Quoted "
                 "Message and Quoted Sender: the message whose ZSTANZAID is field 5 of the reply's "
                 "ZWAMEDIAITEM.ZMETADATA (the reading of Whatsapp-Chat-Exporter), its ZTEXT or [message "
                 "type N] when it has none, and Local User when it is from the device, else its Sender ID "
                 "or ZFROMJID. A field 5 naming no message of the database is shown as not in "
                 "ChatStorage.sqlite with its stanza id. Reactions: field 7 of the message's "
                 "ZWAMESSAGEINFO.ZRECEIPTINFO, read as WhatsApp - Message Reactions reads it, in reaction "
                 "time order, each as the reaction followed by the JID of entry 7.1 as stored (7.2 entries "
                 "carry none); an empty reaction is not listed. On josh_ios15_ffs (sample_data key "
                 "hickman_ios15) 5 rows have a System Event, 1 a quoted message, 1 reactions and 2 a "
                 "Local Path To Media, and no row matched a call; on iphone11_ios17 4 rows took a call "
                 "from CallHistory.sqlite. The other branches of these columns are exercised by synthetic "
                 "databases.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/CallHistory.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/Message/Media/*/*/*/*'),
        'output_types': 'all',
        'artifact_icon': 'message',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 77 rows',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 4 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 33 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 15 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 60 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1803 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 63 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 10 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 12 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 17 rows',
            'hickman_ios15': 'iOS 15.3.1 | 32 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Chat ID',
                'conversationLabelColumn': 'Chat Name',
                'textColumn': 'Message',
                'directionColumn': 'Direction',
                'directionSentValue': 'Outgoing',
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender ID',
                'mediaColumn': 'Attachment File'
            }
        },
    },
    'whatsAppContacts': {
        'name': 'WhatsApp - Contacts',
        'description': "Contact rows from the ZWAADDRESSBOOKCONTACT table of WhatsApp "
                       "ContactsV2.sqlite, with name, about text, phone number and WhatsApp ID as "
                       "stored",
        'author': '@AlexisBrignoni',
        'creation_date': '2021-03-26',
        'last_update_date': '2026-12-08',
        'requirements': '',
        'category': 'Messaging',
        'notes': 'About Text Timestamp is ZABOUTTIMESTAMP read as seconds from 2001-01-01 UTC. '
                 'It is blank where the stored value is NULL, 0 or -978307200. -978307200 would '
                 'read as 1970-01-01 00:00:00 UTC (Unix time 0). On the 8 sample_data images that '
                 'store it (21 rows), ZABOUTTEXT is NULL on every such row, and what the value '
                 'records is not established. No stored 0 was seen on the sample_data images.',
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'users',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 21 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 10 rows',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 7 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 6 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 2 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 12 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1017 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 582 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 6 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 3 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 5 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
        }
    },
    'whatsAppProfilePhotos': {
        'name': 'WhatsApp - Profile Photos',
        'description': 'The profile photos WhatsApp keeps of contacts, groups and the local account',
        'author': '@G33KF, Claude',
        'creation_date': '2026-11-27',
        'last_update_date': '2026-12-07',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "One row per picture in Media/Profile of an app group container that also holds "
                 "ChatStorage.sqlite, the full photo (.jpg) when kept, else its thumbnail (.thumb). A file "
                 "is named <JID user>-<picture id>. The JID is ZWAPROFILEPICTUREITEM.ZJID of the row whose "
                 "ZPATH names the file, and JID Source then reads ZWAPROFILEPICTUREITEM. Where no row names "
                 "the file the JID is built, not stored, and JID Source reads built from the file name: the "
                 "user part with @s.whatsapp.net, or @g.us when longer than the 15 digits of a phone "
                 "number, so a user whose JID ends in @lid gets the wrong domain. Photo.jpg is reported as "
                 "the local account (JID Self). A JID with more than one picture lists the highest picture "
                 "id first. Kind is read from the JID domain, built or stored. These files may be cached "
                 "copies: a photo changed or removed later may still be here. On iphone11_ios17 its 51 "
                 "files give 49 rows, 4 of them with a JID from ZWAPROFILEPICTUREITEM.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/Media/Profile/*'),
        'output_types': 'standard',
        'artifact_icon': 'image',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 49 rows',
        },
    },
}


import os
import re
from pathlib import Path
from scripts.ilapfuncs import (
    artifact_processor,
    get_file_path,
    get_sqlite_db_records, null_absent_columns,
    attach_sqlite_db_readonly, does_column_exist_in_db, does_table_exist_in_db,
    check_in_media,
    convert_cocoa_core_data_ts_to_utc
)
# the ZRECEIPTINFO reader of WhatsApp - Message Reactions, so both artifacts read the blob the same way
from scripts.artifacts.whatsAppExtended import _entries, _iter_field7, _text as _receipt_text, _ts_ms

# ZABOUTTIMESTAMP value that reads as Unix time 0 (1970-01-01 00:00:00 UTC) in seconds from
# 2001-01-01. On the 8 sample_data images that store it (21 rows), ZABOUTTEXT is NULL on each.
ABOUT_TS_UNIX_EPOCH = -978307200


def _varint(blob, pos):
    """Return (value, next position) for the base-128 varint at pos."""
    value = 0
    shift = 0
    while True:
        if pos >= len(blob) or shift > 63:
            raise ValueError('truncated or oversized varint')
        byte = blob[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if not byte & 0x80:
            if value >= 1 << 63:
                value -= 1 << 64
            return value, pos


def _read_metadata_fields(blob):
    """Read fields 17, 21 and 5 off a ZMETADATA blob's protobuf wire format.

    Only the three fields the artifact reports are decoded; every other field is
    skipped by the length its wire type gives, so the cost is one pass over the
    blob and nothing is guessed. Field 17 is taken as a varint and fields 21 and 5
    as UTF-8 strings, the shapes observed on the tested images. A blob that ends
    inside a field, or that reaches a wire type this reader does not walk
    (groups, or an invalid value), yields whatever was read before that point.
    A value that is not a blob yields nothing: SQLite does not enforce column
    types, so ZMETADATA can hold text or a number, and the row keeps blank
    forward columns instead of the artifact stopping.
    Wire format: https://protobuf.dev/programming-guides/encoding/
    """
    count = ''
    forwarder = ''
    quoted = ''
    if not isinstance(blob, (bytes, bytearray)):
        return count, forwarder, quoted
    pos = 0
    end = len(blob)
    try:
        while pos < end:
            tag, pos = _varint(blob, pos)
            field, wire = tag >> 3, tag & 7
            if wire == 0:
                value, pos = _varint(blob, pos)
                if field == 17:
                    count = str(value)
            elif wire == 1:
                pos += 8
            elif wire == 2:
                length, pos = _varint(blob, pos)
                if length < 0 or pos + length > end:
                    break
                if field in (21, 5):
                    try:
                        text = blob[pos:pos + length].decode('utf-8')
                    except UnicodeDecodeError:
                        text = ''
                    if field == 21:
                        forwarder = text
                    else:
                        quoted = text
                pos += length
            elif wire == 5:
                pos += 4
            else:
                break
    except ValueError:
        pass
    return count, forwarder, quoted


def _read_forward_fields(blob):
    """(field 17, field 21) of a ZMETADATA blob."""
    return _read_metadata_fields(blob)[:2]


def _reactions(chat_db):
    """{ZWAMESSAGEINFO.Z_PK: 'reaction jid; reaction'} from field 7 of ZRECEIPTINFO, in reaction time
    order. Field 7.1 entries carry a JID, written as stored; 7.2 entries carry none. An empty one is not
    listed."""
    found = {}
    for sub, record in _iter_field7(chat_db):
        for key, jid_key, reaction_key, time_key in (('1', '2', '3', '4'), ('2', None, '2', '3')):
            for entry in _entries(sub.get(key)):
                if not isinstance(entry, dict):
                    continue
                reaction = _receipt_text(entry.get(reaction_key))
                if reaction:
                    jid = _receipt_text(entry.get(jid_key)) if jid_key else ''
                    found.setdefault(record['Z_PK'], []).append(
                        (str(_ts_ms(entry.get(time_key))), f'{reaction} {jid}'.strip()))
    return {pk: '; '.join(text for _, text in sorted(items, key=lambda item: item[0]))
            for pk, items in found.items()}


def _forwarder_contacts(contacts_db):
    """Map WhatsApp ID to (full name, phone number) from ContactsV2, read once."""
    contacts = {}
    if not contacts_db:
        return contacts
    query = 'SELECT ZWHATSAPPID, ZFULLNAME, ZPHONENUMBER FROM ZWAADDRESSBOOKCONTACT'
    for whatsapp_id, fullname, phone in get_sqlite_db_records(contacts_db, query):
        if whatsapp_id and whatsapp_id not in contacts:
            contacts[whatsapp_id] = (fullname, phone)
    return contacts



def _push_names(chat_db):
    """Map JID to ZPUSHNAME from ChatStorage's ZWAPROFILEPUSHNAME, when the table exists."""
    if not chat_db or not does_table_exist_in_db(chat_db, 'ZWAPROFILEPUSHNAME'):
        return {}
    return {jid: name or '' for jid, name in
            get_sqlite_db_records(chat_db, 'SELECT ZJID, ZPUSHNAME FROM ZWAPROFILEPUSHNAME') if jid}


def _stored(value):
    """A stored value as text, with an absent column and a stored null read the same way."""
    return '' if value is None else value


def _flag(value):
    """A stored boolean rendered Yes or No, blank where the column holds nothing."""
    if value is None:
        return ''
    return 'Yes' if value else 'No'


# The labels whatsAppCallHistory gives ZOUTCOME; no vendor source for them.
_CALL_OUTCOMES = {0: 'Ended', 1: 'Missed', 4: 'Rejected'}


def _beside(files_found, path, name):
    """The file called name found in path's own folder (its app group container), else ''."""
    if not path:
        return ''
    folder = os.path.dirname(str(path))
    return next((str(f) for f in files_found
                 if os.path.basename(str(f)) == name and os.path.dirname(str(f)) == folder), '')


def _calls_by_id(call_db):
    """CallHistory.sqlite calls by ZCALLIDSTRING: (ZOUTCOME, H:M:S, ZVIDEO of its aggregate row).
    Empty where the column is absent."""
    if not call_db or not does_column_exist_in_db(call_db, 'ZWACDCALLEVENT', 'ZCALLIDSTRING'):
        return {}
    video, join = 'NULL', ''
    if does_column_exist_in_db(call_db, 'ZWAAGGREGATECALLEVENT', 'ZVIDEO'):
        video, join = 'a.ZVIDEO', 'LEFT JOIN ZWAAGGREGATECALLEVENT a ON a.Z_PK = e.Z1CALLEVENTS'
    # elapsed H:M:S whose hours go past 23; time(..., 'unixepoch') would wrap at a day
    seconds = 'CAST(e.ZDURATION AS INTEGER)'
    duration = (f"CASE WHEN e.ZDURATION IS NULL THEN NULL ELSE printf('%02d:%02d:%02d', {seconds} / 3600, "
                f"{seconds} % 3600 / 60, {seconds} % 60) END")
    query = f'''SELECT e.ZCALLIDSTRING, e.ZOUTCOME, {duration}, {video}
                FROM ZWACDCALLEVENT e {join}
                WHERE e.ZCALLIDSTRING IS NOT NULL AND e.ZCALLIDSTRING <> '' '''
    calls = {}
    for call_id, outcome, duration, is_video in get_sqlite_db_records(call_db, query):
        calls.setdefault(call_id, (outcome, duration, is_video))
    return calls


def _call_text(call, from_me):
    """'Outgoing voice call · Not answered (outcome 1) · 00:00:00' for a call matched to a message."""
    outcome, duration, is_video = call
    kind = {0: 'voice call', 1: 'video call'}.get(is_video, 'call')
    label = ('Not answered' if from_me else 'Missed') if outcome == 1 else _CALL_OUTCOMES.get(outcome)
    stored = '' if outcome is None else f'outcome {outcome}'
    parts = (f"{'Outgoing' if from_me else 'Incoming'} {kind}",
             f'{label} ({stored})' if label else stored, duration or '')
    return ' · '.join(p for p in parts if p)


# Message rows of these ZMESSAGETYPE values carry no text of their own; the event named here is
# the one another tool showed for the same rows (matched by ZSTANZAID) on a private sample.
# No vendor source.
_SYSTEM_TYPES = (10, 28)
_SYSTEM_EVENTS = {(10, 2): 'End-to-end encryption notice'}


def _system_event(message_type, event_type):
    if message_type not in _SYSTEM_TYPES:
        return ''
    return _SYSTEM_EVENTS.get((message_type, event_type)) or \
        f'message type {message_type}, event type {_stored(event_type)} (as stored)'

@artifact_processor
def whatsAppCallHistory(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'CallHistory.sqlite')
    contacts_db = get_file_path(files_found, 'ContactsV2.sqlite')

    data_list = []

    contact_info = '''
        ,base2.ZFULLNAME,
        base2.ZPHONENUMBER
    '''

    # LEFT JOIN on purpose: the address book is an enrichment, not a filter.
    # With INNER JOIN a call whose participant is not in ZWAADDRESSBOOKCONTACT
    # disappeared entirely (on the hickman_ios14 image all 4 calls were dropped
    # because the caller was not among the 5 stored contacts).
    tables_join = '''
    LEFT JOIN ContactsV2.ZWAADDRESSBOOKCONTACT base2 ON ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING = base2.ZWHATSAPPID
    '''

    # Older releases have no group-call creator column. The query is built here
    # rather than passed through null_absent_columns because the contacts branch
    # attaches a second database, which the helper's connection does not have, so
    # it cannot compile the statement to find out what is missing.
    creator = 'ZWACDCALLEVENT.ZGROUPCALLCREATORUSERJIDSTRING'
    if not does_column_exist_in_db(source_path, 'ZWACDCALLEVENT',
                                   'ZGROUPCALLCREATORUSERJIDSTRING'):
        creator = 'NULL'

    # The same file keeps an aggregate row per group of calls and several per-call
    # columns that older releases do not have. Each is resolved the same way, for
    # the same reason: the contacts branch attaches a second database, so
    # null_absent_columns cannot compile the statement to find out what is missing.
    def column(table, name):
        return f'{table}.{name}' if does_column_exist_in_db(source_path, table, name) else 'NULL'

    aggregate = 'ZWAAGGREGATECALLEVENT'
    has_aggregate = does_table_exist_in_db(source_path, aggregate)
    aggregate_columns = ', '.join(
        column(aggregate, name) if has_aggregate else 'NULL'
        for name in ('ZINCOMING', 'ZVIDEO', 'ZMISSED', 'ZMISSEDREASON'))
    event_columns = ', '.join(
        column('ZWACDCALLEVENT', name)
        for name in ('ZBYTESSENT', 'ZBYTESRECEIVED', 'ZCALLIDSTRING', 'ZGROUPJIDSTRING'))
    aggregate_join = (f'LEFT JOIN {aggregate} ON '
                      f'ZWACDCALLEVENT.Z1CALLEVENTS = {aggregate}.Z_PK' if has_aggregate else '')

    query = f'''
    SELECT
        ZWACDCALLEVENT.ZDATE,
        ZWACDCALLEVENT.ZDATE + ZWACDCALLEVENT.ZDURATION AS 'Datetime_end',
        time(ZWACDCALLEVENT.ZDURATION, 'unixepoch') AS 'Duration',
        CASE
            WHEN {creator} = ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING then 'Incoming'
            WHEN {creator} IS NOT NULL
                AND ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING IS NOT NULL THEN 'Outgoing'
            ELSE {creator}
        END Direction,
        CASE ZWACDCALLEVENT.ZOUTCOME
            WHEN 0 THEN 'Ended'
            WHEN 1 THEN 'Missed'
            WHEN 4 THEN 'Rejected'
            ELSE ZWACDCALLEVENT.ZOUTCOME
        END Disconnected_cause,
        ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING as 'Contact ID',
        {aggregate_columns},
        {event_columns},
        ZWACDCALLEVENT.Z1CALLEVENTS
        {contact_info if contacts_db else ''}
    FROM ZWACDCALLEVENT, ZWACDCALLEVENTPARTICIPANT
    {aggregate_join}
    {tables_join if contacts_db else ''}
    WHERE ZWACDCALLEVENT.Z1CALLEVENTS = ZWACDCALLEVENTPARTICIPANT.Z1PARTICIPANTS
    '''
    data_headers = [
        ('Starting Timestamp', 'datetime'),
        ('Ending Timestamp', 'datetime'),
        'Duration H:M:S',
        'Direction',
        'Disconnected cause',
        'Contact ID',
        'Incoming (as stored)',
        'Video Call',
        'Missed',
        'Missed Reason (as stored)',
        'Bytes Sent',
        'Bytes Received',
        'Call ID',
        'Group JID',
        'Aggregate Event ID']

    if contacts_db:
        attach_query = attach_sqlite_db_readonly(contacts_db, 'ContactsV2')
        db_records = get_sqlite_db_records(source_path, query, attach_query)
        data_headers.extend(
            ['Contact Fullname', ('Phone Number', 'phonenumber')])
    else:
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

    for record in db_records:
        start_time = convert_cocoa_core_data_ts_to_utc(record[0])
        end_time = convert_cocoa_core_data_ts_to_utc(record[1])

        record_data = [
            start_time, end_time, record[2], record[3], record[4], record[5],
            _stored(record[6]), _flag(record[7]), _flag(record[8]), _stored(record[9]),
            _stored(record[10]), _stored(record[11]), _stored(record[12]), _stored(record[13]),
            _stored(record[14])]
        if contacts_db:
            record_data.extend([record[15], record[16]])
        data_list.append(
            tuple(record_data))

    data_headers = tuple(data_headers)
    return data_headers, data_list, source_path


@artifact_processor
def whatsAppContacts(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'ContactsV2.sqlite')
    data_list = []

    query = '''
    SELECT
        ZFULLNAME,
        ZABOUTTEXT,
        ZABOUTTIMESTAMP,
        ZPHONENUMBER,
        ZPHONENUMBERLABEL,
        ZWHATSAPPID,
        ZIDENTIFIER
    FROM ZWAADDRESSBOOKCONTACT
    '''

    data_headers = (
        ('About Text Timestamp', 'datetime'),
        'Fullname',
        'About Text',
        ('Phone Number', 'phonenumber'),
        'Phone Number Label',
        'Whatsapp ID',
        'Identifier')

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

    for record in db_records:

        about_raw = record['ZABOUTTIMESTAMP']
        about_timestamp = None if about_raw in (0, ABOUT_TS_UNIX_EPOCH) \
            else convert_cocoa_core_data_ts_to_utc(about_raw)
        phone_number_label = record['ZPHONENUMBERLABEL']
        cleaned_label = phone_number_label.replace('_$!<', '').replace(
            '>!$_', '') if phone_number_label else ''

        data_list.append(
            (about_timestamp, record[0], record[1], record[3],
             cleaned_label, record[5], record[6]))

    return data_headers, data_list, source_path


@artifact_processor
def whatsAppMessages(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'ChatStorage.sqlite')
    contacts_db = get_file_path(files_found, 'ContactsV2.sqlite')
    calls_db = _beside(files_found, source_path, 'CallHistory.sqlite')
    calls = _calls_by_id(calls_db)
    used_calls = False
    data_list = []
    contacts = None

    query = '''
    SELECT
        ZWAMESSAGE.Z_PK,
        ZMESSAGEDATE,
        ZISFROMME,
        ZPARTNERNAME,
        ZFROMJID,
        ZTOJID,
        ZWAMESSAGE.ZMEDIAITEM,
        ZTEXT,
        ZSTARRED,
        ZMESSAGETYPE,
        ZLONGITUDE,
        ZLATITUDE,
        ZMEDIALOCALPATH,
        ZXMPPTHUMBPATH,
        ZMETADATA,
        ZWACHATSESSION.ZCONTACTJID,
        ZWAMESSAGE.ZSTANZAID,
        ZWAMESSAGE.ZGROUPEVENTTYPE,
        ZWAMESSAGE.ZMESSAGEINFO,
        {member_jid} AS MEMBERJID
    FROM ZWAMESSAGE
    LEFT JOIN ZWAMEDIAITEM ON ZWAMESSAGE.Z_PK = ZWAMEDIAITEM.ZMESSAGE
    LEFT JOIN ZWACHATSESSION ON ZWACHATSESSION.Z_PK = ZWAMESSAGE.ZCHATSESSION
    {member_join}
    '''
    has_members = bool(source_path) and does_table_exist_in_db(source_path, 'ZWAGROUPMEMBER') and \
        does_column_exist_in_db(source_path, 'ZWAMESSAGE', 'ZGROUPMEMBER')
    query = query.format(
        member_jid='ZWAGROUPMEMBER.ZMEMBERJID' if has_members else 'NULL',
        member_join='LEFT JOIN ZWAGROUPMEMBER ON ZWAGROUPMEMBER.Z_PK = ZWAMESSAGE.ZGROUPMEMBER'
        if has_members else '')
    push_names = _push_names(source_path)
    reactions = _reactions(source_path) if source_path and \
        does_table_exist_in_db(source_path, 'ZWAMESSAGEINFO') else {}

    data_headers = (
        ('Timestamp', 'datetime'),
        'Direction',
        'Sender ID',
        'Chat Name',
        'Message',
        ('Attachment File', 'media'),
        'From ID',
        'Group Sender Push Name',
        'Group Sender Address Book Name',
        'Local User or Chat Name',
        'Receiver',
        'To ID',
        ('Thumb', 'media'),
        'Starred?',
        'Metadata Field 17 (forward count, observed)',
        'Metadata Field 21 (forwarder, observed)',
        'Latitude',
        'Longitude',
        'Chat ID',
        'Message Type (as stored)',
        'Call ID',
        'Call Result',
        'System Event',
        'Local Path To Media',
        'Quoted Sender',
        'Quoted Message',
        'Reactions',
        )

    # a list, read twice: a reply can quote a message that comes after it
    db_records = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))
    by_stanza = {record['ZSTANZAID']: record for record in db_records if record['ZSTANZAID']}

    for record in db_records:
        message_date = convert_cocoa_core_data_ts_to_utc(
            record['ZMESSAGEDATE'])

        sender = 'Local User' if record['ZISFROMME'] == 1 else record['ZPARTNERNAME']
        receiver = record['ZPARTNERNAME'] if record['ZISFROMME'] == 1 else 'Local User'

        attach_file = ''
        media_local_path = record['ZMEDIALOCALPATH']
        if media_local_path:
            attach_file_name = Path(media_local_path).name
            attach_file = check_in_media(media_local_path, attach_file_name)

        thumb = ''
        thumb_path = record['ZXMPPTHUMBPATH']
        if thumb_path:
            thumb_name = Path(thumb_path).name
            thumb = check_in_media(thumb_path, thumb_name)

        number_forward, from_forward, stanza = _read_metadata_fields(record['ZMETADATA'])
        if from_forward:
            if contacts is None:
                contacts = _forwarder_contacts(contacts_db)
            contact = contacts.get(from_forward)
            if contact:
                fullname, phone = contact
                from_forward = f"{fullname} ({phone}) - ({from_forward})"

        lon = record['ZLONGITUDE'] if record['ZMESSAGETYPE'] == 5 else ''
        lat = record['ZLATITUDE'] if record['ZMESSAGETYPE'] == 5 else ''

        direction = 'Outgoing' if record['ZISFROMME'] == 1 else 'Incoming'
        call_id = record['ZSTANZAID'] if record['ZSTANZAID'] in calls else ''
        used_calls = used_calls or bool(call_id)
        member_jid = record['MEMBERJID']
        push_name = book_name = ''
        if member_jid:
            push_name = push_names.get(member_jid, '')
            if contacts is None:
                contacts = _forwarder_contacts(contacts_db)
            book_name = (contacts.get(member_jid) or ('',))[0] or ''

        quoted = by_stanza.get(stanza) if stanza else None
        quoted_sender = quoted_text = ''
        if quoted:
            quoted_sender = 'Local User' if quoted['ZISFROMME'] == 1 else \
                (quoted['MEMBERJID'] or quoted['ZFROMJID'] or '')
            quoted_text = quoted['ZTEXT'] or f"[message type {quoted['ZMESSAGETYPE']}]"
        elif stanza:
            quoted_text = f'[not in ChatStorage.sqlite: stanza id {stanza}]'

        data_list.append((
            message_date,
            direction,
            member_jid or record['ZFROMJID'],
            record['ZPARTNERNAME'],
            record['ZTEXT'],
            attach_file,
            record['ZFROMJID'],
            push_name,
            book_name,
            sender,
            receiver,
            record['ZTOJID'],
            thumb,
            record['ZSTARRED'],
            number_forward,
            from_forward,
            lat,
            lon,
            record['ZCONTACTJID'],
            _stored(record['ZMESSAGETYPE']),
            call_id,
            _call_text(calls[call_id], record['ZISFROMME'] == 1) if call_id else '',
            _system_event(record['ZMESSAGETYPE'], record['ZGROUPEVENTTYPE']),
            media_local_path or '',
            quoted_sender,
            quoted_text,
            reactions.get(record['ZMESSAGEINFO'], ''),
        ))

    # CallHistory.sqlite is a source only where a message took a call from it
    return data_headers, data_list, f'{source_path}\n{calls_db}' if used_calls else source_path


# The app group container a file sits in, and a profile picture: <JID user>-<picture id>.<jpg or thumb>
_CONTAINER = re.compile(r'(.*/Containers/Shared/AppGroup/[^/]+)/')
_PROFILE_PHOTO = re.compile(r'(\d+)-(\d+)\.(jpg|thumb)$')
_JID_KINDS = {'s.whatsapp.net': 'Contact', 'lid': 'Contact (LID)', 'g.us': 'Group', 'newsletter': 'Channel',
              'bot': 'Bot', 'broadcast': 'Broadcast list'}


def _profile_jids(chat_db):
    """{file name stem: ZJID} of the ZWAPROFILEPICTUREITEM rows whose ZPATH is under Media/Profile."""
    if not does_table_exist_in_db(chat_db, 'ZWAPROFILEPICTUREITEM'):
        return {}
    query = ("SELECT ZJID, ZPATH FROM ZWAPROFILEPICTUREITEM "
             "WHERE ZJID IS NOT NULL AND ZPATH LIKE 'Media/Profile/%'")
    return {path.rsplit('/', 1)[-1]: jid for jid, path in get_sqlite_db_records(chat_db, query)}


@artifact_processor
def whatsAppProfilePhotos(context):
    containers = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        match = _CONTAINER.match(file_found.replace('\\', '/'))
        if match:
            containers.setdefault(match.group(1), []).append(file_found)

    data_list = []
    source_paths = []
    for _, files in sorted(containers.items()):
        chat_db = next((f for f in files if os.path.basename(f) == 'ChatStorage.sqlite'), None)
        if not chat_db:   # another app's container
            continue
        recorded, photos = _profile_jids(chat_db), {}
        for path in files:
            if '/Media/Profile/' not in path.replace('\\', '/'):
                continue
            name = os.path.basename(path)
            match = _PROFILE_PHOTO.match(name)
            if name == 'Photo.jpg':
                jid, order, built = 'Self', (0, False), True
            elif match:
                user, picture, ext = match.groups()
                jid = recorded.get(f'{user}-{picture}')
                built = not jid
                if built:
                    # a phone number has at most 15 digits (E.164): a longer user part is a group's
                    jid = f"{user}@{'g.us' if len(user) > 15 else 's.whatsapp.net'}"
                order = (-int(picture), ext != 'jpg')   # highest picture id first, the photo before its thumbnail
            else:
                continue
            photos.setdefault((jid, order[0]), []).append((order, path, built))
        for (jid, _), found in sorted(photos.items()):
            _, path, built = min(found)
            domain = jid.split('@')[-1]
            data_list.append((
                jid,
                'built from the file name' if built else 'ZWAPROFILEPICTUREITEM',
                'Own' if jid == 'Self' else _JID_KINDS.get(domain, domain),
                check_in_media(path, name=os.path.basename(path)) or '',
            ))
            source_paths.append(path)

    data_headers = ('JID', 'JID Source', 'Kind', ('Photo', 'media'))
    return data_headers, data_list, '\n'.join(source_paths)
