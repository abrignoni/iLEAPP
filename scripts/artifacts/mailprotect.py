__artifacts_v2__ = {
    "mailprotect": {
        "name": "Apple Email",
        "description": "Apple Mail messages from the Envelope Index and Protected Index databases (iOS 13+), "
                       "with body text read from the message files in Mail/MessageData",
        "author": "@abrignoni - @stark4n6 - @d4nzk and @EmonTzy, Claude",
        "creation_date": "2020-05-07",
        "last_update_date": "2026-12-08",
        "requirements": "BeautifulSoup",
        "category": "Email",
        "notes": ("Reads the Envelope Index and Protected Index layouts found on the tested iOS "
                  "13.3.1 through 18.7.8 images listed in sample_data; later releases were not "
                  "tested. Rows with recipients.type = 1 are reported as To "
                  "recipients; no published source for that mapping is cited and other type "
                  "values are not decoded. "
                  "Body is read from Mail/MessageData/<n>/, where <n> is the row's "
                  "messages.global_message_id; several rows can share one folder. On the josh_ios17_ffs test case (iphone11_ios17) "
                  "the Subject header in the folder named by global_message_id agreed with the row's "
                  "Protected Index subject on 4,018 of 4,040 rows, the other 22 differing only by the "
                  "subject prefix messages stores apart, while a folder named by ROWID agreed on 1,352. "
                  "full.emlx is read when present, otherwise partial.emlx. A part whose body is not "
                  "stored in the .emlx is read from <section>.emlxpart, where <section> is the part "
                  "number of RFC 3501 section 6.4.5, and decoded with the transfer encoding and charset "
                  "the .emlx declares for that part. On mvs2021_ios14 every folder held partial.emlx "
                  "with no part body stored in it, and each of its 113 .emlxpart files matched a part "
                  "number in that partial.emlx and decoded with the part's declared transfer encoding "
                  "and charset. Part selection follows Autopsy's "
                  "MimeJ4MessageParser.handleMultipart (sleuthkit/autopsy@cb3dacd): parts with "
                  "Content-Disposition attachment are skipped, and the first text/plain part and the "
                  "first text/html part that yield text are kept. Body is that text/plain text when "
                  "there is one, with its line ends as line breaks and leading and trailing white "
                  "space removed, otherwise the text/html converted to text as Proton Mail - Inbox "
                  "Messages converts it, with each link marked [n] and its target listed in Body "
                  "Links; Body Links is empty when Body came from text/plain. Body Source File is the "
                  "file the text was read from. A blank Body means no downloaded text/plain or "
                  "text/html part was found for the row, not that the message had no text. Not "
                  "covered: an Envelope Index without global_message_id (the iOS 13.3.1 layout), whose "
                  "rows get no Body; the text of attached messages, as message/rfc822 parts are not "
                  "entered (their inner parts are numbered differently). A part body stored inside "
                  "partial.emlx, skipping a part marked attachment, and an .emlx with a leading byte "
                  "count are handled in code but occur in no tested image, and only synthetic tests "
                  "cover them."),
        "paths": ('*/mobile/Library/Mail/* Index*',
                  '*/mobile/Library/Mail/MessageData/*/*.emlx*'),
        "output_types": "standard",
        "multiline_columns": ('Body', 'Body Links'),
        "artifact_icon": "mail",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 572 rows",
            "felix_ios17": "iOS 17.6.1 | 28 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 268 rows",
            "iphone11_ios17": "iOS 17.3 | 4040 rows",
            "iphone12_ios18": "iOS 18.7 | 64 rows",
            "iphone14plus_ios18": "iOS 18.0 | 62 rows",
            "otto_ios17": "iOS 17.5.1 | 2324 rows",
            "abe_ios16": "iOS 16.5 | 573 rows",
            "felix23_ios16": "iOS 16.5 | 8 rows",
            "hickman_ios13": "iOS 13.3.1 | 214 rows",
            "hickman_ios14": "iOS 14.3 | 869 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 94 rows",
            "mvs2021_ios14": "iOS 14.4 | 86 rows; Body on 86 (27 from text/plain, 59 from text/html)",
        }
    },
    "mailHeaders": {
        "name": "Apple Email - Message Headers",
        "description": "RFC 822 headers of Apple Mail messages, including CC and BCC, read from the .emlx files in MessageData",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-08-24",
        "requirements": "none",
        "category": "Email",
        "notes": ("In the examined corpora no CC/BCC recipients appeared in the Envelope Index recipients table. "
                  "The CC/BCC columns are parsed per RFC 822 but no message in the available test "
                  "corpora carries either header, so those two columns are unexercised. "
                  "Date headers whose zone is '-0000' or an unrecognized name are read as UTC, per "
                  "RFC 5322 sections 3.3 and 4.3 (Universal Time, sender's local zone unknown); "
                  "54 of the 2,010 messages in the tested corpus carry '-0000', none an "
                  "unrecognized zone name, so the unrecognized-name path is unexercised."),
        "paths": ('*/mobile/Library/Mail/MessageData/*/*.emlx',),
        "output_types": "standard",
        "artifact_icon": "mail-opened",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 2010 rows; From/To/Subject/Message-ID on all, 0 with CC or BCC",
        }
    }
}

import email
import email.header
import email.utils
import os
import re
import sqlite3
from datetime import timezone

from scripts.artifacts.protonMailInbox import _body_text_and_links
from scripts.ilapfuncs import (artifact_processor, attach_sqlite_db_readonly,
                               get_sqlite_db_records, logfunc,
                               convert_unix_ts_to_utc,
                               does_table_exist_in_db, does_column_exist_in_db)

# Recipient rows are typed; only To recipients (type 1) are decoded here.
# In the examined corpora no CC/BCC recipients appeared in this table; they
# live in the .emlx headers instead — see the mailHeaders artifact.
_RECIPIENT_TYPE_TO = 1

# LEFT JOINs throughout on purpose. Joining subjects/addresses/summaries with
# inner joins silently drops every message that has no summary row, which on a
# real mailbox is the majority of them.
#
# The attachment link table changed name and key between Envelope Index
# generations. Current schemas carry message_attachments keyed on
# global_message_id; the iOS 13/14 generation instead carries
# attachments(message -> messages.ROWID, name) with no size column, and on
# iOS 13 messages has no global_message_id column either (verified against the
# Josh Hickman iOS 13.3.1 and 14.3 images). _build_query assembles the variant
# the file at hand supports; the shared column list stays identical.
def _build_query(envelope_db):
    if does_table_exist_in_db(envelope_db, 'message_attachments'):
        attachment_names = '''
    (SELECT GROUP_CONCAT(ma.name, ', ')
       FROM main.message_attachments ma
      WHERE ma.global_message_id = main.messages.global_message_id)'''
        attachment_sizes = '''
    (SELECT GROUP_CONCAT(att.size, ', ')
       FROM main.message_attachments ma
       JOIN main.attachments att ON att.ROWID = ma.attachment
      WHERE ma.global_message_id = main.messages.global_message_id)'''
    else:
        attachment_names = '''
    (SELECT GROUP_CONCAT(a.name, ', ')
       FROM main.attachments a
      WHERE a.message = main.messages.ROWID)'''
        # The old attachments table records no size.
        attachment_sizes = 'NULL'

    global_message_id = (
        'main.messages.global_message_id'
        if does_column_exist_in_db(envelope_db, 'messages', 'global_message_id')
        else 'NULL'
    )

    return f'''
SELECT
    datetime(main.messages.date_sent, 'UNIXEPOCH'),
    datetime(main.messages.date_received, 'UNIXEPOCH'),
    PI.addresses.address,
    PI.addresses.comment,
    (SELECT GROUP_CONCAT(ra.address, ', ')
       FROM main.recipients r
       JOIN PI.addresses ra ON ra.ROWID = r.address
      WHERE r.message = main.messages.ROWID
        AND r.type = {_RECIPIENT_TYPE_TO}) AS to_addresses,
    PI.subjects.subject,
    PI.summaries.summary,
    main.messages.read,
    main.messages.flagged,
    main.messages.deleted,
    main.mailboxes.url,
    {attachment_names} AS attachment_names,
    {attachment_sizes} AS attachment_sizes,
    {global_message_id} AS global_message_id
FROM main.messages
LEFT JOIN main.mailboxes ON main.mailboxes.ROWID = main.messages.mailbox
LEFT JOIN PI.subjects ON PI.subjects.ROWID = main.messages.subject
LEFT JOIN PI.addresses ON PI.addresses.ROWID = main.messages.sender
LEFT JOIN PI.summaries ON PI.summaries.ROWID = main.messages.summary
ORDER BY main.messages.date_received, main.messages.ROWID
'''


def _message_folders(files_found, mail_dir):
    """{folder name: {file name: path}} for the files in <mail_dir>/MessageData/<folder>/.

    Only that MessageData is kept, so files from any other Mail tree are not joined
    to this Envelope Index."""
    message_data = os.path.normcase(os.path.normpath(os.path.join(mail_dir, 'MessageData')))
    folders = {}
    for path in files_found:
        path = str(path)
        folder = os.path.dirname(path)
        if os.path.normcase(os.path.normpath(os.path.dirname(folder))) == message_data:
            folders.setdefault(os.path.basename(folder), {})[os.path.basename(path)] = path
    return folders


def _emlx_message(raw):
    """The RFC 822 message in an .emlx. A leading byte count, when present, bounds the
    message, so the plist trailer that follows it is not read as body text."""
    match = _EMLX_LEADING_COUNT_RE.match(raw)
    if match:
        raw = raw[match.end():match.end() + int(match.group())]
    return email.message_from_bytes(raw)


def _leaves(part, section=''):
    """(section, part) for each leaf, numbered as RFC 3501 section 6.4.5 numbers body parts.

    Only multipart parts are entered. A message/rfc822 part is a leaf here, because the
    parts inside it are numbered differently."""
    if part.get_content_maintype() == 'multipart' and isinstance(part.get_payload(), list):
        for index, sub in enumerate(part.get_payload(), 1):
            yield from _leaves(sub, f'{section}.{index}' if section else str(index))
    else:
        yield section or '1', part


def _leaf_text(part, section, files, emlx_path):
    """(text, source path) of one leaf: the body stored in the .emlx, else <section>.emlxpart.

    Both are decoded by the same stdlib call, with the transfer encoding and charset the
    .emlx declares for the part. ('', '') when neither holds a body."""
    data = part.get_payload(decode=True) or b''
    source = emlx_path
    if not data.strip():
        part_path = files.get(f'{section}.emlxpart')
        if not part_path:
            return '', ''
        try:
            with open(part_path, 'rb') as handle:
                raw = handle.read()
        except OSError as ex:
            logfunc(f'Could not read {part_path}: {ex}')
            return '', ''
        # surrogateescape keeps 8-bit bytes intact, as the email parser itself stores them
        part.set_payload(raw.decode('ascii', 'surrogateescape'))
        data = part.get_payload(decode=True) or b''
        source = part_path
    charset = part.get_content_charset() or 'utf-8'
    try:
        text = data.decode(charset, 'replace')
    except (LookupError, UnicodeError):  # unknown codec, or one that refuses 'replace' (idna)
        text = data.decode('utf-8', 'replace')
    # a codec such as unicode_escape can return lone surrogates, which the report writers refuse
    text = text.encode('utf-8', 'replace').decode('utf-8')
    return (text, source) if text.strip() else ('', '')


def _message_body(files):
    """(Body, Body Links, source path) for one MessageData folder, or blanks.

    Part selection ports Autopsy's MimeJ4MessageParser.handleMultipart
    (sleuthkit/autopsy@cb3dacdcad67abe7cf863c74f10dcdb8e25a5c21, lines 224-240):
    attachments are skipped and a text/plain or text/html part fills its slot only
    while that slot is still empty. text/plain is reported when found, otherwise the
    text/html is converted to text."""
    emlx_path = files.get('full.emlx') or files.get('partial.emlx')
    if not emlx_path:
        return '', '', ''
    try:
        with open(emlx_path, 'rb') as handle:
            raw = handle.read()
    except OSError as ex:
        logfunc(f'Could not read {emlx_path}: {ex}')
        return '', '', ''
    try:
        return _select_body(_emlx_message(raw), files, emlx_path)
    except RecursionError:  # MIME parts nested past the interpreter's recursion limit
        logfunc(f'Could not read {emlx_path}: its MIME parts are nested too deeply to parse')
        return '', '', ''


def _select_body(message, files, emlx_path):
    """(Body, Body Links, source path) chosen from the parsed message's leaves."""
    found = {}
    for section, part in _leaves(message):
        if part.get_content_disposition() == 'attachment':
            continue
        content_type = part.get_content_type()
        if content_type in ('text/plain', 'text/html') and content_type not in found:
            text, source = _leaf_text(part, section, files, emlx_path)
            if text:
                found[content_type] = (text, source)
    if 'text/plain' in found:
        text, source = found['text/plain']
        return text.replace('\r\n', '\n').replace('\r', '\n').strip(), '', source
    if 'text/html' in found:
        html, source = found['text/html']
        body, links = _body_text_and_links(html)
        return body, links, source
    return '', '', ''


@artifact_processor
def mailprotect(context):
    data_headers = (
        ('Date Sent', 'datetime'), ('Date Received', 'datetime'), 'Address', 'Comment',
        'To Recipients', 'Subject', 'Summary', 'Body', 'Body Links', 'Read?', 'Flagged?',
        'Deleted', 'Mailbox', 'Attachment Names', 'Attachment Sizes (Bytes)',
        'Global Message ID', 'Body Source File')
    data_list = []

    envelope_db = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('Envelope Index'):
            envelope_db = file_found
            break
    if not envelope_db:
        return data_headers, data_list, ''

    head = os.path.split(envelope_db)[0]
    attach_query = attach_sqlite_db_readonly(os.path.join(head, 'Protected Index'), 'PI')
    try:
        rows = get_sqlite_db_records(envelope_db, _build_query(envelope_db),
                                     attach_query=attach_query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Apple Mail (iOS 13+ schema expected): {ex}')
        return data_headers, data_list, context.get_relative_path(head)

    folders = _message_folders(context.get_files_found(), head)
    bodies = {}  # several rows can share one folder
    for row in rows:
        row = tuple(row)
        folder = str(row[-1]) if row[-1] is not None else None
        if folder not in bodies:
            bodies[folder] = _message_body(folders.get(folder, {}))
        body, links, source = bodies[folder]
        data_list.append(row[:7] + (body, links) + row[7:]
                         + (context.get_relative_path(source) if source else '',))

    return data_headers, data_list, context.get_relative_path(head)


# An .emlx file is a byte-count line, then the RFC 822 message, then an Apple
# plist trailer. Only the message part is of interest here.
_EMLX_LEADING_COUNT_RE = re.compile(rb'^\s*\d+\s*\n')

# Headers surfaced as their own columns; everything else stays in Raw Headers.
_NAMED_HEADERS = (
    ('From', 'From'),
    ('To', 'To'),
    ('Cc', 'CC'),
    ('Bcc', 'BCC'),
    ('Reply-To', 'Reply To'),
    ('Subject', 'Subject'),
    ('Date', 'Date'),
    ('Message-ID', 'Message ID'),
    ('Return-Path', 'Return Path'),
    ('List-Unsubscribe', 'List Unsubscribe'),
)


def _decode_header(value):
    """Decode an RFC 2047 header and unfold its continuation lines."""
    if value is None:
        return ''
    try:
        decoded = str(email.header.make_header(email.header.decode_header(value)))
    except (UnicodeDecodeError, ValueError, LookupError):
        decoded = str(value)
    # Folded headers carry embedded newlines; collapse them so the value fits a cell.
    return ' '.join(decoded.split())


@artifact_processor
def mailHeaders(context):
    data_headers = (
        ('Date (from message Date header, UTC)', 'datetime'), 'From Address', 'To Address', 'CC', 'BCC', 'Reply To',
        'Subject', 'Date', 'Message ID', 'Return Path', 'List Unsubscribe',
        'Attachment Filenames', 'Global Message ID', 'Raw Headers', 'Source File')
    data_list = []
    source_dirs = set()

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.emlx') or os.path.isdir(file_found):
            continue
        try:
            with open(file_found, 'rb') as handle:
                raw = handle.read()
        except OSError as ex:
            logfunc(f'Could not read {file_found}: {ex}')
            continue
        source_dirs.add(os.path.dirname(os.path.dirname(file_found)))

        message = email.message_from_bytes(_EMLX_LEADING_COUNT_RE.sub(b'', raw, count=1))

        values = {label: _decode_header(message.get(header))
                  for header, label in _NAMED_HEADERS}

        filenames = ', '.join(
            _decode_header(part.get_filename())
            for part in message.walk() if part.get_filename())

        # MessageData/<global_message_id>/<name>.emlx ties the file back to the
        # Envelope Index row.
        parent = os.path.basename(os.path.dirname(file_found))
        global_message_id = parent if parent.isdigit() else ''

        raw_headers = '\n'.join(f'{k}: {_decode_header(v)}' for k, v in message.items())

        received = ''
        try:
            parsed = email.utils.parsedate_to_datetime(message.get('Date')) \
                if message.get('Date') else None
            if parsed is not None:
                if parsed.tzinfo is None:
                    # A '-0000' or unrecognized zone parses to a naive datetime.
                    # RFC 5322 (3.3, 4.3) reads both as Universal Time with the
                    # sender's zone unknown, so pin UTC here; a naive value fed to
                    # timestamp() would shift with the host timezone instead.
                    parsed = parsed.replace(tzinfo=timezone.utc)
                received = convert_unix_ts_to_utc(parsed.timestamp())
        except (TypeError, ValueError, OverflowError):
            received = ''

        data_list.append((
            received,
            values['From'], values['To'], values['CC'], values['BCC'],
            values['Reply To'], values['Subject'], values['Date'],
            values['Message ID'], values['Return Path'], values['List Unsubscribe'],
            filenames, global_message_id, raw_headers,
            context.get_relative_path(file_found),
        ))

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
