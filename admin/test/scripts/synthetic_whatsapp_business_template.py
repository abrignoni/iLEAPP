#!/usr/bin/env python3
"""Builds a fully synthetic WhatsApp ChatStorage.sqlite for the business template message tests.

Every value is invented: JIDs are 555-prefixed, texts are labels, links point at example.com.
Nothing here comes from a device or a person. Only the protobuf layout of ZMETADATA follows
what was observed on test devices (field numbers and wire types, never values):

    ZWAMEDIAITEM.ZMETADATA
      24 (message)                      template container
         1 (message)                    the template
            2 (message, empty)          title: came empty on every observed row
            6 (string)                  body text
            8 (message, repeated)       one per button
               1 (message)              quick reply button: 1 = text, 2 = id
               2 (message)              URL button: 1 = text, 2 = URL, 5 = varint
               4 (varint)
            9 (string)                  not interpreted here
            10 (varint)                 not interpreted here
         5..10 (string)                 not interpreted here
      186, 222 (string)                 present on some rows, not interpreted here

The observed rows of ZMESSAGETYPE 19 had no ZTEXT, so their text was only in field 24.

    python synthetic_whatsapp_business_template.py <output folder> [business|personal]
"""
import pathlib
import sqlite3
import sys

# Texts the tests look for. All invented.
BODY_PLAIN = 'Synthetic code 000000 for Example Bank. Do not share it.'
BODY_BUTTONS = 'Synthetic parcel EX-0000 is on its way.'
BUTTON_URL_TEXT = 'Track parcel'
BUTTON_URL = 'https://example.com/track/EX-0000'
BUTTON_REPLY_TEXT = 'Stop alerts'
BUTTON_REPLY_ID = 'synthetic-reply-id'
BODY_WITH_ZTEXT = 'template body that must not replace ZTEXT'
ZTEXT_KEPT = 'type 19 row that has its own ZTEXT'
BODY_NOT_TYPE_19 = 'field 24 on a type 0 row'
ORDINARY_TEXT = 'ordinary message'
REPLY_TEXT = 'reply quoting the code template'
BUTTON_ONLY_TEXT = 'Open link'
PERSONAL_BODY = 'Synthetic notice in WhatsApp, not Business.'


def _varint(value):
    out = b''
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out += bytes([byte | 0x80])
        else:
            return out + bytes([byte])


def _field(number, wire, payload):
    tag = _varint((number << 3) | wire)
    if wire == 2:
        if isinstance(payload, str):
            payload = payload.encode('utf-8')
        return tag + _varint(len(payload)) + payload
    return tag + payload


def quote_metadata(stanza):
    """ZMETADATA of a reply: field 5 holds the quoted message's ZSTANZAID."""
    return _field(5, 2, stanza)


def template_metadata(body, buttons=(), extra_top_fields=False):
    """ZMETADATA blob of a business template row, in the observed layout.
    buttons: ('url', text, url) or ('reply', text, id). body None leaves field 6 out (not observed)."""
    template = _field(2, 2, b'') + (_field(6, 2, body) if body is not None else b'')
    for kind, text, target in buttons:
        if kind == 'url':
            inner = _field(2, 2, _field(1, 2, text) + _field(2, 2, target) + _field(5, 0, _varint(1)))
        else:
            inner = _field(1, 2, _field(1, 2, text) + _field(2, 2, target))
        template += _field(8, 2, inner + _field(4, 0, _varint(0)))
    template += _field(9, 2, 'synthetic-template-id') + _field(10, 0, _varint(1))
    container = _field(1, 2, template)
    for number in range(5, 11):
        container += _field(number, 2, f'synthetic-{number}')
    blob = _field(24, 2, container)
    if extra_top_fields:
        blob += _field(186, 2, 'synthetic-186') + _field(222, 2, 'synthetic-222')
    return blob


SCHEMA = '''
    CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR, ZCONTACTJID VARCHAR);
    CREATE TABLE ZWAMEDIAITEM (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER, ZMEDIALOCALPATH VARCHAR,
        ZXMPPTHUMBPATH VARCHAR, ZMETADATA BLOB, ZLATITUDE FLOAT, ZLONGITUDE FLOAT);
    CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP, ZISFROMME INTEGER,
        ZFROMJID VARCHAR, ZTOJID VARCHAR, ZMEDIAITEM INTEGER, ZTEXT VARCHAR, ZSTARRED INTEGER,
        ZMESSAGETYPE INTEGER, ZCHATSESSION INTEGER, ZSTANZAID VARCHAR);
'''

BUSINESS = (
    [(1, 'Example Bank', '5550002@s.whatsapp.net'), (2, 'Example Parcels', '5550003@s.whatsapp.net'),
     (3, 'Person', '5550004@s.whatsapp.net')],
    [(1, 100, 1, '5550002@s.whatsapp.net', None, 19, template_metadata(BODY_PLAIN)),
     (2, 200, 2, '5550003@s.whatsapp.net', None, 19, template_metadata(
         BODY_BUTTONS, (('url', BUTTON_URL_TEXT, BUTTON_URL), ('reply', BUTTON_REPLY_TEXT, BUTTON_REPLY_ID)),
         extra_top_fields=True)),
     (3, 300, 2, '5550003@s.whatsapp.net', ZTEXT_KEPT, 19, template_metadata(BODY_WITH_ZTEXT)),
     (4, 400, 3, '5550004@s.whatsapp.net', ORDINARY_TEXT, 0, None),
     (5, 500, 3, '5550004@s.whatsapp.net', None, 0, template_metadata(BODY_NOT_TYPE_19)),
     (6, 600, 1, '5550002@s.whatsapp.net', None, 19, b'\xc2\x01\x10\x01'),   # field 24 cut short
     (7, 700, 1, '5550002@s.whatsapp.net', None, 19, None),                 # no media item at all
     (8, 800, 1, '5550002@s.whatsapp.net', REPLY_TEXT, 0, quote_metadata('synthetic-stanza-1')),
     (9, 900, 1, '5550002@s.whatsapp.net', None, 19,                         # buttons, no body
      template_metadata(None, (('url', BUTTON_ONLY_TEXT, BUTTON_URL),)))])

PERSONAL = (
    [(1, 'Person', '5550001@s.whatsapp.net'), (2, 'Example Notices', '5550009@s.whatsapp.net')],
    [(1, 100, 1, '5550001@s.whatsapp.net', ORDINARY_TEXT, 0, None),
     (2, 200, 2, '5550009@s.whatsapp.net', None, 19, template_metadata(PERSONAL_BODY))])


def build(folder, app='business'):
    """Write ChatStorage.sqlite into folder and return its path. app: business (the rows above
    under BUSINESS) or personal (a template row in the personal app, which has them too)."""
    if app not in ('business', 'personal'):
        raise ValueError(f'unknown app {app!r}')
    chats, messages = BUSINESS if app == 'business' else PERSONAL
    path = pathlib.Path(folder) / 'ChatStorage.sqlite'
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    db.executemany('INSERT INTO ZWACHATSESSION VALUES (?, ?, ?)', chats)
    for pk, date, chat, from_jid, text, mtype, meta in messages:
        media = None
        if meta is not None:
            media = pk
            db.execute('INSERT INTO ZWAMEDIAITEM (Z_PK, ZMESSAGE, ZMETADATA) VALUES (?, ?, ?)', (pk, pk, meta))
        db.execute('INSERT INTO ZWAMESSAGE VALUES (?, ?, 0, ?, NULL, ?, ?, 0, ?, ?, ?)',
                   (pk, date, from_jid, media, text, mtype, chat, f'synthetic-stanza-{pk}'))
    db.commit()
    db.close()
    return path


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    print(build(*sys.argv[1:]))
