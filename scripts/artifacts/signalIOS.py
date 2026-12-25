__artifacts_v2__ = {
    "get_signalIOSMessages": {
        "name": "Signal - Messages",
        "description": "Parses the rows of model_TSInteraction in the encrypted Signal database: messages with their direction, author, conversation and body, and other interaction records, which are labelled by their record type.",
        "author": "Alexis Brignoni, Claude",
        "creation_date": "2026-07-26",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Signal's database is encrypted and needs the device's keychain. When none is supplied "
                 "with --keychain or the keychain field in the GUI, a keychain the extraction carries as "
                 "extra/KeychainDump/backup_keychain_v2.plist or keychain-backup.plist is used. Received "
                 "Timestamp is the stored receivedAtTimestamp. On rows that are not Incoming it is a time "
                 "the app set for the record, not a receipt by anyone. Group Name is groupName from the "
                 "archive in the thread's groupModel: the name last saved on this device, which need not "
                 "be the name at the time of the row. It is blank on threads that are not groups, on a "
                 "group with no stored name or an archive that does not decode, and where the thread "
                 "record or the groupModel column is missing. Conversation With is the thread's "
                 "contactPhoneNumber or contactUUID, or Group Name where neither holds a value. The "
                 "conversation view uses it as the label. Thread ID keeps the rows of one group together, "
                 "and tells apart groups of the same name. Other record types are shown by number, among "
                 "them 9 errorMessage, 10 infoMessage and 20 call. Author reads Signed-in account on "
                 "Outgoing rows, which store no author. Attachments and Attachment Count cover only files "
                 "found in the extraction that the model_TSAttachment table links to a message. Newer "
                 "databases keep attachments in the Attachment and MessageAttachmentReference tables, "
                 "which are not read, so a 0 does not show that a message had none. Read, Voice Message, "
                 "View Once and Remotely Deleted show Yes for a stored value other than 0, No for a stored"
                 " 0, and are blank where the value is NULL or the column is absent from this database "
                 "version. Voice Message is not stored on Incoming messages, nor Read on Outgoing ones. "
                 "Reference: Signal-iOS, 'SDSRecordType.swift (errorMessage = 9, infoMessage = 10, "
                 "incomingMessage = 19, call = 20, outgoingMessage = 21)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Storage/Database/SDSRecordType.swift#L18-L26"
                 " 'TSGroupModel.m (groupName)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Groups/TSGroupModel.m#L101-L104"
                 " 'TSGroupThread.swift (groupModel replaced on update)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Threads/TSGroupThread.swift#L163-L183"
                 " 'TSInteraction.h (receivedAtTimestamp)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Messages/Interactions/TSInteraction.h#L97-L109"
                 " Reference: SQLCipher documentation, 'cipher_plaintext_header_size', "
                 "https://www.zetetic.net/sqlcipher/sqlcipher-api/#cipher_plaintext_header_size"),
        "paths": ('*/AppGroup/*/grdb*/signal.sqlite*',
                  # attachments are stored in the clear, so they only need locating
                  '*/AppGroup/*/Attachments/*',
                  # so a keychain the extraction carries is available to decrypt with
                  '*/extra/KeychainDump/backup_keychain_v2.plist',
                  '*/keychain-backup.plist'),
        "output_types": "standard",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "conversationLabelColumn": "Conversation With",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Author",
                "mediaColumn": "Attachments",
            }
        },
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "151 rows",
            "felix23_ios16": "16 rows",
            "iphone11_ios17": "52 rows",
            "otto_ios17": "32 rows",
            "adams_iphone12mini": "40 rows",
            "hickman_ios15": "27 rows",
        },
    },
    "get_signalIOSContacts": {
        "name": "Signal - Contacts",
        "description": "Parses Signal recipients, including phone numbers and ACI/PNI identifiers.",
        "author": "Alexis Brignoni, Claude",
        "creation_date": "2026-07-26",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Signal's database is encrypted and needs the device's keychain. When none is supplied "
                 "with --keychain or the keychain field in the GUI, a keychain the extraction carries as "
                 "extra/KeychainDump/backup_keychain_v2.plist or keychain-backup.plist is used. "
                 "Unregistered is Yes where unregisteredAtTimestamp holds a value other than 0, No where "
                 "it is NULL or 0, and blank where the column is absent from this database version. Marked"
                 " Unregistered Timestamp is when Signal marked the recipient unregistered, on this device"
                 " or on another device or backup of the same account. It is not when an account was "
                 "closed. It is blank for a stored 1, a placeholder Signal writes for a recipient with no "
                 "known device (568 of 582 rows on abe_ios16). Unregistered Yes on such a row does not "
                 "show that the person ever had a Signal account. Phone Number Discoverable shows Yes for "
                 "a stored value other than 0, No for a stored 0, and is blank where the value is NULL or "
                 "the column is absent. Reference: Signal-iOS, 'SignalRecipient.swift "
                 "(distantPastUnregisteredTimestamp = 1)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/SignalRecipient/SignalRecipient.swift#L25"
                 " "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/SignalRecipient/SignalRecipient.swift#L119"
                 " "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/SignalRecipient/SignalRecipient.swift#L205-L218"),
        "paths": ('*/AppGroup/*/grdb*/signal.sqlite*',
                  # so a keychain the extraction carries is available to decrypt with
                  '*/extra/KeychainDump/backup_keychain_v2.plist',
                  '*/keychain-backup.plist'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users",
        "sample_data": {
            "abe_ios16": "582 rows",
            "dexter_ios18": "5 rows",
            "felix23_ios16": "7 rows",
            "felix_ios17": "6 rows",
            "iphone11_ios17": "7 rows",
            "otto_ios17": "39 rows",
            "adams_iphone12mini": "4 rows",
            "hickman_ios15": "10 rows",
        },
    },
    "get_signalIOSThreads": {
        "name": "Signal - Conversations",
        "description": "Parses the thread records of the Signal database, with the contact or group name where one is stored, creation time, Signal's visible flag, archived state and number of interaction records.",
        "author": "Alexis Brignoni, Claude",
        "creation_date": "2026-07-26",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Thread Record Created is the thread's creationDate, which Signal sets from the phone's "
                 "clock when it makes the thread record "
                 "(https://github.com/signalapp/Signal-iOS/blob/8bbac7867195482f5f91d51aa5f2d93d323adeda/SignalServiceKit/Contacts/TSThread.swift#L227-L246). A transfer from another phone copies the database, so the date can come from the earlier phone ("
                 "https://github.com/signalapp/Signal-iOS/blob/8bbac7867195482f5f91d51aa5f2d93d323adeda/Signal/DeviceTransfer/DeviceTransferRestore.swift#L233-L268). A backup restore makes new thread records, so it can be the time of the restore ("
                 "https://github.com/signalapp/Signal-iOS/blob/8bbac7867195482f5f91d51aa5f2d93d323adeda/SignalServiceKit/Backups/Archiving/Archivers/Chat/BackupArchiveThreadStore.swift#L53-L82). "
                 "It does not show when the people first wrote to each other. "
                 "Signal's database is encrypted and needs the device's keychain. When none is supplied "
                 "with --keychain or the keychain field in the GUI, a keychain the extraction carries as "
                 "extra/KeychainDump/backup_keychain_v2.plist or keychain-backup.plist is used. A row is a"
                 " thread record and does not by itself show that messages were exchanged. Archived, "
                 "Marked Unread and Muted Until are read from the thread_associated_data table, where "
                 "Signal keeps the current state, and from model_TSThread, whose columns Signal's code "
                 "names obsolete, only where the database has no such table. Archived and Marked Unread "
                 "show Yes for a stored value other than 0, No for a stored 0, and are blank where nothing"
                 " is stored. Muted Until is blank for a stored 0. A mute with no end is stored as the "
                 "largest signed 64-bit number and shows as 2262-04-11 23:47:16, which is not a real end "
                 "date. Visible is the shouldThreadBeVisible flag: Yes for a stored value other than 0, No"
                 " for a stored 0, and blank where the column is absent. In the cited code Signal's chat "
                 "list shows only threads where it is set. An archived chat can also read Yes. Signal "
                 "lists it under archived chats. In that code a new thread record normally starts without "
                 "it. Deleting a chat removes its records, keeps the thread record and clears the flag. "
                 "The deletion can come from another device linked to the account. No by itself does not "
                 "show that a chat was deleted or hidden. The thread may never have held a message, or may"
                 " hold only records that do not make Signal list it. No is the common value: 49 of the 73"
                 " threads on abe_ios16, adams_iphone12mini, dexter_ios18, felix23_ios16, felix_ios17, "
                 "hickman_ios15, iphone11_ios17 and otto_ios17. Type is Group where the thread's "
                 "groupModel column holds a value, One to one for every other row, and blank where this "
                 "database version has no groupModel column. One to one therefore includes Signal's "
                 "private story threads and its release notes thread, which have no Conversation With. "
                 "Conversation With is the thread's contactPhoneNumber or contactUUID and is blank where "
                 "neither holds a value; kLocalProfileUniqueId there is Signal's placeholder for the local"
                 " user. Group Name is groupName from the archive in groupModel: the name last saved on "
                 "this device. It is blank on threads that are not groups, and on a group with no stored "
                 "name or an archive that does not decode. Record Count is the number of "
                 "model_TSInteraction rows, which include calls, information and error records. Reference:"
                 " Signal-iOS, 'ThreadAssociatedData.swift (isArchived, isMarkedUnread, "
                 "mutedUntilTimestamp, alwaysMutedTimestamp)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/ThreadAssociatedData.swift#L10-L46"
                 " 'TSThread.swift (privateStoryThread = 72, isArchivedObsolete, isMarkedUnreadObsolete, "
                 "mutedUntilTimestampObsolete)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/TSThread.swift#L16-L89"
                 " 'ThreadFinder.swift (chat list and archived chats)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Storage/Database/Records/ThreadFinder.swift#L443-L476"
                 " 'TSThread.swift (new thread not visible)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/TSThread.swift#L195-L210"
                 " 'TSThread.swift (records that do not list the thread)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/TSThread.swift#L456-L470"
                 " 'ThreadDeletionManager.swift (deleteThread)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Threads/ThreadDeletionManager.swift#L156-L176"
                 " 'DeleteForMeIncomingSyncMessageManager.swift (deletion from another device)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Messages/DeviceSyncing/DeleteForMe/DeleteForMeIncomingSyncMessageManager.swift#L286-L320"
                 " 'OWSSyncManager.swift (deletion from another device)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Contacts/OWSSyncManager.swift#L339-L357"
                 " 'TSGroupModel.m (groupName)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Groups/TSGroupModel.m#L101-L104"
                 " 'TSReleaseNotesThread.swift', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Threads/TSReleaseNotesThread.swift#L13-L29"
                 " 'OWSUserProfile.swift (localProfilePhoneNumber)', "
                 "https://github.com/signalapp/Signal-iOS/blob/a9f55ea599561e6d3bcee87d4f1540a7191b28dc/SignalServiceKit/Profiles/OWSUserProfile.swift#L177"),
        "paths": ('*/AppGroup/*/grdb*/signal.sqlite*',
                  # so a keychain the extraction carries is available to decrypt with
                  '*/extra/KeychainDump/backup_keychain_v2.plist',
                  '*/keychain-backup.plist'),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
            "abe_ios16": "17 rows",
            "dexter_ios18": "3 rows",
            "felix23_ios16": "4 rows",
            "felix_ios17": "2 rows",
            "iphone11_ios17": "6 rows",
            "otto_ios17": "32 rows",
            "adams_iphone12mini": "5 rows",
            "hickman_ios15": "4 rows",
        },
    },
}

import hashlib
import os
import sqlite3
import tempfile

import nska_deserialize as nd

from scripts.ios_keychain import get_app_secret, active_keychain_path
from scripts.sqlcipher_decrypt import decrypt_sqlcipher_db
from scripts.ilapfuncs import (artifact_processor, logfunc, convert_unix_ts_to_utc,
                               check_in_media)

SIGNAL_ACCESS_GROUP = 'org.whispersystems.signal'
KEY_SPEC_ACCOUNT = 'GRDBDatabaseCipherKeySpec'
# The keychain entry is a 32 byte key followed by the 16 byte salt
KEY_SPEC_LENGTH = 48

# Signal for iOS keeps the first 32 bytes readable so the file still identifies
# as SQLite; the application must store the salt externally, and Signal keeps
# it in the keychain entry above. It also uses the SQLCipher 4 defaults of
# SHA512 for the HMAC and the KDF.
PLAINTEXT_HEADER_SIZE = 32
SIGNAL_HMAC = 'sha512'

# SDSRecordType values seen in model_TSInteraction. Incoming rows carry an
# author; outgoing rows do not, because the author is the signed-in account.
RECORD_TYPE_INCOMING = 19
RECORD_TYPE_OUTGOING = 21
MESSAGE_DIRECTIONS = {RECORD_TYPE_INCOMING: 'Incoming', RECORD_TYPE_OUTGOING: 'Outgoing'}

# SignalRecipient.Constants.distantPastUnregisteredTimestamp: stored for a recipient that
# has no known device, in place of a time
UNREGISTERED_PLACEHOLDER = 1

_decrypted_cache = {}


def _decrypted_database(database_path):
    """Decrypt the Signal database once per run; return a path or None."""
    if database_path in _decrypted_cache:
        return _decrypted_cache[database_path]
    _decrypted_cache[database_path] = None  # do not retry for every artifact

    key_spec = get_app_secret(SIGNAL_ACCESS_GROUP, KEY_SPEC_ACCOUNT,
                              expected_length=KEY_SPEC_LENGTH)
    if not key_spec:
        if active_keychain_path():
            logfunc('Signal: the keychain in use has no Signal database key, '
                    'the database stays encrypted')
        else:
            logfunc('Signal: found an encrypted database but no keychain is available. '
                    'The extraction does not carry one, so supply it with --keychain or the '
                    'keychain field in the GUI.')
        return None

    digest = hashlib.sha1(database_path.encode('utf-8', 'replace')).hexdigest()[:12]
    output_path = os.path.join(tempfile.gettempdir(), 'ileapp_signal', f'signal_{digest}.db')
    try:
        pages, verified = decrypt_sqlcipher_db(
            database_path, key_spec[:32], output_path, raw_key=True,
            external_salt=key_spec[32:KEY_SPEC_LENGTH],
            plaintext_header_size=PLAINTEXT_HEADER_SIZE,
            hmac_algorithm=SIGNAL_HMAC, kdf_algorithm=SIGNAL_HMAC)
    except Exception as error:  # pylint: disable=broad-except
        logfunc(f'Signal: decryption failed for {database_path}: {error}')
        return None

    if not pages or not verified:
        logfunc('Signal: the keychain key did not authenticate the database. It may belong '
                'to a different device than this extraction.')
        return None
    if verified != pages:
        logfunc(f'Signal: {pages - verified} of {pages} decrypted pages failed HMAC '
                'verification, the recovered data may be incomplete')

    _decrypted_cache[database_path] = output_path
    return output_path


def _open_signal_database(context):
    """Yield (connection, source_path) for each decryptable Signal database."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'signal.sqlite':
            continue
        decrypted = _decrypted_database(file_found)
        if not decrypted:
            continue
        yield sqlite3.connect(decrypted), file_found


def _attachment_files(context):
    """Paths of the Signal attachment files present in the extraction."""
    try:
        seeker = context.get_seeker()
    except Exception:  # pylint: disable=broad-except
        return []
    return [str(path) for path in seeker.search('*/AppGroup/*/Attachments/*')
            if os.path.isfile(str(path))]


def _match_attachment(files, relative_path):
    """Find the extracted file for a localRelativeFilePath recorded in the database.

    The database stores the path relative to the Attachments folder, sometimes
    inside a per-attachment subfolder, so match on that whole suffix rather than
    on the file name alone, which is not guaranteed to be unique.
    """
    if not relative_path:
        return None
    suffix = '/Attachments/' + str(relative_path).replace('\\', '/').lstrip('/')
    for candidate in files:
        if candidate.replace('\\', '/').endswith(suffix):
            return candidate
    return None


def _attachments_by_message(context, connection):
    """Check in each attachment and group the media references by message.

    Unlike Android, Signal for iOS stores attachments in the clear, so they only
    need locating rather than decrypting.
    """
    references = {}
    columns = _table_columns(connection, 'model_TSAttachment')
    if not {'localRelativeFilePath', 'albumMessageId'} <= columns:
        return references

    files = _attachment_files(context)
    if not files:
        return references

    query = (f"SELECT {_select_list(columns, 'model_TSAttachment', ['albumMessageId', 'localRelativeFilePath', 'sourceFilename', 'contentType'])} "
             "FROM model_TSAttachment WHERE model_TSAttachment.albumMessageId IS NOT NULL")

    checked_in = 0
    for message_id, relative_path, source_name, content_type in connection.execute(query):
        path = _match_attachment(files, relative_path)
        if not path:
            continue
        try:
            reference = check_in_media(path, name=source_name or os.path.basename(path),
                                       force_type=content_type)
        except Exception as error:  # pylint: disable=broad-except
            logfunc(f'Signal: could not check in {os.path.basename(path)}: {error}')
            continue
        if reference:
            references.setdefault(message_id, []).append(reference)
            checked_in += 1

    if checked_in:
        logfunc(f'Signal: linked {checked_in} attachment'
                f'{"s" if checked_in > 1 else ""} to messages')
    return references


def _table_columns(connection, table):
    return {row[1] for row in connection.execute(f'PRAGMA table_info({table})')}


def _select_list(available, table_alias, columns):
    """Build SELECT expressions, substituting NULL for columns this version lacks."""
    return ', '.join(f'{table_alias}.{column}' if column in available else 'NULL'
                     for column in columns)


def _yes_no(value):
    """Yes or No for a stored flag; blank where nothing is stored (NULL or no column)."""
    if value is None or value == '':
        return ''
    return 'Yes' if value else 'No'


def _group_name(blob):
    """groupName in the keyed archive of a group thread's groupModel, or ''."""
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    try:
        model = nd.deserialize_plist_from_string(bytes(blob))
    except (nd.DeserializeError, nd.ccl_bplist.BplistError, ValueError, TypeError,
            LookupError, AttributeError, RecursionError) as error:  # what the reader raises on a damaged archive
        logfunc(f'Signal: group model not decoded: {error}')
        return ''
    return str(model.get('groupName') or '') if isinstance(model, dict) else ''


def _group_names(connection):
    """{thread uniqueId: group name} for the threads that hold a groupModel."""
    if 'groupModel' not in _table_columns(connection, 'model_TSThread'):
        return {}
    return {thread_id: _group_name(group_model) for thread_id, group_model in connection.execute(
        'SELECT uniqueId, groupModel FROM model_TSThread WHERE groupModel IS NOT NULL')}


@artifact_processor
def get_signalIOSMessages(context):
    data_list = []
    source_path = ''
    for connection, source_path in _open_signal_database(context):
        columns = _table_columns(connection, 'model_TSInteraction')
        if not columns:
            connection.close()
            continue
        attachments_by_message = _attachments_by_message(context, connection)
        group_names = _group_names(connection)
        cursor = connection.cursor()
        cursor.execute(f'''
        SELECT
            {_select_list(columns, 'model_TSInteraction',
                          ['timestamp', 'receivedAtTimestamp', 'recordType', 'body',
                           'authorPhoneNumber', 'authorUUID', 'uniqueThreadId', 'read',
                           'isVoiceMessage', 'isViewOnceMessage', 'wasRemotelyDeleted',
                           'expiresInSeconds', 'serverTimestamp', 'attachmentIds', 'id',
                           'uniqueId'])},
            model_TSThread.contactPhoneNumber, model_TSThread.contactUUID
        FROM model_TSInteraction
        LEFT JOIN model_TSThread ON model_TSInteraction.uniqueThreadId = model_TSThread.uniqueId
        ORDER BY model_TSInteraction.timestamp
        ''')
        for row in cursor:
            direction = MESSAGE_DIRECTIONS.get(row[2], f'Other (record type {row[2]})')
            # Outgoing rows have no author: the signed-in account sent them
            author = row[4] or row[5] or ('Signed-in account' if row[2] == RECORD_TYPE_OUTGOING else '')
            # A message can carry several attachments, so the media cell takes a list
            attachments = attachments_by_message.get(row[15], [])
            group_name = group_names.get(row[6], '')
            data_list.append((
                convert_unix_ts_to_utc(row[0]),
                convert_unix_ts_to_utc(row[1]),
                convert_unix_ts_to_utc(row[12]) if row[12] else '',
                direction,
                author,
                row[16] or row[17] or group_name,
                row[3] or '',
                attachments,
                len(attachments),
                group_name,
                _yes_no(row[7]),
                _yes_no(row[8]),
                _yes_no(row[9]),
                _yes_no(row[10]),
                row[11] or '',
                row[6] or '',
                row[14],
            ))
        connection.close()

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Received Timestamp', 'datetime'),
        ('Server Timestamp', 'datetime'),
        'Direction',
        'Author',
        'Conversation With',
        'Message',
        ('Attachments', 'media'),
        'Attachment Count',
        'Group Name',
        'Read',
        'Voice Message',
        'View Once',
        'Remotely Deleted',
        'Disappearing Timer (Seconds)',
        'Thread ID',
        'Row ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def get_signalIOSContacts(context):
    data_list = []
    source_path = ''
    for connection, source_path in _open_signal_database(context):
        columns = _table_columns(connection, 'model_SignalRecipient')
        if not columns:
            connection.close()
            continue
        cursor = connection.cursor()
        cursor.execute(f'''
        SELECT {_select_list(columns, 'model_SignalRecipient',
                             ['recipientPhoneNumber', 'recipientUUID', 'pni',
                              'unregisteredAtTimestamp', 'isPhoneNumberDiscoverable',
                              'devices', 'uniqueId'])}
        FROM model_SignalRecipient
        ORDER BY model_SignalRecipient.id
        ''')
        for row in cursor:
            data_list.append((
                row[0] or '',
                row[1] or '',
                row[2] or '',
                ('Yes' if row[3] else 'No') if 'unregisteredAtTimestamp' in columns else '',
                convert_unix_ts_to_utc(row[3]) if row[3] not in (None, 0, UNREGISTERED_PLACEHOLDER) else '',
                _yes_no(row[4]),
                row[6] or '',
            ))
        connection.close()

    data_headers = (
        'Phone Number',
        'ACI',
        'PNI',
        'Unregistered',
        ('Marked Unregistered Timestamp', 'datetime'),
        'Phone Number Discoverable',
        'Unique ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def get_signalIOSThreads(context):
    data_list = []
    source_path = ''
    for connection, source_path in _open_signal_database(context):
        columns = _table_columns(connection, 'model_TSThread')
        if not columns:
            connection.close()
            continue
        # Signal moved the thread's state to its own table and calls the old columns obsolete
        state_table, state_columns, state_join = 'model_TSThread', columns, ''
        associated_columns = _table_columns(connection, 'thread_associated_data')
        if associated_columns:
            state_table, state_columns = 'thread_associated_data', associated_columns
            state_join = ('LEFT JOIN thread_associated_data '
                          'ON thread_associated_data.threadUniqueId = model_TSThread.uniqueId')
        cursor = connection.cursor()
        cursor.execute(f'''
        SELECT {_select_list(columns, 'model_TSThread',
                             ['creationDate', 'contactPhoneNumber', 'contactUUID',
                              'groupModel', 'messageDraft', 'uniqueId', 'shouldThreadBeVisible'])},
            {_select_list(state_columns, state_table,
                          ['isArchived', 'isMarkedUnread', 'mutedUntilTimestamp'])},
            (SELECT count(*) FROM model_TSInteraction
             WHERE model_TSInteraction.uniqueThreadId = model_TSThread.uniqueId)
        FROM model_TSThread
        {state_join}
        ORDER BY model_TSThread.creationDate
        ''')
        for (created, phone_number, uuid, group_model, draft, thread_id, visible, archived,
             marked_unread, muted_until, record_count) in cursor:
            data_list.append((
                convert_unix_ts_to_utc(created) if created else '',
                phone_number or uuid or '',
                _group_name(group_model),
                ('Group' if group_model else 'One to one') if 'groupModel' in columns else '',
                record_count,
                _yes_no(visible),
                _yes_no(archived),
                _yes_no(marked_unread),
                draft or '',
                convert_unix_ts_to_utc(muted_until) if muted_until else '',
                thread_id or '',
            ))
        connection.close()

    data_headers = (
        ('Thread Record Created', 'datetime'),
        'Conversation With',
        'Group Name',
        'Type',
        'Record Count',
        'Visible',
        'Archived',
        'Marked Unread',
        'Draft Message',
        ('Muted Until', 'datetime'),
        'Thread ID',
    )
    return data_headers, data_list, source_path
