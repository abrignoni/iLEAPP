__artifacts_v2__ = {
    "weatherFetchHistory": {
        "name": "Weather - Last Fetch by Coordinate",
        "description": "Rows of the lastFetch table in the Weather app's weather-data.db: one row "
                       "per stored coordinate key with its timestamp and products.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-18",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "No Apple documentation of the Weather app's stores was found, so the table and "
                 "key names are the only labels used here. Text values are reported as stored. "
                 "Coordinates are the stored latitude and longitude columns on the iOS 26 images "
                 "in sample_data and the numbers read from the id text on the iOS 18 images. "
                 "Time columns are converted as described below, and a missing or non-positive "
                 "time shows as blank. One row per row of lastFetch. The table is keyed on "
                 "latitude, longitude and id on the iOS 26 images and on id alone on the iOS 18 "
                 "images, so it holds one row per coordinate key, and a key's row is rewritten "
                 "with a later timestamp: between the database file and its write-ahead log, 3 "
                 "keys on hill_iphone15pro_ios26 and 2 on wilkerson_iphone16_ios26 keep their "
                 "key and take a later timestamp. The id is the coordinate pair, latitude then "
                 "longitude separated by a comma, and is not shown. On the iOS 18 images in "
                 "sample_data the table has no latitude or longitude column, so there both are "
                 "read from the id. That order comes from the iOS 26 images, where the two "
                 "numbers in the id equal the two columns on every row. On each iOS 18 image at "
                 "least one second number has a magnitude larger than 90 and no first number "
                 "does. An id that neither starts with two comma-separated numbers nor has the "
                 "older languageLocationID form leaves both blank; no such id is on the tested "
                 "images. Timestamp is timestamp read as seconds since 1970 UTC; read that way "
                 "it falls between March or April and October 2026 on hill_iphone15pro_ios26 and "
                 "wilkerson_iphone16_ios26, the latest on the extraction date or the day before. "
                 "On the iOS 18 images it falls between November 2024 and June 2026. No source "
                 "for the epoch was found. Latitude and Longitude hold at most three decimal "
                 "places on the tested images; 0.001 degree of latitude is about 111 metres. "
                 "hill_iphone15pro_ios26 holds 156 keys and wilkerson_iphone16_ios26 holds 817 "
                 "(96 and 406 distinct pairs at two decimal places), so the table is not a list "
                 "of a few saved places; whether each pair is the device's position when a fetch "
                 "was made is not established. Products is the products column as stored, a "
                 "comma-separated list of names. iphone11_ios17 (iOS 17.3) has weather-data.db "
                 "without a lastFetch table. The other tables of weather-data.db (forecasts, air "
                 "quality, alerts, news, metadata and others) are not read here; on the iOS 26 "
                 "images most of them carry latitude and longitude columns.",
        "paths": ('*/mobile/Library/Weather/weather-data.db*',),
        "output_types": "all",
        "artifact_icon": "cloud",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 156 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 817 rows",
            "dexter_ios18": "iOS 18.3.2 | 187 rows",
            "iphone12_ios18": "iOS 18.7 | 43 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 32 rows",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 0 rows, no lastFetch table",
        },
    },
    "weatherCurrentLocation": {
        "name": "Weather - Current Location",
        "description": "The current location records in the Weather app's current-location.db: "
                       "the raw coordinate and its date, and the geocoded name, time zone and "
                       "refresh date.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-18",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "No Apple documentation of the Weather app's stores was found, so the table and "
                 "key names are the only labels used here. Text and coordinate values are reported "
                 "as stored; time columns are converted as described below, and a missing or "
                 "non-positive time shows as blank. One row per row of currentLocationRaw and of "
                 "currentLocationGeocoded, named in Table. Date is the date column read as seconds "
                 "since 1970 UTC; read that way it falls on the extraction date or the day before "
                 "on the three tested images, and no source for the epoch was found. Last Refresh "
                 "Date is the geocoded record's lastRefreshDate read as seconds since 2001 UTC. "
                 "That reading equals the row's Date to the second on wilkerson_iphone16_ios26 and "
                 "falls 2.7 and 4.4 days before it on hill_iphone15pro_ios26 and iphone11_ios17; "
                 "read as seconds since 1970 it would fall in 1995 or 1993, and no source for the "
                 "epoch was found. Each tested image holds one row in each table, and ID held one "
                 "fixed value on every row of the tested images. On all three images the database "
                 "file without its write-ahead log holds an older version of the row, which is not "
                 "reported.",
        "paths": ('*/mobile/Library/Weather/current-location.db*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
        },
    },
    "weatherReverseGeocodes": {
        "name": "Weather - Reverse Geocode Results",
        "description": "Rows of the reverseGeocodeResult table in the Weather app's "
                       "geocode_wk.db: the stored key, the place name, country code and time "
                       "zone, and the expiry time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-18",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "No Apple documentation of the Weather app's stores was found, so the table and "
                 "key names are the only labels used here. Text and coordinate values are reported "
                 "as stored; time columns are converted as described below, and a missing or "
                 "non-positive time shows as blank. One row per row of reverseGeocodeResult. Key "
                 "is the id column as stored. On the tested images it holds two numbers with three "
                 "decimal places, a locale-shaped token and a two-letter code equal to Configured "
                 "Country Code; the numbers read as a coordinate pair, but no source says so. "
                 "Expires is expires read as seconds since 1970 UTC; read that way it falls within "
                 "about two months of the extraction date on the tested images, no source for the "
                 "epoch was found, and what expires is not established. Name, Country Code and "
                 "Time Zone come from the reverseGeocodeResult JSON. hill_iphone15pro_ios26 holds "
                 "38 rows (9 names), wilkerson_iphone16_ios26 21 (7 names) and iphone11_ios17 4. "
                 "Country Code and Configured Country Code held one value on every row of "
                 "wilkerson_iphone16_ios26 and iphone11_ios17, and Time Zone held one value on "
                 "every row of iphone11_ios17. On wilkerson_iphone16_ios26 the database file "
                 "without its write-ahead log holds 45 older rows with no key in common with the "
                 "21 reported; they are not reported. geocode.db, notifications.db, "
                 "weather-available-data-sets.db, aqiscales.db and countrycodes.db are not read "
                 "here.",
        "paths": ('*/mobile/Library/Weather/geocode_wk.db*',),
        "output_types": "standard",
        "artifact_icon": "map",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 38 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 21 rows",
            "iphone11_ios17": "iOS 17.3 | 4 rows",
        },
    },
    "weatherDataLocations": {
        "name": "Weather - Cached Locations",
        "description": "Rows of the locationInfo and currentWeather tables in the Weather app's "
                       "weather-data.db: the stored location key, its coordinates when recognized, and "
                       "the modified and expires times. The description rests on the table names only.",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "No Apple documentation of the Weather app's stores was found, so the table and "
                 "column names are the only labels used here. One row per row of locationInfo and "
                 "of currentWeather, named in Table. Modified and Expires are modified and expires "
                 "read as seconds since 1970 UTC; no source for the epoch was found. Read that way, on "
                 "iphone11_ios17 each of the 8 rows has its modified time before its expires time, "
                 "the modified times fall within three days of each other, and the currentWeather "
                 "row expires 5 minutes after it was modified. A missing "
                 "or non-positive time shows as blank. ID is the id column as stored. On iphone11_ios17 the first two "
                 "comma-separated numbers in the ID have three decimal places. On the two iOS 26 samples "
                 "below, those numbers match the latitude and longitude columns. The older languageLocationID "
                 "format separates latitude and longitude with colons before the language tag. On jess_ios15 "
                 "both pairs matched coordinates in the Weather geocoding database to three decimal places. "
                 "Unrecognized keys leave the coordinate columns blank. "
                 "Whether a place was saved by the user or was the device's position is not "
                 "established. Every weather-data.db found is listed as a source; one without "
                 "either table is logged. Checked on iphone11_ios17 (7 locationInfo rows, 1 "
                 "currentWeather row); also seen on a private sample.",
        "paths": ('*/mobile/Library/Weather/weather-data.db*',),
        "output_types": "all",
        "artifact_icon": "cloud",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 8 rows",
            "jess_ios15": "iOS 15 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 10 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 27 rows",
        },
    },
}


import json
import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (artifact_processor, does_column_exist_in_db, does_table_exist_in_db, get_sqlite_db_records,
                               is_sqlite_sidecar, logfunc)

_EPOCH_2001 = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _unix(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _cocoa(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return _EPOCH_2001 + timedelta(seconds=value)
    except OverflowError:
        return ''


def _json(value, label):
    if value is None:
        return {}
    try:
        parsed = json.loads(value)
    except (ValueError, TypeError, UnicodeDecodeError) as error:
        logfunc(f'Weather: could not read a {label} value: {error}')
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _store(context, name, table):
    for found in sorted(str(path) for path in context.get_files_found()):
        if os.path.basename(found) == name and not is_sqlite_sidecar(found):
            if does_table_exist_in_db(found, table):
                yield found


def _text(value):
    return '' if value is None else str(value)


_LANGUAGE_LOCATION_ID = re.compile(
    r'ID#languageLocationID:([+-]?[0-9]+(?:\.[0-9]+)?):([+-]?[0-9]+(?:\.[0-9]+)?)-'
    r'[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*'
)


def _lat_lon(row_id):
    """Read the coordinates in a languageLocationID or the leading comma-separated pair."""
    key = _text(row_id)
    legacy = _LANGUAGE_LOCATION_ID.fullmatch(key)
    if legacy:
        return float(legacy[1]), float(legacy[2])
    parts = key.split(',')
    try:
        return float(parts[0]), float(parts[1])
    except (ValueError, IndexError):
        return '', ''


@artifact_processor
def weatherFetchHistory(context):
    data_list, sources = [], []
    for found in _store(context, 'weather-data.db', 'lastFetch'):
        sources.append(found)
        # iOS 18 keeps the coordinate pair only in the id
        has_columns = all(does_column_exist_in_db(found, 'lastFetch', name) for name in ('latitude', 'longitude'))
        coordinates = 'latitude, longitude' if has_columns else 'NULL, NULL'
        for row in get_sqlite_db_records(
                found, f'SELECT timestamp, {coordinates}, products, id FROM lastFetch ORDER BY timestamp'):
            latitude, longitude = row[1:3] if has_columns else _lat_lon(row[4])
            data_list.append((_unix(row[0]), latitude, longitude, _text(row[3])))
    headers = (('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
               'Products')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def weatherCurrentLocation(context):
    data_list, sources = [], []
    for found in _store(context, 'current-location.db', 'currentLocationRaw'):
        sources.append(found)
        for row in get_sqlite_db_records(found, 'SELECT id, coordinate, date FROM currentLocationRaw'):
            coordinate = _json(row[1], 'coordinate')
            data_list.append((_unix(row[2]), '', 'currentLocationRaw', coordinate.get('latitude', ''),
                              coordinate.get('longitude', ''), '', '', '', _text(row[0])))
        if does_table_exist_in_db(found, 'currentLocationGeocoded'):
            for row in get_sqlite_db_records(
                    found, 'SELECT id, location, date FROM currentLocationGeocoded'):
                location = _json(row[1], 'location')
                coordinate = location.get('coordinate') if isinstance(location.get('coordinate'), dict) else {}
                zone = location.get('timeZone') if isinstance(location.get('timeZone'), dict) else {}
                data_list.append((_unix(row[2]), _cocoa(location.get('lastRefreshDate')),
                                  'currentLocationGeocoded', coordinate.get('latitude', ''),
                                  coordinate.get('longitude', ''), _text(location.get('name')),
                                  _text(location.get('preciseName')), _text(zone.get('identifier')),
                                  _text(row[0])))
    headers = (('Date', 'datetime'), ('Last Refresh Date', 'datetime'), 'Table',
               ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Name', 'Precise Name',
               'Time Zone', 'ID')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def weatherReverseGeocodes(context):
    data_list, sources = [], []
    for found in _store(context, 'geocode_wk.db', 'reverseGeocodeResult'):
        sources.append(found)
        for row in get_sqlite_db_records(
                found, 'SELECT id, expires, reverseGeocodeResult, configuredCountryCode '
                       'FROM reverseGeocodeResult ORDER BY expires'):
            result = _json(row[2], 'reverse geocode')
            zone = result.get('timeZone') if isinstance(result.get('timeZone'), dict) else {}
            data_list.append((_unix(row[1]), _text(row[0]), _text(result.get('name')),
                              _text(result.get('countryCode')), _text(zone.get('identifier')),
                              _text(row[3])))
    headers = (('Expires', 'datetime'), 'Key (as stored)', 'Name', 'Country Code', 'Time Zone',
               'Configured Country Code')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def weatherDataLocations(context):
    data_list, sources = [], []
    for found in sorted(str(path) for path in context.get_files_found()):
        if os.path.basename(found) != 'weather-data.db' or is_sqlite_sidecar(found):
            continue
        sources.append(found)
        tables = [table for table in ('locationInfo', 'currentWeather') if does_table_exist_in_db(found, table)]
        if not tables:
            logfunc(f'Weather: no locationInfo or currentWeather table in {context.get_relative_path(found)}')
        for table in tables:
            for row in get_sqlite_db_records(found, f'SELECT id, modified, expires FROM {table}'):
                data_list.append((_unix(row[1]), _unix(row[2]), table, *_lat_lon(row[0]), _text(row[0])))
    headers = (('Modified', 'datetime'), ('Expires', 'datetime'), 'Table', ('Latitude', 'latitude'),
               ('Longitude', 'longitude'), 'ID (as stored)')
    return headers, data_list, '\n'.join(sources)
