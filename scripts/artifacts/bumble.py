__artifacts_v2__ = {
    "bumbleMessages": {
        "name": "Bumble - Messages",
        "description": "Bumble chat messages read from the app's Chat.sqlite database, with the "
                       "stored delivery status, server error and attached media kind",
        "author": "@KevinPagano3",
        "creation_date": "2022-04-16",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Dating",
        "notes": "One row per database2 entry that decodes to a plist with a self.dateCreated value "
                 "and has a row in secondaryIndex_isReadIndex; entries without either are not "
                 "listed. The file is matched by its name in any Library/Caches folder of the "
                 "extraction, the first one matched is read, and this artifact does not check that "
                 "it is Bumble's. In an iTunes backup the source path names the app's bundle ID; in "
                 "a full file system extraction it names the container by a GUID. Sender ID, Receiver ID and Message are the entry's "
                 "self.fromPersonUid, self.toPersonUid and self.messageText values, shown as "
                 "stored. "
                 "Created Timestamp and "
                 "Modified Timestamp are the entry's self.dateCreated and self.dateModified values "
                 "read as Unix timestamps, with the unit taken from the value's size, and shown "
                 "in UTC. On abe_ios16 and jess_ios15 Modified Timestamp was equal to Created "
                 "Timestamp on every row; both are kept because they are read from separate "
                 "keys. Which event sets either time is not established. "
                 "Message Direction and Message Read come "
                 "from the isIncoming and isRead columns of that index, shown as Incoming or "
                 "Outgoing and as Yes or blank. What sets isRead is not established. On those two "
                 "images it was 1 only on Incoming rows, so a blank on an Outgoing row does not "
                 "show that the recipient left the message unread. "
                 "Collection is the entry's collection value in database2, shown as stored; "
                 "the conversation view groups messages by it. What the value identifies is "
                 "not established. "
                 "Delivery Status and Message Type are the entry's self.deliveryStatus and "
                 "self.messageType values, shown as stored; what each value means is not "
                 "established. Server Error is the text in the entry's stored server error "
                 "object (self.errorMessage, class BMServerErrorMessage): fields 5 and 2 of its "
                 "protobuf message. An error object with no text in those fields is shown as "
                 "Present, text not decoded. One Outgoing row, on jess_ios15, had a server error, "
                 "and it was the only row on the two images with a Delivery Status other than 0. "
                 "An Outgoing row does not by itself show that the message was delivered. "
                 "Media Kind says which media object the entry holds: GIF (self.gifMessageInfo), "
                 "Video (self.video) or Photo (a photo item in self.mediaContent). It is blank when "
                 "the entry holds none of them. The media file is not shown, nor is any link the "
                 "media object stores. "
                 "On abe_ios16 14 of 40 rows and on jess_ios15 1 of 8 rows had a Message Type "
                 "other than 1, and 5 and 1 rows had a media object.",
        "paths": ('**/Library/Caches/Chat.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Bumble: Dating & Friends App 5.315.0 | 40 rows",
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
        "description": "Bumble local user account details (user id/name, app version, the location and its horizontal accuracy stored under the app's lastLocation key)",
        "author": "@KevinPagano3",
        "creation_date": "2022-04-16",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Dating",
        "notes": "The Timestamp row is the lastLocation key's stored time read as "
                 "Cocoa/Mac absolute time, cut to whole seconds and converted to UTC. "
                 "What position the app stores under that key, and when it is refreshed, "
                 "is not established. Last Latitude and Last Longitude are the record's "
                 "RawCoordinate values. Horizontal Accuracy is the record's "
                 "kCLLocationCodingKeyHorizontalAccuracy value as stored. Apple's Core Location "
                 "documentation gives the CLLocation property horizontalAccuracy as a radius in "
                 "meters, with a negative value for a coordinate that is not valid. The "
                 "record does not name its class, so reading the key as that property rests on the "
                 "key's name. The record also holds Coordinate and RawHorizontalAccuracy values, "
                 "which are not shown; on abe_ios16 and jess_ios15 they were equal to the values "
                 "shown. Its other values, such as altitude and speed, are not shown. The file is "
                 "matched by its name in any Documents folder of the extraction, the first one "
                 "matched is read, and this artifact does not check that it is Bumble's. In an iTunes "
                 "backup the source path names the app's bundle ID; in a full file system extraction "
                 "it names the container by a GUID.",
        "paths": ('**/Documents/yap-database.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Bumble: Dating & Friends App 5.315.0 | 7 rows",
            "jess_ios15": "iOS 15.0.2 | Bumble - Dating. Friends. Bizz 5.247.0 | 7 rows",
        }
    }
}

import io
import plistlib
import struct

import nska_deserialize as nd
from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records, logfunc,
                               convert_unix_ts_to_utc, convert_cocoa_core_data_ts_to_utc)

_PLIST_ERRORS = (nd.DeserializeError, nd.biplist.NotBinaryPlistException,
                 nd.biplist.InvalidPlistException, nd.plistlib.InvalidFileException,
                 nd.ccl_bplist.BplistError, ValueError, TypeError, OSError, OverflowError)

_PROTOBUF_ERRORS = (DecodeError, struct.error, ValueError, TypeError, KeyError, IndexError)

# The two text fields of a stored server error; the other fields are left to the decoder.
_SERVER_ERROR_TYPES = {'2': {'type': 'bytes', 'name': ''}, '5': {'type': 'bytes', 'name': ''}}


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


def _server_error(error):
    """Text of an entry's stored server error object, '' when the entry holds none."""
    if not isinstance(error, dict):
        return ''
    data = error.get('$1')
    data = data.get('NS.data') if isinstance(data, dict) else None
    texts = []
    if data:
        try:
            message, _ = blackboxprotobuf.decode_message(bytes(data), _SERVER_ERROR_TYPES)
            texts = [message[field].decode('utf-8') for field in ('5', '2')
                     if isinstance(message.get(field), bytes)]
        except _PROTOBUF_ERRORS as ex:
            logfunc(f'Bumble: a stored server error was not decoded: {ex}')
    return ' - '.join(text for text in texts if text) or 'Present, text not decoded'


def _media_kind(plist):
    """Which media objects the entry holds, by the key that holds them."""
    kinds = []
    if isinstance(plist.get('self.gifMessageInfo'), dict):
        kinds.append('GIF')
    if isinstance(plist.get('self.video'), dict):
        kinds.append('Video')
    content = plist.get('self.mediaContent')
    if isinstance(content, dict) and isinstance(content.get('self.photoItem'), dict):
        kinds.append('Photo')
    return ', '.join(kinds)


@artifact_processor
def bumbleMessages(context):
    data_headers = (('Created Timestamp', 'datetime'), ('Modified Timestamp', 'datetime'),
                    'Message Direction', 'Sender ID', 'Collection', 'Message', 'Receiver ID', 'Message Read',
                    'Delivery Status', 'Server Error', 'Message Type', 'Media Kind')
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
                          row[3],  # Message Read
                          plist.get('self.deliveryStatus', ''),
                          _server_error(plist.get('self.errorMessage')),
                          plist.get('self.messageType', ''),
                          _media_kind(plist)))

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
            data_list.append(('Horizontal Accuracy',
                              plist.get('kCLLocationCodingKeyHorizontalAccuracy', '')))

    return data_headers, data_list, context.get_relative_path(source_path)
