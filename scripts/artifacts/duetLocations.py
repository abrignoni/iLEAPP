__artifacts_v2__ = {
    "duetlocations": {
        "name": "Duet Locations",
        "description": (
            "Location records decoded from the DuetExpertCenter location stream (SEGB) files, with "
            "the stored flag for a location simulated by software"),
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("One row per record that decodes to a plist holding a latitude and a longitude; other "
                 "records are skipped. Simulated Location is the stored flag "
                 "kCLLocationCodingKeyFromSoftwareSimulator, held in kCLLocationCodingKeySimulationParams."
                 " In a third-party decompilation of iOS 18.2 (22C152), Apple's code stores the property "
                 "isSimulatedBySoftware under that key "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/Frameworks/CoreLocation.framework/CLLocationSourceInformation.m#L52-L59)."
                 " Apple documents that property as true when the system generated the location using "
                 "on-device software simulation, for example from a GPX file loaded with the Xcode "
                 "debugger "
                 "(https://developer.apple.com/documentation/corelocation/cllocationsourceinformation/issimulatedbysoftware)."
                 " A row marked True is therefore not evidence that the device was at that place. False is"
                 " the default Apple documents and does not by itself show that the location is genuine. "
                 "The flag is True on all 6 rows of belkactf6_tar and False on all rows of abe_ios16 and "
                 "felix23_ios16. A blank means the record does not hold the flag. When the record holds "
                 "the flag, it is also in the description of its point in the KML file. Values not shown "
                 "include a flag for a location from an external accessory, False on all 85 rows, the "
                 "course and a second pair of coordinates under Raw key names, which was 0.6 to 5.6 meters"
                 " from the pair shown on all 85 rows. Which of the two is more accurate is not "
                 "established. The same location can be stored in more than one record, so the row count "
                 "is not a count of separate locations. The 58 rows on abe_ios16 hold 54 distinct records "
                 "at 6 distinct coordinate pairs, and the 21 on felix23_ios16 hold 16 at 13. Timestamp is "
                 "the record's kCLLocationCodingKeyTimestamp read as seconds since 2001-01-01 UTC. The "
                 "SEGB entry times and entry state are not reported. Horizontal Accuracy, Altitude, "
                 "Vertical Accuracy and Speed are shown as stored. For the CLLocation properties of the "
                 "same names, Apple documents both accuracies in meters "
                 "(https://developer.apple.com/documentation/corelocation/cllocation/horizontalaccuracy), "
                 "the altitude in meters above mean sea level "
                 "(https://developer.apple.com/documentation/corelocation/cllocation/altitude) and the "
                 "speed in meters per second. A negative speed is invalid "
                 "(https://developer.apple.com/documentation/corelocation/cllocation/speed). Speed was "
                 "-1.0 on 53 of 58 rows on abe_ios16, 20 of 21 on felix23_ios16 and 6 of 6 on "
                 "belkactf6_tar. A Vertical Accuracy of 0 or less means the altitude is invalid "
                 "(https://developer.apple.com/documentation/corelocation/cllocation/verticalaccuracy). It"
                 " was -1.0 on all 6 rows of belkactf6_tar and above 0 on the other 79. An empty result "
                 "does not show that no location was recorded. On fsfull002_ios17, hc_ios17_2, "
                 "hexordia_ios1651, iphone11_ios17 and magnet_ios16 the stream file held only deleted "
                 "entries whose content was zeros, 192 to 1,507 of them. The deleted entries still hold "
                 "their SEGB entry times, which can show when a record was written. On the 85 rows the "
                 "first entry time was within 59 seconds of Timestamp. The other images in sample_data "
                 "with 0 rows had the folder but no stream file."),
        "paths": ('*/DuetExpertCenter/streams/location/local/*',),
        "output_types": "all",
        "kml_columns": ("Simulated Location",),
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
    data_headers = (('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Simulated Location',
                    'Horizontal Accuracy', 'Altitude', 'Vertical Accuracy', 'Speed')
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
            ab.read(8)   # date1 (SEGB time, not surfaced: the record uses the plist timestamp)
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
                        source = plist.get('kCLLocationCodingKeySimulationParams')
                        simulated = source.get('kCLLocationCodingKeyFromSoftwareSimulator', '') \
                            if isinstance(source, dict) else ''
                        data_list.append((webkit_timestampsconv(ts) if ts is not None else '', lat, lon,
                                          simulated,
                                          plist.get('kCLLocationCodingKeyHorizontalAccuracy', ''),
                                          plist.get('kCLLocationCodingKeyAltitude', ''),
                                          plist.get('kCLLocationCodingKeyVerticalAccuracy', ''),
                                          plist.get('kCLLocationCodingKeySpeed', '')))
                        found_any = True

            mod = size % 8
            if mod != 0:
                ab.read(8 - mod)

        if found_any:
            sources.append(context.get_relative_path(file_found))

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
