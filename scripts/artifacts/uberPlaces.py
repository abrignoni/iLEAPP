""" uberPlaces """
__artifacts_v2__ = {
    "uber_places": {
        "name": "Uber - Places",
        "description": "Parses the place table of the Uber database.db. place.timestamp_ms is "
                       "converted to UTC. Despite its name it can hold 10-digit Unix seconds, so the "
                       "unit is detected from the magnitude of the value.",
        "author": 'Heather Charpentier, @JamesHabben, @AlexisBrignoni, Codex',
        "creation_date": "2024-04-10",
        "last_update_date": '2026-12-15',
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "timestamp_ms and lastUsedTimeMillis are converted with a unit auto-detect (seconds, ms, us, ns). In the BelkaCTF6 Bogus Bill extraction timestamp_ms holds 10-digit Unix seconds. Last Used was empty in that extraction because place_result has no personalPreferencesPayload. Distance To Target, Usage and Trip Count were also empty on all 4 rows there. Tag was set only on the Home row. Historical was 1 on all 4 rows there. Provider was google_places on all 4 rows there.",
        "paths": ('*/Documents/database.db*',), # shorter path for itunes backups also
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Uber - Request a ride 3.688.10004 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | Uber - Request a ride 3.629.10000 | 1 row",
            "otto_ios17": "iOS 17.5.1 | Uber - Request a ride 3.627.10000 | 1 row",
            "belkactf6_bogus_bill": "iPhone | 4 rows; timestamp_ms holds 10-digit Unix seconds; Last Used empty",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, open_sqlite_db_readonly, convert_unix_ts_to_utc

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
                # The column is named timestamp_ms but may hold 10-digit Unix seconds;
                # convert_unix_ts_to_utc detects the unit from the magnitude.
                timestamp = convert_unix_ts_to_utc(row[0])

                last_used = convert_unix_ts_to_utc(row[1])

                data_list.append((
                    timestamp,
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
        ('Last Used', 'datetime'),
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