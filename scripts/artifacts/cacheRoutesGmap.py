__artifacts_v2__ = {
    "get_cacheRoutesGmap": {
        "name": "Google Maps Cache Routes",
        "description": "Parses coordinates and a file name time from NSKeyedArchiver plists in an app's Library/Application Support/CachedRoutes folder. On the tested extractions the folder belonged to Google Maps.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-08-03",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per object in the archive that carries a _coordinateLat and "
                 "_coordinateLong pair. The time on every row of a file is the file name read as "
                 "Unix milliseconds, which is an interpretation based on the values seen on the "
                 "tested extractions; what event that time marks is not established. When the name "
                 "is a number that cannot be read as a time, the file's rows are kept with a "
                 "blank time (N/A in the KML output) and the run log says so. A file is skipped, with a run log line "
                 "naming it, when Python's int() cannot read its name as a number, when plistlib "
                 "raises any error reading it, or when it has no $objects list. Rows come from any object with the pair, whatever "
                 "its class: on abe_ios16, iphone11_ios17, otto_ios17 and hill_iphone15pro_ios26, "
                 "628 of 842 rows come from objects of class GMSDStep and the rest from objects of "
                 "class AZPlacemark, AZMutablePlacemark, GMSDLandmark, AZRefinedWaypoint and "
                 "AZPanoramaData; what each class represents is not established. The class is not "
                 "reported. No column records an object's position in the file; rows follow the "
                 "order of the $objects list, and what that order means is not established. A row "
                 "is a point stored in the cached route data, not necessarily a point on the "
                 "route. The coordinates are not shown to be positions of the "
                 "device, and the file does not establish that the route was travelled. A 0.0, "
                 "0.0 pair is reported as stored (1 row on abe_ios16) and the KML output leaves "
                 "it out. App attribution rests on the tested extractions.",
        "paths": ('*/Library/Application Support/CachedRoutes/*.plist',),
        "output_types": "all",
        "artifact_icon": "route",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Google Maps 26.24.1 | 77 rows",
            "iphone11_ios17": "iOS 17.3 | Google Maps 6.125.1 | 35 rows",
            "otto_ios17": "iOS 17.5.1 | Google Maps 6.127.2 | 433 rows",
            "abe_ios16": "iOS 16.5 | Google Maps 6.51.0 | 249 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | Google Maps 26.39.0 | 125 rows",
        },
    }
}

import os
import plistlib
from datetime import datetime, timezone
from scripts.ilapfuncs import artifact_processor, logfunc

@artifact_processor
def get_cacheRoutesGmap(context):
    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        relative_path = context.get_relative_path(file_found)
        noext = os.path.splitext(os.path.basename(file_found))[0]
        try:
            epoch_ms = int(noext)
        except ValueError:
            logfunc(f'Cache Routes: skipped {relative_path}, the file name is not a number')
            continue
        try:
            datetime_time = datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc)
        except (OverflowError, ValueError, OSError):
            # Which one is raised depends on the platform
            logfunc(f'Cache Routes: {relative_path} name is out of range as a time, rows kept with no time')
            datetime_time = None

        # Read the raw archive and walk $objects ourselves. Do NOT route this
        # through get_plist_file_content / nska_deserialize: these CachedRoutes
        # archives contain unhashable NSDictionary keys, which makes the
        # deserializer emit noisy "unhashable" warnings, and it strips the
        # $objects array this artifact actually needs.
        try:
            with open(file_found, 'rb') as f:
                deserialized = plistlib.load(f)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            # plistlib raises many types on a damaged file (ExpatError, IndexError, AttributeError ...)
            logfunc(f'Cache Routes: skipped {relative_path}, not readable as a plist ({type(ex).__name__})')
            continue
        objects = deserialized.get('$objects') if isinstance(deserialized, dict) else None
        if not isinstance(objects, list):
            logfunc(f'Cache Routes: skipped {relative_path}, no $objects list')
            continue
        source_dirs.add(os.path.dirname(file_found))
        for entry in objects:
            try:
                lat = entry['_coordinateLat']
                lon = entry['_coordinateLong']  # lat/longs
                data_list.append((datetime_time, lat, lon, relative_path))
            except (KeyError, TypeError):
                pass

    data_headers = (('Timestamp (from filename)', 'datetime'), 'Latitude', 'Longitude', 'Source File')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))