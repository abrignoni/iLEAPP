__artifacts_v2__ = {
    "weather_app_locations": {
        "name": "Weather App - Locations",
        "description": "Parses the Cities list and the LocalWeather entry of "
                       "group.com.apple.weather.plist.",
        "author": "@Anna-Mariya Mateyna",
        "creation_date": "2021-01-29",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "The Type values Saved City and Local are labels added by this module for an "
                 "entry of the Cities list and for the LocalWeather entry. Latitude and Longitude "
                 "are the coordinates stored with the entry. How an entry was added is not "
                 "established, and a row does not by itself show that the device was at that "
                 "place, the Local row included. On PrefsVersion 2.1 plists, Entry Update Time is "
                 "the entry's own UpateTime and Plist Last Updated is the plist's single "
                 "LastUpdated date repeated on each row. The two can be far apart: on "
                 "fsfull002_ios17 the Local entry's own time is about 600 days before the "
                 "plist's. Entry Update Time is blank when the entry stores no UpateTime, which "
                 "is all rows on 5 of the 9 tested images with rows. City Time Zone Update Date "
                 "is the entry's CityTimeZoneUpdateDateKey, read as Unix seconds in UTC. Last "
                 "Location Update is the plist's LastLocationUpdateTime, read the same way and "
                 "shown on the Local row only; it is blank when the stored value is 0, and one "
                 "tested image holds another value. What event each of these times marks is not "
                 "established. All are cut to the whole second and a time the plist does not "
                 "store is blank. Other values of an entry are not reported, among them "
                 "PreciseName, CitySearchTitle and SecondsFromGMT. Plists with another "
                 "PrefsVersion get a different set of columns: Update Time (the entry's own), "
                 "Type, Last Location Update, Latitude, Longitude, City, Country and Seconds from "
                 "GMT. No tested image holds such a plist with cities, so that layout was not "
                 "exercised on real data.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.com.apple.weather.plist',),
        "output_types": "all",
        "artifact_icon": "sun",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.apple.weather | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | com.apple.weather | 0 rows",
            "felix_ios17": "iOS 17.6.1 | com.apple.weather | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.weather | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | com.apple.weather | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.apple.weather | 4 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.weather | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | com.apple.weather | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.weather | 6 rows",
            "abe_ios16": "iOS 16.5 | com.apple.weather | 6 rows",
            "felix23_ios16": "iOS 16.5 | com.apple.weather | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | com.apple.weather | 4 rows",
            "hickman_ios14": "iOS 14.3 | com.apple.weather | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | com.apple.weather | 3 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | com.apple.weather | 3 rows",
            "jess_ios15": "iOS 15.0.2 | com.apple.weather | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.apple.weather | 0 rows",
        }
    }
}
from scripts.ilapfuncs import (
    logfunc,
    artifact_processor,
    get_plist_file_content,
    get_file_path,
    convert_unix_ts_to_utc,
    convert_plist_date_to_utc
    )

from datetime import datetime as _dt

def _safe_plist_date(value):
    """Convert plist <date> objects to UTC; pass strings/None through unchanged."""
    return convert_plist_date_to_utc(value) if isinstance(value, _dt) else value



@artifact_processor
def weather_app_locations(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = get_file_path(files_found, 'group.com.apple.weather.plist')
    if not source_path:
        logfunc('No weather app location plist found')
        return (), [], ''
    plist_content = get_plist_file_content(source_path)
    if plist_content.get('PrefsVersion') == '2.1':
        data_headers = (
                    ('Plist Last Updated', 'datetime'),
                    ('Entry Update Time', 'datetime'),
                    ('City Time Zone Update Date', 'datetime'),
                    ('Last Location Update', 'datetime'),
                    'Type',
                    'Name',
                    'Country',
                    'TimeZone',
                    'Latitude',
                    'Longitude',
                )

        lastupdated = _safe_plist_date(plist_content.get('LastUpdated'))
        entries = [('Saved City', city) for city in plist_content.get('Cities') or []]
        if plist_content.get('LocalWeather'):
            entries.append(('Local', plist_content['LocalWeather']))
        if not entries:
            logfunc('No cities available')
            return (), [], source_path

        for entry_type, x in entries:
            lon = x.get('Lon', '')
            lat = x.get('Lat', '')
            name = x.get('Name', '')
            country = x.get('Country', '')
            timezone = x.get('TimeZone', '')
            cityupdate = convert_unix_ts_to_utc(x.get('CityTimeZoneUpdateDateKey', ''))
            # A stored 0 means no time, not 1970.
            last_location_update = convert_unix_ts_to_utc(
                plist_content.get('LastLocationUpdateTime') or '') if entry_type == 'Local' else ''
            data_list.append((
                lastupdated,
                _safe_plist_date(x.get('UpateTime', '')),
                cityupdate,
                last_location_update,
                entry_type,
                name,
                country,
                timezone,
                lat,
                lon
                ))
    else:
        data_headers = (
            ('Update Time', 'datetime'),
            'Type',
            ('Last Location Update', 'datetime'),
            'Latitude',
            'Longitude',
            'City',
            'Country',
            'Seconds from GMT',
            )
        if plist_content.get('Cities', '0') == '0':
            logfunc('No cities available')
            return (), [], source_path
        for city in plist_content['Cities']:
            update_time = _safe_plist_date(city.get('UpateTime', ''))
            data_list.append((
                update_time,
                'Saved City',
                '',
                city['Lat'],
                city['Lon'],
                city['Name'],
                city['Country'],
                city['SecondsFromGMT']
                ))
        local_weather = plist_content.get('LocalWeather')
        if not local_weather:
            return data_headers, data_list, source_path
        local_update_time = _safe_plist_date(local_weather.get('UpateTime', ''))
        last_location_update = convert_unix_ts_to_utc(plist_content.get('LastLocationUpdateTime') or '')
        data_list.append((
            local_update_time,
            'Local',
            last_location_update,
            local_weather['Lat'],
            local_weather['Lon'],
            local_weather['Name'],
            local_weather['Country'],
            local_weather['SecondsFromGMT'],
            ))

    if not data_list:
        logfunc('No weather app location data available')
        return (), [], source_path
    return data_headers, data_list, source_path
