""" uberPlaces """
__artifacts_v2__ = {
    "uber_places": {
        "name": "Uber - Places",
        "description": "Parses the place table of the Uber database.db.",
        "author": 'Heather Charpentier, @JamesHabben, @AlexisBrignoni, Codex, Claude',
        "creation_date": "2024-04-10",
        "last_update_date": '2026-12-15',
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "Timestamp is place.timestamp_ms read as seconds since 1970 (UTC), despite the "
                 "column name, and timestamp_ms (as stored) keeps the stored value. On the 8 rows "
                 "of the 4 tested images every value has 10 digits, and on the 3 images whose "
                 "accelerator table has rows it falls within two minutes of that table's "
                 "update_timestamp_ms and last_modified_ms in the same database (the Uber - "
                 "Cached Locations notes give the detail). What event it "
                 "records is not established. Last Used is lastUsedTimeMillis of the first "
                 "preferred vehicle in place_result, converted only when it is ISO 8601 text "
                 "ending in Z (UTC); lastUsedTimeMillis (as stored) keeps the value as written. "
                 "lastUsedTimeMillis and Last Used are empty on 7 of the 8 tested rows; the one "
                 "value (otto_ios17) is in that text form. A numeric value was not seen and "
                 "would be left as stored.",
        "paths": ('*/Documents/database.db*',), # shorter path for itunes backups also
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "otto_ios17": "iOS 17.5.1 | Uber - Request a ride 3.627.10000 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 4 rows",
        }
    }
}

from datetime import datetime, timedelta, timezone
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, open_sqlite_db_readonly


def _unix_seconds_to_utc(value):
    """place.timestamp_ms holds whole seconds since 1970 despite its name (measured)."""
    if isinstance(value, bool) or not isinstance(value, int):
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=value)
    except OverflowError:
        return ''


def _iso_utc_to_datetime(value):
    """ISO 8601 text that ends in Z as a UTC datetime; anything else stays blank."""
    if not isinstance(value, str) or not value.endswith('Z'):
        return ''
    try:
        return datetime.fromisoformat(value[:-1] + '+00:00')
    except ValueError:
        return ''

@artifact_processor
def uber_places(context):
    """ see artifact description """
    data_list = []
    found_files = context.get_files_found()
    file_found = ''

    for file_found in found_files:
        file_found = str(file_found)

        if file_found.endswith('database.db'):
            # Check if it's the right database before querying to avoid log noise
            db = open_sqlite_db_readonly(file_found)
            if db:
                cursor = db.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='place'")
                table_exists = cursor.fetchone()
                db.close()

                if not table_exists:
                    continue

            query = '''
            SELECT
            timestamp_ms, 
            json_extract(place.place_result, '$.payload.personalPreferencesPayload.preferredVehicles[0].lastUsedTimeMillis') as Last_Used,
            json_extract(place.place_result, '$.payload.personalPayload.id') as Personal_ID,
            title_segment,
            subtitle_segment,
            COALESCE(latitude, latitude_v2) as Latitude,
            COALESCE(longitude, longitude_v2) as Longitude,
            historical,
            json_extract(place.place_result, '$.location.categories') as Categories,
            json_extract(place.place_result, '$.payload.locationPayload.distanceMeters') as Distance_Meters,
            json_extract(place.place_result, '$.location.accessPoints[0].attachments.distance_to_target') as Distance_To_Target,
            tag,
            json_extract(place.place_result, '$.location.accessPoints[0].usage') as Usage,
            json_extract(place.place_result, '$.location.accessPoints[0].attachments.tripCount') as Trip_Count,
            json_extract(place.place_result, '$.location.provider') as Provider
            FROM place
            '''

            db_records = get_sqlite_db_records(file_found, query)
            for row in db_records:
                timestamp = str(row[0]) if row[0] is not None else ''

                last_used = str(row[1]) if row[1] is not None else ''

                data_list.append((
                    _unix_seconds_to_utc(row[0]),
                    timestamp,
                    _iso_utc_to_datetime(row[1]),
                    last_used,
                    row[2], # Personal ID
                    row[3], # Title
                    row[4], # Subtitle
                    row[5], # Latitude
                    row[6], # Longitude
                    row[7], # Historical
                    row[8], # Categories
                    row[9], # Distance Meters
                    row[10], # Distance To Target
                    row[11], # Tag
                    row[12], # Usage
                    row[13], # Trip Count
                    row[14], # Provider
                    context.get_relative_path(file_found)
                ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'timestamp_ms (as stored)',
        ('Last Used', 'datetime'),
        'lastUsedTimeMillis (as stored)',
        'Personal ID',
        'Title',
        'Subtitle',
        'Latitude',
        'Longitude',
        'Historical',
        'Categories',
        'Distance (Meters)',
        'Distance To Target',
        'Tag',
        'Usage',
        'Trip Count',
        'Provider',
        'Source File'
    )

    return data_headers, data_list, file_found
