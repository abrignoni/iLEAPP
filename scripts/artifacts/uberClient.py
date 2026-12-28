__artifacts_v2__ = {
    "uber_account": {
        "name": "Uber - Account",
        "description": "Parses the Uber client file (name, phone, email, user id, trip count). "
                       "City, client status time and the targetLocationSynced coordinates are read "
                       "from the city, clientStatus and targetLocationSynced files beside it, where"
                       " present. What the coordinates record is not established.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Client File Last Modified is meta.lastModifiedTimeMs of the client file and "
                 "Client Status Last Modified is the same key of the clientStatus file, both read "
                 "as milliseconds since 1970 (UTC). On dexter_ios18 and felix_ios17 each is within "
                 "a second of its file's modification time. On belkactf6_tar Client File Last "
                 "Modified is about 50 days later than its file and Client Status Last Modified "
                 "about 75 days later than its file. The reason is not established. The coordinates"
                 " come from a third file, which stores no time, so when they were recorded is not "
                 "established. The KML point is labelled with Client Status Last Modified or, when "
                 "that is blank, with Client File Last Modified. Completed Trips Count is "
                 "totalCompletedRidersTripsCount as stored; which trips Uber counts in it is not "
                 "established. Mobile Country Code (ISO) is mobileCountryIso2 as stored. It is read"
                 " from the client file, not from the city file.",
        "paths": (
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/client',
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/city',
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/clientStatus',
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/targetLocationSynced',
        ),
        "output_types": "all",
        "artifact_icon": "user",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 1 row",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
        }
    },
    "uber_vehicles": {
        "name": "Uber - Nearby Vehicles",
        "description": "Reports the path points listed under nearbyVehicles in the eyeball file.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Timestamp is the epoch value of the path point read as milliseconds since 1970 "
                 "(UTC). What event it marks is not established. On belkactf6_tar 1,600 of 1,607 "
                 "points fall in the 31 seconds before meta.lastModifiedTimeMs of the clientStatus "
                 "file, and the other 7 have an epoch of 0 and no course, so Timestamp and Course "
                 "are blank there. The 1,600 times and that clientStatus time are about 75 days "
                 "later than the modification time of the eyeball and clientStatus files. The "
                 "reason is not established. The points are stored under nearbyVehicles: do not "
                 "read one as a position of the examined device. The eyeball file on felix_ios17 "
                 "lists no vehicle.",
        "paths": (
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/eyeball',
        ),
        "output_types": "all",
        "artifact_icon": "truck",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 1607 rows",
        }
    },
    "uber_user_address": {
        "name": "Uber - Reverse Geocode Address",
        "description": "Parses the reverseGeocode entry (coordinates and address) of the eyeball "
                       "file. What position the entry was computed for is not established.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "An entry with no address is still reported: the one row on felix_ios17 and the "
                 "one on belkactf6_tar have zero coordinates and a blank Address and ID.",
        "paths": (
            '*/Library/Application Support/PersistentStorage/BootstrapStore/RealtimeRider.StreamModelKey/eyeball',
        ),
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
        }
    },
    "uber_payment_profiles": {
        "name": "Uber - Payment Profiles",
        "description": "Parses Uber payment methods and profiles.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Updated At is updatedAt, an ISO 8601 time shown in UTC. What change it records is"
                 " not established, so do not read it as the last use of the payment method. "
                 "Expires is cardExpirationEpoch read as a Unix time (UTC). Of the 9 items on "
                 "dexter_ios18, felix_ios17 and belkactf6_tar 1 has it, set to the last second of a"
                 " month, so read it as an expiry month. Display Name is displayable.displayName "
                 "and Token Type is tokenType: both are filled on all 9 items, while Card type is "
                 "blank on 4. cardNumber (as stored) is a word on 4 of the 5 items that have it and"
                 " four digits on the other. Billing Country Code (ISO) is billingCountryIso2.",
        "paths": (
            '*/Library/Application Support/PersistentStorage/Store/PaymentFoundation.PaymentStreamModelKey/profiles',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "credit-card",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 4 rows",
            "belkactf6_tar": "iOS 16.3 | 3 rows",
        }
    },
    "uber_searched_rides": {
        "name": "Uber - Place Hits",
        "description": "Parses the hits table of database.db joined to its place rows.",
        "author": "Django Faiola, @AlexisBrignoni, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Timestamp is hits.timestamp_ms read as seconds since 1970 (UTC), despite the "
                 "column name: on the one tested row (felix_ios17) the stored value has 10 "
                 "digits and equals place.timestamp_ms of the joined place row. What event it "
                 "records is not established. timestamp_ms (as stored) keeps the value.",
        "paths": ('*/Documents/database.db*',),
        "output_types": "all",
        "artifact_icon": "search",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "otto_ios17": "iOS 17.5.1 | Uber - Request a ride 3.627.10000 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
        }
    },
    "uber_cached_locations": {
        "name": "Uber - Place Table",
        "description": "Rows of the place table in the Uber database.db, with type, tag, name, address and coordinates.",
        "author": 'Django Faiola, @AlexisBrignoni, Codex, Claude',
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Timestamp is place.timestamp_ms read as seconds since 1970 (UTC), despite the "
                 "column name, and timestamp_ms (as stored) keeps the stored value beside it. On "
                 "the 8 place rows of the 4 tested images that hold this database every value has "
                 "10 digits. On the 3 of them whose accelerator table has rows (dexter_ios18, "
                 "felix_ios17, otto_ios17) it falls within two minutes of that table's "
                 "update_timestamp_ms (10 digits) and last_modified_ms (13 digits, milliseconds), "
                 "and on felix_ios17 it equals hits.timestamp_ms. What event timestamp_ms records "
                 "is not established. Type is payload.personalPayload.labelType, Name is "
                 "location.addressLine1 and Address is location.fullAddress from the "
                 "place_result JSON.",
        "paths": ('*/Documents/database.db*',),
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "otto_ios17": "iOS 17.5.1 | Uber - Request a ride 3.627.10000 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 4 rows",
        }
    },
    "uber_ur_locations": {
        "name": "Uber - UR Messages",
        "description": "Rows of the message table in ur_message.db, with selected time, location "
                       "and event fields from its JSON content. Many rows have no coordinates.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Timestamp is meta.time_ms, GPS timestamp is meta.location.gps_time_ms and UI "
                 "Timestamp is data.ui_state.timestamp_ms, read as milliseconds since 1970 (UTC) "
                 "and shown in whole seconds. On dexter_ios18, felix_ios17 and belkactf6_tar the "
                 "latest meta.time_ms is within 3 seconds of the modification time of "
                 "ur_message.db-wal. Latitude and Longitude are filled on 278 of 643 rows on "
                 "felix_ios17 and on none of the 301 rows on dexter_ios18 or the 467 on "
                 "belkactf6_tar. The 278 rows hold 11 distinct coordinate pairs, their GPS "
                 "timestamp is up to 507 seconds before Timestamp, and the KML labels each point "
                 "with Timestamp, so a row does not show a new position at that time. City is "
                 "filled without coordinates on 175 rows of dexter_ios18. Speed is as stored and is"
                 " -1 on 264 of the 278 rows. Coordinates come from meta.location only. Some "
                 "messages also hold coordinates in data.value_map, which are not reported here: on"
                 " felix_ios17, 1 message under targetLocation and 2 under userLocationInfo. Data "
                 "Name is data.name, and UI State Metadata and UI State Scene are the metadata and "
                 "scene of data.ui_state.",
        "paths": ('*/Documents/ur_message.db*',),
        "output_types": "all",
        "artifact_icon": "navigation",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 301 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 643 rows",
            "belkactf6_tar": "iOS 16.3 | 467 rows",
        }
    },
    "uber_metadata_leveldb": {
        "name": "Uber - Metadata LevelDB",
        "description": "Reads records keyed UBLocationNode.__DEFAULT_INDEX from the __METADATA "
                       "LevelDB store and reports the location plist they hold. The path pattern "
                       "matches the files of the store folder, so the .ldb tables and the .log file"
                       " are both read.",
        "author": "Django Faiola, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "No row on dexter_ios18, felix_ios17 or belkactf6_tar: the store holds 2, 4 and "
                 "4 records there, none with that key, and its .log file is empty.",
        "paths": ('*/Library/Application Support/com.ubercab.UberClient/__METADATA/*',),
        "output_types": "all",
        "artifact_icon": "database",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
        }
    }
}

import os
import json
from datetime import datetime, timedelta, timezone
import scripts.vendor.ccl.ccl_leveldb
from leapp_functions.app.platform import short_path
from scripts.ilapfuncs import (
    logfunc,
    artifact_processor,
    get_file_path,
    get_sqlite_db_records,
    get_txt_file_content,
    convert_unix_ts_to_utc,
    get_plist_content,
    convert_cocoa_core_data_ts_to_utc,
    open_sqlite_db_readonly
)


def _load_json_file(file_path):
    try:
        file_content = get_txt_file_content(file_path)
        if not file_content:
            return None
        return json.loads(''.join(file_content))
    except json.JSONDecodeError as ex:
        logfunc(f'Error reading Uber JSON file {file_path}: {ex}')
        return None


def _first_sqlite_db_with_table(context, table_name):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('database.db'):
            continue

        db = open_sqlite_db_readonly(file_found)
        if not db:
            continue

        try:
            cursor = db.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,)
            )
            if cursor.fetchone():
                return file_found
        finally:
            db.close()

    return ''


# --- Helper Functions ---
def _unix_seconds_to_utc(value):
    """database.db timestamp_ms columns hold whole seconds since 1970 despite their name
    (measured on every tested image). Anything that is not an integer stays blank here and
    is kept in the as-stored column where the artifact has one."""
    if isinstance(value, bool) or not isinstance(value, int):
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=value)
    except OverflowError:
        return ''


def _iso_to_utc(value):
    if not value:
        return ''
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            logfunc('Uber: a payment profile has an updatedAt with no UTC offset')
            return ''
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        logfunc('Uber: a payment profile has an updatedAt that cannot be read as a time')
        return ''


def format_location(location, values, item, key,
                    sep_split: str = chr(29), sep_item=' ', sep_key=': ', sep_val=', ', sep_items='; ',
                    group_kv=True, brackets='()') -> str:
    newLocation = ''
    str_values = str(values)
    str_item = str(item)
    if bool(str_values):
        str_item = short_path(str_item)
        str_values = str_values.split(sep_split)
        for elem in range(0, len(str_values)):
            if bool(str_values[elem]) and (str_values[elem].lower() != 'none'):
                if len(newLocation) > 0:
                    newLocation += sep_val
                if len(key) > 0 and group_kv:
                    newLocation += brackets[0] + key + sep_key + str_values[elem] + brackets[1]
                elif len(key) > 0:
                    newLocation += key + brackets[0] + str_values[elem] + brackets[1]
                else:
                    newLocation += brackets[0] + str_values[elem] + brackets[1]
    if len(newLocation) > 0:
        if bool(item) > 0:
            newLocation = str_item + sep_item + newLocation
        if len(location) > 0:
            newLocation = sep_items + newLocation
    return location + newLocation


@artifact_processor
def uber_account(context):
    source_path = get_file_path(context.get_files_found(), 'client')

    if not source_path:
        return (), [], ''

    data_list = []
    row = [None] * 19

    json_data = _load_json_file(source_path)
    if json_data:
        row[0] = json_data.get('firstName')
        row[1] = json_data.get('lastName')
        row[2] = json_data.get('mobileDigits')
        row[3] = json_data.get('email')
        row[4] = json_data.get('referralCode')
        row[5] = json_data.get('pictureUrl')
        row[6] = json_data.get('profileType')
        row[7] = json_data.get('mobileCountryIso2')
        row[15] = json_data.get('lastSelectedPaymentProfileUUID')
        row[16] = json_data.get('uuid')
        row[17] = convert_unix_ts_to_utc((json_data.get('meta') or {}).get('lastModifiedTimeMs'))
        row[18] = json_data.get('totalCompletedRidersTripsCount')

    # 2. Process sibling files 'city', 'clientStatus', 'targetLocationSynced'
    base_dir = os.path.dirname(source_path)

    def _sibling(name):
        sibling_path = os.path.join(base_dir, name)
        if not os.path.isfile(sibling_path):
            return None
        loaded = _load_json_file(sibling_path)
        return loaded if isinstance(loaded, dict) else None

    json_data = _sibling('city')
    if json_data:
        row[8] = json_data.get('cityId')
        row[9] = json_data.get('cityName')
        row[10] = json_data.get('currencyCode')
        row[11] = json_data.get('timezone')

    json_data = _sibling('clientStatus')
    if json_data:
        meta = json_data.get('meta')
        if meta:
            ts_ms = meta.get('lastModifiedTimeMs')
            if ts_ms:
                row[12] = convert_unix_ts_to_utc(ts_ms)

    json_data = _sibling('targetLocationSynced')
    if json_data:
        row[13] = json_data.get('latitude')
        row[14] = json_data.get('longitude')

    if any(row):
        # row[12], the client status time, leads the output, then row[17], the client file time
        data_list.append((row[12], row[17], *row[:12], *row[13:17], row[18]))

    data_headers = (
        ('Client Status Last Modified', 'datetime'),
        ('Client File Last Modified', 'datetime'),
        'First name', 'Last name',
        ('Mobile phone', 'phonenumber'),
        'Email', 'Share code',
        'Profile picture url', 'Profile type',
        'Mobile Country Code (ISO)', 'City ID', 'City',
        'Currency code', 'Timezone',
        'Latitude', 'Longitude',
        'Last Selected Payment Profile ID', 'User ID', 'Completed Trips Count'
    )

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_vehicles(context):
    source_path = get_file_path(context.get_files_found(), '*eyeball')

    if not source_path:
        return (), [], ''

    data_list = []
    json_data = _load_json_file(source_path)
    if json_data:
        nearby_vehicles = json_data.get('nearbyVehicles', {})

        for v, vehicle in nearby_vehicles.items():
            if not isinstance(vehicle, dict):
                continue

            vehicle_paths = vehicle.get('vehiclePaths', {})
            for vp, vehicle_path in vehicle_paths.items():
                for j, item in enumerate(vehicle_path):
                    ts_ms = item.get('epoch')
                    timestamp = convert_unix_ts_to_utc(ts_ms) if ts_ms else ''

                    location = f'[nearbyVehicles][{v}][vehiclePaths][{vp}][{j}]'

                    data_list.append((
                        timestamp,
                        item.get('latitude'),
                        item.get('longitude'),
                        item.get('course'),
                        location
                    ))

    data_headers = (('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Course', 'Record Reference')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_user_address(context):
    source_path = get_file_path(context.get_files_found(), '*eyeball')

    if not source_path:
        return (), [], ''

    data_list = []
    json_data = _load_json_file(source_path)
    if json_data:
        reverse_geocode = json_data.get('reverseGeocode')
        if reverse_geocode:
            location = '[reverseGeocode]'
            data_list.append((
                reverse_geocode.get('latitude'),
                reverse_geocode.get('longitude'),
                reverse_geocode.get('longAddress'),
                reverse_geocode.get('uuid'),
                location
            ))

    data_headers = ('Latitude', 'Longitude', 'Address', 'ID', 'Record Reference')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_payment_profiles(context):
    source_path = get_file_path(context.get_files_found(), '*profiles')

    if not source_path:
        return (), [], ''

    data_list = []
    json_data = _load_json_file(source_path)
    if isinstance(json_data, list):
        for i, item in enumerate(json_data):
            exp_epoch = item.get('cardExpirationEpoch')
            expires = convert_unix_ts_to_utc(exp_epoch) if exp_epoch else ''

            location = f'[{i}]'
            data_list.append((
                _iso_to_utc(item.get('updatedAt')),
                expires,
                (item.get('displayable') or {}).get('displayName'),
                item.get('tokenType'),
                item.get('cardType'),
                item.get('accountName'),
                item.get('cardBin'),
                item.get('cardNumber'),
                item.get('cardCategory'),
                item.get('status'),
                item.get('useCase'),
                item.get('billingCountryIso2'),
                item.get('uuid'),
                location
            ))

    data_headers = (
        ('Updated At', 'datetime'), ('Expires', 'datetime'), 'Display Name', 'Token Type',
        'Card type', 'Account name', 'Card BIN', 'cardNumber (as stored)', 'Category', 'Status',
        'Use Case', 'Billing Country Code (ISO)', 'ID', 'Record Reference'
    )
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_searched_rides(context):
    source_path = _first_sqlite_db_with_table(context, 'hits')

    if not source_path:
        return (), [], ''

    query = '''
        SELECT
            h._id AS "h_id",
            p._id AS "p_id",
            h.timestamp_ms AS "timestamp",
            p.tag,
            p.title_segment AS "destTitle",
            p.subtitle_segment AS "destAddr",
            coalesce(p.latitude, p.latitude_v2, "") AS "destLat",
            coalesce(p.longitude, p.longitude_v2, "") AS "destLng"
        FROM hits AS "h"
        LEFT JOIN place AS "p" ON (h.fk_place_row_id = p._id)
    '''

    db_records = get_sqlite_db_records(source_path, query)
    data_list = []
    for row in db_records:
        ts = _unix_seconds_to_utc(row[2])

        location = format_location('', row[0], 'hits', '_id')
        location = format_location(location, row[1], 'place', '_id')

        data_list.append((ts, row[2], row[3], row[4], row[5], row[6], row[7], location))

    data_headers = (('Timestamp', 'datetime'), 'timestamp_ms (as stored)', 'Tag', 'Title', 'Address', 'Latitude', 'Longitude', 'Record Reference')
    return data_headers, data_list, context.get_relative_path(source_path)

# --- Artefacto 6: Place Table ---
@artifact_processor
def uber_cached_locations(context):
    source_path = _first_sqlite_db_with_table(context, 'place')

    if not source_path:
        return (), [], ''

    query = '''
        SELECT
            p._id AS "p_id",
            p.timestamp_ms AS "lastHit",
            json_extract(p.place_result, '$.payload.personalPayload.labelType') AS "type",
            p.tag,
            json_extract(p.place_result, '$.location.addressLine1') AS "name",
            json_extract(p.place_result, '$.location.fullAddress') AS "address",
            coalesce(p.latitude, p.latitude_v2, "") AS "lat",
            coalesce(p.longitude, p.longitude_v2, "") AS "lng",
            (SELECT group_concat(json_each.value, ', ') FROM json_each(json_extract(p.place_result, '$.location.categories'))) AS "categories",
            p.uber_id
        FROM place AS "p"
    '''

    db_records = get_sqlite_db_records(source_path, query)
    data_list = []

    for row in db_records:
        stored = str(row[1]) if row[1] is not None else ''
        location = format_location('', row[0], 'place', '_id')

        data_list.append((_unix_seconds_to_utc(row[1]), stored, row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9], location))

    data_headers = (('Timestamp', 'datetime'), 'timestamp_ms (as stored)', 'Type', 'Tag', 'Name', 'Address', 'Latitude', 'Longitude', 'Categories', 'Uber ID', 'Record Reference')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_ur_locations(context):
    source_path = get_file_path(context.get_files_found(), '*ur_message.db')

    if not source_path:
        return (), [], ''

    query = '''
        SELECT
            m.auto_row_id,
            (json_extract(m.content, '$.jsonConformingObject.meta.time_ms')) AS "timestamp",
            m.message_type AS "messageType",
            (json_extract(m.content, '$.jsonConformingObject.meta.location.gps_time_ms') ) AS "gpsTime",
            json_extract(m.content, '$.jsonConformingObject.meta.location.city') AS "city",
            json_extract(m.content, '$.jsonConformingObject.meta.location.latitude') AS "lat",
            json_extract(m.content, '$.jsonConformingObject.meta.location.longitude') AS "lng",
            json_extract(m.content, '$.jsonConformingObject.meta.location.horizontal_accuracy') AS "accuracy",
            json_extract(m.content, '$.jsonConformingObject.meta.location.speed') AS "speed",
            json_extract(m.content, '$.jsonConformingObject.data.name') AS "name",
            (json_extract(m.content, '$.jsonConformingObject.data.ui_state.timestamp_ms')) AS "uiTimestamp",
            json_extract(m.content, '$.jsonConformingObject.data.ui_state.metadata') AS "uiMetadata",
            json_extract(m.content, '$.jsonConformingObject.data.ui_state.scene') AS "uiScene",
            json_extract(m.content, '$.jsonConformingObject.data.app_type_value_map') AS "appTypeValueMap",
            json_extract(m.content, '$.jsonConformingObject.data.active_trips') AS "actTrips"
        FROM message AS "m"
    '''

    db_records = get_sqlite_db_records(source_path, query)
    data_list = []

    for row in db_records:

        timestamp = convert_unix_ts_to_utc(row[1])
        gps_timestamp = convert_unix_ts_to_utc(row[3])
        ui_timestamp = convert_unix_ts_to_utc(row[10])
        location = format_location('', row[0], 'message', 'auto_row_id')

        data_list.append((
            timestamp, gps_timestamp, ui_timestamp, row[2], row[4], row[5], row[6], row[7],
            row[8], row[9], row[11], row[12], row[13], row[14], location
        ))

    data_headers = (
        ('Timestamp', 'datetime'), ('GPS timestamp', 'datetime'), ('UI Timestamp', 'datetime'),
        'Type', 'City', 'Latitude', 'Longitude', 'Horizontal acc.', 'Speed', 'Data Name',
        'UI State Metadata', 'UI State Scene', 'App type value map', 'Active trips', 'Record Reference'
    )
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def uber_metadata_leveldb(context):
    files_found = context.get_files_found()
    data_list = []

    ldb_dirs = set()
    for f in files_found:
        f = str(f)
        if os.path.isdir(f):
            continue
        if os.path.basename(os.path.dirname(f)) == '__METADATA':
            ldb_dirs.add(os.path.dirname(f))

    for ldb_path in ldb_dirs:
        try:
            leveldb_records = scripts.vendor.ccl.ccl_leveldb.RawLevelDb(ldb_path)
            for record in leveldb_records.iterate_records_raw():
                if record.user_key.decode() != 'UBLocationNode.__DEFAULT_INDEX':
                    continue

                plist = get_plist_content(record.value)

                sample = plist.get('_sample', {})
                loc = sample.get('_location', {})

                if loc:
                    ts = loc.get('kCLLocationCodingKeyTimestamp')
                    timestamp = convert_cocoa_core_data_ts_to_utc(ts) if ts else ''

                    origin = f'{os.path.basename(str(record.origin_file))} (seq: {record.seq})'
                    source_file = context.get_relative_path(str(record.origin_file))

                    data_list.append((
                        timestamp,
                        loc.get('kCLLocationCodingKeyCoordinateLatitude'),
                        loc.get('kCLLocationCodingKeyCoordinateLongitude'),
                        loc.get('kCLLocationCodingKeyHorizontalAccuracy'),
                        loc.get('kCLLocationCodingKeyAltitude'),
                        loc.get('kCLLocationCodingKeyVerticalAccuracy'),
                        loc.get('kCLLocationCodingKeyCourse'),
                        loc.get('kCLLocationCodingKeySpeed'),
                        record.state.name,
                        origin,
                        source_file
                    ))
        except (OSError, ValueError, UnicodeDecodeError) as ex:
            logfunc(f"Error reading LevelDB at {ldb_path}: {ex}")

    data_headers = (
        ('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Horizontal acc.',
        'Altitude', 'Vertical acc.', 'Course', 'Speed', 'State', 'Record Reference',
        'Source File'
    )

    return data_headers, data_list, '\n'.join(sorted(ldb_dirs))
