__artifacts_v2__ = {
    "bumbleMessages": {
        "name": "Bumble - Messages",
        "description": "Bumble chat messages read from the app's Chat.sqlite database",
        "author": "@KevinPagano3",
        "creation_date": "2022-04-16",
        "last_update_date": "2026-10-14",
        "requirements": "none",
        "category": "Dating",
        "notes": "One row per database2 entry that decodes to a plist with a self.dateCreated value "
                 "and has a row in secondaryIndex_isReadIndex; entries without either are not "
                 "listed. Only the first Chat.sqlite matched is read. Created Timestamp and "
                 "Modified Timestamp are the entry's self.dateCreated and self.dateModified values "
                 "read as Unix timestamps, with the unit taken from the value's size, and shown "
                 "in UTC. On abe_ios16 and jess_ios15 Modified Timestamp was equal to Created "
                 "Timestamp on every row; both are kept because they are read from separate "
                 "keys. Message Direction and Message Read come "
                 "from the isIncoming and isRead columns of that index, shown as Incoming or "
                 "Outgoing and as Yes or blank. What sets isRead is not established. "
                 "Collection is the entry's collection value in database2, shown as stored; "
                 "the conversation view groups messages by it. What the value identifies is "
                 "not established.",
        "paths": ('**/Library/Caches/Chat.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Bumble: Dating & Friends App 5.319.0 | 40 rows",
            "jess_ios15": "iOS 15.0.2 | Bumble - Dating. Friends. Bizz 5.247.0 | 8 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Collection",
                "conversationLabelColumn": "Collection",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Created Timestamp",
                "senderColumn": "Sender ID"
            }
        }
    },
    "bumbleAccount": {
        "name": "Bumble - Account Details",
        "description": "Bumble local user account details (user id/name, app version, the location stored under the app's lastLocation key)",
        "author": "@KevinPagano3",
        "creation_date": "2022-04-16",
        "last_update_date": "2026-06-24",
        "requirements": "none",
        "category": "Dating",
        "notes": "The Timestamp row is the lastLocation key's stored time read as "
                 "Cocoa/Mac absolute time, cut to whole seconds and converted to UTC. "
                 "What position the app stores under that key, and when it is refreshed, "
                 "is not established. Only the first yap-database.sqlite matched is "
                 "read.",
        "paths": ('**/Documents/yap-database.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Bumble: Dating & Friends App 5.319.0 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | Bumble - Dating. Friends. Bizz 5.247.0 | 6 rows",
        }
    }
}

import io
import plistlib

import nska_deserialize as nd

from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records, logfunc,
                               convert_unix_ts_to_utc, convert_cocoa_core_data_ts_to_utc)

_PLIST_ERRORS = (nd.DeserializeError, nd.biplist.NotBinaryPlistException,
                 nd.biplist.InvalidPlistException, nd.plistlib.InvalidFileException,
                 nd.ccl_bplist.BplistError, ValueError, TypeError, OSError, OverflowError)


def _load_blob_plist(blob):
    """Decode a YapDatabase value blob: NSKeyedArchiver via nska_deserialize, otherwise plain plist."""
    if blob is None:
        return None
    obj = io.BytesIO(blob)
    if blob.find(b'NSKeyedArchiver') == -1:
        try:
            return plistlib.load(obj)
        except (plistlib.InvalidFileException, ValueError, OSError):
            return None
    try:
        return nd.deserialize_plist(obj)
    except _PLIST_ERRORS as ex:
        logfunc(f'Bumble: failed to read plist, error was: {ex}')
        return None


@artifact_processor
def bumbleMessages(context):
    data_headers = (('Created Timestamp', 'datetime'), ('Modified Timestamp', 'datetime'),
                    'Message Direction', 'Sender ID', 'Collection', 'Message', 'Receiver ID', 'Message Read')
    data_list = []

    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('Chat.sqlite'):
            source_path = file_found
            break
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        database2.data,
        CASE secondaryIndex_isReadIndex.isIncoming WHEN 0 THEN 'Outgoing' WHEN 1 THEN 'Incoming' END,
        database2.collection,
        CASE secondaryIndex_isReadIndex.isRead WHEN 0 THEN '' WHEN 1 THEN 'Yes' END
    FROM database2
    JOIN secondaryIndex_isReadIndex ON database2.rowid = secondaryIndex_isReadIndex.rowid
    '''
    for row in get_sqlite_db_records(source_path, query):
        plist = _load_blob_plist(row[0])
        if not isinstance(plist, dict) or 'self.dateCreated' not in plist:
            continue
        data_list.append((convert_unix_ts_to_utc(plist['self.dateCreated']),
                          convert_unix_ts_to_utc(plist.get('self.dateModified')),
                          row[1],  # Message Direction
                          plist.get('self.fromPersonUid', ''),
                          row[2],  # Collection
                          plist.get('self.messageText', ''),
                          plist.get('self.toPersonUid', ''),
                          row[3]))  # Message Read

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def bumbleAccount(context):
    data_headers = ('Key', 'Value')
    data_list = []

    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('yap-database.sqlite'):
            source_path = file_found
            break
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT data, key FROM database2
    WHERE key IN ('lastLocation', 'appVersion', 'userName', 'userId')
    '''
    for row in get_sqlite_db_records(source_path, query):
        plist = _load_blob_plist(row[0])
        if not isinstance(plist, dict):
            continue
        key = row[1]
        if key == 'userId':
            data_list.append(('User ID', str(plist.get('root', ''))))
        elif key == 'userName':
            data_list.append(('User Name', str(plist.get('root', ''))))
        elif key == 'appVersion':
            data_list.append(('App Version', str(plist.get('root', ''))))
        elif key == 'lastLocation':
            ts = plist.get('kCLLocationCodingKeyTimestamp')
            if ts is not None:
                data_list.append(('Timestamp', str(convert_cocoa_core_data_ts_to_utc(int(ts)))))
            data_list.append(('Last Latitude', plist.get('kCLLocationCodingKeyRawCoordinateLatitude', '')))
            data_list.append(('Last Longitude', plist.get('kCLLocationCodingKeyRawCoordinateLongitude', '')))

    return data_headers, data_list, context.get_relative_path(source_path)
