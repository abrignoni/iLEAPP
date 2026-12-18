"""Proton Mail iOS 'Inbox' local cache.

Proton Mail 7.x for iOS (the 'Inbox' rewrite, app version 7.9.2 in the tested
image) keeps a local SQLite cache under the group.me.proton.mail app group,
separate from the older ch.protonmail.protonmail / ProtonMail.sqlite store that
scripts/artifacts/protonMail.py parses. In the tested image the message
subjects, bodies, sender and recipient addresses, contacts and account details
sit in this cache in clear text, and attachments are written to disk decrypted,
so no keychain or PGP key is needed to read them.

Two databases are read, dispatched by the tables they carry:
  - support/account.db          -> core_accounts / users -> account artifact
  - support/<base64 id>.db      -> messages, contacts, attachments, labels

Timestamps are Unix seconds. Label names come from the app's own labels table
through message_labels, resolved per database, with no filter on label_type.
Address columns hold JSON, decoded here to
'Name <address>' strings.
"""
__artifacts_v2__ = {
    "protonMailInboxMessages": {
        "name": "Proton Mail - Inbox Messages",
        "description": "Messages in the local mail cache of the Proton Mail iOS app, read with no filter "
                       "on folder or label: the cached subject, the sender and recipients "
                       "decoded from the cached JSON, and the body as readable text",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-18",
        "requirements": "BeautifulSoup",
        "category": "Email",
        "notes": "Reads any .db file under an app group support/ folder that has a messages table and "
                 "a labels table; the row query also needs the message_body and conversations "
                 "tables. The module does not check the app group identifier or the app "
                 "version. On hc_ios18_7 the cached subject, body, sender and recipient values are stored in clear "
                 "text. On hc_ios18_7 one of the 2 messages had a message_body row, with mime_type "
                 "text/html, and the other had none, so its Body is empty. Body is text extracted from"
                 " a text/html body. A body with no mime_type is also read as HTML. A body of another "
                 "mime_type is reported as stored; hc_ios18_7 held none. Tags, comments and the "
                 "text of closed style and script elements are removed, and line breaks are placed at "
                 "br and block tags. Malformed HTML that the parser refuses is reported as stored. Malformed HTML can leave markup or style text in Body, and the "
                 "result can differ between Python versions. Text the message hides with styling is "
                 "still reported, and soft hyphens and the zero-width characters U+034F, U+200B to "
                 "U+200D and U+FEFF show as a space. Each link with a non-empty href is marked [n], and"
                 " Links lists the link targets by those numbers as the HTML parser returns them. "
                 "The parser decodes character references, so a target can differ from the stored "
                 "href (&amp; becomes &). A repeated target keeps its first"
                 " number. An empty or short Body does not show the message had no text. Check the "
                 "stored HTML in message_body when the row exists. On hc_ios18_7 the cache also has a "
                 "message_bodies table with header and parsed_headers columns. This artifact does "
                 "not report them. On hc_ios18_7 both messages had a message_bodies "
                 "row, including the one with no message_body row. "
                 "A link with no "
                 "words of its own, such as a linked image, still gets a marker, so the words just "
                 "before a marker are not always the link's text. The unmodified "
                 "HTML stays in the source database. Labels lists the name of every labels row that "
                 "message_labels links to the message, whatever its label_type, sorted and separated "
                 "by commas; a name carried by more than one linked row appears once. Whether a "
                 "name is a folder or a label is not distinguished. On hc_ios18_7 all 24 labels "
                 "rows stored label_type 4, each of the 2 messages was linked to 4 labels rows, and "
                 "2 of those rows shared one name, so each Labels cell lists 3 names. What a "
                 "label_type value means is not established here. From Me is Yes when the first sender "
                 "address equals an email value in the cache's addresses table. No also covers a "
                 "sender that did not decode and a cache with no addresses rows. On hc_ios18_7 the "
                 "one addresses row matched users.email. The Attachment column shows a staged file from the cache folder numbered "
                 "with the message's lowest attachments.local_id that has one. The match is by that "
                 "folder number, not by the stored cache path, and it has not been run on an image "
                 "with more than one mail cache database. The Inbox Attachments artifact lists "
                 "every attachment. Stored Attachment Count is the stored messages.num_attachments. It "
                 "is not a count of the attachments rows linked to the message: on hc_ios18_7 one "
                 "message stored 0 and had 2 attachments rows, and the other stored 1 and had 2. "
                 "What the app counts in it is not established here. Size is the stored "
                 "messages.size integer; its unit and what it covers are not established here. "
                 "Time is messages.time read as Unix seconds in UTC; which event it marks is not "
                 "established here. Deleted Flag is Yes when the stored messages.deleted value is not zero. What sets "
                 "that value is not established here; hc_ios18_7 held only 0. A row is what the cache held when the extraction was made. It "
                 "does not establish the contents of the full mailbox.",
        "paths": ('*/Shared/AppGroup/*/support/*.db*',
                  '*/Shared/AppGroup/*/cache/mail-cache/attachments/*'),
        "output_types": "standard",
        "multiline_columns": ["Body", "Links"],
        "artifact_icon": "mail",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Conversation Subject",
                "textColumn": "Body",
                "senderColumn": "From",
                "directionColumn": "From Me",
                "directionSentValue": "Yes",
                "timeColumn": "Time",
                "mediaColumn": "Attachment"
            }
        },
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Proton Mail 7.9.2 | 2 rows",
            "hc_ios26": "iOS 26.5.2 | Proton Mail 7.x (installed, no mail cache) | 0 rows",
        }
    },
    "protonMailInboxAttachments": {
        "name": "Proton Mail - Inbox Attachments",
        "description": "Attachment records in the local mail cache of the Proton Mail iOS app, with the "
                       "cached file when one is staged",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Email",
        "notes": "Attachment metadata from the cache's attachments table, joined through "
                 "attachment_cache to the files the app wrote under cache/mail-cache/attachments/. "
                 "The media column shows a staged file matched from the stored cache path "
                 "(Cached Path). When only one staged file has that file name it is used without "
                 "comparing folders; when several share the name, the path decides. An empty cell "
                 "means the attachment has no attachment_cache row, or the run found no staged file "
                 "for the stored path. Check Cached Path against the extraction. On hc_ios18_7 all 4 rows had media. Stored Size is attachments.size. On hc_ios18_7 it was "
                 "not the size of the cached file: it was 59 more than the cached file's size on "
                 "all 4 rows. What it measures is not established here. attachment_cache also "
                 "stores atime, ctime and hit_count for each cached file. This artifact does not "
                 "report them, and which event each time marks, and what hit_count counts, is not "
                 "established here. MIME Type is the stored attachments.mime_type value; on "
                 "hc_ios18_7 it was a JSON object with one mime_type key on all 4 rows, shown as "
                 "stored.",
        "paths": ('*/Shared/AppGroup/*/support/*.db*',
                  '*/Shared/AppGroup/*/cache/mail-cache/attachments/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "paperclip",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Proton Mail 7.9.2 | 4 rows",
        }
    },
    "protonMailInboxContacts": {
        "name": "Proton Mail - Inbox Contacts",
        "description": "Contact email addresses in the local mail cache of the Proton Mail iOS app",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Email",
        "notes": "Contact email rows from the mail cache's contact_emails table. A uid beginning proton-autosave is "
                 "reported as stored; what distinguishes those rows from other contact rows is "
                 "not established here. Last Used is contact_emails.last_used_time read as Unix "
                 "seconds in UTC; what updates it is not established here. On "
                 "hc_ios18_7 the one value was 12 seconds before the Date header of the message "
                 "sent to that address.",
        "paths": ('*/Shared/AppGroup/*/support/*.db*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Proton Mail 7.9.2 | 1 row",
        }
    },
    "protonMailInboxAccount": {
        "name": "Proton Mail - Inbox Account",
        "description": "Proton account and user records from the Proton Mail iOS app's account "
                       "database and mail cache",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-14",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Email",
        "notes": "User rows from the mail cache and account rows from any support/ .db that has a "
                 "core_accounts table (account.db on hc_ios18_7). Used Space and "
                 "Max Space are the stored integers. The unit is not established here. For "
                 "account.db rows, Email is core_accounts.primary_addr and Display Name is "
                 "core_accounts.display_name. Login Name Or Address is the stored "
                 "core_accounts.name_or_addr, which the table's schema comment describes as the "
                 "username or email address used for login; on hc_ios18_7 it held a username, not an "
                 "address. Mail cache rows leave Login Name Or Address and Ready "
                 "empty. Account database rows leave Create Time, Used Space and Max Space empty. "
                 "Create Time is users.create_time read as Unix seconds in UTC. That reading is not "
                 "sourced here. On hc_ios18_7 it gave a time 8 minutes before the first cached "
                 "message. Which event it marks is not established here. Ready is Yes when "
                 "core_accounts.is_ready is not zero. The table's schema comment describes it as "
                 "the login flow being completed.",
        "paths": ('*/Shared/AppGroup/*/support/*.db*',),
        "output_types": "standard",
        "artifact_icon": "user-check",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Proton Mail 7.9.2 | 2 rows (one from the mail cache users table, one from account.db core_accounts)",
        }
    }
}

import json
import re

from html.parser import HTMLParser

from bs4 import BeautifulSoup, CData, NavigableString
from bs4.builder import ParserRejectedMarkup
from bs4.element import PreformattedString, Tag

from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records,
                               does_table_exist_in_db, convert_unix_ts_to_utc,
                               check_in_media)

_ATTACHMENT_ID_RE = re.compile(r'/mail-cache/attachments/(\d+)/')
# whitespace plus the invisible padding characters observed in marketing preheaders
_WHITESPACE_RUN = re.compile(r'[\s\u00ad\u034f\u200b\u200c\u200d\ufeff]+')
_LINE_END = re.compile(r'\r\n|\r|\n')
_NON_DISPLAY_TAGS = ('script', 'style')
_CELL_TAGS = ('td', 'th')
_BLOCK_TAGS = ('address', 'article', 'aside', 'blockquote', 'center', 'dd', 'details', 'div', 'dl',
               'dt', 'fieldset', 'figcaption', 'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4',
               'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav', 'ol', 'p', 'pre', 'section',
               'table', 'title', 'tr', 'ul')


class _LineBreak(NavigableString):
    """A marker placed in the parsed tree. It is not evidence text and is never emitted."""


def _body_text_and_links(html_body):
    """The readable text of an HTML body plus the link targets it carries.

    Tags and the contents of closed style and script elements are dropped. A br or block element
    ends a line, table cells are separated by a space and text inside pre keeps its
    lines. Within a line, whitespace runs (including the zero-width padding marketing
    mail hides its preheader behind) collapse to one space. Each link's place in the
    text is marked [n], and the second value lists the targets by those numbers, as
    the parser returns them. A repeated target keeps its first number. A link with no words of its own,
    such as a linked image, still gets a marker, so the words just before a marker are
    not always the link's text."""
    if not html_body:
        return '', ''
    source = html_body.decode('utf-8', 'replace') if isinstance(html_body, bytes) else str(html_body)
    try:
        scan = HTMLParser()
        scan.feed(source)
        # A style or script left open holds the rest of the body. Closing it for the parse keeps
        # that text on Python versions that would otherwise drop it at the end of the input.
        open_element = scan.cdata_elem if scan.cdata_elem in _NON_DISPLAY_TAGS else None
        closer = f'</{open_element}>' if open_element else ''
        soup = BeautifulSoup(html_body + (closer.encode() if isinstance(html_body, bytes) else closer),
                             'html.parser')
    except (AssertionError, ParserRejectedMarkup):
        # Some Python versions refuse malformed markup. One body must not stop the artifact,
        # so the body is reported as stored.
        return source, ''
    for name in _NON_DISPLAY_TAGS:
        found = soup.find_all(name)
        # The scan and the tree can disagree on malformed input, so the element may be absent.
        if name == open_element and found:
            found.pop()
        for hidden in found:
            hidden.extract()
    targets = []
    numbers = {}
    for anchor in soup.find_all('a', href=True):
        href = anchor.get('href')
        if not href:
            continue
        if href not in numbers:
            targets.append(href)
            numbers[href] = len(targets)
        anchor.append(NavigableString(f' [{numbers[href]}]'))
    for tag in soup.find_all(_BLOCK_TAGS):
        tag.insert(0, _LineBreak(''))
        tag.append(_LineBreak(''))
    for tag in soup.find_all(_CELL_TAGS):
        tag.append(NavigableString(' '))
    has_pre = soup.find('pre') is not None
    lines = [[]]
    for node in soup.descendants:
        if isinstance(node, _LineBreak):
            # A block edge ends a line that has text. It never makes a blank line by itself.
            if _WHITESPACE_RUN.sub('', ''.join(lines[-1])):
                lines.append([])
            else:
                lines[-1] = []
        elif isinstance(node, Tag) and node.name == 'br':
            lines.append([])
        elif isinstance(node, NavigableString) and (
                isinstance(node, CData) or not isinstance(node, PreformattedString)):
            if has_pre and node.find_parent('pre') is not None:
                first, *rest = _LINE_END.split(str(node))
                lines[-1].append(first)
                lines.extend([line] for line in rest)
            else:
                lines[-1].append(str(node))
    kept = []
    for line in lines:
        line = _WHITESPACE_RUN.sub(' ', ''.join(line)).strip()
        if line or (kept and kept[-1]):  # one blank line at most, none at the start
            kept.append(line)
    text = '\n'.join(kept).rstrip('\n')
    links = '\n'.join(f'[{number}] {target}' for number, target in enumerate(targets, 1))
    return text, links


def _message_body(body, mime_type):
    """Readable text and links of an HTML body. A body of another stored type is left as stored."""
    if mime_type and str(mime_type).split(';')[0].strip().lower() != 'text/html':
        return (body.decode('utf-8', 'replace') if isinstance(body, bytes) else body or ''), ''
    return _body_text_and_links(body)


def _is_mail_cache(file_found):
    return does_table_exist_in_db(file_found, 'messages') and \
        does_table_exist_in_db(file_found, 'labels')


def _first_address(raw):
    """The first address in a Proton address JSON value, lowercased, or ''."""
    if not raw:
        return ''
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return ''
    if isinstance(data, dict):
        data = [data]
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and item.get('address'):
                return item['address'].lower()
    return ''


def _is_account_db(file_found):
    return does_table_exist_in_db(file_found, 'core_accounts')


def _format_addresses(raw):
    """Decode a Proton address JSON value to a 'Name <address>' string.

    Accepts a single object or a list of them. Anything that does not decode is
    returned unchanged so a format change surfaces rather than being dropped.
    """
    if not raw:
        return ''
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return str(raw)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return str(raw)
    parts = []
    for item in data:
        if not isinstance(item, dict):
            continue
        address = item.get('address', '')
        name = item.get('name', '')
        parts.append(f'{name} <{address}>'.strip() if name else address)
    return '; '.join(p for p in parts if p)


def _labels_by_message(file_found):
    """message local_id -> sorted names of every linked labels row (any label_type)."""
    names = {row[0]: row[1] for row in
             get_sqlite_db_records(file_found, 'SELECT local_id, name FROM labels')}
    out = {}
    for message_id, label_id in get_sqlite_db_records(
            file_found, 'SELECT local_message_id, local_label_id FROM message_labels'):
        name = names.get(label_id)
        if name:
            out.setdefault(message_id, set()).add(name)
    return {mid: ', '.join(sorted(labels)) for mid, labels in out.items()}


@artifact_processor
def protonMailInboxMessages(context):
    data_headers = (
        ('Time', 'datetime'),
        'From Me',
        'From',
        'Conversation Subject',
        'Body',
        ('Attachment', 'media'),
        'Links',
        'Labels',
        'Conversation ID',
        'Subject',
        'To',
        'CC',
        'BCC',
        'Read',
        'Replied',
        'Forwarded',
        'Stored Attachment Count',
        'Size',
        'Deleted Flag',
        'Source File',
    )
    data_list = []
    sources = []

    query = '''
        SELECT m.local_id, m.time, m.subject, m.sender, m.to_list, m.cc_list, m.bcc_list,
               b.body, m.unread, m.is_replied, m.is_forwarded, m.num_attachments, m.size,
               m.deleted, m.remote_conversation_id, c.subject, b.mime_type
        FROM messages m
        LEFT JOIN message_body b ON b.message_id = m.local_id
        LEFT JOIN conversations c ON c.local_id = m.local_conversation_id
    '''

    # attachment files matched by the id embedded in their cache path
    found_by_id = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        match = _ATTACHMENT_ID_RE.search(file_found.replace('\\', '/'))
        if match:
            found_by_id[int(match.group(1))] = file_found

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.db') or not _is_mail_cache(file_found):
            continue
        rel_path = context.get_relative_path(file_found)
        folders = _labels_by_message(file_found)

        owner_addresses = {row[0].lower() for row in
                           get_sqlite_db_records(file_found, 'SELECT email FROM addresses')
                           if row[0]}

        # first cached attachment file per message, for inline display
        first_attachment = {}
        if does_table_exist_in_db(file_found, 'attachments'):
            for att_id, message_id, filename in get_sqlite_db_records(
                    file_found,
                    'SELECT local_id, local_message_id, filename FROM attachments ORDER BY local_id'):
                if message_id not in first_attachment and att_id in found_by_id:
                    first_attachment[message_id] = (found_by_id[att_id], filename)

        rows_seen = False
        has_mime_type = any(column[1] == 'mime_type' for column in
                            get_sqlite_db_records(file_found, 'PRAGMA table_info(message_body)'))
        store_query = query if has_mime_type else query.replace('b.mime_type', 'NULL')
        for row in get_sqlite_db_records(file_found, store_query):
            sender_address = _first_address(row[3])
            from_me = 'Yes' if sender_address and sender_address in owner_addresses else 'No'
            media_ref = ''
            attachment = first_attachment.get(row[0])
            if attachment:
                media_ref = check_in_media(attachment[0], attachment[1]) or ''
            body, body_links = _message_body(row[7], row[16])
            data_list.append((
                convert_unix_ts_to_utc(row[1]),
                from_me,
                _format_addresses(row[3]),
                row[15],
                body,
                media_ref,
                body_links,
                folders.get(row[0], ''),
                row[14],
                row[2],
                _format_addresses(row[4]),
                _format_addresses(row[5]),
                _format_addresses(row[6]),
                'No' if row[8] else 'Yes',
                'Yes' if row[9] else 'No',
                'Yes' if row[10] else 'No',
                row[11],
                row[12],
                'Yes' if row[13] else 'No',
                rel_path,
            ))
            rows_seen = True
        if rows_seen:
            sources.append(rel_path)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def protonMailInboxAttachments(context):
    data_headers = (
        'Filename',
        ('Attachment', 'media'),
        'Stored Size',
        'MIME Type',
        'Cached Path',
        'Remote Message ID',
        'Source File')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.db') or not _is_mail_cache(file_found):
            continue
        if not does_table_exist_in_db(file_found, 'attachments'):
            continue
        rel_path = context.get_relative_path(file_found)

        cache_paths = {}
        if does_table_exist_in_db(file_found, 'attachment_cache'):
            cache_paths = {row[0]: row[1] for row in get_sqlite_db_records(
                file_found, 'SELECT attachment_id, path FROM attachment_cache')}

        rows_seen = False
        for row in get_sqlite_db_records(
                file_found,
                'SELECT local_id, filename, size, mime_type, remote_message_id FROM attachments'):
            local_id, filename, size, mime_type, remote_message_id = row
            cached_path = cache_paths.get(local_id, '')
            media_ref = ''
            if cached_path:
                # The stored path is absolute on the device. Two cached files can share a
                # name, and the staged-file lookup tells them apart only by a relative path.
                media_ref = check_in_media(cached_path.lstrip('/'), filename) or ''
            data_list.append((filename, media_ref, size, mime_type, cached_path,
                              remote_message_id, rel_path))
            rows_seen = True
        if rows_seen:
            sources.append(rel_path)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def protonMailInboxContacts(context):
    data_headers = (
        ('Last Used', 'datetime'),
        'Name',
        'Email',
        'Is Proton',
        'Contact UID',
        'Source File')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.db') or not _is_mail_cache(file_found):
            continue
        if not does_table_exist_in_db(file_found, 'contact_emails'):
            continue
        rel_path = context.get_relative_path(file_found)

        uids = {}
        if does_table_exist_in_db(file_found, 'contacts'):
            uids = {row[0]: row[1] for row in get_sqlite_db_records(
                file_found, 'SELECT local_id, uid FROM contacts')}

        rows_seen = False
        for row in get_sqlite_db_records(
                file_found,
                'SELECT name, email, last_used_time, is_proton, local_contact_id FROM contact_emails'):
            name, email, last_used, is_proton, local_contact_id = row
            data_list.append((convert_unix_ts_to_utc(last_used), name, email,
                              'Yes' if is_proton else 'No',
                              uids.get(local_contact_id, ''), rel_path))
            rows_seen = True
        if rows_seen:
            sources.append(rel_path)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def protonMailInboxAccount(context):
    data_headers = (
        ('Create Time', 'datetime'),
        'Username',
        'Display Name',
        'Email',
        'Used Space',
        'Max Space',
        'Ready',
        'Login Name Or Address',
        'Source File')
    data_list = []
    sources = []

    # users table (mail cache) carries the richer record; account.db core_accounts
    # carries the login state. Read whichever the file has.
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.db'):
            continue
        rel_path = context.get_relative_path(file_found)
        rows_seen = False

        if _is_mail_cache(file_found) and does_table_exist_in_db(file_found, 'users'):
            for row in get_sqlite_db_records(
                    file_found,
                    'SELECT name, display_name, email, create_time, used_space, max_space FROM users'):
                name, display_name, email, create_time, used_space, max_space = row
                data_list.append((convert_unix_ts_to_utc(create_time),
                                  name, display_name, email,
                                  used_space, max_space, '', '', rel_path))
                rows_seen = True
        elif _is_account_db(file_found):
            columns = {column[1] for column in
                       get_sqlite_db_records(file_found, 'PRAGMA table_info(core_accounts)')}
            display_col = 'display_name' if 'display_name' in columns else 'NULL'
            address_col = 'primary_addr' if 'primary_addr' in columns else 'NULL'
            for row in get_sqlite_db_records(
                    file_found,
                    f'SELECT username, name_or_addr, is_ready, {display_col}, {address_col} '
                    'FROM core_accounts'):
                username, name_or_addr, is_ready, display_name, primary_addr = row
                data_list.append(('', username, display_name or '', primary_addr or '', '', '',
                                  'Yes' if is_ready else 'No', name_or_addr, rel_path))
                rows_seen = True
        if rows_seen:
            sources.append(rel_path)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
