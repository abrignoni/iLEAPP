__artifacts_v2__ = {
    "weChatMessages": {
        "name": "WeChat - Messages",
        "description": "Chat messages from the WeChat (Weixin) iOS client",
        "author": "@AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2026-09-22",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Messages were seen on a private sample in tables named Chat_ followed by 32 hex characters, "
                 "spread across MM.sqlite and message_N.sqlite in the account's DB folder. Every such table in "
                 "those databases is read. CreateTime is the stored column read as Unix seconds in UTC; whether "
                 "it marks sending, receipt or storage is not established. Direction is the Des column and is "
                 "reported as stored, because no source for the mapping of its two values was established from "
                 "the closed source client. Type is the client's message type integer, reported as stored, "
                 "without a mapping. Chat Partner is the Friend table userName whose MD5 equals the 32 "
                 "characters in the table name, and Chat Partner Name is that row's nickname where the contact "
                 "store holds one. A message table with no matching Friend row is still reported, with the id "
                 "and name blank. The cells are also blank when no contact database was found for the account "
                 "folder. The account id is the MD5 folder under Documents, and every account folder in the "
                 "extraction is read. Message holds text stored in the clear as stored, and a blob decoded as "
                 "UTF-8 with undecodable bytes replaced. A blob that starts with the zstd frame magic bytes is "
                 "decompressed first when the frame was made without a dictionary and the Python running the "
                 "artifact has compression.zstd (3.14 and later); otherwise Message is a placeholder naming the "
                 "dictionary id (0 for a frame made without one on an older Python). The dictionaries were not "
                 "found in the database or the app container of the private sample. For a placeholder row, when "
                 "the client's search index (fts/fts_message.db) holds a document for the same contact, "
                 "MesLocalID and CreateTime, Message holds the indexed text and Message Source is 'search "
                 "index'; otherwise Message Source is 'message table'. The index columns read (c0 the text, c1 "
                 "CreateTime, c2 MesLocalID, c5 the user id) were mapped on a private sample. The indexed text "
                 "is what the client stored for search, not the decompressed body; for types other than 1 what "
                 "it holds was not established. Attachment File and Attachment Files are matched by name only: "
                 "the files under Documents/<account>/Img, Audio, Video or OpenData/<the 32 characters of the "
                 "row's Chat_ table name>/<the row's MesLocalID>.<suffix>, not by size or time. They are listed "
                 "other files first, then partial recordings (_tmp) and .txt files, then thumbnails (_thum), and "
                 "Attachment File is the first of them. Rows of the account that share the Chat_ table and "
                 "MesLocalID all list the same files. Some .aud and .pic files are in the client's own audio "
                 "and picture formats, which are not converted. Chat Table is the message table the row was "
                 "read from. Chat Type is Group when Chat Partner ends with @chatroom, the suffix the group ids "
                 "of a private sample carried, Private for another resolved id, and empty when the table is not "
                 "resolved. The zstd, search index and attachment readings were seen on a private sample.",
        "paths": ('*/Documents/*/DB/message_*.sqlite*',
                  '*/Documents/*/DB/MM.sqlite*',
                  '*/Documents/*/DB/WCDB_Contact.sqlite*',
                  '*/Documents/*/fts/fts_message.db*',
                  '*/Documents/*/Img/????????????????????????????????/*',
                  '*/Documents/*/Audio/????????????????????????????????/*',
                  '*/Documents/*/Video/????????????????????????????????/*',
                  '*/Documents/*/OpenData/????????????????????????????????/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 0 rows"
        }
    },
    "weChatMediaFiles": {
        "name": "WeChat - Media Files",
        "description": "Files the WeChat (Weixin) iOS client keeps per chat under the account folder (Img, Audio, "
                       "Video, OpenData), each with the message row it belongs to or the reason it has none",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file under Documents/<account>/Img, Audio, Video or OpenData/<32 hex characters>/"
                 "<number>.<suffix>, matched to a message by name only. The folder's 32 characters are those of a "
                 "Chat_ table name and the number is a MesLocalID: Message Row is 'Row found' when that Chat_ "
                 "table holds a row with that MesLocalID (the row shown in WeChat - Messages, whose CreateTime, "
                 "direction, type and chat are repeated here), 'No row with this MesLocalID' when the table holds "
                 "none, 'More than one row with this MesLocalID' when the account's message databases hold "
                 "several (the row columns are then blank), 'No Chat_ table for this folder' when no message "
                 "database of the account has that table, "
                 "and 'Not compared' when a message database or a Chat_ table of the account could not be read. "
                 "A file without a row may belong to a deleted message; that is not established. The type of "
                 "each file is read from its content, not from its suffix. Seen on a private sample.",
        "paths": ('*/Documents/*/DB/message_*.sqlite*',
                  '*/Documents/*/DB/MM.sqlite*',
                  '*/Documents/*/DB/WCDB_Contact.sqlite*',
                  '*/Documents/*/fts/fts_message.db*',
                  '*/Documents/*/Img/????????????????????????????????/*',
                  '*/Documents/*/Audio/????????????????????????????????/*',
                  '*/Documents/*/Video/????????????????????????????????/*',
                  '*/Documents/*/OpenData/????????????????????????????????/*'),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 0 rows"
        }
    },
    "weChatContacts": {
        "name": "WeChat - Contacts",
        "description": "Contacts recorded by the WeChat (Weixin) iOS client",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-22",
        "last_update_date": "2026-09-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the Friend table of WCDB_Contact.sqlite. A row is a contact record "
                 "the client holds. On the two devices tested the table also held WeChat's own "
                 "official accounts (WeChat-Team, File Transfer, New Friends and the like), so a "
                 "row is not by itself evidence that the account communicated with that contact. "
                 "WeChat ID is the userName column. Nickname is read from the first protobuf "
                 "field of the dbContactRemark blob, which held the contact's display name on "
                 "every row checked against a known official account (the WeChat-Team, File "
                 "Transfer and New Friends accounts each resolved to their published name). The "
                 "other fields of that blob are not decoded here, because no source for their "
                 "meaning in the closed source client was established. Type is reported as "
                 "stored. Field mapping was done against two private samples; no sample data is "
                 "recorded for them.",
        "paths": ('*/Documents/*/DB/WCDB_Contact.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users"
    },
    "weChatMoments": {
        "name": "WeChat - Moments",
        "description": "Moments (timeline) posts cached by the WeChat (Weixin) iOS client",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from every wc/wcN_N.db in the account folder: the Buffer column of MyWC_Timeline01, of "
                 "the per-contact MyWC01_ tables, of WCTogether_ tables and of timeline_micro_merchant_feed01, "
                 "decoded with the vendored blackboxprotobuf. MyWC_Message01 and MyWC_Stranger_Message, which may "
                 "hold likes and comments, are not read. Every Buffer is a protobuf with no published schema; "
                 "the fields were mapped against a private sample. A post cached in more than one table of a "
                 "file is reported once, keyed by its id (field 2); a post with no id is always reported. "
                 "Author is field 5 and Author Name field 6. Created is field 7 read as Unix seconds in UTC; "
                 "whether it marks posting or caching is not established. Text is field 23. Content Type is "
                 "field 5 of the content object (field 18), reported as stored. Title, Description and Link are "
                 "fields 1, 2 and 3 of the content object. Media URLs are the first URL of each attachment in "
                 "the content object's attachment list (field 11); the files are the client's remote URLs and "
                 "no cached copy is linked. Longitude and Latitude are the two doubles at fields 39.2 and 39.3, "
                 "blank when both are 0 or absent; the assignment of each to latitude or longitude rests on "
                 "their ranges on a private sample, not on a published source. Place holds the strings of "
                 "fields 19.1 to 19.5 as stored, joined with a comma. A Buffer that does not parse as a "
                 "protobuf gives no row. A cached post is not by itself evidence that the account viewed it.",
        "paths": ('*/Documents/*/wc/wc*.db*',),
        "output_types": "all",
        "artifact_icon": "image",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 0 rows"
        }
    },
}

import collections
import hashlib
import os
import re

from scripts.blackboxprotobuf.lib.types.varint import decode_uvarint
from scripts.ilapfuncs import (artifact_processor, check_in_media, get_sqlite_db_records, convert_unix_ts_to_utc)
from scripts import blackboxprotobuf

try:
    from compression import zstd  # Python 3.14 and later
except ImportError:
    zstd = None

CHAT_TABLE = re.compile(r'^Chat_[0-9a-f]{32}$')
# Chat_<md5>: the 32 hex after the underscore is MD5(userName).
CHAT_MD5 = re.compile(r'^Chat_([0-9a-f]{32})')


def _account_dir(path):
    """The .../Documents/<md5> account directory a WeChat store sits in."""
    found = re.match(r'(?P<root>.*/Documents/[0-9a-f]{32})/', path.replace('\\', '/'))
    if found:
        return found.group('root')
    return os.path.dirname(os.path.dirname(path.replace('\\', '/')))


ZSTD_MAGIC = bytes.fromhex('28b52ffd')
UNDECODED = '[zstd-compressed body'


def _body(value):
    """A message body as text. WCDB stores some bodies as zstd frames (WCDB_CT_Message 2): frames
    made without a dictionary are decompressed; the others name the dictionary they need."""
    if not isinstance(value, (bytes, bytearray)):
        return value or ''
    value = bytes(value)
    if not value.startswith(ZSTD_MAGIC) or len(value) < 6:
        return value.decode('utf-8', 'replace')
    if zstd is not None:
        try:
            return zstd.decompress(value).decode('utf-8', 'replace')
        except zstd.ZstdError:
            pass
    descriptor = value[4]
    size = (0, 1, 2, 4)[descriptor & 3]
    start = 5 if descriptor & 0x20 else 6
    dict_id = int.from_bytes(value[start:start + size], 'little') if size else 0
    return f'{UNDECODED}, dictionary {dict_id}: not decoded]'


def _tables(db_path):
    return [row[0] for row in get_sqlite_db_records(
        db_path, "SELECT name FROM sqlite_master WHERE type='table'")]


def _nickname(blob):
    """The display name WeChat packs in the first field of dbContactRemark."""
    if not blob:
        return ''
    try:
        decoded, _ = blackboxprotobuf.decode_message(bytes(blob))
    except Exception:  # pylint: disable=broad-exception-caught
        return ''
    value = decoded.get('1')
    if isinstance(value, (bytes, bytearray)):
        try:
            return bytes(value).decode('utf-8')
        except UnicodeDecodeError:
            return ''
    return ''


def _friends_by_md5(contact_path):
    """MD5(userName) -> (userName, nickname), for linking a Chat table to a contact."""
    by_md5 = {}
    if not contact_path:
        return by_md5
    for row in get_sqlite_db_records(contact_path, 'SELECT userName, dbContactRemark FROM Friend'):
        user = row[0]
        if not isinstance(user, str) or not user:
            continue
        by_md5[hashlib.md5(user.encode('utf-8')).hexdigest()] = (user, _nickname(row[1]))
    return by_md5


def _stores(context):
    """Group WeChat message databases, the contact store and the search index by account directory."""
    grouped = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        name = os.path.basename(file_found.replace('\\', '/'))
        entry = grouped.setdefault(_account_dir(file_found), {})
        if name == 'WCDB_Contact.sqlite':
            entry['contact'] = file_found
        elif name == 'MM.sqlite' or re.match(r'message_\d+\.sqlite$', name):
            entry.setdefault('messages', []).append(file_found)
        elif name == 'fts_message.db':
            entry['fts'] = file_found
    return grouped


def _search_index(fts_path):
    """(MD5(userName), MesLocalID, CreateTime) -> text from the client's message search index, None when
    two documents under the same key differ."""
    docs = {}
    if not fts_path:
        return docs
    tables = set(_tables(fts_path))
    if 'fts_username_id' not in tables:
        return docs
    users = {row[0]: row[1] for row in
             get_sqlite_db_records(fts_path, 'SELECT usernameid, UsrName FROM fts_username_id')}
    for n in range(4):
        if f'fts5_message_table_{n}_content' not in tables:
            continue
        for text, created, local_id, user_id in get_sqlite_db_records(
                fts_path, f'SELECT c0, c1, c2, c5 FROM fts5_message_table_{n}_content'):
            user = users.get(user_id)
            if isinstance(user, str) and user and local_id is not None:
                key = (hashlib.md5(user.encode('utf-8')).hexdigest(), local_id, created)
                text = text or ''
                docs[key] = text if docs.get(key, text) == text else None
    return docs


# A file WeChat keeps for a message: Documents/<account>/<folder>/<MD5 of the Chat_ table>/<MesLocalID>.<suffix>.
_MEDIA = re.compile(r'(?P<account>.*/Documents/[0-9a-f]{32})/(?P<folder>Img|Audio|Video|OpenData)/'
                    r'(?P<chat>[0-9a-f]{32})/(?P<id>\d+)(\.[^/]*)?$')


def _media_files(context):
    """(account directory, chat MD5, MesLocalID) -> [(path, folder, file name)]: other files first, then partial
    recordings (_tmp) and .txt files, then thumbnails (_thum)."""
    files = collections.defaultdict(list)
    for file_found in context.get_files_found():
        file_found = str(file_found)
        found = _MEDIA.match(file_found.replace('\\', '/'))
        if found and os.path.isfile(file_found):
            name = os.path.basename(file_found.replace('\\', '/'))
            files[(found['account'], found['chat'], int(found['id']))].append((file_found, found['folder'], name))
    for found in files.values():
        found.sort(key=lambda f: (f[2].endswith('_thum'), f[2].endswith('_tmp') or f[2].endswith('.txt'), f[2]))
    return files


def _chat_type(user):
    """Group for a WeChat group id (@chatroom), Private for another resolved id, '' when unresolved."""
    return '' if not user else 'Group' if user.endswith('@chatroom') else 'Private'


# One WeChat - Messages row: key (account directory, chat MD5, MesLocalID) and the stored values.
_Row = collections.namedtuple('_Row', 'key created des type message source user nickname stores')


def _message_rows(context):
    """The rows of the Chat_ tables, the source paths, and per account directory (whether every message
    database and Chat_ table could be read, the Chat_ tables read)."""
    rows, source_paths, accounts = [], [], {}
    for account, entry in sorted(_stores(context).items()):
        message_dbs = entry.get('messages') or []
        if not message_dbs:
            continue
        friends = _friends_by_md5(entry.get('contact'))
        index = _search_index(entry.get('fts'))
        compared, tables, from_index = True, set(), 0
        for db_path in sorted(message_dbs):
            count = 0
            names = get_sqlite_db_records(db_path, "SELECT name FROM sqlite_master WHERE type='table'")
            if isinstance(names, list):
                compared = False
            for table in [name[0] for name in names]:
                found = CHAT_MD5.match(table)
                if not found or not CHAT_TABLE.match(table):
                    continue
                user, nickname = friends.get(found.group(1), ('', ''))
                query = f'SELECT CreateTime, Des, Type, Message, MesLocalID FROM "{table}"'
                records = get_sqlite_db_records(db_path, query)
                if isinstance(records, list):
                    compared = False
                    continue
                tables.add(table)
                for row in records:
                    message, source = _body(row[3]), 'message table'
                    doc = index.get((found.group(1), row[4], row[0]))
                    if isinstance(message, str) and message.startswith(UNDECODED) and doc:
                        message, source = doc, 'search index'
                        from_index += 1
                    rows.append(_Row(
                        (account, found.group(1), row[4]),
                        convert_unix_ts_to_utc(row[0]) if row[0] else '',
                        row[1] if row[1] is not None else '',
                        row[2] if row[2] is not None else '',
                        message, source, user, nickname,
                        (db_path, entry['contact']) if user else (db_path,)))
                    count += 1
            if count:
                source_paths.append(db_path)
        if from_index:
            source_paths.append(entry['fts'])
        accounts[account] = (compared, tables)
    return rows, source_paths, accounts


@artifact_processor
def weChatMessages(context):
    data_headers = (
        ('CreateTime', 'datetime'),
        'Direction (as stored)',
        'Type (as stored)',
        'Message',
        'Chat Partner',
        'Chat Partner Name',
        ('Attachment File', 'media'),
        'Attachment Files',
        'Message Source',
        'Chat Type',
        'Chat Table',
    )
    files = _media_files(context)
    rows, source_paths, _ = _message_rows(context)
    data_list = []
    for row in rows:
        found = files.get(row.key, ())
        data_list.append((
            row.created, row.des, row.type, row.message, row.user, row.nickname,
            (check_in_media(found[0][0], found[0][2]) or '') if found else '',
            '\n'.join(f[2] for f in found),
            row.source, _chat_type(row.user), f'Chat_{row.key[1]}',
        ))
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def weChatMediaFiles(context):
    data_headers = (
        ('CreateTime', 'datetime'),
        ('File', 'media'),
        'File Name',
        'Folder',
        'Message Row',
        'Direction (as stored)',
        'Type (as stored)',
        'Chat Partner',
        'Chat Partner Name',
        'Chat Table',
        'MesLocalID',
    )
    files = _media_files(context)
    rows, _, accounts = _message_rows(context)
    by_key = collections.defaultdict(list)
    for row in rows:
        by_key[row.key].append(row)
    data_list, stores = [], []
    for (account, md5, local_id), found in sorted(files.items()):
        matches = by_key.get((account, md5, local_id), [])
        row = matches[0] if len(matches) == 1 else None
        compared, tables = accounts.get(account, (False, set()))
        if len(matches) > 1:
            state = 'More than one row with this MesLocalID'
        elif row:
            state = 'Row found'
            stores.extend(store for store in row.stores if store not in stores)
        elif not compared:
            state = 'Not compared'
        elif f'Chat_{md5}' in tables:
            state = 'No row with this MesLocalID'
        else:
            state = 'No Chat_ table for this folder'
        for path, folder, name in found:
            data_list.append((
                row.created if row else '',
                check_in_media(path, name) or '',
                name, folder, state,
                row.des if row else '', row.type if row else '',
                row.user if row else '', row.nickname if row else '',
                f'Chat_{md5}', local_id,
            ))
    return data_headers, data_list, '\n'.join([path for found in files.values() for path, _, _ in found] + stores)


@artifact_processor
def weChatContacts(context):
    data_headers = (
        'WeChat ID',
        'Nickname',
        'Type (as stored)',
        'Source File',
    )
    data_list = []
    source_paths = []

    for _, entry in sorted(_stores(context).items()):
        contact_path = entry.get('contact')
        if not contact_path:
            continue
        rows = 0
        for row in get_sqlite_db_records(contact_path,
                                         'SELECT userName, dbContactRemark, type FROM Friend'):
            if not row[0]:
                continue
            data_list.append((
                row[0],
                _nickname(row[1]),
                row[2] if row[2] is not None else '',
                context.get_relative_path(contact_path),
            ))
            rows += 1
        if rows:
            source_paths.append(contact_path)

    return data_headers, data_list, '\n'.join(source_paths)


FEED_TABLE = re.compile(r'^(MyWC_Timeline01|MyWC01_[0-9a-f]{32}|WCTogether_[0-9a-f]{32}|timeline_micro_merchant_feed01)$')


def _decoded(buf, typedef):
    """The fields of a protobuf message decoded with typedef, or {} when buf is not one."""
    if not isinstance(buf, (bytes, bytearray)):
        return {}
    try:
        return blackboxprotobuf.decode_message(bytes(buf), typedef)[0]
    except Exception:  # pylint: disable=broad-exception-caught
        return {}


def _bytes_fields(*numbers):
    return {str(number): {'type': 'bytes', 'name': ''} for number in numbers}


_POST = {**_bytes_fields(2, 5, 6, 18, 19, 23, 39), '7': {'type': 'uint', 'name': ''}}
_CONTENT = {**_bytes_fields(1, 2, 3, 11), '5': {'type': 'uint', 'name': ''}}
_ATTACHMENT = _bytes_fields(13)
_URL = _bytes_fields(1)
_PLACE = _bytes_fields(1, 2, 3, 4, 5)
_WHERE = {'2': {'type': 'double', 'name': ''}, '3': {'type': 'double', 'name': ''}}


def _all(fields, number):
    value = fields.get(str(number), [])
    return value if isinstance(value, list) else [value]


def _first(fields, number, default=None):
    return (_all(fields, number) or [default])[0]


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode('utf-8', 'replace')
    return ''


def _attachments(buf):
    """The attachment list: varint-length-prefixed protobuf messages, one per attachment."""
    out, i = [], 0
    if not isinstance(buf, (bytes, bytearray)):
        return out
    try:
        while i < len(buf):
            size, i = decode_uvarint(buf, i)
            if size > len(buf) - i:
                break
            entry = _decoded(buf[i:i + size], _ATTACHMENT)
            if entry:
                out.append(entry)
            i += size
    except Exception:  # pylint: disable=broad-exception-caught
        pass
    return out


@artifact_processor
def weChatMoments(context):
    data_headers = (
        ('Created', 'datetime'),
        'Author',
        'Author Name',
        'Text',
        'Content Type (as stored)',
        'Title',
        'Description',
        'Link',
        'Media Count',
        'Media URLs',
        ('Latitude', 'latitude'),
        ('Longitude', 'longitude'),
        'Place (as stored)',
        'Post ID',
    )
    data_list = []
    source_paths = []
    seen = set()

    for file_found in sorted(str(path) for path in context.get_files_found()):
        if not re.search(r'wc\d*_\d+\.db$', file_found):
            continue
        rows = 0
        for table in _tables(file_found):
            if not FEED_TABLE.match(table):
                continue
            for (buffer,) in get_sqlite_db_records(file_found, f'SELECT Buffer FROM "{table}"'):
                if not isinstance(buffer, (bytes, bytearray)):
                    continue
                post = _decoded(buffer, _POST)
                post_id = _text(_first(post, 2))
                if not post or (post_id and (file_found, post_id) in seen):
                    continue
                seen.add((file_found, post_id))
                content = _decoded(_first(post, 18, b''), _CONTENT)
                media = [m for raw in _all(content, 11) for m in _attachments(raw)]
                urls = [_text(_first(_decoded(_first(m, 13, b''), _URL), 1)) for m in media]
                where = _decoded(_first(post, 39, b''), _WHERE)
                lon, lat = _first(where, 2), _first(where, 3)
                located = lat is not None and lon is not None and bool(lat or lon)
                place = _decoded(_first(post, 19, b''), _PLACE)
                created = _first(post, 7)
                data_list.append((
                    convert_unix_ts_to_utc(created) if created else '',
                    _text(_first(post, 5)),
                    _text(_first(post, 6)),
                    _text(_first(post, 23)),
                    _first(content, 5, ''),
                    _text(_first(content, 1)),
                    _text(_first(content, 2)),
                    _text(_first(content, 3)),
                    len(media),
                    '\n'.join(u for u in urls if u),
                    lat if located else '',
                    lon if located else '',
                    ', '.join(t for t in (_text(_first(place, n)) for n in range(1, 6)) if t),
                    post_id,
                ))
                rows += 1
        if rows:
            source_paths.append(file_found)

    return data_headers, data_list, '\n'.join(source_paths)
