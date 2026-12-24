__artifacts_v2__ = {
    "duetlocations": {
        "name": "Duet Locations",
        "description": (
            "Location records decoded from the DuetExpertCenter location stream (SEGB) files. Each "
            "record can carry a software simulator flag that is not shown: see the notes."),
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "One row per record that decodes to a plist holding a latitude and a longitude; other "
            "records are skipped. Each record also stores values that are not shown. One is a flag "
            "named kCLLocationCodingKeyFromSoftwareSimulator, inside "
            "kCLLocationCodingKeySimulationParams. It was True on all 6 records on belkactf6_tar "
            "and False on all records of abe_ios16 and felix23_ios16. No source for this key was "
            "found; its name suggests a simulated location. Check it in the source file before "
            "relying on a location. Others are the course, the vertical accuracy and a second pair "
            "of coordinates under Raw key names, which was 0.6 to 5.6 meters from the pair shown on "
            "all 85 records. Which of the two is more accurate is not established. The same "
            "location can be stored in more than one record, so the row count is not a count of "
            "separate locations. The 58 rows on abe_ios16 hold 54 distinct records at 6 distinct "
            "coordinate pairs, and the 21 on felix23_ios16 hold 16 at 13. Timestamp is the record's "
            "kCLLocationCodingKeyTimestamp read as seconds since 2001-01-01 UTC. The SEGB entry "
            "times and entry state are not reported. Horizontal Accuracy, Altitude and Speed are "
            "shown as stored. Apple documents the CLLocation properties of the same names in meters "
            "(https://developer.apple.com/documentation/corelocation/cllocation/horizontalaccuracy), "
            "meters above mean sea level and meters per second, and says that a negative speed is "
            "invalid (https://developer.apple.com/documentation/corelocation/cllocation/speed). "
            "Speed was -1.0 on 53 of 58 rows on abe_ios16, 20 of 21 on felix23_ios16 and 6 of 6 on "
            "belkactf6_tar. The stored vertical accuracy was also negative on those 6, and Apple "
            "documents the altitude as invalid in that case "
            "(https://developer.apple.com/documentation/corelocation/cllocation/altitude). An empty "
            "result does not show that no location was recorded. On fsfull002_ios17, hc_ios17_2, "
            "hexordia_ios1651, iphone11_ios17 and magnet_ios16 the stream file held only deleted "
            "entries whose content was zeros, 192 to 1,507 of them. The deleted entries still hold "
            "their SEGB entry times, which can show when a record was written. On the 85 rows the "
            "first entry time was within 59 seconds of Timestamp. The other images in sample_data "
            "with 0 rows had the folder but no stream file."),
        "paths": ('*/DuetExpertCenter/streams/location/local/*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 58 rows",
            "felix23_ios16": "iOS 16.5 | 21 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 6 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        }
    }
}

import os
import struct
from io import BytesIO

import nska_deserialize as nd

from scripts.ilapfuncs import artifact_processor, webkit_timestampsconv

_PLIST_ERRORS = (nd.DeserializeError, nd.biplist.NotBinaryPlistException,
                 nd.biplist.InvalidPlistException, nd.plistlib.InvalidFileException,
                 nd.ccl_bplist.BplistError, ValueError, TypeError, OSError, OverflowError)


@artifact_processor
def duetlocations(context):
    data_headers = (('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Horizontal Accuracy',
                    'Altitude', 'Speed')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.') or not os.path.isfile(file_found) or 'tombstone' in context.get_relative_path(file_found):
            continue
        with open(file_found, 'rb') as f:
            data = f.read()
        try:
            headerloc = data.index(b'SEGB')
        except ValueError:
            continue

        ab = BytesIO(data)
        ab.seek(headerloc)
        ab.read(4)  # main header
        found_any = False
        while True:
            size_hex = ab.read(4)
            try:
                size = struct.unpack_from("<i", size_hex)[0]
            except struct.error:
                break
            if size == 0:
                break
            ab.read(4)   # allocation
            ab.read(8)   # date1 (SEGB time, not surfaced — record uses the plist timestamp)
            ab.read(8)   # date2
            ab.read(8)   # ignore
            datos = ab.read(size)

            if datos[:1] != b'\x00':
                try:
                    plist = nd.deserialize_plist_from_string(datos)
                except _PLIST_ERRORS:
                    plist = None
                if isinstance(plist, dict) and plist:
                    lat = plist.get('kCLLocationCodingKeyCoordinateLatitude', '')
                    lon = plist.get('kCLLocationCodingKeyCoordinateLongitude', '')
                    if lat != '' and lon != '':
                        ts = plist.get('kCLLocationCodingKeyTimestamp')
                        data_list.append((webkit_timestampsconv(ts) if ts is not None else '', lat, lon,
                                          plist.get('kCLLocationCodingKeyHorizontalAccuracy', ''),
                                          plist.get('kCLLocationCodingKeyAltitude', ''),
                                          plist.get('kCLLocationCodingKeySpeed', '')))
                        found_any = True

            mod = size % 8
            if mod != 0:
                ab.read(8 - mod)

        if found_any:
            sources.append(context.get_relative_path(file_found))

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
