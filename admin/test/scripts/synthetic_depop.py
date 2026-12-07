#!/usr/bin/env python3
"""Build a SYNTHETIC Depop ``atevents.sqlite`` container: invented values only.

Writes the three files the Depop artifacts read, under the container path the
parser glob matches::

    private/var/mobile/Containers/Data/Application/<uuid>/Documents/
        atevents.sqlite
        atevents.sqlite-wal
        atevents.sqlite-shm

``build_files(variant)`` returns ``{path below the extraction root: bytes}``.

Two variants:

    current  the columns and JSON shapes seen on the iphone14plus_ios18 image:
             one ProductImpressions event carrying six impressions and one
             session, with offset-bearing ISO timestamps.
    drift    events lacks ``isAttributionEvent`` and ``sessionIdentifier`` (a
             schema an older build could write) and the eventTime has no zone,
             so the parser must leave those cells empty instead of guessing.

Every identifier, price and timestamp is invented.  The main database is left
with its committed rows in the ``-wal`` sidecar (no checkpoint, as on a live
container) so the fixture also proves the parser reads the WAL.

    python synthetic_depop.py current out.zip
    python synthetic_depop.py drift out.zip
"""
import json
import sqlite3
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path

APPS = "private/var/mobile/Containers/Data/Application"
_NS = uuid.UUID("00000000-0000-4000-8000-0000000000d0")


def _container():
    return f"{APPS}/{str(uuid.uuid5(_NS, 'depop')).upper()}"


def _event(event_index, event_type="ProductImpressions", has_zone=True):
    return {
        "schemaVersion": "4.0",
        "identifier": f"DD41AB92-449D-4FD8-B5CE-B53BA82D98A{event_index}",
        "userId": f"28829657{event_index}",
        "eventType": event_type,
        "eventTime": "2025-12-11T18:59:05.770Z" if has_zone else "2025-12-11T18:59:05",
        "transitionFrom": "browseResults.view",
        "loadedComponents": [],
        "eventJourney": [],
    }


def _impressions():
    return [
        {
            "productId": f"6500367{index:02d}",
            "isEnd": index == 5,
            "tileType": "Boosted" if index == 5 else "Organic",
            "impressionTime": "2025-12-11T18:58:06Z",
            "page": 1,
            "component": "in_country_search",
            "prices": {"currency": "USD", "originalPrice": 15 - index},
            "position": index,
        }
        for index in range(6)
    ]


def _event_rows(variant):
    properties = {
        "productImpressions": _impressions(),
        "depopSearchId": "F3580F22-41D0-436E-B320-C605255CD452",
        "page": "searchResults.view",
    }
    rows = [
        ("DD41AB92-449D-4FD8-B5CE-B53BA82D98A0", "4.0", json.dumps(properties),
         json.dumps(_event(0, has_zone=(variant == "current"))), 0,
         "49544B4A-21AC-4BB5-A197-F88540D0CC0B"),
        ("DD41AB92-449D-4FD8-B5CE-B53BA82D98A1", "2.0", json.dumps({"page": "bag.view"}),
         json.dumps(_event(1, event_type="BagView")), 1, None),
    ]
    if variant == "drift":
        rows = [(row[0], row[1], row[2], row[3]) for row in rows]
    return rows


def _database_bytes(base, variant):
    """Build the database in a temp dir and return the main/WAL/SHM bytes."""
    with tempfile.TemporaryDirectory(prefix="depop-build-") as work:
        db_path = str(Path(work) / "atevents.sqlite")
        connection = sqlite3.connect(db_path)
        try:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA wal_autocheckpoint=0")
            if variant == "drift":
                connection.executescript("""
                    CREATE TABLE events (
                        identifier TEXT PRIMARY KEY NOT NULL,
                        schemaVersion TEXT NOT NULL,
                        properties TEXT NOT NULL,
                        baseEvent TEXT NOT NULL
                    );
                    CREATE TABLE sessions (
                        identifier TEXT PRIMARY KEY NOT NULL, schemaVersion TEXT NOT NULL,
                        persistentIdentifier TEXT NOT NULL, platform TEXT NOT NULL,
                        platformModifier TEXT NOT NULL, appVersion TEXT NOT NULL,
                        "end" REAL, start REAL NOT NULL, referrals TEXT
                    );
                """)
            else:
                connection.executescript("""
                    CREATE TABLE events (
                        identifier TEXT PRIMARY KEY NOT NULL, schemaVersion TEXT NOT NULL,
                        properties TEXT NOT NULL, baseEvent TEXT NOT NULL,
                        isAttributionEvent BOOLEAN DEFAULT 0, sessionIdentifier TEXT
                    );
                    CREATE TABLE sessions (
                        identifier TEXT PRIMARY KEY NOT NULL, schemaVersion TEXT NOT NULL,
                        persistentIdentifier TEXT NOT NULL, platform TEXT NOT NULL,
                        platformModifier TEXT NOT NULL, appVersion TEXT NOT NULL,
                        "end" REAL, start REAL NOT NULL, referrals TEXT, location TEXT
                    );
                """)
            for row in _event_rows(variant):
                placeholders = ",".join("?" * len(row))
                connection.execute(
                    f"INSERT INTO events VALUES ({placeholders})", row)
            session_columns = (
                ("identifier", "schemaVersion", "persistentIdentifier", "platform",
                 "platformModifier", "appVersion", "end", "start", "referrals")
                if variant == "drift" else
                ("identifier", "schemaVersion", "persistentIdentifier", "platform",
                 "platformModifier", "appVersion", "end", "start", "referrals", "location")
            )
            session_values = {
                "identifier": "49544B4A-21AC-4BB5-A197-F88540D0CC0B",
                "schemaVersion": "1.0",
                "persistentIdentifier": "EA5B43DC-4049-4ED9-904D-82509D1481C9",
                "platform": "iOS",
                "platformModifier": "Apple | iPhone14,8 | iOS | 18.0",
                "appVersion": "2.375",
                "end": None,
                "start": 1765477016.5703049,
                "referrals": "[]",
                "location": None,
            }
            connection.execute(
                f"INSERT INTO sessions ({', '.join(session_columns)}) VALUES "
                f"({', '.join('?' * len(session_columns))})",
                tuple(session_values[name] for name in session_columns))
            connection.commit()
            files = {
                f"{base}/Documents/atevents.sqlite": Path(db_path).read_bytes(),
            }
            for suffix in ("-wal", "-shm"):
                sidecar = Path(db_path + suffix)
                if sidecar.exists():
                    files[f"{base}/Documents/atevents.sqlite{suffix}"] = sidecar.read_bytes()
        finally:
            connection.close()
    return files


def build_files(variant="current"):
    if variant not in ("current", "drift"):
        raise ValueError(f"unknown variant: {variant}")
    return _database_bytes(_container(), variant)


def write_archive(path, variant="current"):
    files = build_files(variant)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            archive.writestr(name, files[name])
    return path


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("current", "drift"):
        sys.exit("usage: synthetic_depop.py current|drift output.zip")
    write_archive(sys.argv[2], sys.argv[1])
