__artifacts_v2__ = {
    "appleMapsApplication": {
        "name": "Apple Maps Last Activity Camera",
        "description": "Reads the __internal__LastActivityCamera value from com.apple.Maps.plist "
                       "and reports the first two fields of its protobuf as Latitude and Longitude.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-08-03",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Reading protobuf fields 1 and 2 as latitude and longitude rests on the key name and "
                 "on values that fall in coordinate range on ctf2020_ios12 and fsfull002_ios17. "
                 "The module cites no Apple source for the value, so that meaning is not established. Fields 3 to "
                 "5 are decoded and not reported. No time is read, so the row does not show when the "
                 "value was written. Only the first com.apple.Maps.plist the paths match is read. "
                 "An empty result means the plist was not found or could not be read, the key was "
                 "absent or empty, or the value did not decode; it does not show that Maps was not "
                 "used. Rows were recovered on images running iOS 12.4, 13.3.1 and 17.1, one row "
                 "each. The 11 other images listed in sample_data (iOS 14.3 to 18.7.8) gave no "
                 "row.",
        "paths": ('*/Data/Application/*/Library/Preferences/com.apple.Maps.plist'),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.apple.Maps | 1 row",
            "dexter_ios18": "iOS 18.3.2 | com.apple.Maps | 0 rows",
            "felix_ios17": "iOS 17.6.1 | com.apple.Maps | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.Maps | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | com.apple.Maps | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.apple.Maps | 0 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.Maps | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.Maps | 0 rows",
            "abe_ios16": "iOS 16.5 | com.apple.Maps | 0 rows",
            "felix23_ios16": "iOS 16.5 | com.apple.Maps | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | com.apple.Maps | 1 row",
            "hickman_ios14": "iOS 14.3 | com.apple.Maps | 0 rows",
            "jess_ios15": "iOS 15.0.2 | com.apple.Maps | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.apple.Maps | 0 rows",
        }
    }
}


from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ilapfuncs import artifact_processor, get_file_path, get_plist_file_content, logfunc

_DECODE_ERRORS = (DecodeError, KeyError, ValueError, TypeError,
                  IndexError)

@artifact_processor
def appleMapsApplication(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.Maps.plist")
    data_list = []
    
    plist = get_plist_file_content(source_path)
    
    # Check if plist is valid before processing
    if not plist or not isinstance(plist, dict):
        return (), [], source_path
    
    types = {'1': {'type': 'double', 'name': 'Latitude'},
            '2': {'type': 'double', 'name': 'Longitude'}, 
            '3': {'type': 'double', 'name': ''}, 
            '4': {'type': 'fixed64', 'name': ''}, 
            '5': {'type': 'double', 'name': ''}
            }    
    
    protobuf = plist.get('__internal__LastActivityCamera', None)
    if protobuf:
        try:
            internal_plist, _ = blackboxprotobuf.decode_message(protobuf,types)
            latitude = (internal_plist['Latitude'])
            longitude = (internal_plist['Longitude'])
            data_list.append((latitude, longitude))
        except _DECODE_ERRORS as ex:
            logfunc(f'Apple Maps Last Activity Camera: could not decode '
                    f'__internal__LastActivityCamera: {ex}')
                            
    data_headers = ('Latitude','Longitude')
    return data_headers, data_list, source_path    
