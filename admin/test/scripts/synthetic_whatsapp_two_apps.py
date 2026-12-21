#!/usr/bin/env python3
"""Builds two synthetic WhatsApp app group containers, one ChatStorage.sqlite each, for the tests of
WhatsApp - Messages reading every ChatStorage.sqlite.

Every value is invented: JIDs are 555-prefixed, texts are labels, the app group identifiers end in
'.example'. Nothing comes from a device or a person.

Both databases have the same Z_PK values, the same chat JID and the same stanza ids, so a lookup
that crosses containers shows up as a wrong value. The first container holds a ContactsV2.sqlite, a
media file and its metadata plist; the second holds a CallHistory.sqlite and a row that stores the
same media path, with no file of its own.

layout 'ffs': containers named by UUID, each identified by its metadata plist (the second has none).
layout 'itunes': containers named by app group identifier, as an iTunes backup maps AppDomainGroup.

    python synthetic_whatsapp_two_apps.py <output folder> [ffs|itunes]
"""
import pathlib
import plistlib
import sqlite3
import sys

APP_GROUP = 'private/var/mobile/Containers/Shared/AppGroup'
FIRST_ID = 'group.first.whatsapp.example'
SECOND_ID = 'group.second.whatsapp.example'
FIRST_UUID = '11111111-1111-4111-8111-111111111111'
SECOND_UUID = '22222222-2222-4222-8222-222222222222'
CHAT_JID = '5550002@s.whatsapp.net'
MEMBER_JID = '5550001@s.whatsapp.net'
MEDIA = 'Media/5550002@s.whatsapp.net/a/b/photo.jpg'
MCM_PLIST = '.com.apple.mobile_container_manager.metadata.plist'

SCHEMA = '''
    CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR, ZCONTACTJID VARCHAR);
    CREATE TABLE ZWAMEDIAITEM (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER, ZMEDIALOCALPATH VARCHAR,
        ZXMPPTHUMBPATH VARCHAR, ZMETADATA BLOB, ZLATITUDE FLOAT, ZLONGITUDE FLOAT);
    CREATE TABLE ZWAGROUPMEMBER (Z_PK INTEGER PRIMARY KEY, ZCHATSESSION INTEGER, ZMEMBERJID VARCHAR);
    CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP, ZISFROMME INTEGER,
        ZFROMJID VARCHAR, ZTOJID VARCHAR, ZMEDIAITEM INTEGER, ZTEXT VARCHAR, ZSTARRED INTEGER,
        ZMESSAGETYPE INTEGER, ZCHATSESSION INTEGER, ZSTANZAID VARCHAR, ZGROUPMEMBER INTEGER);
    INSERT INTO ZWACHATSESSION VALUES (1, 'Person', '5550002@s.whatsapp.net');
    INSERT INTO ZWACHATSESSION VALUES (2, 'Group', '1-2@g.us');
    INSERT INTO ZWAGROUPMEMBER VALUES (1, 2, '5550001@s.whatsapp.net');
'''


def _varint(value):
    out = b''
    while True:
        byte, value = value & 0x7F, value >> 7
        out += bytes([byte | (0x80 if value else 0)])
        if not value:
            return out


def quote(stanza):
    """ZMETADATA quoting a stanza id (field 5)."""
    raw = stanza.encode()
    return _varint(5 << 3 | 2) + _varint(len(raw)) + raw


def _chat(path, label, date_offset):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    rows = (
        (1, 100 + date_offset, 1, None, CHAT_JID, None, f'{label} hello', 0, 0, 1, 'S1', None),
        (2, 200 + date_offset, 0, CHAT_JID, None, 1, f'{label} reply', 0, 0, 1, 'S2', None),
        (3, 300 + date_offset, 1, None, CHAT_JID, None, None, 0, 59, 1, 'CALL1', None),
        (4, 400 + date_offset, 0, '1-2@g.us', None, None, f'{label} group', 0, 0, 2, 'S4', 1),
    )
    db.executemany('INSERT INTO ZWAMESSAGE VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', rows)
    db.execute('INSERT INTO ZWAMEDIAITEM VALUES (1, 2, ?, NULL, ?, NULL, NULL)', (MEDIA, quote('S1')))
    db.commit()
    db.close()


def build(root, layout='ffs'):
    """Write both containers under root; return {'first': folder, 'second': folder, 'files': [...]}."""
    if layout not in ('ffs', 'itunes'):
        raise ValueError(layout)
    names = (FIRST_UUID, SECOND_UUID) if layout == 'ffs' else (FIRST_ID, SECOND_ID)
    first, second = (pathlib.Path(root) / APP_GROUP / name for name in names)
    files = []
    for folder, label, offset in ((first, 'first', 0), (second, 'second', 1000)):
        folder.mkdir(parents=True)
        _chat(folder / 'ChatStorage.sqlite', label, offset)
        files.append(folder / 'ChatStorage.sqlite')
    book = sqlite3.connect(first / 'ContactsV2.sqlite')
    book.executescript('''
        CREATE TABLE ZWAADDRESSBOOKCONTACT (Z_PK INTEGER PRIMARY KEY, ZWHATSAPPID VARCHAR, ZFULLNAME VARCHAR,
            ZPHONENUMBER VARCHAR);
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (1, '5550001@s.whatsapp.net', 'Book of first', '5550001');
    ''')
    book.commit()
    book.close()
    files.append(first / 'ContactsV2.sqlite')
    calls = sqlite3.connect(second / 'CallHistory.sqlite')
    calls.executescript('''
        CREATE TABLE ZWACDCALLEVENT (Z_PK INTEGER PRIMARY KEY, ZCALLIDSTRING VARCHAR, ZOUTCOME INTEGER,
            ZDURATION FLOAT, Z1CALLEVENTS INTEGER);
        INSERT INTO ZWACDCALLEVENT VALUES (1, 'CALL1', 1, 5, NULL);
    ''')
    calls.commit()
    calls.close()
    files.append(second / 'CallHistory.sqlite')
    media = first / 'Message' / pathlib.Path(*MEDIA.split('/'))
    media.parent.mkdir(parents=True)
    media.write_bytes(b'synthetic')
    files.append(media)
    if layout == 'ffs':
        plist = first / MCM_PLIST
        plist.write_bytes(plistlib.dumps({'MCMMetadataIdentifier': FIRST_ID}))
        files.append(plist)
    return {'first': first, 'second': second, 'files': [str(f) for f in files]}


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    print(build(sys.argv[1], *sys.argv[2:]))


if __name__ == '__main__':
    main()
