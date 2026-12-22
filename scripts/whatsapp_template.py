"""Text of WhatsApp business template messages (ZMESSAGETYPE 19) in the iOS ChatStorage.sqlite.

On the observed rows of that type ZTEXT was empty and the body was in ZWAMEDIAITEM.ZMETADATA.
Shared by the WhatsApp artifacts that show the text of a message, so all of them show the same.
"""
from google.protobuf.message import DecodeError

from scripts.blackboxprotobuf.lib.types.varint import decode_varint
from scripts.ilapfuncs import does_column_exist_in_db, get_sqlite_db_records


def _fields(blob, cut=None):
    """Yield (field number, wire type, value) for each top-level field of a protobuf blob.

    A varint value is the decoded integer and a length-delimited value is its bytes;
    fixed 64 and 32 bit values are skipped by their length and yield None. A blob that
    ends inside a field, or that reaches a wire type this reader does not walk
    (groups, or an invalid value), stops the walk after the fields read before that
    point. A value that is not a blob yields nothing: SQLite does not enforce column
    types, so ZMETADATA can hold text or a number. Where the walk stops before the end
    of a blob, True is appended to cut, if given, so a caller can tell a cut blob from
    one read to its end.
    Wire format: https://protobuf.dev/programming-guides/encoding/
    """
    if not isinstance(blob, (bytes, bytearray)):
        return
    stopped = cut.append if cut is not None else lambda _flag: None
    pos = 0
    end = len(blob)
    try:
        while pos < end:
            tag, pos = decode_varint(blob, pos)
            field, wire = tag >> 3, tag & 7
            if wire == 0:
                value, pos = decode_varint(blob, pos)
            elif wire == 1:
                value, pos = None, pos + 8
                if pos > end:
                    stopped(True)
                    return
            elif wire == 2:
                length, pos = decode_varint(blob, pos)
                if length < 0 or pos + length > end:
                    stopped(True)
                    return
                value, pos = bytes(blob[pos:pos + length]), pos + length
            elif wire == 5:
                value, pos = None, pos + 4
                if pos > end:
                    stopped(True)
                    return
            else:
                stopped(True)
                return
            yield field, wire, value
    except (DecodeError, IndexError):
        stopped(True)  # Keep complete fields preceding an unreadable varint.


def _utf8(value):
    try:
        return value.decode('utf-8')
    except UnicodeDecodeError:
        return ''


# Template Buttons line for a template blob that ends inside a field: what was read before
# that point is shown, and this says that more may have been stored.
_TEMPLATE_CUT = '[metadata ends inside a field; buttons may be missing]'


def _one_line(text):
    """A button text or URL on one line: a stored line break is shown as \\n or \\r, so each
    line of Template Buttons stays one button."""
    return text.replace('\r', '\\r').replace('\n', '\\n')


def _template(blob):
    """(body, buttons) of a ZMESSAGETYPE 19 row from ZMETADATA field 24 -> 1.

    Read as observed on a private sample (no vendor source): field 6 holds the body
    and each field 8 one button, where 8 -> 1 is a quick reply button (1 = text) and
    8 -> 2 a URL button (1 = text, 2 = URL). The body is returned as stored. The
    buttons are built by this artifact, one line per button: '[Button: text]', plus
    the URL for a URL button ('[Button]' when it has no text); the quick reply id is
    not shown. Other fields of the template, the title (2) among them, are not read:
    the title was empty on every observed row. The first field 24 that has a field 1
    is read, and in it the first field 6. A blob without that layout, or one that
    cannot be walked, yields ('', '').
    """
    template = None
    for field, wire, value in _fields(blob):
        if field == 24 and wire == 2:
            container_cut = []
            template = next((v for f, w, v in _fields(value, container_cut) if f == 1 and w == 2), None)
            if template is not None:
                break
    if template is None:
        return '', ''
    cut = container_cut
    body = None
    buttons = []
    for field, wire, value in _fields(template, cut):
        if wire != 2:
            continue
        if field == 6 and body is None:
            body = _utf8(value)
        elif field == 8:
            for kind, kind_wire, button in _fields(value, cut):
                if kind not in (1, 2) or kind_wire != 2:
                    continue
                parts = {}
                for f, w, v in _fields(button, cut):
                    if w == 2 and f in (1, 2) and f not in parts:
                        parts[f] = _one_line(_utf8(v))
                label = parts.get(1, '')
                url = parts.get(2, '') if kind == 2 else ''
                if label or url:
                    line = f'[Button: {label}]' if label else '[Button]'
                    buttons.append(f'{line} {url}' if url else line)
    if cut:
        buttons.append(_TEMPLATE_CUT)
    return body or '', '\n'.join(buttons)


def _is_template(message_type, text):
    """True for a row whose text is read from field 24: ZMESSAGETYPE 19 with no ZTEXT."""
    return message_type == 19 and not text


def _message_text(text, message_type, metadata):
    """ZTEXT, or on a ZMESSAGETYPE 19 row without ZTEXT the template body from ZMETADATA
    field 24 (see _template). Used for Message and for Quoted Message."""
    if not _is_template(message_type, text):
        return text
    return _template(metadata)[0] or text


def template_bodies(chat_db):
    """{ZWAMESSAGE.Z_PK: body} of the template messages of a ChatStorage.sqlite that have no ZTEXT.

    A row whose body cannot be read is left out. Empty where the database has no media table or
    lacks a column this needs.
    """
    needed = {'ZWAMESSAGE': ('Z_PK', 'ZMESSAGETYPE', 'ZTEXT', 'ZMEDIAITEM'), 'ZWAMEDIAITEM': ('Z_PK', 'ZMETADATA')}
    if not all(does_column_exist_in_db(chat_db, table, column)
               for table, columns in needed.items() for column in columns):
        return {}
    bodies = {}
    for row_id, metadata in get_sqlite_db_records(chat_db, '''
            SELECT m.Z_PK, i.ZMETADATA
            FROM ZWAMESSAGE m
            JOIN ZWAMEDIAITEM i ON i.Z_PK = m.ZMEDIAITEM
            WHERE m.ZMESSAGETYPE = 19 AND COALESCE(m.ZTEXT, '') = ''
            '''):
        body = _template(metadata)[0]
        if body:
            bodies[row_id] = body
    return bodies
