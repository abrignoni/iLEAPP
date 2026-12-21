__artifacts_v2__ = {
    "get_appleMapsSearchHistory": {
        "name": "Apple Maps - GeoHistory Records",
        "description": "Records stored under MSPHistory in GeoHistory.mapsdata, one row per record that "
                       "has a contents value, with its modificationDate. Not every record carries a "
                       "search term.",
        "author": "@any333",
        "creation_date": "2021-01-29",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "GeoHistory.mapsdata was found on the iOS 12.4 and 13.3.1 images in sample_data and on "
                 "none of abe_ios16, hickman_ios15, iphone11_ios17 and hc_ios18_7. Why is not "
                 "established, and a missing file is not evidence that Maps was not used. The Maps "
                 "Sync artifact reads another Apple Maps store, MapsSync_0.0.1. "
                 "Timestamp is the record's modificationDate; what event it marks is not established. "
                 "Each record also stores a 20-byte contentsTimestamp, which is not decoded or shown. "
                 "Records with no contents value are not reported (2 of 16 on ctf2020_ios12). "
                 "The contents are decoded without a schema: the field positions are not sourced to "
                 "vendor documentation and the column names are labels chosen here. "
                 "App, the search terms and the Lat and Lon pairs come from a placeRequest "
                 "payload embedded in some records. App is the text at its position 1.1, "
                 "which has the shape of a bundle identifier. Search Term 1 (8.1.7.12.1) and Search "
                 "Term 2 (8.1.7.10000) were filled on 4 of the 21 rows and equal on all 4; whether "
                 "either is the text as typed is not established. Lat1, Lon1, Lat2 and Lon2 are the "
                 "numbers at 8.1.4.1.5 to 8.1.4.1.8, and Lat3 and Lon3 those at 8.1.7.5.1.1 and "
                 "8.1.7.5.1.2. What point or area they describe is not established, and they are not "
                 "evidence of where the device was. "
                 "Location or Request Text holds contents fields 6.1 and 6.2 joined with a comma (3 "
                 "rows), or the text at 8.1.3 of the placeRequest payload (4 rows), the position Maps "
                 "Sync reports as Query (Sent). Place Text is the text at 8.1.10.3 of a list item. On "
                 "the 10 rows that have it, it belongs to the first of the two entries the record "
                 "holds, and the second entry is shown only in Items; whether it is a place the user "
                 "chose is not established. "
                 "Short Address, Latitude, Longitude, Text at 8.2.1.201.2.2.1 and Current Location are "
                 "empty on both images, so their labels have not been checked against any data; "
                 "Current Location would not by itself show the device's position. "
                 "Items is the text form of the decoded contents, or of part of them on some records. "
                 "The decoder guesses field types, so it is not the stored bytes. "
                 "Search terms have been documented in GeoHistory.mapsdata by published research. "
                 "Reference: Heather Barnhart, 'How the Grinch stole Apple Maps artifacts... or "
                 "did he just hide them?', "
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
from datetime import datetime, timezone

from scripts.ilapfuncs import (
    artifact_processor,
    get_plist_file_content,
    logfunc
)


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
        longstuff, _ = blackboxprotobuf.decode_message(base64.b64decode(longstuff), longtypes)
        return longstuff
    except (DecodeError, binascii.Error, ValueError, IndexError) as ex:
        logfunc(f"Error decoding Apple Maps Search History protobuf: {ex}")
        return None


def shortbase64proto(shortstuff, shorttypes):
    try:
        shortstuff = shortstuff.split('=', 1)[1]
        shortstuff += '=' * (-len(shortstuff) % 4)
        shortstuff, _ = blackboxprotobuf.decode_message(base64.b64decode(shortstuff), shorttypes)
        return shortstuff
    except (DecodeError, binascii.Error, ValueError) as ex:
        logfunc(f"Error decoding Apple Maps Search History protobuf: {ex}")
        return None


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
                    shortadd = pname = app = location = geo1 = geo2 = geo3 = geo4 = geo5 = geo6 = usersearch1 = usersearch2 = shortlat = shortlon = usersearchnotinproto = items = currentlocation = ''
                    if not f or not isinstance(f, dict):
                        continue
                    for g, h in f.items():
                        
                        if g == 'modificationDate':
                            modificationdate = (h.replace(tzinfo=timezone.utc)
                                                if isinstance(h, datetime) and h.tzinfo is None else h)
                        if g == 'contents':
                            try:
                                protostuff, _ = blackboxprotobuf.decode_message(h)
                            except (DecodeError, ValueError, TypeError) as ex:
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
                                                pname = (data['10']['3'].decode())
                                except (KeyError, IndexError, AttributeError, TypeError):
                                    #yelp like stuff
                                    pp = pprint.PrettyPrinter(indent = 0)
                                    items = pp.pformat(protostuff.get('7')['1']['1'][1])
                                    
                                            
                            if protostuff.get('6'):
                                try:
                                    location = protostuff['6']['1'].decode()
                                    location = location + ', ' + protostuff['6']['2'].decode() #GPs after it?
                                except (KeyError, AttributeError, UnicodeDecodeError):
                                    pass
                            try:    
                                if protostuff.get('8'):
                                    usersearch = get_nested_value(
                                        protostuff, ('8', '2', '1', '201', '2', '2', '1')
                                    )
                                    if usersearch:
                                        usersearchnotinproto = usersearch.decode()
                            except (KeyError, AttributeError, UnicodeDecodeError):
                                #pass
                                try:
                                    for mira in (protostuff['8']['2']['1']['4']):
                                        #print(mira)
                                        if mira.get('11'):
                                            if mira['11']['2'].startswith(b'pl'):
                                                try:
                                                    longstuff = longbase64proto(mira['11']['2'].decode(), longtypes)
                                                    app = longstuff['1']['1'].decode()
                                                    location = longstuff['8']['1']['3'].decode()
                                                    geo1 = longstuff['8']['1']['4']['1']['5']
                                                    geo2 = longstuff['8']['1']['4']['1']['6']
                                                    geo3 = longstuff['8']['1']['4']['1']['7']
                                                    geo4 = longstuff['8']['1']['4']['1']['8']
                                                    usersearch1 = longstuff['8']['1']['7']['12']['1'].decode()
                                                    usersearch2 = longstuff['8']['1']['7']['10000'].decode()
                                                    geo5 = longstuff['8']['1']['7']['5']['1']['1']
                                                    geo6 = longstuff['8']['1']['7']['5']['1']['2']
                                                except (KeyError, AttributeError, UnicodeDecodeError, TypeError):
                                                    pass
                                                    
                                                try: 
                                                    
                                                    shortstuff = shortbase64proto(mira['11']['2'].decode(), shorttypes)
                                                    
                                                    if shortstuff:
                                                        shortlat = (shortstuff['8']['4']['4']['1']['1'])
                                                        shortlon = (shortstuff['8']['4']['4']['1']['2'])
                                                    
                                                    
                                                except (KeyError, AttributeError, UnicodeDecodeError, TypeError):
                                                    pass
                                                
                                                if mira.get('8'):
                                                    pname = (mira.get('8')['1']['10']['3'].decode())
                                except (KeyError, AttributeError, UnicodeDecodeError, TypeError):
                                    currentlocation_value = get_nested_value(protostuff, ('8', '2', '8', '3'))
                                    if currentlocation_value:
                                        currentlocation = currentlocation_value.decode()
                                    
                            try: 
                                if protostuff.get('7'):
                                    shortstuff = shortbase64proto(protostuff.get('7')['1']['1'][0]['2']['1']['4'][8]['11']['2'].decode(), shorttypes)
                                    if shortstuff:
                                        app = shortstuff['1']['1'].decode()
                                        location = (shortstuff['8']['1']['3'].decode())
                                        shortlat = (shortstuff['8']['4']['4']['1']['1'])
                                        shortlon = (shortstuff['8']['4']['4']['1']['2'])
                                    
                                    if (protostuff.get('7')['1']['1'][1]['1'].get('2')):
                                        
                                        #pp.pprint(protostuff.get('7')['1']['1'][1]['1'].get('2')['4']) #address
                                        pname = (protostuff.get('7')['1']['1'][1]['1'].get('2')['5'].decode()) #place name
                                        shortadd = ''
                                        for parts in (protostuff.get('7')['1']['1'][1]['1'].get('2')['6']):
                                            shortadd = shortadd  + parts.decode() + ', '
                                        shortadd = (shortadd[:-2])
                            except (KeyError, IndexError, AttributeError, UnicodeDecodeError, TypeError):
                                #pass
                                
                                
                                # counter = 0
                                # for masa in protostuff.get('7')['1']['1'][1]['2']['1']['4']:
                                #     print(counter)
                                #     print(masa)
                                #     counter = counter + 1
                                
                                try:
                                    for mira in (protostuff.get('7')['1']['1'][1]['2']['1']['4']):
                                        #print(mira)
                                        if mira.get('11'):
                                            if mira['11']['2'].startswith(b'pl'):
                                                try:
                                                    longstuff = longbase64proto(mira['11']['2'].decode(), longtypes)
                                                    app = longstuff['1']['1'].decode()
                                                    location = longstuff['8']['1']['3'].decode()
                                                    geo1 = longstuff['8']['1']['4']['1']['5']
                                                    geo2 = longstuff['8']['1']['4']['1']['6']
                                                    geo3 = longstuff['8']['1']['4']['1']['7']
                                                    geo4 = longstuff['8']['1']['4']['1']['8']
                                                    usersearch1 = longstuff['8']['1']['7']['12']['1'].decode()
                                                    usersearch2 = longstuff['8']['1']['7']['10000'].decode()
                                                    geo5 = longstuff['8']['1']['7']['5']['1']['1']
                                                    geo6 = longstuff['8']['1']['7']['5']['1']['2']
                                                except (KeyError, AttributeError, UnicodeDecodeError, TypeError):
                                                    pass
                                except (KeyError, IndexError, AttributeError, TypeError):
                                    pp = pprint.PrettyPrinter(indent = 0)
                                    items = pp.pformat(protostuff['7']['1']['1'][0]['2']['1']['4'])
                                    
                            data_list.append((
                                modificationdate, app, location, shortadd, pname, shortlat,
                                shortlon, usersearchnotinproto, usersearch1, usersearch2,
                                geo1, geo2, geo3, geo4, geo5, geo6, guid,
                                currentlocation, str(items), context.get_relative_path(file_found)
                            ))
                            modificationdate = app = location = shortadd = pname = shortlat = shortlon = usersearch1 = usersearch2 = geo1 = geo2 = geo3 = geo4 = geo5 = geo6 = guid = items = currentlocation = '' 
    
    data_headers = (
        ('Timestamp', 'datetime'), 'App', 'Location or Request Text', 'Short Address', 'Place Text',
        'Latitude', 'Longitude', 'Text at 8.2.1.201.2.2.1', 'Search Term 1',
        'Search Term 2', 'Lat1', 'Lon1', 'Lat2', 'Lon2', 'Lat3', 'Lon3',
        'Record GUID', 'Current Location', 'Items', 'Source File'
    )

    return data_headers, data_list, '\n'.join(sorted(source_files))
