__artifacts_v2__ = {
    "weatherDataLocations": {
        "name": "Weather - Cached Locations",
        "description": "Places the Weather service cached weather data for in weather-data.db (locationInfo and "
                       "currentWeather tables), with the coordinates in each row id and the cache times",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per row of the locationInfo and currentWeather tables of Library/Weather/weather-data.db. "
                 "Modified and Expires are modified and expires, Unix times in UTC. Latitude and Longitude are "
                 "the first two comma-separated numbers of the row id, which is also shown as stored; an id "
                 "that does not start with two numbers gives no coordinates. The ids held three decimals on "
                 "the extractions checked. These places can be locations saved in the Weather app rather than "
                 "where the device was. appleWeather.py reads the lastFetch table and current-location.db; this artifact "
                 "reads only the two tables named here. Checked on a public iOS 17.3 full file system image (7 "
                 "locationInfo rows, 1 currentWeather row); also seen on a private sample.",
        "paths": ('*/mobile/Library/Weather/weather-data.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | weather-data.db | 8 rows"
        },
        "output_types": "all",
        "artifact_icon": "cloud"
    },
}

import os
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)


def _unix(value):
    """A Unix time in UTC; zero and negative values are dates too (1970 and before), the same on every platform."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=value)
    except (OverflowError, ValueError):
        return ''


def _lat_lon(row_id):
    """Latitude and longitude from a row id 'lat,lon[,...]'; ('', '') when it does not start with two valid coordinates."""
    parts = str(row_id or '').split(',')
    try:
        lat, lon = float(parts[0]), float(parts[1])
    except (ValueError, IndexError):
        return '', ''
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else ('', '')


@artifact_processor
def weatherDataLocations(context):
    data_headers = (('Modified', 'datetime'), ('Expires', 'datetime'), ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'Record', 'ID (as stored)')
    data_list, sources = [], []
    for found in sorted(sqlite_databases(context.get_files_found())):
        # Same case folding as the file search (case-insensitive on Windows); sidecars stay excluded
        if os.path.normcase(os.path.basename(found)) != os.path.normcase('weather-data.db'):
            continue
        tables = [table for table in ('locationInfo', 'currentWeather') if does_table_exist_in_db(found, table)]
        if not tables:
            logfunc(f'weather-data.db: no locationInfo or currentWeather table in {context.get_relative_path(found)}; not read')
            continue
        sources.append(found)
        for table in tables:
            for row in get_sqlite_db_records(found, f'SELECT id, modified, expires FROM {table}'):
                data_list.append((_unix(row[1]), _unix(row[2]), *_lat_lon(row[0]), table, row[0]))
    return data_headers, data_list, '\n'.join(sources)
