#!/usr/bin/env python3
"""Builds a fully synthetic WhatsApp app group folder (ChatStorage, ContactsV2, LID) for the LID sender tests.

Every value is invented: LIDs are 1000000000000nn, phone numbers are 555-prefixed, names are labels. Nothing
here comes from a device or a person.

    python synthetic_whatsapp_lid.py <output folder> [account|pair|missing|empty]
"""
import pathlib
import sqlite3
import sys

L_RESOLVED, L_UNRESOLVED, L_CHAT, L_BOOKONLY, L_TWO = ('1000000000000%02d@lid' % n for n in (1, 2, 3, 4, 5))
PHONE_RESOLVED, PHONE_CHAT, PHONE_TWO_A, PHONE_TWO_B = '5550101', '5550103', '5550106', '5550107'

# (LID, phone number) rows; L_UNRESOLVED and L_BOOKONLY have none, L_TWO has two different numbers
MAPPING = ((L_RESOLVED, PHONE_RESOLVED), (L_CHAT, PHONE_CHAT), (L_TWO, PHONE_TWO_A), (L_TWO, PHONE_TWO_B))


def build(folder, mode='account'):
    """Write the three databases into folder. mode: account (ZWAZACCOUNT mapping), pair
    (ZWAPHONENUMBERLIDPAIR mapping), missing (no LID.sqlite), empty (LID.sqlite with empty tables)."""
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    chat = sqlite3.connect(folder / 'ChatStorage.sqlite')
    chat.executescript(f'''
        CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR, ZCONTACTJID VARCHAR);
        CREATE TABLE ZWAMEDIAITEM (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER, ZMEDIALOCALPATH VARCHAR,
            ZXMPPTHUMBPATH VARCHAR, ZMETADATA BLOB, ZLATITUDE FLOAT, ZLONGITUDE FLOAT);
        CREATE TABLE ZWAGROUPMEMBER (Z_PK INTEGER PRIMARY KEY, ZCHATSESSION INTEGER, ZMEMBERJID VARCHAR);
        CREATE TABLE ZWAPROFILEPUSHNAME (Z_PK INTEGER PRIMARY KEY, ZJID VARCHAR, ZPUSHNAME VARCHAR);
        CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP, ZISFROMME INTEGER,
            ZFROMJID VARCHAR, ZTOJID VARCHAR, ZMEDIAITEM INTEGER, ZTEXT VARCHAR, ZSTARRED INTEGER,
            ZMESSAGETYPE INTEGER, ZCHATSESSION INTEGER, ZGROUPMEMBER INTEGER);
        INSERT INTO ZWACHATSESSION VALUES (1, 'Group One', '1-2@g.us');
        INSERT INTO ZWACHATSESSION VALUES (2, 'Phone Chat', '5550104@s.whatsapp.net');
        INSERT INTO ZWACHATSESSION VALUES (3, 'Lid Chat', '{L_CHAT}');
        INSERT INTO ZWAGROUPMEMBER VALUES (1, 1, '{L_RESOLVED}');
        INSERT INTO ZWAGROUPMEMBER VALUES (2, 1, '{L_UNRESOLVED}');
        INSERT INTO ZWAGROUPMEMBER VALUES (3, 1, '5550105@s.whatsapp.net');
        INSERT INTO ZWAGROUPMEMBER VALUES (4, 1, '{L_BOOKONLY}');
        INSERT INTO ZWAGROUPMEMBER VALUES (5, 1, '{L_TWO}');
        INSERT INTO ZWAPROFILEPUSHNAME VALUES (1, '{PHONE_RESOLVED}@s.whatsapp.net', 'Push Phone');
        INSERT INTO ZWAPROFILEPUSHNAME VALUES (2, '{L_CHAT}', 'Push Lid');
        INSERT INTO ZWAPROFILEPUSHNAME VALUES (3, '{L_UNRESOLVED}', 'Push Unresolved');
        INSERT INTO ZWAPROFILEPUSHNAME VALUES (4, '{PHONE_TWO_A}@s.whatsapp.net', 'Push Two Phone');
        INSERT INTO ZWAPROFILEPUSHNAME VALUES (5, '{L_TWO}', 'Push Two Lid');
        INSERT INTO ZWAMESSAGE VALUES (1, 100, 0, '1-2@g.us', NULL, NULL, 'group resolved', 0, 0, 1, 1);
        INSERT INTO ZWAMESSAGE VALUES (2, 200, 0, '1-2@g.us', NULL, NULL, 'group unresolved', 0, 0, 1, 2);
        INSERT INTO ZWAMESSAGE VALUES (3, 300, 0, '5550104@s.whatsapp.net', NULL, NULL, 'phone one to one', 0, 0, 2,
            NULL);
        INSERT INTO ZWAMESSAGE VALUES (4, 400, 0, '{L_CHAT}', NULL, NULL, 'lid one to one', 0, 0, 3, NULL);
        INSERT INTO ZWAMESSAGE VALUES (5, 500, 1, NULL, '{L_CHAT}', NULL, 'lid outgoing', 0, 0, 3, NULL);
        INSERT INTO ZWAMESSAGE VALUES (6, 600, 0, '5550105@s.whatsapp.net', NULL, NULL, 'group phone', 0, 0, 1, 3);
        INSERT INTO ZWAMESSAGE VALUES (7, 700, 0, '1-2@g.us', NULL, NULL, 'group book only', 0, 0, 1, 4);
        INSERT INTO ZWAMESSAGE VALUES (8, 800, 0, '1-2@g.us', NULL, NULL, 'group two numbers', 0, 0, 1, 5);
    ''')
    chat.commit()
    chat.close()
    book = sqlite3.connect(folder / 'ContactsV2.sqlite')
    book.executescript(f'''
        CREATE TABLE ZWAADDRESSBOOKCONTACT (Z_PK INTEGER PRIMARY KEY, ZWHATSAPPID VARCHAR, ZFULLNAME VARCHAR,
            ZPHONENUMBER VARCHAR, ZLID VARCHAR);
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (1, '{PHONE_RESOLVED}@s.whatsapp.net', 'Book By Phone',
            '{PHONE_RESOLVED}', NULL);
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (2, NULL, 'Book By Lid', NULL, '{L_RESOLVED}');
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (3, NULL, 'Book By Lid Only', NULL, '{L_BOOKONLY}');
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (4, NULL, 'Book Lid Chat', NULL, '{L_CHAT}');
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (5, '{PHONE_TWO_A}@s.whatsapp.net', 'Book Two Phone', '{PHONE_TWO_A}',
            NULL);
        INSERT INTO ZWAADDRESSBOOKCONTACT VALUES (6, NULL, 'Book Two Lid', NULL, '{L_TWO}');
    ''')
    book.commit()
    book.close()
    if mode == 'missing':
        return
    lid = sqlite3.connect(folder / 'LID.sqlite')
    lid.executescript('''
        CREATE TABLE ZWAZACCOUNT (Z_PK INTEGER PRIMARY KEY, ZCREATEDAT TIMESTAMP, ZIDENTIFIER VARCHAR,
            ZPHONENUMBER VARCHAR);
        CREATE TABLE ZWAPHONENUMBERLIDPAIR (Z_PK INTEGER PRIMARY KEY, ZTIMESTAMP TIMESTAMP, ZLID VARCHAR,
            ZPHONENUMBER VARCHAR);
        CREATE TABLE ZWALIDPROPERTIES (Z_PK INTEGER PRIMARY KEY, ZDISPLAYNAME VARCHAR, ZLID VARCHAR);
    ''')
    if mode in ('account', 'pair'):
        for number, (key, phone) in enumerate(MAPPING, 1):
            if mode == 'account':
                lid.execute('INSERT INTO ZWAZACCOUNT VALUES (?, NULL, ?, ?)', (number, key, phone))
            else:
                lid.execute('INSERT INTO ZWAPHONENUMBERLIDPAIR VALUES (?, NULL, ?, ?)',
                            (number, key.split('@')[0], phone))
    lid.commit()
    lid.close()


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'account')
