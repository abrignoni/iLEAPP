__artifacts_v2__ = {
    "biomeLocationHashedCoordinates": {
        "name": "Biome - Location Hashed Coordinates",
        "description": "Records of the Location.HashedCoordinates biome stream: three hash values of "
                       "the device's location, named for 300 meters, 2500 meters and 156 kilometers, "
                       "with ranges for speed, altitude and distance from home. No coordinates are "
                       "stored. On the tested images, records with the same hash that could be "
                       "paired with a location fix were within the distances given in the notes.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "One row per written record that decodes. A record that does not decode is "
                 "named in the run log and not listed. SEGB Timestamp is the time the SEGB file "
                 "stores with the record. Field names and range names are those of the "
                 "BMLocationHashedCoordinates class in BiomeLibrary.framework on macOS 27.2.1 "
                 "(26B131), listed in admin/data/biome_framework_reference.json; no iOS copy of "
                 "the class was read. The hashes are fields 1 (locationHashAt300Meters), 2 "
                 "(locationHashAt2500Meters) and 3 (locationHashAt156Kilometers), read as signed "
                 "64-bit numbers. The LocationHashedCoordinatesMatView tables store the same "
                 "values. How they are computed is not established, and this module does not "
                 "derive coordinates from them. What a hash can be used for was measured on the "
                 "20 images in sample_data with rows, by pairing 20,633 of their 48,836 records "
                 "with the nearest location fix that routined Cache.sqlite stored within 2 "
                 "seconds. Same hash: where that fix had an accuracy of 50 meters or better, two "
                 "records of one image with the same 300 m hash were at most 0.57 km apart, with "
                 "the same 2500 m hash 4.3 km and with the same 156 km hash 168 km. With less "
                 "accurate fixes included the 300 m figure was 2.7 km. The nearest fix was "
                 "chosen before its accuracy was looked at: on otto_ios17, dropping inaccurate "
                 "fixes first pairs some records with a fix from another moment and gives a "
                 "larger distance. The same hashes also appear on days with no routined fix: "
                 "iphone11_ios17 has records on 29 UTC days and paired fixes on 8. The distance "
                 "could not be measured for records on those days. Different hash, no "
                 "conclusion: records paired with fixes less than 20 meters apart can carry "
                 "different 300 m hashes. On otto_ios17 more than a quarter of such pairs did, "
                 "and on iphone11_ios17 fewer than 1 in 100. A hash from one phone may not "
                 "appear on another phone in the same area: dexter_ios18 and "
                 "wilkerson_iphone16_ios26 have fixes in the same areas and no hash in common. "
                 "hc_ios18_7 and hc_ios26 share values, and so do felix23_ios16 and felix_ios17; "
                 "whether each pair is one device or one account was not checked. Speed Range "
                 "(field 9) and Altitude Range (field 10) show the range name and the stored "
                 "number. The class gives no units. On the paired records the ranges agree with "
                 "the speed in meters per second on 12,018 of 12,020 and the altitude in meters "
                 "on 20,468 of 20,475; altitude numbers above 5 were not on a paired record. "
                 "Speed Unknown (0) goes with a negative stored speed on 8,604 of 8,613. "
                 "Distance From Home Range (field 11) was compared with the paired fixes of 50 "
                 "meters or better on hc_ios17_2, iphone11_ios17, iphone14plus_ios18_mvs2025 and "
                 "otto_ios17, the images with three or more such records in ZeroToFifty (1). "
                 "Distances were taken from the median position of those records. Read as "
                 "meters, the range held the distance on 227 of 232 records in ranges 2 to 8 and "
                 "on 3,261 of 3,645 in FiveThousandPlus (9). The other 384 are all on otto_ios17 "
                 "and earlier than its first paired record in ranges 1 to 8. This is consistent "
                 "with the phone measuring from another place before then. That was not checked. "
                 "Whether the place is the owner's home was not checked. Unknown (0) gives no "
                 "distance: such records were both within 200 meters of that place and more than "
                 "300 km from it. The field is blank on records without the field, which is "
                 "every record of the four iOS 16 images with rows and 521 on hc_ios17_2. "
                 "Distance From Work, Gym or School Range (fields 12, 13 and 14) shows a place "
                 "only when its number is not 0, and is blank on every row of the tested images. "
                 "Floor (field 8) is the stored number read as signed, and is blank on most "
                 "rows. Fields 4 to 7, exact distances by name, were on no record. On a phone "
                 "without this stream, the LocationHashedCoordinatesMatView tables of "
                 "ApplePay.Security.Features.sqlite3 are a second place to look; no artifact "
                 "reads them. On the 16 images in sample_data with both, they held the first "
                 "record of each UTC day and group of three hashes, with the number of records "
                 "in the group, and no record the stream did not have. CRC Passed says whether "
                 "the record's data matched the checksum the SEGB file stores for it, and held "
                 "True on every row of the tested images. A record that fails the check but "
                 "still decodes is listed and shows False: its data may have been overwritten, "
                 "so its values may not be what was written. Entries whose state is not Written "
                 "are counted in the run log and not listed. On the tested images all of them "
                 "were marked deleted and their data was all zeros. The tombstone folder is not "
                 "read, and it can hold written records. Offset is the reader's record offset: "
                 "the start of the data in SEGB version 1 files and of the 8-byte entry header "
                 "in version 2 files.",
        "paths": ('*/streams/*/Location.HashedCoordinates/local/*',),
        "output_types": "standard",
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 11918 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 750 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 103 rows",
            "dexter_ios18": "iOS 18.3.2 | 2586 rows",
            "falken_ios26": "iOS 26.2.1 | 331 rows",
            "felix23_ios16": "iOS 16.5 | 1169 rows",
            "felix_ios17": "iOS 17.6.1 | 3044 rows",
            "fsfull002_ios17": "iOS 17.1 | 26 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3247 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3224 rows",
            "hc_ios26": "iOS 26.5.2 | 10 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1824 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 934 rows",
            "iphone11_ios17": "iOS 17.3 | 11711 rows",
            "iphone12_ios18": "iOS 18.7 | 128 rows",
            "iphone14plus_ios18": "iOS 18.0 | 23 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 131 rows",
            "magnet_ios16": "iOS 16.1.1 | 1442 rows",
            "otto_ios17": "iOS 17.5.1 | 3136 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 3099 rows",
        },
    }
}


import os
import struct
from datetime import timezone

from google.protobuf.message import DecodeError
from scripts import blackboxprotobuf
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError, IndexError)
_TYPEDEF = {str(field): {'type': 'int', 'name': ''} for field in (1, 2, 3, *range(8, 15))}
# Bucket names of BMLocationHashedCoordinates in BiomeLibrary.framework, macOS 27.2.1 (26B131).
_SPEED = dict(enumerate((
    'Unknown', 'ZeroToTwo', 'TwoToFour', 'FourToSix', 'SixToEight', 'EightToTen', 'TenToTwelve',
    'TwelveToSixteen', 'SixteenToTwenty', 'TwentyToTwentyFour', 'TwentyFourPlus')))
_ALTITUDE = dict(enumerate((
    'Unknown', 'ZeroToHundred', 'HundredToTwoHundred', 'TwoHundredToFiveHundred',
    'FiveHundredToOneThousand', 'OneThousandToTwoThousand', 'TwoThousandToThreeThousand',
    'ThreeThousandToFourThousand', 'FourThousandToFiveThousand', 'FiveThousandPlus')))
_DISTANCE = dict(enumerate((
    'Unknown', 'ZeroToFifty', 'FiftyToTwoHundred', 'TwoHundredToFiveHundred',
    'FiveHundredToOneThousand', 'OneThousandToTwoThousand', 'TwoThousandToThreeThousand',
    'ThreeThousandToFourThousand', 'FourThousandToFiveThousand', 'FiveThousandPlus')))
_OTHER_PLACES = (('12', 'Work'), ('13', 'Gym'), ('14', 'School'))


def _bucket(names, value):
    '''The framework's name with the stored number, or '' when the field is absent.'''
    if value is None:
        return ''
    return f'{names.get(value, "Unknown value")} ({value})'


def _hash(value):
    '''A hash as text: the numbers are too large for a viewer that rounds to 53 bits.'''
    return '' if value is None else str(value)


def _row(record, filename):
    try:
        message, _ = blackboxprotobuf.decode_message(record.data, _TYPEDEF)
        if any(isinstance(value, list) for value in message.values()):
            raise ValueError('a field is stored more than once')
    except _DECODE_ERRORS as error:
        logfunc(f'Location Hashed Coordinates: could not decode record at offset '
                f'{record.data_start_offset} in {filename}: {error}')
        return None
    return (
        record.timestamp1.replace(tzinfo=timezone.utc),
        _hash(message.get('1')),
        _hash(message.get('2')),
        _hash(message.get('3')),
        _bucket(_SPEED, message.get('9')),
        _bucket(_ALTITUDE, message.get('10')),
        _bucket(_DISTANCE, message.get('11')),
        ', '.join(f'{place}: {_bucket(_DISTANCE, message[field])}'
                  for field, place in _OTHER_PLACES if message.get(field)),
        message.get('8', ''),
        str(record.crc_passed),
        filename,
        record.data_start_offset,
    )


@artifact_processor
def biomeLocationHashedCoordinates(context):
    data_list, source_dirs = [], set()
    not_written = 0
    for found in sorted(str(found) for found in context.get_files_found()):
        filename = os.path.basename(found)
        if (filename.startswith('.') or not os.path.isfile(found)
                or 'tombstone' in context.get_relative_path(found)):
            continue
        source_dirs.add(os.path.dirname(found))
        try:
            for record in read_segb_file(found):
                if record.state != EntryState.Written:
                    not_written += 1
                    continue
                row = _row(record, filename)
                if row:
                    data_list.append(row)
        except (OSError, ValueError, OverflowError, struct.error) as error:
            logfunc(f'Location Hashed Coordinates: could not finish reading {filename}: {error}')
    if not_written:
        logfunc(f'Location Hashed Coordinates: {not_written} record(s) in a state other than Written '
                'are not listed')
    data_headers = (
        ('SEGB Timestamp', 'datetime'), 'Location Hash (300 m)', 'Location Hash (2500 m)',
        'Location Hash (156 km)', 'Speed Range', 'Altitude Range', 'Distance From Home Range',
        'Distance From Work, Gym or School Range', 'Floor', 'CRC Passed',
        'Filename', 'Offset')
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
