__artifacts_v2__ = {
    "faceTimeMessages": {
        "name": "FaceTime Messages",
        "description": "Messages stored in FaceTimeMessageStore-local.sqlitedb, with sender, "
                       "recipient, duration, transcript, summary text and the recorded media file",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-01",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per ZSTOREDMESSAGE row in FaceTimeMessageStore-local.sqlitedb under "
                 "mobile/Library/Application Support/com.apple.FaceTime. Counts below are for the 32 rows "
                 "on adams_iphone12mini, cookbook_ios1751, dexter_ios18, falken_ios26, felix_ios17, "
                 "hc_ios17_2, hc_ios18_7, hc_ios26, iphone14plus_ios18_mvs2025, otto_ios17 and "
                 "wilkerson_iphone16_ios26. From, Recipient, File Type and Provider are ZFROM, ZRECIPIENT,"
                 " ZFILETYPE and ZPROVIDER as stored (a NULL is shown blank). Provider was "
                 "com.apple.coretelephony on all 32 rows. Its meaning is not established, so a row here "
                 "does not by itself show that the message was sent through FaceTime. Message is the media"
                 " file under Assets/<folder>/ named for the row's ZRECORDUUID with ZFILETYPE as its "
                 "extension. The file is matched by name, a convention that was observed, not sourced; all"
                 " 32 rows had their file. A MOV file here is not proof of video: all 18 held one audio "
                 "track and no video track, although the report shows them in a video player. A MOV file "
                 "on another device may hold video. The 14 amr files are audio. Message Type "
                 "(ZMESSAGETYPE) was 0 on every MOV row and 1 on every amr row. Date Created and Date "
                 "Modified are ZDATECREATED and ZDATEMODIFIED, Core Data timestamps shown in UTC. Which "
                 "event each one marks is not established. On the 18 MOV rows Date Created was within 1.1 "
                 "seconds after the end of the recording, by the creation time and length stored in the "
                 "file. On 1 amr row each of dexter_ios18, hc_ios18_7, hc_ios26 and otto_ios17, Date "
                 "Modified was within 1 second of the modification time of a .transcript file beside the "
                 "audio, so Date Modified does not by itself show a user action. Duration is ZDURATION, "
                 "shown as seconds; on all 32 rows it was within 1 second of the media file's own length "
                 "as read by afinfo. Transcript is the text of the keyed archive in ZTRANSCRIPT: "
                 "transcriptionString when it is a dictionary, the text of each entry (a word or a phrase)"
                 " joined in order when it is a list. The archive also holds confidence values and, on "
                 "some rows, times or durations, which are not reported. Transcript was blank on 8 rows: 7"
                 " with Transcription Status (ZTRANSCRIPTIONSTATUS) 0 and 1 with status 4. Summary is the "
                 "text in field 2 of ZSUMMARYDATA, which reads as a protobuf message on the one row that "
                 "holds a value. The column was seen only on the iOS 26 images (falken_ios26, hc_ios26, "
                 "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26) and held the value on "
                 "wilkerson_iphone16_ios26. That text is worded differently from the Transcript of the "
                 "same row, so do not read it as the words spoken. What wrote it is not established. Read,"
                 " Message Type, Mailbox Type and Transcription Status are integers as stored; their "
                 "meanings are not established (Mailbox Type was 0 on 31 rows and 2 on 1). The .transcript"
                 " and .plist files beside the media (25 of 32 rows had one or more) are not read; their "
                 "text was the same as Transcript apart from a leading space in some files. Not reported: "
                 "ZCALLUUID (it matched a CallHistory.storedata ZUNIQUE_ID on 1 row, on falken_ios26), "
                 "ZCONVERSATIONID, ZSIMID, ZQUALITY, ZMESSAGEFILE (a reference to a second copy of the "
                 "media in .FaceTimeMessageStore-local_SUPPORT/_FBF), ZMESSAGETHUMBNAIL, ZTHUMBNAILTYPE, "
                 "ZISSENSITIVE, ZISRTT, ZTRANSCRIPTTYPE, ZDATEDELETED (NULL on all 32 rows), "
                 "ZTRANSCRIPTDATA and ZREMINDERUUID where present, the CloudKit mirroring tables, "
                 "FaceTimeMessageStore-local-properties.sqlitedb (rows pairing a ZVOICEMAILID with a "
                 "ZRECORDUUID) and temp/FaceTimeMessageStore-temp.sqlitedb (ZLOCALMESSAGE, empty on all 11"
                 " images). Record UUID is ZRECORDUUID rendered as text. Not tested on an iTunes backup."),
        "paths": ('*/mobile/Library/Application Support/com.apple.FaceTime/FaceTimeMessageStore-local.sqlitedb*',
                  '*/mobile/Library/Application Support/com.apple.FaceTime/Assets/*/*'),
        "output_types": "standard",
        "artifact_icon": "video",
        "sample_data": {
            "adams_iphone12mini": "iOS 17.1.1 | 12 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 3 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
        }
    }
}

import os
import struct
import uuid

import nska_deserialize as nd
from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_cocoa_core_data_ts_to_utc,
                               does_column_exist_in_db, get_sqlite_db_records, logfunc)

STORE_NAME = 'FaceTimeMessageStore-local.sqlitedb'

# ZSUMMARYDATA: field 2 is the text; typed here so it is not guessed from its bytes
SUMMARY_TYPE = {'2': {'type': 'str', 'name': ''}}


def _uuid_text(value):
    """A 16-byte UUID blob as its usual upper-case text form, or '' when it is not one."""
    if isinstance(value, (bytes, bytearray)) and len(value) == 16:
        return str(uuid.UUID(bytes=bytes(value))).upper()
    return ''


def _transcript_text(blob):
    """The text of the keyed archive in ZTRANSCRIPT.

    amr rows carried a dictionary with transcriptionString; MOV rows carried a list of entries
    (a word or a phrase each) with text and confidence, which are joined in order.
    """
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    try:
        transcript = nd.deserialize_plist_from_string(bytes(blob))
    except (ValueError, TypeError, nd.DeserializeError) as ex:
        logfunc(f'FaceTime Messages: transcript not decoded: {ex}')
        return ''
    if isinstance(transcript, dict):
        return str(transcript.get('transcriptionString') or '')
    if isinstance(transcript, list):
        return ' '.join(str(entry.get('text', '')) for entry in transcript
                        if isinstance(entry, dict) and entry.get('text'))
    return ''


def _summary_text(blob):
    """The text in field 2 of the protobuf message in ZSUMMARYDATA, or '' when there is none."""
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    try:
        message, _ = blackboxprotobuf.decode_message(bytes(blob), SUMMARY_TYPE)
    except (DecodeError, KeyError, ValueError, TypeError, IndexError, struct.error) as ex:
        logfunc(f'FaceTime Messages: summary not decoded: {ex}')
        return ''
    return str(message.get('2') or '')


def _asset_index(files_found):
    """{(FaceTime folder, record UUID): [(extension, path)]} for the files under Assets.

    An asset file is named for the message's ZRECORDUUID, so the name carries the link.
    The FaceTime folder is part of the key so two extraction roots never share files.
    """
    index = {}
    for entry in files_found:
        path = str(entry)
        parent = os.path.dirname(path)
        if not os.path.isfile(path) or os.path.basename(os.path.dirname(parent)) != 'Assets':
            continue
        facetime = os.path.dirname(os.path.dirname(parent))
        stem, _, extension = os.path.basename(path).partition('.')
        index.setdefault((facetime, stem.upper()), []).append((extension, path))
    return index


@artifact_processor
def faceTimeMessages(context):
    data_headers = (('Date Created', 'datetime'), ('Date Modified', 'datetime'), 'From', 'Recipient',
                    'File Type', 'Duration (seconds)', ('Message', 'media'), 'Transcript',
                    'Summary', 'Read (as stored)', 'Message Type (as stored)', 'Mailbox Type (as stored)',
                    'Transcription Status (as stored)', 'Provider', 'Record UUID')
    files_found = context.get_files_found()
    assets = _asset_index(files_found)
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != STORE_NAME or file_found in sources:
            continue
        if not does_column_exist_in_db(file_found, 'ZSTOREDMESSAGE', 'ZRECORDUUID'):
            logfunc(f'FaceTime Messages: no ZSTOREDMESSAGE.ZRECORDUUID in {file_found}')
            continue
        # not every iOS version's store has the summary column
        summary_column = ('ZSUMMARYDATA' if does_column_exist_in_db(file_found, 'ZSTOREDMESSAGE', 'ZSUMMARYDATA')
                          else 'NULL')
        rows = get_sqlite_db_records(file_found, f'''
            SELECT ZDATECREATED, ZDATEMODIFIED, ZFROM, ZRECIPIENT, ZFILETYPE, ZDURATION, ZTRANSCRIPT,
                   ZISREAD, ZMESSAGETYPE, ZMAILBOXTYPE, ZTRANSCRIPTIONSTATUS, ZPROVIDER, ZRECORDUUID,
                   {summary_column}
            FROM ZSTOREDMESSAGE''')
        sources.append(file_found)
        facetime = os.path.dirname(file_found)
        for (created, modified, sender, recipient, file_type, duration, transcript, is_read,
             message_type, mailbox_type, status, provider, record, summary) in rows:
            record_uuid = _uuid_text(record)
            media = ''
            for extension, path in sorted(assets.get((facetime, record_uuid), [])):
                if file_type and extension.lower() == str(file_type).lower():
                    media = check_in_media(path, os.path.basename(path)) or ''
            data_list.append((convert_cocoa_core_data_ts_to_utc(created),
                              convert_cocoa_core_data_ts_to_utc(modified), sender or '',
                              recipient or '', file_type or '', duration if duration is not None else '',
                              media, _transcript_text(transcript), _summary_text(summary), is_read,
                              message_type, mailbox_type, status, provider or '', record_uuid))

    return data_headers, data_list, '\n'.join(sources)
