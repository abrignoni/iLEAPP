__artifacts_v2__ = {
    "get_appleMapsSearchHistory": {
        "name": "Apple Maps - GeoHistory Records",
        "description": "Records stored under MSPHistory in GeoHistory.mapsdata, one row per record whose "
                       "contents value decodes, with its modificationDate. An empty Search Term cell does not show "
                       "that the record holds no search text.",
        "author": "@any333",
        "creation_date": "2021-01-29",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "GeoHistory.mapsdata was found on the iOS 12.4 and 13.3.1 images in sample_data and "
                 "on none of abe_ios16, hickman_ios15, iphone11_ios17 and hc_ios18_7. Why is not "
                 "established, and a missing file is not evidence that Maps was not used. The Maps "
                 "Sync artifact reads another Apple Maps store, MapsSync_0.0.1. Timestamp is the "
                 "record's modificationDate; what event it marks is not established. On both images "
                 "every record with contents also stores a 20-byte contentsTimestamp, which is not "
                 "decoded or shown. Records with no contents value are not reported (2 of 16 on "
                 "ctf2020_ios12). The contents are decoded without a schema and the placeRequest "
                 "payloads with a type map written here: the field positions are "
                 "not sourced to vendor documentation and the column names are labels chosen here. "
                 "App, the search terms and the Lat and Lon pairs come from placeRequest payloads "
                 "embedded in 17 of the 21 records. App is the text at position 1.1 of the payload, "
                 "which has the shape of a bundle identifier on 16 of those 17 rows. Search Term 1 "
                 "(8.1.7.12.1) and Search Term 2 (8.1.7.10000) were filled on 10 of the 21 rows and "
                 "equal on all 10; the version before 2026-12-21 left them blank on 6 of those rows, "
                 "and Latitude and Longitude blank on all 11 of theirs. Whether either is the text as "
                 "typed is not established. Lat1, Lon1, Lat2 and Lon2 are the numbers at 8.1.4.1.5 to "
                 "8.1.4.1.8, and Lat3 and Lon3 those at 8.1.7.5.1.1 and 8.1.7.5.1.2. The names follow "
                 "the field order; no source says which value is a latitude and which a longitude. "
                 "What point or area they describe is not established, and they are not evidence of "
                 "where the device was. Location or Request Text holds contents fields 6.1 and 6.2 "
                 "joined with a comma (3 rows), or the text at 8.1.3 of the placeRequest payload (10 "
                 "rows), the position Maps Sync reports as Query (Sent). Place Text is the text at "
                 "8.1.10.3 of a list item. It was filled on 18 rows. Latitude and Longitude are the "
                 "numbers at 8.4.4.1.1 and 8.4.4.1.2 of the payload, filled on 11 rows and used for "
                 "the KML output; no source says which of the two is the latitude, and the KML output "
                 "plots the first as latitude. What they locate is not established, and they are not "
                 "evidence of where the device was. On 10 rows the record holds two entries, and one "
                 "row can describe two places. Place Text, Latitude and Longitude are then from the "
                 "first entry. The search terms, the 8.1.3 text and the Lat and Lon values are from "
                 "the second when it has them (4 rows). App is read from both and the second wins; the "
                 "two were equal on the 6 rows that have both. Second Entry Address is the text lines "
                 "at 1.2.6 of the second entry, joined with a comma (6 rows); address is a label "
                 "chosen here. Other values of the second entry, its own place text among them, are "
                 "shown only in Items. What either place is to the record is not established. Text at "
                 "8.2.1.201.2.2.1 and Text at 8.2.8.3 are empty on both images, and what they hold is "
                 "not established. Items is the text form of the decoded contents. When reading Place Text from the first of "
                 "two entries fails, Items holds only the second; that did not happen on "
                 "either image. The decoder guesses field types, so it is not the stored bytes. Search "
                 "terms have been documented in GeoHistory.mapsdata by published research. Reference: "
                 "Heather Barnhart, 'How the Grinch stole Apple Maps artifacts... or did he just hide "
                 "them?', "
                 "https://smarterforensics.com/2016/12/how-the-grinch-stole-apple-maps-artifacts-or-did-he-just-hide-them/",
        "paths": (
            '*/mobile/Containers/Data/Application/*/Library/Maps/GeoHistory.mapsdata',
            '*/GeoHistory.mapsdata',
        ),
        "output_types": "all",
        "artifact_icon": "search",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.apple.Maps | 14 rows",
            "hickman_ios13": "iOS 13.3.1 | com.apple.Maps | 7 rows",
        },
    }
}

from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
import base64
import binascii
import pprint
import struct
from datetime import datetime, timezone

from scripts.ilapfuncs import (
    artifact_processor,
    get_plist_file_content,
    logfunc
)


_DECODE_ERRORS = (DecodeError, binascii.Error, ValueError, IndexError, KeyError, TypeError, struct.error)


def get_nested_value(data, path):
    value = data
    for key in path:
        try:
            value = value[key]
        except (KeyError, IndexError, TypeError):
            return None
    return value


def longbase64proto(longstuff, longtypes):
    try:
        longstuff = longstuff.split('placeRequest=')[1]
        longstuff += '=' * (-len(longstuff) % 4)
        longstuff, _ = blackboxprotobuf.decode_message(base64.b64decode(longstuff), longtypes)
        return longstuff
    except _DECODE_ERRORS as ex:
        logfunc(f"Error decoding Apple Maps Search History protobuf: {ex}")
        return None


def shortbase64proto(shortstuff, shorttypes):
    try:
        shortstuff = shortstuff.split('=', 1)[1]
        shortstuff += '=' * (-len(shortstuff) % 4)
        shortstuff, _ = blackboxprotobuf.decode_message(base64.b64decode(shortstuff), shorttypes)
        return shortstuff
    except _DECODE_ERRORS as ex:
        logfunc(f"Error decoding Apple Maps Search History protobuf: {ex}")
        return None


def request_values(request, longtypes, shorttypes):
    """{name: value} of the fields a placeRequest payload holds. Each is read on its own, so one that
    is missing does not hide the others."""
    if not isinstance(request, bytes) or not request.startswith(b'pl'):
        return {}
    request = request.decode(errors='replace')
    longstuff = longbase64proto(request, longtypes)
    shortstuff = shortbase64proto(request, shorttypes)
    found = {
        'app': get_nested_value(longstuff, ('1', '1')),
        'location': get_nested_value(longstuff, ('8', '1', '3')),
        'usersearch1': get_nested_value(longstuff, ('8', '1', '7', '12', '1')),
        'usersearch2': get_nested_value(longstuff, ('8', '1', '7', '10000')),
        'geo1': get_nested_value(longstuff, ('8', '1', '4', '1', '5')),
        'geo2': get_nested_value(longstuff, ('8', '1', '4', '1', '6')),
        'geo3': get_nested_value(longstuff, ('8', '1', '4', '1', '7')),
        'geo4': get_nested_value(longstuff, ('8', '1', '4', '1', '8')),
        'geo5': get_nested_value(longstuff, ('8', '1', '7', '5', '1', '1')),
        'geo6': get_nested_value(longstuff, ('8', '1', '7', '5', '1', '2')),
        'shortlat': get_nested_value(shortstuff, ('8', '4', '4', '1', '1')),
        'shortlon': get_nested_value(shortstuff, ('8', '4', '4', '1', '2')),
    }
    return {name: value.decode(errors='replace') if isinstance(value, bytes) else value
            for name, value in found.items() if isinstance(value, (bytes, int, float))}


@artifact_processor
def get_appleMapsSearchHistory(context):
    data_list = []
    source_files = set()

    shorttypes = {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}, '7': {'type': 'int', 'name': ''}, '8': {'type': 'message', 'message_typedef': {'4': {'type': 'message', 'message_typedef': {'3': {'type': 'int', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'double', 'name': ''}, '2': {'type': 'double', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}

    longtypes = {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}, '7': {'type': 'int', 'name': ''}, '8': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'3': {'type': 'bytes', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'5': {'type': 'double', 'name': ''}, '6': {'type': 'double', 'name': ''}, '7': {'type': 'double', 'name': ''}, '8': {'type': 'double', 'name': ''}}, 'name': ''}, '3': {'type': 'int', 'name': ''}}, 'name': ''}, '7': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}, '3': {'type': 'int', 'name': ''}, '5': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'double', 'name': ''}, '2': {'type': 'double', 'name': ''}}, 'name': ''}, '2': {'type': 'int', 'name': ''}, '3': {'type': 'int', 'name': ''}}, 'name': ''}, '12': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}, '15': {'type': 'int', 'name': ''}, '16': {'type': 'message', 'message_typedef': {'1': {'type': 'fixed32', 'name': ''}}, 'name': ''}, '10000': {'type': 'bytes', 'name': ''}, '10001': {'type': 'int', 'name': ''}, '10011': {'type': 'message', 'message_typedef': {'1': {'type': 'double', 'name': ''}, '2': {'type': 'double', 'name': ''}, '6': {'type': 'bytes', 'name': ''}}, 'name': ''}, '10019': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}

    for file_found in context.get_files_found():
        file_found = str(file_found)
        
        plist_content = get_plist_file_content(file_found)
        
        if not plist_content or not isinstance(plist_content, dict):
            continue
            
        b = None  # Initialize to avoid undefined variable warning
        for _, b in plist_content.items():
            pass
        
        if not b or not isinstance(b, dict):
            continue

        source_files.add(file_found)

        for _, d in b.items():
            if isinstance(d, str):
                pass
            if isinstance(d, dict): #records
                for e, f in d.items():
                    guid = e
                    pname = location = usersearchnotinproto = items = currentlocation = ''
                    request = {}
                    if not f or not isinstance(f, dict):
                        continue
                    modificationdate = f.get('modificationDate', '')
                    if isinstance(modificationdate, datetime) and modificationdate.tzinfo is None:
                        modificationdate = modificationdate.replace(tzinfo=timezone.utc)
                    for g, h in f.items():
                        if g == 'contents':
                            try:
                                protostuff, _ = blackboxprotobuf.decode_message(h)
                            except _DECODE_ERRORS as ex:
                                logfunc(f'Apple Maps Search History: could not decode record '
                                        f'{guid} in {file_found}: {ex}')
                                continue
                            #pp.pprint(protostuff)
                            items = (protostuff)
                            if protostuff.get('7'):
                                try:
                                    for look in (protostuff.get('7')['1']['1'][0]['2']['1']['4']):
                                        if look.get('8'):
                                            data = (look['8'].get('1'))
                                            if data is not None:
                                                pname = data['10']['3'].decode(errors='replace')
                                except (KeyError, IndexError, AttributeError, TypeError):
                                    #yelp like stuff
                                    pp = pprint.PrettyPrinter(indent = 0)
                                    second = get_nested_value(protostuff, ('7', '1', '1', 1))
                                    if isinstance(second, dict):
                                        items = pp.pformat(second)
                                    
                                            
                            if protostuff.get('6'):
                                try:
                                    location = protostuff['6']['1'].decode()
                                    location = location + ', ' + protostuff['6']['2'].decode() #GPs after it?
                                except (KeyError, AttributeError, TypeError, UnicodeDecodeError):
                                    pass
                            if protostuff.get('8'):
                                usersearch = get_nested_value(
                                    protostuff, ('8', '2', '1', '201', '2', '2', '1')
                                )
                                if isinstance(usersearch, bytes):
                                    usersearchnotinproto = usersearch.decode(errors='replace')
                                entries = get_nested_value(protostuff, ('8', '2', '1', '4'))
                                if isinstance(entries, dict):
                                    entries = [entries]
                                if not isinstance(entries, list):
                                    entries = []
                                    currentlocation_value = get_nested_value(protostuff, ('8', '2', '8', '3'))
                                    if isinstance(currentlocation_value, bytes):
                                        currentlocation = currentlocation_value.decode(errors='replace')
                                for mira in entries:
                                    place_text = get_nested_value(mira, ('8', '1', '10', '3'))
                                    if isinstance(place_text, bytes):
                                        pname = place_text.decode(errors='replace')
                                    request.update(request_values(get_nested_value(mira, ('11', '2')), longtypes, shorttypes))

                            # A field 7 record holds two entries. Place text and Latitude/Longitude are kept
                            # to the first one, so a row does not pair one entry's place with the other's.
                            for index in (0, 1):
                                entries = get_nested_value(protostuff, ('7', '1', '1', index, '2', '1', '4'))
                                for mira in entries if isinstance(entries, list) else [entries]:
                                    values = request_values(get_nested_value(mira, ('11', '2')), longtypes, shorttypes)
                                    if index == 1:
                                        values.pop('shortlat', None)
                                        values.pop('shortlon', None)
                                    request.update(values)
                            lines = get_nested_value(protostuff, ('7', '1', '1', 1, '1', '2', '6'))
                            shortadd = ', '.join(line.decode(errors='replace')
                                                 for line in (lines if isinstance(lines, list) else [lines])
                                                 if isinstance(line, bytes))

                            data_list.append((
                                modificationdate, request.get('app', ''), request.get('location', location),
                                shortadd, pname, request.get('shortlat', ''), request.get('shortlon', ''),
                                usersearchnotinproto,
                                *(request.get(name, '') for name in (
                                    'usersearch1', 'usersearch2', 'geo1', 'geo2', 'geo3', 'geo4', 'geo5', 'geo6')),
                                guid, currentlocation, str(items), context.get_relative_path(file_found)
                            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'App', 'Location or Request Text', 'Second Entry Address', 'Place Text',
        'Latitude', 'Longitude', 'Text at 8.2.1.201.2.2.1', 'Search Term 1',
        'Search Term 2', 'Lat1', 'Lon1', 'Lat2', 'Lon2', 'Lat3', 'Lon3',
        'Record GUID', 'Text at 8.2.8.3', 'Items', 'Source File'
    )

    return data_headers, data_list, '\n'.join(sorted(source_files))
