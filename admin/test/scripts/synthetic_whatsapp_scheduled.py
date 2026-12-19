#!/usr/bin/env python3
"""Builds a fully synthetic WhatsApp ChatStorage.sqlite with scheduled messages, for the scheduled message tests.

Every value is invented: JIDs, texts, stanza ids, times and the image. The layout and the
fields reproduce what a private sample showed (no vendor source):

- ZWAMEDIAITEM.ZMETADATA field 226: scheduled time (Unix seconds) while the message is
  pending; 0, still present, once it has been sent.
- ZWAMESSAGE.ZPUSHNAME on outgoing rows: a base64 protobuf whose field 1 is the time the
  message was written (Unix seconds).
- ZMESSAGEDATE: time written while pending; scheduled time once sent.
- ZSENTDATE: time written, also after sending.
- ZMESSAGESTATUS: 6 while pending, 8 once sent. 6 is also found on ordinary messages.
- A ZWAMESSAGE row with ZMESSAGETYPE 10 and ZGROUPEVENTTYPE 121 next to each scheduled
  message, at the time it was written, also for one deleted before it was due.
- A message sent and then deleted for everyone: ZMESSAGETYPE 14, new stanza id, empty media
  item (no ZMETADATA), ZMESSAGEDATE at the scheduled time.
- In a private sample, outgoing rows of ZMESSAGETYPE 14 had ZMESSAGEDATE
  about a day later than field 1, and no 10/121 row.

The fixture is acquired at ACQUIRED_AT: the pending messages are due after it.

    python synthetic_whatsapp_scheduled.py <output folder>

writes <output folder>/<GROUP>/ChatStorage.sqlite and prints the expected reading of each row.
Field meanings are observations from testing, not a vendor source.
"""

from __future__ import annotations

import base64
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/33333333-3333-4333-8333-333333333333'
COCOA = 978307200                      # 2001-01-01 in Unix seconds
BASE = 1770724800                      # 2026-02-10 12:00:00 UTC, invented
ACQUIRED_AT = BASE + 3600              # the extraction is made one hour later
OWNER = '5550000@s.whatsapp.net'
PEER = '5550001@s.whatsapp.net'
DAY = 86400


def _varint(n: int) -> bytes:
    out = b''
    while True:
        byte, n = n & 0x7f, n >> 7
        out += bytes([byte | (0x80 if n else 0)])
        if not n:
            return out


def _vi(field: int, n: int) -> bytes:
    return _varint(field << 3) + _varint(n)


def push_name(written: int) -> str:
    """ZPUSHNAME of an outgoing row: base64 protobuf, field 1 = time written."""
    return base64.b64encode(_vi(1, written)).decode()


def metadata(scheduled: int | None) -> bytes | None:
    """ZWAMEDIAITEM.ZMETADATA with field 226 (scheduled time, or 0 once sent)."""
    return None if scheduled is None else _vi(226, scheduled)


def cocoa(unix: int | float | None):
    return None if unix is None else unix - COCOA


# Z_PK, kind, text, type, from_me, status, written, message_date, sent_date, field 226,
# stanza, media path. 'event' rows are the 10/121 system rows. Z_PK 9 is missing on purpose:
# the message scheduled at BASE + 300 was deleted before it was due and left only its event.
MESSAGES = [
    # ordinary outgoing message, the control
    (1, 'ordinary', 'Ordinary message', 0, 1, 8, BASE, BASE, BASE, None, 'SYN0000000000000001', None),
    # scheduled text, already sent at its scheduled time (10 minutes later)
    (2, 'scheduled_sent', 'Scheduled text, sent', 0, 1, 8, BASE + 60, BASE + 660, BASE + 60, 0,
     'SYN0000000000000002', None),
    (3, 'event', None, 10, 0, 0, BASE + 60, BASE + 60, None, None, 'SYN0000000000000003', None),
    # scheduled text, pending, due in 14 days
    (4, 'scheduled_pending', 'Scheduled text, pending', 0, 1, 6, BASE + 120, BASE + 120, BASE + 120,
     BASE + 14 * DAY, 'SYN0000000000000004', None),
    (5, 'event', None, 10, 0, 0, BASE + 120, BASE + 120, None, None, 'SYN0000000000000005', None),
    # scheduled image, pending, due in 3 hours
    (6, 'scheduled_pending', None, 1, 1, 6, BASE + 180, BASE + 180, BASE + 180, BASE + 3 * 3600,
     'SYN0000000000000006', 'Media/synthetic/a/pending.jpg'),
    (7, 'event', None, 10, 0, 0, BASE + 180, BASE + 180, None, None, 'SYN0000000000000007', None),
    # scheduled image, sent at BASE + 1800 and deleted for everyone 37 s later
    (8, 'scheduled_deleted_for_everyone', None, 14, 1, 6, BASE + 240, BASE + 1800, BASE + 1837, None,
     'SYN0000000000000008', None),
    (10, 'event', None, 10, 0, 0, BASE + 240, BASE + 240, None, None, 'SYN0000000000000010', None),
    # scheduled message deleted before it was due: only its event row is left
    (11, 'event', None, 10, 0, 0, BASE + 300, BASE + 300, None, None, 'SYN0000000000000011', None),
    # ordinary outgoing message with status 6: status alone is not a marker
    (12, 'ordinary', 'Ordinary message, status 6', 0, 1, 6, BASE + 400, BASE + 400, BASE + 400, None,
     'SYN0000000000000012', None),
    # ordinary outgoing message whose ZMESSAGEDATE is earlier than the time written
    (13, 'ordinary', 'Ordinary message, date earlier', 0, 1, 8, BASE + 500, BASE + 380, BASE + 380, None,
     'SYN0000000000000013', None),
    # ordinary incoming message
    (14, 'ordinary', 'Incoming message', 0, 0, 8, None, BASE + 600, BASE + 600, None,
     'SYN0000000000000014', None),
    # outgoing row of type 14 with ZMESSAGEDATE about a day later than field 1 and no 10/121 row:
    # later than field 1 like a sent scheduled message, but not one
    (15, 'ordinary', None, 14, 1, 6, BASE + 700, BASE + 700 + 86030, BASE + 700 + 86028, None,
     'SYN0000000000000015', None),
]


def build_database(path: Path) -> list[dict]:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    expected = []
    with closing(sqlite3.connect(path)) as db:
        db.executescript('''
            CREATE TABLE ZWACHATSESSION (Z_PK INTEGER PRIMARY KEY, ZPARTNERNAME VARCHAR,
                ZCONTACTJID VARCHAR);
            CREATE TABLE ZWAMEDIAITEM (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER,
                ZMEDIALOCALPATH VARCHAR, ZXMPPTHUMBPATH VARCHAR, ZMETADATA BLOB,
                ZLATITUDE FLOAT, ZLONGITUDE FLOAT, ZFILESIZE INTEGER);
            CREATE TABLE ZWAMESSAGEINFO (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER,
                ZRECEIPTINFO BLOB);
            CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGEDATE TIMESTAMP,
                ZSENTDATE TIMESTAMP, ZISFROMME INTEGER, ZFROMJID VARCHAR, ZTOJID VARCHAR,
                ZMEDIAITEM INTEGER, ZTEXT VARCHAR, ZSTARRED INTEGER, ZMESSAGETYPE INTEGER,
                ZMESSAGESTATUS INTEGER, ZGROUPEVENTTYPE INTEGER, ZCHATSESSION INTEGER,
                ZSTANZAID VARCHAR, ZMESSAGEINFO INTEGER, ZPUSHNAME VARCHAR, ZSORT INTEGER);
        ''')
        db.execute('INSERT INTO ZWACHATSESSION VALUES (1, ?, ?)', ('Synthetic Peer', PEER))
        media_pk = 100
        rows = sorted(MESSAGES, key=lambda m: m[7])  # sorted by ZMESSAGEDATE, as ZSORT is
        for sort, (pk, kind, text, mtype, from_me, status, written, mdate, sdate, f226, stanza,
                   media_path) in enumerate(rows, 1):
            media = None
            if kind != 'event':
                media_pk += 1
                media = media_pk
                db.execute('INSERT INTO ZWAMEDIAITEM (Z_PK, ZMESSAGE, ZMEDIALOCALPATH, ZMETADATA) '
                           'VALUES (?, ?, ?, ?)', (media, pk, media_path, metadata(f226)))
            db.execute(
                'INSERT INTO ZWAMESSAGE (Z_PK, ZMESSAGEDATE, ZSENTDATE, ZISFROMME, ZFROMJID, ZTOJID, '
                'ZMEDIAITEM, ZTEXT, ZSTARRED, ZMESSAGETYPE, ZMESSAGESTATUS, ZGROUPEVENTTYPE, '
                'ZCHATSESSION, ZSTANZAID, ZPUSHNAME, ZSORT) VALUES (?,?,?,?,?,?,?,?,0,?,?,?,1,?,?,?)',
                (pk, cocoa(mdate), cocoa(sdate), from_me,
                 None if from_me else PEER, PEER if from_me else None,
                 media, text, mtype, status, 121 if kind == 'event' else 0, stanza,
                 push_name(written) if from_me and written is not None else None, sort))
            scheduled = kind.startswith('scheduled')
            expected.append({
                'z_pk': pk,
                'kind': kind,
                'message_date_utc': mdate,
                'written_utc': written if from_me else None,
                'scheduled_for_utc': f226 if f226 else None,
                'scheduled': scheduled if kind != 'event' else None,
                'pending_at_acquisition': kind == 'scheduled_pending',
                'by_field_226': f226 is not None,
            })
        db.commit()
    return expected


def build(folder) -> tuple[Path, list[dict]]:
    """Write ChatStorage.sqlite under folder/GROUP; return its path and the expected reading."""
    db = Path(folder) / GROUP / 'ChatStorage.sqlite'
    return db, build_database(db)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path, expected = build(sys.argv[1])
    print(path)
    print(json.dumps(expected, indent=2))


if __name__ == '__main__':
    main()
