__artifacts_v2__ = {
    "carCD": {
        "name": "Last Car Connection and UDID",
        "description": "Parses the last connected CarPlay vehicle and the CalibrationUDID value from the locationd cache.plist.",
        "author": "@AlexisBrignoni",
        "creation_date": "2023-09-30",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The LastVehicleConnection (4 values) or LastVehicleConnectionV2 (6 values) array "
                 "holds three numbers in Cocoa seconds (since 2001-01-01 UTC) and a text value. The "
                 "first is reported as Last Connected, the second as Last Disconnected, the text as "
                 "Vehicle Name and the last number as Third Time Value. A value that is not a number "
                 "is left empty. On dexter_ios18, hc_ios18_7 and iphone11_ios17, Last Connected and "
                 "Last Disconnected each fell within 14 seconds of the start and end of a Biome "
                 "_DKEvent.Carplay.IsConnected record holding 1 (see Biome - Carplay). On those three "
                 "images and on abe_ios16, hickman_ios13 and hickman_ios14, the Third Time Value was "
                 "later than Last Disconnected, by 18 seconds to 38 hours; its meaning is not "
                 "established. The cited research names the text value as the vehicle name. On "
                 "abe_ios16 the connection recorded here is later than the last record of that image's "
                 "Biome CarPlay stream. Neither key was present on ctf2020_ios12, felix23_ios16, "
                 "felix_ios17, fsfull002_ios17, hc_ios26, iphone12_ios18, iphone14plus_ios18, "
                 "jess_ios15, magnet_ios16 or otto_ios17. Last Connected, Last Disconnected and Vehicle "
                 "Name also go to Device Info, with the CalibrationUDID. Reference: Josh Hickman, 'Ridin' With Apple CarPlay', "
                 "https://thebinaryhick.blog/2019/05/08/ridin-with-apple-carplay/",
        "paths": ('*/Library/Caches/locationd/cache.plist'),
        "output_types": "standard",
        "artifact_icon": "car",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    }
}

import math
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, webkit_timestampsconv, device_info, get_plist_file_content

_COCOA_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _cocoa_utc(value):
    """Cocoa seconds as an aware UTC datetime; None for anything that is not a usable number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    try:
        return _COCOA_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return None


@artifact_processor
def carCD(context):
    files_found = context.get_files_found()
    source_path = str(files_found[0])
    data_list = []

    pl = get_plist_file_content(source_path) or {}
    for key, value in pl.items():
        if key in ('LastVehicleConnection', 'LastVehicleConnectionV2'):
            lastconn = list(value) if isinstance(value, (list, tuple)) else []
            first = lastconn[0] if len(lastconn) > 0 else None
            second = lastconn[1] if len(lastconn) > 1 else None
            contype = lastconn[2] if len(lastconn) > 2 else ''
            later = [v for v in lastconn[3:] if isinstance(v, (int, float)) and not isinstance(v, bool)]
            device_info("Vehicle", "Vehicle Name", contype, source_path)
            if _cocoa_utc(first) is not None:
                device_info("Vehicle", "Last Connected", webkit_timestampsconv(first), source_path)
            if _cocoa_utc(second) is not None:
                device_info("Vehicle", "Last Disconnected", webkit_timestampsconv(second), source_path)
            data_list.append((_cocoa_utc(first), _cocoa_utc(second),
                              _cocoa_utc(later[-1]) if later else None, contype, key))
        elif key == 'CalibrationUDID':
            device_info("Vehicle", "CalibrationUDID", value, source_path)

    data_headers = (('Last Connected', 'datetime'), ('Last Disconnected', 'datetime'),
                    ('Third Time Value', 'datetime'), 'Vehicle Name', 'Key')
    return data_headers, data_list, source_path
