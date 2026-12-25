"""
United Airlines (com.united.UnitedCustomerFacingIPhone) artifact module.

Parses MileagePlus account data, saved travelers, wallet trips/passengers,
PNR documents, booking and flight-status searches, boarding status logs,
inflight media entries, Watch complications trip summaries, and the handle
keys of the United iMessage extension plugin cache.
"""

__artifacts_v2__ = {
    "united_account": {
        "name": "United - Account",
        "description": "MileagePlus account profile from United Core Data.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (table present, empty)'},
        "notes": ("Core Data table: ZUACDUSER. Birth Date is ZBIRTHDATE and Club Expiration is "
                 "ZCLUBEXPIRATIONDATESTR, both shown as stored. Known Traveler Number is the ktnNumber key"
                 " of ZSAVEDTRAVELERSJSON. The abe_ios16 schema has neither ZBIRTHDATE nor "
                 "ZSAVEDTRAVELERSJSON. On a store like it, Birth Date and Known Traveler Number are blank "
                 "for every row. Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the same "
                 "Z_METADATA.Z_UUID are treated as copies. One is read and the others are not compared "
                 "with it, so a row held only in another copy is not reported. The run log names each copy"
                 " left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*",
        ),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "united_saved_travelers": {
        "name": "United - Saved Travelers",
        "description": (
            "Entries of the simplifiedTravelers list in the United profile, which can include "
            "the profile owner."
        ),
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (no ZSAVEDTRAVELERSJSON column)'},
        "notes": ("Core Data: ZUACDUSER.ZSAVEDTRAVELERSJSON (simplifiedTravelers). MileagePlus Number and "
                 "Known Traveler Number are the profile's own values and are shown only on the profile "
                 "owner's row. Such values on another traveler's entry are not read. The Trip Passengers "
                 "artifact reads other sources, the wallet reservations and boarding passes. A database "
                 "whose ZUACDUSER table has no ZSAVEDTRAVELERSJSON column gives no row, which is the case "
                 "on abe_ios16. Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the same "
                 "Z_METADATA.Z_UUID are treated as copies. One is read and the others are not compared "
                 "with it, so a row held only in another copy is not reported. The run log names each copy"
                 " left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
    },
    "united_trips": {
        "name": "United - Trips",
        "description": "Reservations and flight segments from the United wallet reservation "
                       "tables and their past-reservation counterparts.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (tables present, empty)'},
        "notes": ("Core Data tables: ZUACDWALLETRESERVATION, ZUACDWALLETRESERVATIONSEGMENT, "
                 "ZUACDWALLETPASTRESERVATION, ZUACDWALLETPASTRESERVATIONSEGMENT. Wallet Reservation and "
                 "Active Segment rows come from the wallet reservation tables, and Past and Past Segment "
                 "rows from the past-reservation tables. The Record Type labels are assigned by this "
                 "module from the table a row was read from; whether an Active Segment row is a current "
                 "trip is not established. Flight Date is ZFLIGHTDATESTR on reservation rows (ZFLIGHTDATE "
                 "when that is empty on past rows) and ZSCHEDULEDDEPARTUREDATETIMESTR on segment rows, "
                 "reported without conversion (VARCHAR columns in the abe_ios16 schema; a NULL is shown as"
                 " empty). Sort Flight Date is ZSORTFLIGHTDATE on reservation rows and ZSORTDATE on "
                 "segment rows. Sort Flight Date is converted from a Core Data time; its time zone and "
                 "what it marks are not established, nor is the time zone of Flight Date, Display "
                 "Departure and Display Arrival. The segment tables also have scheduled departure and "
                 "arrival columns with GMT in their names, which are not reported. Trip Dates is ZTRIPDATE"
                 " on Wallet Reservation rows and Trip Number is ZTRIPNUMBER on segment rows; the "
                 "abe_ios16 schema has neither column. On a store like it, both are blank for every row. "
                 "Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the same "
                 "Z_METADATA.Z_UUID are treated as copies. One is read and the others are not compared "
                 "with it, so a row held only in another copy is not reported. The run log names each copy"
                 " left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": "standard",
        "artifact_icon": "navigation",
    },
    "united_trip_passengers": {
        "name": "United - Trip Passengers",
        "description": "Passengers on United trips, including MileagePlus IDs and KTNs when present.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (tables present, empty)'},
        "notes": ("Core Data: ZUACDWALLETRESERVATION.ZJSON / ZUACDWALLETPASTRESERVATION.ZJSON "
                 "(pnr.passengers); also reports each distinct passenger on ZUACDWALLETMBP rows with "
                 "Source Type Mobile Boarding Pass, whether or not the reservation JSON held passengers, "
                 "so one passenger can appear once from each source. Within one store, repeats of the same"
                 " status, record locator, name, MileagePlus ID and KTN are reported once. Trip Status is "
                 "assigned by this module from the table a row was read from: Active is "
                 "ZUACDWALLETRESERVATION, Past is ZUACDWALLETPASTRESERVATION and Boarding Pass is "
                 "ZUACDWALLETMBP. Whether an Active trip is current is not established. Birth Date is "
                 "shown as the stored text. Each distinct UnitediPhoneCoreData.sqlite is read. Stores with"
                 " the same Z_METADATA.Z_UUID are treated as copies. One is read and the others are not "
                 "compared with it, so a row held only in another copy is not reported. The run log names "
                 "each copy left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
    },
    "united_boarding_passes": {
        "name": "United - Boarding Passes",
        "description": "Rows of the ZUACDWALLETMBP table of the United Core Data store, read "
                       "here as mobile boarding passes.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (table present, empty)'},
        "notes": ("Core Data table: ZUACDWALLETMBP. Birth Date is the dob key of ZADDITIONALDATA and Cabin "
                 "/ Class is ZCOS, both reported without conversion; Birth Date is the text after dob= "
                 "with surrounding spaces removed. Flight Date and the departure, arrival, boarding and "
                 "boarding end times are VARCHAR columns in the abe_ios16 schema, reported without "
                 "conversion. Their time zone is not established. Sort Flight Date is ZSORTFLIGHTDATE "
                 "converted from a Core Data time; its time zone and what it marks are not established. "
                 "ZSCHEDULEDDEPARTTIMEGMT and ZESTIMATEDARRIVALTIMEGMT are not reported. Each distinct "
                 "UnitediPhoneCoreData.sqlite is read. Stores with the same Z_METADATA.Z_UUID are treated "
                 "as copies. One is read and the others are not compared with it, so a row held only in "
                 "another copy is not reported. The run log names each copy left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "united_pnr_documents": {
        "name": "United - PNR Documents",
        "description": "Rows of ZUACDPNRDOCUMENT and the Reservations entries of "
                       "ZUACDRESERVATIONRESPONSEJSON from the United Core Data store.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (tables present, empty)'},
        "notes": ("Core Data tables: ZUACDPNRDOCUMENT (ZJSONRESPONSE) and ZUACDRESERVATIONRESPONSEJSON "
                 "(ZRESPONSEJSON). Reservation Creation Date is shown as the text in the JSON. The order "
                 "of day and month and the time zone are not established. Flights lists the JSON flight "
                 "numbers as written, with no carrier code added. Client TTL is ZCLIENTTTL converted from "
                 "a Core Data time. What it marks is not established. Created On is ZCREATEDON as stored. "
                 "Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the same "
                 "Z_METADATA.Z_UUID are treated as copies. One is read and the others are not compared "
                 "with it, so a row held only in another copy is not reported. The run log names each copy"
                 " left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "file-text",
    },
    "united_booking_searches": {
        "name": "United - Booking Searches",
        "description": "Recent United flight booking searches.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (table present, empty)'},
        "notes": ("Core Data table: ZUACDBOOKINGRECENTSEARCH. Depart Date and Return Date are converted "
                 "from Core Data times and shown as UTC. Their time zone is not established, so the day "
                 "and time shown may not be the ones searched for. ZDATEDEPARTSTRING and ZDATERETURNSTRING"
                 " are not reported. Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the "
                 "same Z_METADATA.Z_UUID are treated as copies. One is read and the others are not "
                 "compared with it, so a row held only in another copy is not reported. The run log names "
                 "each copy left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "united_flight_status_searches": {
        "name": "United - Flight Status Searches",
        "description": "Recent United flight status (FLIFO) lookups.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": ("Core Data table: ZUACDFLIFORECENTSEARCH. Scheduled Departure and Scheduled Arrival are "
                 "shown as stored, as seconds from 2001-01-01, because the time zone is not recorded. Read"
                 " as UTC, or with the UTC clock reading taken as the airport's local time, not all of the"
                 " values on abe_ios16 (2 rows) fit the phone's own location records. All four values fit "
                 "within about 25 minutes when the number is read in the phone's time zone at the time of "
                 "the search and that clock reading is taken as local time at the airport. This assumes "
                 "the phone was on those flights. Both searches were saved within a minute of each other "
                 "on one phone, so other devices may differ. Expiry is ZEXPIRYDATE. On both rows it is "
                 "midnight in the phone's time zone at the time of the search. What it marks is not "
                 "established. Each distinct UnitediPhoneCoreData.sqlite is read. Stores with the same "
                 "Z_METADATA.Z_UUID are treated as copies. One is read and the others are not compared "
                 "with it, so a row held only in another copy is not reported. The run log names each copy"
                 " left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*"
        ),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 2 rows",
        },
    },
    "united_boarding_status_log": {
        "name": "United - Boarding Status Log",
        "description": ("JSON objects from the United app file Documents/logFile.txt, with the flight, boarding "
                 "and seat keys they hold. On abe_ios16 the app's Documents folder holds no logFile.txt, "
                 "so what each object records is not established."),
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": (
            "Source: Documents/logFile.txt, read as JSON objects one after another. All times "
            "are shown as stored and their time zone is not established. The path patterns "
            "match the file only below a folder whose name begins with the bundle id, or "
            "directly in the Documents folder of "
            "AppDomain-com.united.UnitedCustomerFacingIPhone. A container named by GUID, the layout on "
            "abe_ios16, is not matched, so no result here does not show that the file is "
            "absent. The first matched file is read, and reading stops at the first text that "
            "is not valid JSON."
        ),
        "paths": (
            "*/com.united.UnitedCustomerFacingIPhone*/Documents/logFile.txt",
            "*/AppDomain-com.united.UnitedCustomerFacingIPhone/Documents/logFile.txt",
        ),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "united_ife_watch_history": {
        "name": "United - Inflight Media Entries",
        "description": ("Rows of the ZUACDINFLIGHTMEDIA Core Data table and the .mpd, .mp4, MOV_ and stream URL "
                 "keys of the app preferences plist. On abe_ios16 the table held no rows and the plist "
                 "held none of these keys, so what they record is not established."),
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows'},
        "notes": ("Core Data rows come from ZUACDINFLIGHTMEDIA. Preferences rows come from keys of "
                 "com.united.UnitedCustomerFacingIPhone.plist that end in .mpd or .mp4 or start with MOV_,"
                 " and Stream URL Flag rows from keys set to true that contain .m3u8 or "
                 "inflytxp.net/media. On plist rows Asset / Media ID is the key as stored and Title is "
                 "made by this module from the key text. Position (raw) is ZPOSITION and is filled only on"
                 " Core Data rows. Position (as stored) is the plist value and is filled only on "
                 "Preferences rows. That either is a playback position is not established, and neither is "
                 "its unit. Timestamp on a Preferences row is the value of the matching key ending in "
                 "-date, and what it marks is not established. Timestamp on a Core Data row is ZTIMESTAMP,"
                 " and what it marks is not established. Only the first preferences plist that can be read"
                 " is used. Keys ending in -subtitle are not reported. On abe_ios16 the table has no rows,"
                 " and the plist, found in a container named by GUID, holds none of these keys. Each "
                 "distinct UnitediPhoneCoreData.sqlite is read. Stores with the same Z_METADATA.Z_UUID are"
                 " treated as copies. One is read and the others are not compared with it, so a row held "
                 "only in another copy is not reported. The run log names each copy left out this way."),
        "paths": (
            "*/UnitediPhoneCoreData.sqlite*",
            "*/Library/Preferences/com.united.UnitedCustomerFacingIPhone.plist",
        ),
        "output_types": "standard",
        "artifact_icon": "film",
    },
    "united_watch_complications": {
        "name": "United - Watch Complications",
        "description": "Trip entries from the WatchComplicationsData.WatchData value of the "
                       "United app group preferences plist. What the app uses the value for is "
                       "not established.",
        "author": "James Habben, Claude",
        "creation_date": "2026-07-13",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (no WatchComplicationsData key)'},
        "notes": (
            "Source: group.com.united.UnitedCustomerFacingIPhone.plist key "
            "WatchComplicationsData.WatchData (complicationData / reservations JSON). The path "
            "pattern matches a file of that name directly under any Library/Preferences folder, "
            "so an app group container named by GUID is matched as well as one named for the "
            "group id. On abe_ios16 the file is in a container named by GUID and has no "
            "WatchComplicationsData key, so the reading of trip entries is unexercised."
        ),
        "paths": (
            "*/Library/Preferences/group.com.united.UnitedCustomerFacingIPhone.plist",
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "watch",
    },
    "united_imessage_recipients": {
        "name": "United - iMessage Plugin Cache Handles",
        "description": (
            "Handle keys of the metadata cache kept for the United Airlines iMessage "
            "balloon plugin."
        ),
        "author": "James Habben, Claude",
        "creation_date": "2026-07-16",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "sample_data": {'abe_ios16': 'iOS 16.5 | 0 rows (no matching file)'},
        "notes": ("Source: MobileSMS PluginMetaDataCache plist for "
                 "com.united.UnitedCustomerFacingIPhone.UnitedCustomerFacingIMessageExtension. Every "
                 "string key of the plugin's metadata cache other than localID is reported. Handle is the "
                 "key as stored, with a leading iMessage;-; prefix removed, so a key stored both bare and "
                 "with that prefix gives one row; Key Forms says which forms were present. The key is not "
                 "validated, so it may not be a phone number or an email address. Bare Key Cache ID and "
                 "iMessage Key Cache ID are the values stored under each form. This artifact reports no "
                 "message content. What the presence of a handle records is not established, so a handle "
                 "listed here is not shown to have received a message. Every matching file is read. "
                 "abe_ios16 holds the app but no such cache file, so the reading of its keys is "
                 "unexercised."),
        "paths": (
            "*/Library/SMS/PluginMetaDataCache/*/com.apple.messages."
            "MSMessageExtensionBalloonPlugin:*:"
            "com.united.UnitedCustomerFacingIPhone.UnitedCustomerFacingIMessageExtension.plist",
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "message-circle",
    },
}

import json
import os
import re
import sqlite3
from datetime import datetime, timezone

from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    is_sqlite_sidecar,
    get_plist_file_content,
    get_sqlite_db_path,
    logfunc,
)


# What reading one store can raise on a value of an unexpected type or size.
_STORE_ERRORS = (sqlite3.Error, AttributeError, LookupError, OverflowError, TypeError, ValueError)


def _is_core_data_db(path):
    name = os.path.basename(path).lower()
    if not name.startswith("unitediphonecoredata.sqlite"):
        return False
    return not is_sqlite_sidecar(name)


def _core_data_dbs(context):
    """Return unique Core Data DB paths, the ones named for the app group first."""
    dbs = {}
    for path in context.get_files_found():
        path = str(path)
        if _is_core_data_db(path):
            dbs.setdefault(os.path.realpath(path), path)
    group = "group.com.united.UnitedCustomerFacingIPhone"
    return sorted(dbs.values(), key=lambda p: group not in context.get_relative_path(p))


def _open_sqlite(path):
    """Open SQLite read-only; fall back to immutable=1 for Core Data without WAL."""
    uri_path = get_sqlite_db_path(path)
    for query in ("mode=ro", "immutable=1"):
        try:
            db = sqlite3.connect(f"file:{uri_path}?{query}", uri=True)
            db.row_factory = sqlite3.Row
            db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()
            return db
        except sqlite3.Error:
            continue
    logfunc(f"Unable to open SQLite database: {path}")
    return None


def _table_exists(db, table_name):
    row = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1",
        (table_name,),
    ).fetchone()
    return row is not None


def _table_columns(db, table_name):
    return {c[1] for c in db.execute(f"PRAGMA table_info({table_name})")}


def _store_uuid(db):
    """Return the identifier Core Data writes in a store, or None where it has none."""
    if "Z_UUID" not in _table_columns(db, "Z_METADATA"):
        return None
    row = db.execute("SELECT Z_UUID FROM Z_METADATA LIMIT 1").fetchone()
    return row[0] if row else None


def _read_stores(context, data_list, read_store, table=None, column=None):
    """Call read_store(db, relative path) on each distinct store and return the paths read.

    Copies of one store carry the same Z_METADATA.Z_UUID, so only the first that reads in full
    is used. When none does, the copy that gave the most rows is. Stores without the table, or
    without the column in it, are passed over and leave their copies to be read.
    """
    source_paths = []
    read = set()
    partial = {}
    for db_path in _core_data_dbs(context):
        db = _open_sqlite(db_path)
        if not db:
            continue
        relative = context.get_relative_path(db_path)
        store = db_path
        start = len(data_list)
        try:
            if table and not _table_exists(db, table):
                continue
            if column and column not in _table_columns(db, table):
                continue
            store = _store_uuid(db) or db_path
            if store in read:
                logfunc(f"United store not read, a copy of it was read already: {relative}")
                continue
            read_store(db, relative)
            read.add(store)
            partial.pop(store, None)
            source_paths.append(db_path)
        except _STORE_ERRORS as err:
            logfunc(f"United store not read in full: {relative}: {err}")
            rows = data_list[start:]
            del data_list[start:]
            if len(rows) > len(partial.get(store, ("", []))[1]):
                partial[store] = (db_path, rows)
        finally:
            db.close()
    for db_path, rows in partial.values():
        source_paths.append(db_path)
        data_list.extend(rows)
    return "\n".join(source_paths)


def _row_get(row, key, default=""):
    keys = row.keys()
    if key not in keys:
        return default
    value = row[key]
    return default if value is None else value


def _cocoa_ts(value):
    if value in (None, ""):
        return None
    try:
        return convert_cocoa_core_data_ts_to_utc(float(value))
    except OverflowError:
        # Left blank: a number in a datetime column would be read as a Unix time.
        logfunc(f"United: a stored time is out of range and is left blank: {value}")
        return None
    except (TypeError, ValueError):
        return value


def _json_part(value, kind, key):
    """Return a JSON value of the expected type, or an empty one after logging another type."""
    if isinstance(value, kind):
        return value
    if value:
        logfunc(f"United: the {key} value is not a {kind.__name__} and is left out")
    return kind()


def _loads_json(value):
    if value in (None, ""):
        return None
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="ignore")
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or value.lower() == "null":
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None


def _parse_mbp_additional(additional):
    """Parse MBP ZADDITIONALDATA key=value~key=value string."""
    out = {}
    if not additional or not isinstance(additional, str):
        return out
    for part in additional.split("~"):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def _append_trip_segment_rows(data_list, status_label, segments, record_locator, relative):
    for seg in segments:
        data_list.append((
            _cocoa_ts(_row_get(seg, "ZLASTREFRESHED", None)),
            _row_get(seg, "ZSCHEDULEDDEPARTUREDATETIMESTR"),
            "",
            _cocoa_ts(_row_get(seg, "ZSORTDATE", None)),
            _row_get(seg, "ZDISPLAYDEPARTUREDATETIME"),
            _row_get(seg, "ZDISPLAYARRIVALDATETIME"),
            status_label,
            _row_get(seg, "ZRECORDLOCATOR", record_locator),
            "",
            _row_get(seg, "ZORIGIN"),
            "",
            _row_get(seg, "ZDESTINATION"),
            "",
            "",
            "",
            "",
            "",
            "",
            _row_get(seg, "ZFLIGHTNUMBER"),
            _row_get(seg, "ZTRIPNUMBER"),
            _row_get(seg, "ZPASSENGERSEATS"),
            relative,
        ))


def _passenger_name(passenger):
    name = passenger.get("passengerName") or {}
    if isinstance(name, dict):
        parts = [name.get("title"), name.get("first"), name.get("middle"), name.get("last"), name.get("suffix")]
        return " ".join(str(p) for p in parts if p).strip()
    return str(name) if name else ""


def _mileage_plus_id(passenger):
    mp = passenger.get("mileagePlus")
    if isinstance(mp, dict):
        return mp.get("mileagePlusId") or mp.get("key") or ""
    if isinstance(mp, str):
        return mp
    return ""


def _iter_concat_json_objects(text):
    decoder = json.JSONDecoder()
    idx = 0
    length = len(text)
    while idx < length:
        while idx < length and text[idx].isspace():
            idx += 1
        if idx >= length:
            break
        try:
            obj, end = decoder.raw_decode(text, idx)
        except json.JSONDecodeError:
            break
        yield obj
        idx = end


def _title_from_asset_key(key):
    """Best-effort human title from the text of an IFE preferences key."""
    base = key
    for suffix in ("-subtitle-date", "-subtitle", "-date"):
        if base.endswith(suffix):
            base = base[: -len(suffix)]
    base = re.sub(r"\.(mpd|mp4|m3u8)$", "", base, flags=re.I)
    base = base.split("/")[-1]
    # Strip common pack prefixes like UWMay21_PT_
    base = re.sub(r"^[0-9A-Za-z]*_", "", base)
    base = re.sub(r"_(En|Th|TH|PT|BV|SN)_?", " ", base)
    base = base.replace("_", " ").strip()
    return base or key


@artifact_processor
def united_account(context):
    data_list = []

    def read_store(db, relative):
        rows = db.execute("SELECT * FROM ZUACDUSER").fetchall()
        for row in rows:
            keys = row.keys()
            saved = _loads_json(row["ZSAVEDTRAVELERSJSON"]) if "ZSAVEDTRAVELERSJSON" in keys else None
            owner_ktn = ""
            if isinstance(saved, dict):
                owner_ktn = saved.get("ktnNumber") or ""
            data_list.append((
                _cocoa_ts(row["ZLASTLOGINDATETIME"]) if "ZLASTLOGINDATETIME" in keys else None,
                _row_get(row, "ZCLUBEXPIRATIONDATESTR"),
                _row_get(row, "ZBIRTHDATE"),
                row["ZFIRSTNAME"] if "ZFIRSTNAME" in keys else "",
                row["ZMIDDLENAME"] if "ZMIDDLENAME" in keys else "",
                row["ZLASTNAME"] if "ZLASTNAME" in keys else "",
                row["ZTITLE"] if "ZTITLE" in keys else "",
                row["ZMILEAGEPLUSNUMBER"] if "ZMILEAGEPLUSNUMBER" in keys else "",
                row["ZELITESTATUSDESCRIPTION"] if "ZELITESTATUSDESCRIPTION" in keys else "",
                row["ZELITESTATUSCODE"] if "ZELITESTATUSCODE" in keys else "",
                row["ZMILEAGEBALANCE"] if "ZMILEAGEBALANCE" in keys else "",
                row["ZMILLIONMILERINDICATOR"] if "ZMILLIONMILERINDICATOR" in keys else "",
                row["ZSTARELITEDESCRIPTION"] if "ZSTARELITEDESCRIPTION" in keys else "",
                row["ZISCLUBMEMBER"] if "ZISCLUBMEMBER" in keys else "",
                row["ZCLUBDESCRIPTION"] if "ZCLUBDESCRIPTION" in keys else "",
                owner_ktn,
                row["ZCUSTOMERID"] if "ZCUSTOMERID" in keys else "",
                row["ZBILLINGCOUNTRY"] if "ZBILLINGCOUNTRY" in keys else "",
                row["ZSESSIONID"] if "ZSESSIONID" in keys else "",
                relative,
            ))

    source_path = _read_stores(context, data_list, read_store, "ZUACDUSER")

    data_headers = (
        ("Last Login", "datetime"),
        "Club Expiration",
        "Birth Date",
        "First Name",
        "Middle Name",
        "Last Name",
        "Title",
        "MileagePlus Number",
        "Elite Status",
        "Elite Status Code",
        "Mileage Balance",
        "Million Miler Indicator",
        "Star Elite Description",
        "Club Member",
        "Club Description",
        "Known Traveler Number",
        "Customer ID",
        "Billing Country",
        "Session ID",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_saved_travelers(context):
    data_list = []

    def read_store(db, relative):
        for row in db.execute(
            "SELECT ZMILEAGEPLUSNUMBER, ZSAVEDTRAVELERSJSON FROM ZUACDUSER"
        ):
            payload = _loads_json(row["ZSAVEDTRAVELERSJSON"])
            if not isinstance(payload, dict):
                continue
            profile_mp = payload.get("mileagePlusNumber") or row["ZMILEAGEPLUSNUMBER"] or ""
            profile_ktn = payload.get("ktnNumber") or ""
            for traveler in _json_part(payload.get("simplifiedTravelers"), list, "simplifiedTravelers"):
                if not isinstance(traveler, dict):
                    continue
                is_owner = bool(traveler.get("isProfileOwner"))
                data_list.append((
                    traveler.get("firstName") or "",
                    traveler.get("lastName") or "",
                    traveler.get("prefix") or "",
                    traveler.get("birthDate") or "",
                    traveler.get("age") if traveler.get("age") is not None else "",
                    traveler.get("paxTypeID") or "",
                    is_owner,
                    profile_mp if is_owner else "",
                    profile_ktn if is_owner else "",
                    traveler.get("travelerKey") or "",
                    relative,
                ))

    source_path = _read_stores(context, data_list, read_store, "ZUACDUSER", "ZSAVEDTRAVELERSJSON")

    data_headers = (
        "First Name",
        "Last Name",
        "Prefix",
        "Birth Date",
        "Age",
        "Passenger Type",
        "Profile Owner",
        "MileagePlus Number",
        "Known Traveler Number",
        "Traveler Key",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_trips(context):
    data_list = []

    def read_store(db, relative):
        # Active reservations
        if _table_exists(db, "ZUACDWALLETRESERVATION"):
            for row in db.execute("SELECT * FROM ZUACDWALLETRESERVATION"):
                record_locator = _row_get(row, "ZRECORDLOCATOR")
                data_list.append((
                    _cocoa_ts(_row_get(row, "ZLASTREFRESHED", None)),
                    _row_get(row, "ZFLIGHTDATESTR"),
                    _row_get(row, "ZTRIPDATE"),
                    _cocoa_ts(_row_get(row, "ZSORTFLIGHTDATE", None)),
                    "",
                    "",
                    "Wallet Reservation",
                    record_locator,
                    _row_get(row, "ZFIRSTNAME"),
                    _row_get(row, "ZORIGIN"),
                    _row_get(row, "ZORIGINCITY"),
                    _row_get(row, "ZDESTINATION"),
                    _row_get(row, "ZDESTINATIONCITY"),
                    _row_get(row, "ZCARRIERCODE"),
                    _row_get(row, "ZNUMBEROFTRAVELERS"),
                    _row_get(row, "ZMILEAGEPLUSACCOUNT"),
                    _row_get(row, "ZCHECKINELIGIBLE"),
                    _row_get(row, "ZIRROPS"),
                    "",
                    "",
                    "",
                    relative,
                ))
                if _table_exists(db, "ZUACDWALLETRESERVATIONSEGMENT"):
                    segments = db.execute(
                        """
                        SELECT * FROM ZUACDWALLETRESERVATIONSEGMENT
                        WHERE ZWALLETRESERVATION = ?
                        ORDER BY ZSORTDATE
                        """,
                        (row["Z_PK"],),
                    ).fetchall()
                    _append_trip_segment_rows(
                        data_list, "Active Segment", segments, record_locator, relative
                    )

        # Past reservations. The columns are read first. ZJSON is used for the record
        # locator only when ZRECORDLOCATOR is empty.
        if _table_exists(db, "ZUACDWALLETPASTRESERVATION"):
            for row in db.execute("SELECT * FROM ZUACDWALLETPASTRESERVATION"):
                record_locator = _row_get(row, "ZRECORDLOCATOR")
                if not record_locator and _row_get(row, "ZJSON"):
                    payload = _loads_json(row["ZJSON"])
                    if isinstance(payload, dict):
                        pnr = payload.get("pnr") if isinstance(payload.get("pnr"), dict) else {}
                        record_locator = (
                            payload.get("recordLocator")
                            or pnr.get("uaRecordLocator")
                            or ""
                        )
                data_list.append((
                    _cocoa_ts(_row_get(row, "ZLASTREFRESHED", None)),
                    _row_get(row, "ZFLIGHTDATESTR") or _row_get(row, "ZFLIGHTDATE"),
                    "",
                    _cocoa_ts(_row_get(row, "ZSORTFLIGHTDATE", None)),
                    "",
                    "",
                    "Past",
                    record_locator,
                    " ".join(
                        str(p) for p in (
                            _row_get(row, "ZFIRSTNAME"),
                            _row_get(row, "ZLASTNAME"),
                        ) if p
                    ),
                    _row_get(row, "ZORIGIN"),
                    _row_get(row, "ZORIGINCITY"),
                    _row_get(row, "ZDESTINATION"),
                    _row_get(row, "ZDESTINATIONCITY"),
                    _row_get(row, "ZCARRIERCODE"),
                    _row_get(row, "ZNUMBEROFTRAVELERS"),
                    _row_get(row, "ZMILEAGEPLUSACCOUNT"),
                    _row_get(row, "ZCHECKINELIGIBLE"),
                    _row_get(row, "ZIRROPS"),
                    "",
                    "",
                    "",
                    relative,
                ))
                if _table_exists(db, "ZUACDWALLETPASTRESERVATIONSEGMENT"):
                    segments = db.execute(
                        """
                        SELECT * FROM ZUACDWALLETPASTRESERVATIONSEGMENT
                        WHERE ZWALLETRESERVATION = ?
                        ORDER BY ZSORTDATE
                        """,
                        (row["Z_PK"],),
                    ).fetchall()
                    _append_trip_segment_rows(
                        data_list, "Past Segment", segments, record_locator, relative
                    )

    source_path = _read_stores(context, data_list, read_store)

    data_headers = (
        ("Last Refreshed", "datetime"),
        "Flight Date",
        "Trip Dates",
        ("Sort Flight Date", "datetime"),
        "Display Departure",
        "Display Arrival",
        "Record Type",
        "Record Locator",
        "Traveler / Name",
        "Origin",
        "Origin City",
        "Destination",
        "Destination City",
        "Carrier",
        "Travelers",
        "MileagePlus Account",
        "Check-In Eligible",
        "Irrops",
        "Flight Number",
        "Trip Number",
        "Passenger Seats",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_trip_passengers(context):
    data_list = []

    def read_store(db, relative):
        seen = set()
        reservation_tables = []
        if _table_exists(db, "ZUACDWALLETRESERVATION"):
            reservation_tables.append(("Active", "ZUACDWALLETRESERVATION"))
        if _table_exists(db, "ZUACDWALLETPASTRESERVATION"):
            reservation_tables.append(("Past", "ZUACDWALLETPASTRESERVATION"))

        for status, table in reservation_tables:
            cols = _table_columns(db, table)
            select_cols = ["Z_PK", "ZJSON"]
            if "ZRECORDLOCATOR" in cols:
                select_cols.insert(1, "ZRECORDLOCATOR")
            for row in db.execute(f"SELECT {', '.join(select_cols)} FROM {table}"):
                payload = _loads_json(_row_get(row, "ZJSON", None))
                if not isinstance(payload, dict):
                    continue
                pnr = payload.get("pnr") if isinstance(payload.get("pnr"), dict) else payload
                record_locator = (
                    _row_get(row, "ZRECORDLOCATOR")
                    or payload.get("recordLocator")
                    or (pnr.get("uaRecordLocator") if isinstance(pnr, dict) else "")
                    or ""
                )
                passengers = []
                if isinstance(pnr, dict):
                    passengers = _json_part(pnr.get("passengers"), list, "passengers")
                if not passengers and isinstance(payload.get("passengers"), list):
                    passengers = payload.get("passengers")
                for passenger in passengers:
                    if not isinstance(passenger, dict):
                        continue
                    name = _passenger_name(passenger)
                    mp = _mileage_plus_id(passenger)
                    ktn = passenger.get("knownTravelerNumber") or ""
                    dedupe = repr((status, record_locator, name, mp, ktn))
                    if dedupe in seen:
                        continue
                    seen.add(dedupe)
                    data_list.append((
                        status,
                        record_locator,
                        name,
                        passenger.get("birthDate") or "",
                        passenger.get("travelerTypeCode") or passenger.get("paxTypeID") or "",
                        mp,
                        ktn,
                        passenger.get("redressNumber") or "",
                        passenger.get("isProfileOwner"),
                        "Reservation JSON",
                        relative,
                    ))

        # Mobile boarding pass rows are reported as a second source, whether or not the
        # reservation JSON held passengers.
        if _table_exists(db, "ZUACDWALLETMBP"):
            for row in db.execute("SELECT * FROM ZUACDWALLETMBP"):
                extra = _parse_mbp_additional(_row_get(row, "ZADDITIONALDATA"))
                record_locator = _row_get(row, "ZPNR")
                name = _row_get(row, "ZCUSTOMERNAME")
                mp = _row_get(row, "ZMILEAGEPLUSNUMBER")
                dob = extra.get("dob", "")
                dedupe = repr(("Boarding Pass", record_locator, name, mp, ""))
                if dedupe in seen:
                    continue
                seen.add(dedupe)
                data_list.append((
                    "Boarding Pass",
                    record_locator,
                    name,
                    dob,
                    "",
                    mp,
                    "",
                    "",
                    "",
                    "Mobile Boarding Pass",
                    relative,
                ))

    source_path = _read_stores(context, data_list, read_store)

    data_headers = (
        "Trip Status",
        "Record Locator",
        "Passenger Name",
        "Birth Date",
        "Traveler Type",
        "MileagePlus ID",
        "Known Traveler Number",
        "Redress Number",
        "Profile Owner",
        "Source Type",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_boarding_passes(context):
    data_list = []

    def read_store(db, relative):
        for row in db.execute("SELECT * FROM ZUACDWALLETMBP"):
            extra = _parse_mbp_additional(_row_get(row, "ZADDITIONALDATA"))
            data_list.append((
                _cocoa_ts(_row_get(row, "ZLASTREFRESHED", None)),
                extra.get("dob", ""),
                _row_get(row, "ZFLIGHTDATESTR"),
                _row_get(row, "ZDEPARTURETIME"),
                _row_get(row, "ZARRIVALTIME"),
                _row_get(row, "ZBOARDTIME"),
                _row_get(row, "ZBOARDENDTIME"),
                _cocoa_ts(_row_get(row, "ZSORTFLIGHTDATE", None)),
                _row_get(row, "ZPNR"),
                _row_get(row, "ZCUSTOMERNAME"),
                _row_get(row, "ZMILEAGEPLUSNUMBER"),
                _row_get(row, "ZFLIGHTINFO"),
                _row_get(row, "ZORIGIN"),
                _row_get(row, "ZDEPARTURECITY"),
                _row_get(row, "ZDESTINATION"),
                _row_get(row, "ZARRIVALCITY"),
                _row_get(row, "ZGATE"),
                _row_get(row, "ZTERMINAL"),
                _row_get(row, "ZSEATNO"),
                _row_get(row, "ZLEGSTATUS"),
                _row_get(row, "ZPREMIERSTATUS"),
                _row_get(row, "ZTSAPRECHECK"),
                _row_get(row, "ZONEPASS"),
                _row_get(row, "ZSEQUENCENUMBER"),
                _row_get(row, "ZCOS"),
                relative,
            ))

    source_path = _read_stores(context, data_list, read_store, "ZUACDWALLETMBP")

    data_headers = (
        ("Last Refreshed", "datetime"),
        "Birth Date",
        "Flight Date",
        "Departure Time",
        "Arrival Time",
        "Boarding Time",
        "Boarding End Time",
        ("Sort Flight Date", "datetime"),
        "Record Locator",
        "Passenger Name",
        "MileagePlus Number",
        "Flight",
        "Origin",
        "Departure City",
        "Destination",
        "Arrival City",
        "Gate",
        "Terminal",
        "Seat",
        "Leg Status",
        "Premier Status",
        "TSA PreCheck",
        "OnePass",
        "Sequence Number",
        "Cabin / Class",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_pnr_documents(context):
    data_list = []

    def read_store(db, relative):
        if _table_exists(db, "ZUACDPNRDOCUMENT"):
            for row in db.execute("SELECT * FROM ZUACDPNRDOCUMENT"):
                payload = _loads_json(_row_get(row, "ZJSONRESPONSE", None))
                is_cancelled = ""
                creation_date = ""
                sequence = ""
                if isinstance(payload, dict):
                    is_cancelled = payload.get("isCancelled")
                    creation_date = payload.get("reservationCreationDate") or ""
                    if payload.get("sequenceNumber") is not None:
                        sequence = payload.get("sequenceNumber")
                data_list.append((
                    creation_date,
                    _row_get(row, "ZCREATEDON"),
                    _cocoa_ts(_row_get(row, "ZCLIENTTTL", None)),
                    "PNR Document",
                    _row_get(row, "ZRECORDLOCATOR"),
                    _row_get(row, "ZLASTNAME"),
                    _row_get(row, "ZMPNUMBER"),
                    is_cancelled,
                    sequence,
                    _row_get(row, "ZBUCKETTYPE", None),
                    "",
                    "",
                    relative,
                ))

        # Second source: ZUACDRESERVATIONRESPONSEJSON
        if _table_exists(db, "ZUACDRESERVATIONRESPONSEJSON"):
            for row in db.execute("SELECT * FROM ZUACDRESERVATIONRESPONSEJSON"):
                payload = _loads_json(_row_get(row, "ZRESPONSEJSON", None))
                reservations = []
                if isinstance(payload, dict):
                    reservations = _json_part(payload.get("Reservations"), list, "Reservations")
                for reservation in reservations:
                    if not isinstance(reservation, dict):
                        continue
                    dep = _json_part(reservation.get("CurrentTripDeparture"), dict, "CurrentTripDeparture")
                    arr = _json_part(reservation.get("CurrentTripArrival"), dict, "CurrentTripArrival")
                    trips = _json_part(reservation.get("Trips"), list, "Trips")
                    flight_summary = ", ".join(
                        str(t.get("FlightNumber")) for t in trips
                        if isinstance(t, dict) and t.get("FlightNumber")
                    )
                    data_list.append((
                        reservation.get("ReservationCreationDate") or "",
                        _row_get(row, "ZCREATEDON"),
                        None,
                        "Reservation Response",
                        reservation.get("RecordLocator") or "",
                        "",
                        reservation.get("MileagePlusNumber") or _row_get(row, "ZMPNUMBER"),
                        "",
                        "",
                        "",
                        f"{dep.get('Code', '')}-{arr.get('Code', '')}".strip("-"),
                        flight_summary,
                        relative,
                    ))

    source_path = _read_stores(context, data_list, read_store)

    data_headers = (
        "Reservation Creation Date",
        "Created On",
        ("Client TTL", "datetime"),
        "Source Type",
        "Record Locator",
        "Last Name",
        "MileagePlus Number",
        "Cancelled",
        "Sequence Number",
        "Bucket Type",
        "Route",
        "Flights",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_booking_searches(context):
    data_list = []

    def read_store(db, relative):
        for row in db.execute(
            """
            SELECT ZAIRPORTORIGCODE, ZAIRPORTDESTCODE, ZDATEDEPART, ZDATERETURN,
                   ZDATEINSERT, ZISAWARDTRAVEL, ZTAG, ZTRAVELERSINFO, ZCABININFO,
                   ZPOINTOFSALECOUNTRYCODE
            FROM ZUACDBOOKINGRECENTSEARCH
            ORDER BY ZDATEINSERT DESC
            """
        ):
            data_list.append((
                _cocoa_ts(row["ZDATEINSERT"]),
                row["ZAIRPORTORIGCODE"] or "",
                row["ZAIRPORTDESTCODE"] or "",
                _cocoa_ts(row["ZDATEDEPART"]),
                _cocoa_ts(row["ZDATERETURN"]),
                row["ZISAWARDTRAVEL"],
                row["ZTAG"] or "",
                row["ZTRAVELERSINFO"] or "",
                row["ZCABININFO"] or "",
                row["ZPOINTOFSALECOUNTRYCODE"] or "",
                relative,
            ))

    source_path = _read_stores(context, data_list, read_store, "ZUACDBOOKINGRECENTSEARCH")

    data_headers = (
        ("Search Inserted", "datetime"),
        "Origin",
        "Destination",
        ("Depart Date", "datetime"),
        ("Return Date", "datetime"),
        "Award Travel",
        "Tag",
        "Travelers Info",
        "Cabin Info",
        "Point of Sale Country",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_flight_status_searches(context):
    data_list = []

    def read_store(db, relative):
        for row in db.execute(
            """
            SELECT ZCARRIERCODE, ZFLIGHTNUMBER, ZORIGIN, ZORIGINNAME, ZDESTINATION,
                   ZDESTINATIONNAME, ZSCHEDULEDDEPARTURE, ZSCHEDULEDARRIVAL,
                   ZLASTUPDATED, ZEXPIRYDATE, ZTYPE
            FROM ZUACDFLIFORECENTSEARCH
            ORDER BY ZLASTUPDATED DESC
            """
        ):
            data_list.append((
                _cocoa_ts(row["ZLASTUPDATED"]),
                row["ZCARRIERCODE"] or "",
                row["ZFLIGHTNUMBER"] or "",
                row["ZORIGIN"] or "",
                row["ZORIGINNAME"] or "",
                row["ZDESTINATION"] or "",
                row["ZDESTINATIONNAME"] or "",
                _row_get(row, "ZSCHEDULEDDEPARTURE"),
                _row_get(row, "ZSCHEDULEDARRIVAL"),
                _cocoa_ts(row["ZEXPIRYDATE"]),
                row["ZTYPE"] or "",
                relative,
            ))

    source_path = _read_stores(context, data_list, read_store, "ZUACDFLIFORECENTSEARCH")

    data_headers = (
        ("Last Updated", "datetime"),
        "Carrier",
        "Flight Number",
        "Origin",
        "Origin Name",
        "Destination",
        "Destination Name",
        "Scheduled Departure",
        "Scheduled Arrival",
        ("Expiry", "datetime"),
        "Type",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_boarding_status_log(context):
    data_list = []
    source_path = ""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != "logFile.txt":
            continue
        if not os.path.isfile(file_found):
            continue
        source_path = file_found
        relative = context.get_relative_path(file_found)
        try:
            text = open(file_found, "r", encoding="utf-8", errors="ignore").read()
        except OSError as err:
            logfunc(f"Unable to read United boarding log {file_found}: {err}")
            continue
        for obj in _iter_concat_json_objects(text):
            if not isinstance(obj, dict):
                continue
            data_list.append((
                obj.get("lastUpdatedTime") or "",
                obj.get("activationTime") or "",
                obj.get("recordLocator") or "",
                obj.get("lastName") or "",
                obj.get("flightNumber") or "",
                obj.get("origin") or "",
                obj.get("originCity") or "",
                obj.get("destination") or "",
                obj.get("destinationCity") or "",
                obj.get("scheduledDepartureTime") or "",
                obj.get("scheduledArrivalTime") or "",
                obj.get("boardingTime") or "",
                obj.get("boardingEndTime") or "",
                obj.get("departureGate") or "",
                obj.get("arrivalGate") or "",
                obj.get("seatNumber") or "",
                obj.get("flightStatus") or "",
                obj.get("boardingStatus") or "",
                obj.get("boardingPassKey") or "",
                obj.get("tripNumber") or "",
                relative,
            ))
        break

    data_headers = (
        "Last Updated",
        "Activation Time",
        "Record Locator",
        "Last Name",
        "Flight Number",
        "Origin",
        "Origin City",
        "Destination",
        "Destination City",
        "Scheduled Departure",
        "Scheduled Arrival",
        "Boarding Time",
        "Boarding End Time",
        "Departure Gate",
        "Arrival Gate",
        "Seat",
        "Flight Status",
        "Boarding Status",
        "Boarding Pass Key",
        "Trip Number",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_ife_watch_history(context):
    data_list = []
    source_paths = []
    files_found = [str(p) for p in context.get_files_found()]

    def read_store(db, relative):
        for row in db.execute(
            """
            SELECT ZTITLE, ZMEDIAIDSTRING, ZMEDIAID, ZPOSITION, ZTIMESTAMP, ZSUBTITLE
            FROM ZUACDINFLIGHTMEDIA
            """
        ):
            data_list.append((
                _cocoa_ts(row["ZTIMESTAMP"]),
                "Core Data",
                row["ZTITLE"] or "",
                row["ZMEDIAIDSTRING"] or "",
                row["ZMEDIAID"] if row["ZMEDIAID"] is not None else "",
                "",
                row["ZPOSITION"] if row["ZPOSITION"] is not None else "",
                row["ZSUBTITLE"] or "",
                relative,
            ))

    # Core Data IFE table
    db_paths = _read_stores(context, data_list, read_store, "ZUACDINFLIGHTMEDIA")
    if db_paths:
        source_paths.append(db_paths)

    # Preferences keys
    for file_found in files_found:
        base = os.path.basename(file_found)
        # Do not match group.com.united...plist (same suffix as the app prefs file).
        if base != "com.united.UnitedCustomerFacingIPhone.plist":
            continue
        if "Library/Preferences/" not in file_found.replace("\\", "/"):
            continue
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue
        source_paths.append(file_found)
        relative = context.get_relative_path(file_found)

        # Pair MOV_* / asset keys with optional -date siblings
        date_map = {}
        for key, value in plist.items():
            if isinstance(key, str) and key.endswith("-date") and isinstance(value, datetime):
                date_map[key[:-5]] = value if value.tzinfo else value.replace(tzinfo=timezone.utc)

        for key, value in plist.items():
            if not isinstance(key, str):
                continue
            if key.endswith(("-date", "-subtitle", "-subtitle-date")):
                continue
            is_resume = key.endswith((".mpd", ".mp4")) or key.startswith("MOV_")
            if not is_resume:
                continue
            position = value
            timestamp = date_map.get(key)
            data_list.append((
                timestamp,
                "Preferences",
                _title_from_asset_key(key),
                key,
                "",
                position if position is not None else "",
                "",
                "",
                relative,
            ))

        # Stream keys present in the plist (corroboration only)
        for key, value in plist.items():
            if not isinstance(key, str):
                continue
            if value is True and (".m3u8" in key.lower() or "inflytxp.net/media" in key.lower()):
                data_list.append((
                    None,
                    "Stream URL Flag",
                    _title_from_asset_key(key),
                    key,
                    "",
                    "",
                    "",
                    "",
                    relative,
                ))
        break

    data_headers = (
        ("Timestamp", "datetime"),
        "Source Type",
        "Title",
        "Asset / Media ID",
        "Media ID (int)",
        "Position (as stored)",
        "Position (raw)",
        "Subtitle",
        "Source File",
    )
    source_path = "\n".join(source_paths)
    return data_headers, data_list, source_path


@artifact_processor
def united_watch_complications(context):
    data_list = []
    source_path = ""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith("group.com.united.UnitedCustomerFacingIPhone.plist"):
            continue
        if "Library/Preferences/" not in file_found.replace("\\", "/"):
            continue
        source_path = file_found
        relative = context.get_relative_path(file_found)
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue
        watch = plist.get("WatchComplicationsData") or {}
        raw = watch.get("WatchData") if isinstance(watch, dict) else None
        payload = None
        if isinstance(raw, (bytes, bytearray)):
            try:
                payload = json.loads(raw.decode("utf-8", errors="ignore"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                payload = None
        elif isinstance(raw, str):
            payload = _loads_json(raw)
        elif isinstance(raw, dict):
            payload = raw

        if not isinstance(payload, dict):
            continue

        items = payload.get("complicationData") or []
        if not items:
            # Older payloads may only populate reservations[]
            items = payload.get("reservations") or []

        for item in items:
            if not isinstance(item, dict):
                continue
            data_list.append((
                item.get("recordLocator") or item.get("RecordLocator") or "",
                item.get("flightNumber") or item.get("FlightNumber") or "",
                item.get("departure") or item.get("Departure") or "",
                item.get("arrival") or item.get("Arrival") or "",
                item.get("scheduledDepartureDate") or "",
                item.get("scheduledDepartureTime") or "",
                item.get("scheduledDepartureDateTime")
                or item.get("ScheduledDepartureDateTime")
                or "",
                item.get("scheduledArrivalDate") or "",
                item.get("scheduledArrivalTime") or "",
                item.get("scheduledArrivalDateTime")
                or item.get("ScheduledArrivalDateTime")
                or "",
                item.get("statusShort") or item.get("status") or "",
                relative,
            ))
        break

    data_headers = (
        "Record Locator",
        "Flight Number",
        "Departure",
        "Arrival",
        "Scheduled Departure Date",
        "Scheduled Departure Time",
        "Scheduled Departure DateTime",
        "Scheduled Arrival Date",
        "Scheduled Arrival Time",
        "Scheduled Arrival DateTime",
        "Status",
        "Source File",
    )
    return data_headers, data_list, source_path


@artifact_processor
def united_imessage_recipients(context):
    """Parse the handle keys of the United iMessage plugin cache in SMS PluginMetaDataCache."""
    data_list = []
    source_paths = []
    imessage_prefix = "iMessage;-;"
    plugin_suffix = (
        "com.united.UnitedCustomerFacingIPhone.UnitedCustomerFacingIMessageExtension.plist"
    )

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith(plugin_suffix):
            continue
        if "PluginMetaDataCache" not in file_found.replace("\\", "/"):
            continue
        if not os.path.isfile(file_found):
            continue

        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue

        relative = context.get_relative_path(file_found)
        local_id = plist.get("localID") or ""

        # Collapse a bare key and its iMessage;-; form into one row per handle.
        by_number = {}
        for key, value in plist.items():
            if key == "localID" or not isinstance(key, str):
                continue
            handle_type = "Phone"
            number = key
            if key.startswith(imessage_prefix):
                handle_type = "iMessage"
                number = key[len(imessage_prefix):]
            if not number:
                continue
            entry = by_number.setdefault(
                number,
                {
                    "phone": number,
                    "has_phone": False,
                    "has_imessage": False,
                    "phone_uuid": "",
                    "imessage_uuid": "",
                },
            )
            cache_id = value if isinstance(value, str) else str(value) if value is not None else ""
            if handle_type == "iMessage":
                entry["has_imessage"] = True
                entry["imessage_uuid"] = cache_id
            else:
                entry["has_phone"] = True
                entry["phone_uuid"] = cache_id

        if not by_number:
            # Notification-extension stubs often only have localID, so skip the empty noise.
            continue

        source_paths.append(relative)
        for number in sorted(by_number):
            entry = by_number[number]
            handle_types = []
            if entry["has_phone"]:
                handle_types.append("Bare")
            if entry["has_imessage"]:
                handle_types.append("iMessage;-;")
            data_list.append((
                entry["phone"],
                ", ".join(handle_types),
                entry["phone_uuid"],
                entry["imessage_uuid"],
                local_id,
                relative,
            ))

    data_headers = (
        "Handle",
        "Key Forms",
        "Bare Key Cache ID",
        "iMessage Key Cache ID",
        "Local ID",
        "Source File",
    )
    source_path = "\n".join(source_paths)
    return data_headers, data_list, source_path
