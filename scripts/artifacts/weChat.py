__artifacts_v2__ = {
    "weChatMessages": {
        "name": "WeChat - Messages",
        "description": "Chat messages from the WeChat (Weixin) iOS client, with the body as stored",
        "author": "@AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2026-09-22",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "On the two devices tested, messages were held in tables named Chat_ followed by "
                 "32 hex characters, spread across MM.sqlite and message_N.sqlite in the "
                 "account's DB folder. Every such table in those databases is read. On the two "
                 "devices tested the message body was in the clear, so the Message column carries "
                 "the text as stored; a row whose type is not text carries the client's own "
                 "payload for that type instead, also as stored. CreateTime is the stored column "
                 "read as Unix seconds in UTC; whether it marks sending, receipt or storage is "
                 "not established. Direction is the Des column and is reported as stored, because "
                 "no source for the mapping of its two values was established from the closed "
                 "source client; it held 0 and 1 on both devices. Type is the client's message "
                 "type integer, reported as stored: the text messages held type 1, and the other "
                 "values are reported as stored, without a mapping. Chat Partner is the Friend "
                 "table userName whose MD5 equals the 32 characters in the table name, and Chat "
                 "Partner Name is that row's nickname where the contact store holds one. A "
                 "message table with no matching Friend row is still reported, with the id and "
                 "name blank. The cells are also blank when no contact database was found for the "
                 "account folder. Field mapping was done against private samples; no sample "
                 "data is recorded for them. The account id is the MD5 folder under Documents, "
                 "and every account folder in the extraction is read. Original contribution: @AlexisBrignoni, Claude. "
                 "Rows whose WCDB_CT_Message column is 2 hold the body as a zstd frame: a frame made "
                 "without a dictionary is decompressed where the Python running the artifact has "
                 "compression.zstd (3.14 and later), and a frame made with one is reported as a "
                 "placeholder naming the dictionary id, because the dictionary is not stored in the "
                 "database or the app container. On an older Python every frame is reported as a "
                 "placeholder, a frame made without a dictionary as dictionary 0. Dictionaries 3 and 5 "
                 "were seen on rows of many types (text, images, voice, links, locations and transfers "
                 "among them). For such a row, when the client's search index (fts/fts_message.db) "
                 "holds a document for the same contact and MesLocalID, Message carries the indexed "
                 "text and Message Source is 'search index'; otherwise Message Source is 'message "
                 "table'. The indexed text is what the client stored for search, not the decompressed "
                 "body; for types other than 1 what it holds was not established. A dictionary frame "
                 "with no index document stays undecoded, so the content of such a row is not shown "
                 "here. A body stored as a blob that is not a zstd frame is decoded as UTF-8, with "
                 "undecodable bytes replaced. Attachment File is the file the client keeps for the row "
                 "under Documents/<account>/Img, Audio, Video or OpenData/<the 32 characters of the "
                 "row's Chat_ table name>/<the row's MesLocalID>.<suffix>, linked by these two "
                 "recorded values only, not by size or time; with several files the row's own file "
                 "comes before a thumbnail (_thum), a partial recording (_tmp) or a .txt file, and "
                 "Attachment Files names them all. The .aud files began with #!SILK and some .pic files "
                 "with wxgf, the client's own audio and picture formats, which are not converted. "
                 "Chat Table is the message table the row was read from. Chat Type is Group when Chat "
                 "Partner ends with @chatroom, Private for another resolved id, empty when the table "
                 "is not resolved. The zstd, search index and attachment readings were seen on a "
                 "private sample.",
        "paths": ('*/Documents/*/DB/message_*.sqlite*',
                  '*/Documents/*/DB/MM.sqlite*',
                  '*/Documents/*/DB/WCDB_Contact.sqlite*',
                  '*/Documents/*/fts/fts_message.db*',
                  '*/Documents/*/Img/????????????????????????????????/*',
                  '*/Documents/*/Audio/????????????????????????????????/*',
                  '*/Documents/*/Video/????????????????????????????????/*',
                  '*/Documents/*/OpenData/????????????????????????????????/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle"
    },
    "weChatMediaFiles": {
        "name": "WeChat - Media Files",
        "description": "Files the WeChat (Weixin) iOS client keeps per chat under the account folder (Img, Audio, "
                       "Video, OpenData), each with the message row it belongs to or the reason it has none",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file under Documents/<account>/Img, Audio, Video or OpenData/<32 hex characters>/"
                 "<number>.<suffix>. The folder's 32 characters are those of a Chat_ table name and the number is "
                 "a MesLocalID: Message Row is Live when that Chat_ table holds a row with that MesLocalID (the "
                 "row shown in WeChat - Messages, whose CreateTime, direction, type and chat are repeated here), "
                 "'No row with this MesLocalID' when the table holds none, 'No Chat_ table for this folder' when "
                 "no message database of the account has that table, and 'Not compared' when a message database "
                 "or a Chat_ table of the account could not be read. A file without a row may belong to a deleted "
                 "message; that is not established. The type of each file is read from its content, not from its "
                 "suffix. Seen on a private sample.",
        "paths": ('*/Documents/*/DB/message_*.sqlite*',
                  '*/Documents/*/DB/MM.sqlite*',
                  '*/Documents/*/DB/WCDB_Contact.sqlite*',
                  '*/Documents/*/fts/fts_message.db*',
                  '*/Documents/*/Img/????????????????????????????????/*',
                  '*/Documents/*/Audio/????????????????????????????????/*',
                  '*/Documents/*/Video/????????????????????????????????/*',
                  '*/Documents/*/OpenData/????????????????????????????????/*'),
        "output_types": "standard",
        "artifact_icon": "image"
    },
    "weChatContacts": {
        "name": "WeChat - Contacts",
        "description": "Contacts recorded by the WeChat (Weixin) iOS client",
        "author": "@AlexisBrignoni, Claude, @G33KF",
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
                 "stored. Field mapping was done against private samples; no sample data is "
                 "recorded for them.",
        "paths": ('*/Documents/*/DB/WCDB_Contact.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "users"
    },
    "weChatMoments": {
        "name": "WeChat - Moments",
        "description": "Moments (timeline) posts cached by the WeChat (Weixin) iOS client",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from wc/wc005_008.db in the account folder: the Buffer column of "
                 "MyWC_Timeline01, of the per-contact MyWC01_ tables, of WCTogether_ tables and of "
                 "timeline_micro_merchant_feed01. Every Buffer is a protobuf with no published "
                 "schema; the fields were mapped against a private sample, "
                 "and no sample data is recorded. A post cached in more than one table of a "
                 "file is reported once, keyed by its id (field 2). Author is field 5, which equalled "
                 "the row's FromUser column on every row of that extraction; Author Name is field 6. "
                 "Created is field 7 read as Unix seconds in UTC; it was the only field in the Unix "
                 "range on every row, and whether it marks posting or caching is not established. "
                 "Text is field 23. Content Type is field 5 of the content object (field 18), "
                 "reported as stored. "
                 "Title, Description and Link are fields 1, 2 and 3 of the content object. Media "
                 "URLs are the first URL of each attachment in the content object's attachment list "
                 "(field 11); the files are the client's remote URLs and no cached copy is linked. "
                 "Longitude and Latitude are the two doubles at fields 39.2 and 39.3, blank when both "
                 "are 0 or absent; the assignment of each to latitude or longitude rests on their "
                 "ranges in that extraction, not on a published source. Place holds the strings of "
                 "fields 19.1 to 19.5 as stored, joined with a comma. A Buffer that does not parse as "
                 "a protobuf gives no row. A cached post is not by itself evidence that the account "
                 "viewed it. Likes and comments were not present in this store on that extraction: "
                 "MyWC_Message01 and MyWC_Stranger_Message were empty, so none are reported.",
        "paths": ('*/Documents/*/wc/wc*.db*',),
        "output_types": "all",
        "artifact_icon": "image"
    },
}

import collections
import hashlib
import os
import re
import struct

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
        if not user:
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
    """(MD5(userName), MesLocalID) -> (text, CreateTime, userName) from the client's message search index."""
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
            if user and local_id is not None:
                docs[(hashlib.md5(user.encode('utf-8')).hexdigest(), local_id)] = (text or '', created, user)
    return docs


# A file WeChat keeps for a message: Documents/<account>/<folder>/<MD5 of the Chat_ table>/<MesLocalID>.<suffix>.
_MEDIA = re.compile(r'(?P<account>.*/Documents/[0-9a-f]{32})/(?P<folder>Img|Audio|Video|OpenData)/'
                    r'(?P<chat>[0-9a-f]{32})/(?P<id>\d+)(\.[^/]*)?$')


def _media_files(context):
    """(account directory, chat MD5, MesLocalID) -> [(path, folder, file name)], the message's own file before a
    thumbnail (_thum), a partial recording (_tmp) or a text file."""
    files = collections.defaultdict(list)
    for file_found in context.get_files_found():
        file_found = str(file_found)
        found = _MEDIA.match(file_found.replace('\\', '/'))
        if found and os.path.isfile(file_found):  # OpenData also holds folders named by MesLocalID
            name = os.path.basename(file_found.replace('\\', '/'))
            files[(found['account'], found['chat'], int(found['id']))].append((file_found, found['folder'], name))
    for found in files.values():
        found.sort(key=lambda f: (f[2].endswith('_thum'), f[2].endswith('_tmp') or f[2].endswith('.txt'), f[2]))
    return files


def _chat_type(user):
    """Group for a WeChat group id (@chatroom), Private for another resolved id, '' when unresolved."""
    return '' if not user else 'Group' if user.endswith('@chatroom') else 'Private'


# One WeChat - Messages row: key (account directory, chat MD5, MesLocalID) and the stored values.
_Row = collections.namedtuple('_Row', 'key created des type message source user nickname path')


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
            # get_sqlite_db_records returns [] when the query fails, its rows otherwise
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
                    doc = index.get((found.group(1), row[4]))
                    if isinstance(message, str) and message.startswith(UNDECODED) and doc and doc[0]:
                        message, source = doc[0], 'search index'
                        from_index += 1
                    rows.append(_Row(
                        (account, found.group(1), row[4]),
                        convert_unix_ts_to_utc(row[0]) if row[0] else '',
                        row[1] if row[1] is not None else '',
                        row[2] if row[2] is not None else '',
                        message, source, user, nickname, context.get_relative_path(db_path)))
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
        'Source File',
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
            row.created, row.des, row.type, row.message, row.user, row.nickname, row.path,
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
        'Source File',
    )
    files = _media_files(context)
    rows, _, accounts = _message_rows(context)
    by_key = {}
    for row in rows:
        by_key.setdefault(row.key, row)
    data_list = []
    for (account, md5, local_id), found in sorted(files.items()):
        row = by_key.get((account, md5, local_id))
        compared, tables = accounts.get(account, (False, set()))
        if row:
            state = 'Live'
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
                f'Chat_{md5}', local_id, context.get_relative_path(path),
            ))
    return data_headers, data_list, '\n'.join(path for found in files.values() for path, _, _ in found)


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


def _varint(buf, i):
    value = shift = 0
    while True:
        byte = buf[i]
        i += 1
        value |= (byte & 0x7f) << shift
        shift += 7
        if byte < 0x80:
            return value, i


def _fields(buf):
    """{field: [value, ...]} of a protobuf message, or {} when buf is not one."""
    if not isinstance(buf, (bytes, bytearray)):
        return {}
    out, i = {}, 0
    try:
        while i < len(buf):
            key, i = _varint(buf, i)
            field, wire = key >> 3, key & 7
            if wire == 0:
                value, i = _varint(buf, i)
            elif wire == 1:
                value = struct.unpack('<d', buf[i:i + 8])[0]
                i += 8
            elif wire == 5:
                value = buf[i:i + 4]
                i += 4
            elif wire == 2:
                size, i = _varint(buf, i)
                value = buf[i:i + size]
                if len(value) != size:
                    return {}
                i += size
            else:
                return {}
            out.setdefault(field, []).append(value)
    except (IndexError, struct.error):
        return {}
    return out if i == len(buf) else {}


def _first(fields, number, default=None):
    return fields.get(number, [default])[0]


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
            size, i = _varint(buf, i)
            out.append(_fields(buf[i:i + size]))
            i += size
    except IndexError:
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
        'Latitude',
        'Longitude',
        'Place (as stored)',
        'Post ID',
        'Source File',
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
                post = _fields(bytes(buffer))
                post_id = _text(_first(post, 2))
                if not post or (file_found, post_id) in seen:
                    continue
                seen.add((file_found, post_id))
                content = _fields(_first(post, 18, b''))
                media = [m for raw in content.get(11, []) for m in _attachments(raw)]
                urls = [_text(_first(_fields(_first(m, 13, b'')), 1)) for m in media]
                where = _fields(_first(post, 39, b''))
                lon, lat = _first(where, 2, 0.0), _first(where, 3, 0.0)
                place = _fields(_first(post, 19, b''))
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
                    lat if lat or lon else '',
                    lon if lat or lon else '',
                    ', '.join(t for t in (_text(_first(place, n)) for n in range(1, 6)) if t),
                    post_id,
                    context.get_relative_path(file_found),
                ))
                rows += 1
        if rows:
            source_paths.append(file_found)

    return data_headers, data_list, '\n'.join(source_paths)
