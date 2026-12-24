__artifacts_v2__ = {
    "photosDbexif": {
        "name": "Photos.sqlite EXIF Analysis",
        "description": "Correlates Photos.sqlite asset records with on-disk file EXIF to surface "
                       "timestamp and coordinate mismatches between the library database, cached EXIF, "
                       "and the media file.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are limited to ZKIND = 0 where the column exists (labelled '0-Photo-0' in "
                 "Scott Koenig's query, "
                 "https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/iOS15/Previous_Queries/iOS15_LPL_Phsql_Locations.txt#L257-L260) "
                 "and to file names ending in HEIC, HEIF, JPG, JPEG or PNG. Only assets with a "
                 "matching on-disk image file and at least one EXIF tag in the main image IFD are output. "
                 "The EXIF reader is chosen by the file's content, not its name: a file whose bytes at offsets 4 to 7 are "
                 "ftyp is read with heicreader, and any other file with Pillow. On iphone11_ios17, 2 files "
                 "named .HEIC held JPEG content and are read with Pillow. The number of assets "
                 "skipped for each reason is written to the run log, not to the table. Search "
                 "patterns cover files in DCIM and PhotoCloudSharingData whose names end in .HEIC, "
                 ".HEIF, .JPG, .JPEG or .PNG in any ASCII letter case. Original contribution "
                 "credited to @abrignoni. Bundle Creator reads ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID "
                 "and Imported by Bundle ID reads ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER; "
                 "whichever column a library lacks is reported empty (on jess_ios15, Bundle Creator is "
                 "empty because ZCREATORBUNDLEID is absent, and 1 of 12 rows carries a value in Imported "
                 "by Bundle ID). DB Created is ZDATECREATED and DB Modified is "
                 "ZMODIFICATIONDATE from the asset table, read as seconds from 2001-01-01 and "
                 "shown in UTC. What event sets each value is not established here; ZADDEDDATE is "
                 "not read. File DateTime is EXIF tag 306 from the main image IFD and File DateTimeOriginal "
                 "is tag 36867 from the Exif sub-IFD of the media file; Cache DateTime is ZEXIFTIMESTAMPSTRING from Photos.sqlite. "
                 "On iphone11_ios17 and felix_ios17 none of the three strings contains a time zone, which is what (no zone recorded) in the heading of Cache DateTime "
                 "means, and they are reported as stored. The file may record an offset separately. "
                 "File Offset Time and File Offset Time Original are EXIF tags 36880 and 36881 as stored, which "
                 "Exiv2 describes as the difference from UTC, daylight saving included, of DateTime and "
                 "DateTimeOriginal "
                 "(https://github.com/Exiv2/exiv2/blob/bb47d8c1adac89806402a87312189f1d43243b85/src/tags_int.cpp#L1871-L1876). "
                 "They are blank when the file has no such tag. Tag 36882 is not read. The comparisons use wall-clock "
                 "readings and do not use these offsets. DB Modify Lag is the interval "
                 "from DB Created to DB Modified; its cause is not established. DB Modify Drift is "
                 "Yes when DB Modify Lag is more than 5 minutes. DB Latitude and DB Longitude are "
                 "ZLATITUDE and ZLONGITUDE as stored, including a stored -180; what a stored -180 "
                 "means is not established here. When the stored latitude is outside -90 to 90 the "
                 "pair cannot be a position, and Coordinate Mismatch treats it as no database "
                 "coordinates. Scott Koenig's published queries "
                 "print a stored latitude or longitude of -180.0 as the text -180.0 and give it no "
                 "stated meaning (iOS15_LPL_Phsql_Locations.txt lines 148 to 151, "
                 "https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/iOS15/Previous_Queries/iOS15_LPL_Phsql_Locations.txt#L148-L151). "
                 "DB Horizontal Accuracy is ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY as stored; its unit, and "
                 "what a stored -1 means, are not established here. "
                 "Latitude/Longitude are file EXIF GPS for KML output. File GPS Positioning Error is EXIF GPS tag "
                 "31, which Exiv2 describes as the horizontal positioning error in meters "
                 "(https://github.com/Exiv2/exiv2/blob/bb47d8c1adac89806402a87312189f1d43243b85/src/tags_int.cpp#L2424-L2425), "
                 "and is blank when the file has no such tag or its value does not read as a number. File vs DB Delta is the "
                 "file time minus DB Created, where the file time is DateTimeOriginal when present "
                 "and DateTime otherwise. File vs DB Mismatch is No when that difference, within 2 "
                 "seconds, is a multiple of 15 minutes and no more than 14 hours, and Yes "
                 "otherwise; it does not test whether the difference is the offset of any "
                 "particular time zone. File vs Cache Mismatch is Yes when the file time and Cache "
                 "DateTime differ by more than 2 seconds. Coordinate Mismatch is Yes when only one "
                 "side has coordinates or they differ by more than one part in a million. The lag, "
                 "delta, drift and time mismatch cells are blank when either of the two times "
                 "compared is missing or does not parse. Mismatch flags are investigative leads, "
                 "not conclusions.",
        "paths": (
            '*Media/PhotoData/Photos.sqlite*',
            '*Media/DCIM/*/*.[Hh][Ee][Ii][Cc]',
            '*Media/DCIM/*/*.[Hh][Ee][Ii][Ff]',
            '*Media/DCIM/*/*.[Jj][Pp][Gg]',
            '*Media/DCIM/*/*.[Jj][Pp][Ee][Gg]',
            '*Media/DCIM/*/*.[Pp][Nn][Gg]',
            '*Media/PhotoData/PhotoCloudSharingData/*/*/*/*.[Hh][Ee][Ii][Cc]',
            '*Media/PhotoData/PhotoCloudSharingData/*/*/*/*.[Hh][Ee][Ii][Ff]',
            '*Media/PhotoData/PhotoCloudSharingData/*/*/*/*.[Jj][Pp][Gg]',
            '*Media/PhotoData/PhotoCloudSharingData/*/*/*/*.[Jj][Pp][Ee][Gg]',
            '*Media/PhotoData/PhotoCloudSharingData/*/*/*/*.[Pp][Nn][Gg]',
        ),
        "output_types": "all",
        "artifact_icon": "photo",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | co.visualsupply.cam | 348 rows",
            "dexter_ios18": "iOS 18.3.2 | 337 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 25 rows",
            "iphone11_ios17": "iOS 17.3 | 271 rows",
            "iphone12_ios18": "iOS 18.7 | 4086 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 450 rows",
            "abe_ios16": "iOS 16.5 | 1683 rows",
            "felix23_ios16": "iOS 16.5 | 33 rows",
            "hickman_ios13": "iOS 13.3.1 | 49 rows",
            "hickman_ios14": "iOS 14.3 | 62 rows",
            "jess_ios15": "iOS 15.0.2 | 12 rows",
            "magnet_ios16": "iOS 16.1.1 | 74 rows",
        }
    }
}

import math
import os
import sqlite3
from datetime import datetime, timedelta

import heicreader
from PIL import Image

from scripts.ilapfuncs import (artifact_processor, check_in_media,
                               does_column_exist_in_db, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_EXIF_ERRORS = (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError,
                heicreader.HeicReaderError)
_MAX_LATITUDE = 90.0
_DB_MODIFY_DRIFT_THRESHOLD = timedelta(minutes=5)
_TIMESTAMP_TOLERANCE = timedelta(seconds=2)
_MAX_UTC_OFFSET = timedelta(hours=14)
_IMAGE_EXTENSIONS = ('.HEIC', '.HEIF', '.JPG', '.JPEG', '.PNG')

_EXIF_TAG_NAMES = {
    271: 'Manufacturer',
    272: 'Model',
    305: 'Software',
    274: 'Orientation',
    306: 'DateTime',
    36867: 'DateTimeOriginal',
    36868: 'DateTimeDigitized',
    282: 'Resolution X',
    283: 'Resolution Y',
    316: 'Host device',
}


def _is_exif_image_path(path):
    return str(path).upper().endswith(_IMAGE_EXTENSIONS)


def _resolved_path_matches(resolved_path, zdirectory, zfilename):
    """Require the resolved path to match the Photos.sqlite directory and filename."""
    suffix = f'{zdirectory}/{zfilename}'.replace('\\', '/')
    norm = str(resolved_path).replace('\\', '/')
    return norm == suffix or norm.endswith('/' + suffix)


def _resolve_media_path(context, zdirectory, zfilename):
    """Resolve on-disk media via Context's pre-built filename lookup map."""
    if not zdirectory or not zfilename:
        return None
    partials = [
        f'Media/{zdirectory}/{zfilename}',
        f'private/var/mobile/Media/{zdirectory}/{zfilename}',
    ]
    if '/' not in zdirectory:
        partials.extend([
            f'Media/DCIM/{zdirectory}/{zfilename}',
            f'private/var/mobile/Media/DCIM/{zdirectory}/{zfilename}',
        ])
    for partial in partials:
        path = context.get_source_file_path(partial)
        if path and _resolved_path_matches(path, zdirectory, zfilename):
            return path
    return None


def isclose(a, b, rel_tol=1e-06, abs_tol=0.0):
    return abs(a - b) <= max(rel_tol * max(abs(a), abs(b)), abs_tol)


def _normalize_db_coord(value):
    """Return the stored coordinate as a float, or None when it is absent or not a number."""
    if value is None or value == '':
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _format_db_coord(value):
    """Report the coordinate as stored; only SQL NULL becomes a blank cell."""
    return '' if value is None else value


def _parse_exif_datetime(value):
    if not value:
        return None
    text = str(value).strip()
    for fmt in ('%Y:%m:%d %H:%M:%S', '%Y-%m-%d %H:%M:%S'):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def _parse_db_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).strip())
    except ValueError:
        return None


def _format_timedelta(delta):
    if delta is None:
        return ''
    total = int(delta.total_seconds())
    sign = '+' if total >= 0 else '-'
    total = abs(total)
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    if days:
        return f'{sign}{days} days, {hours}:{minutes:02d}:{seconds:02d}'
    return f'{sign}{hours}:{minutes:02d}:{seconds:02d}'


def _format_utc_offset(delta):
    if delta is None:
        return ''
    total = int(delta.total_seconds())
    sign = '+' if total >= 0 else '-'
    total = abs(total)
    hours, rem = divmod(total, 3600)
    minutes, seconds = divmod(rem, 60)
    if seconds:
        return f'{sign}{hours:02d}:{minutes:02d}:{seconds:02d}'
    return f'{sign}{hours:02d}:{minutes:02d}'


def _snap_offset_to_minute(delta):
    """Snap offsets within _TIMESTAMP_TOLERANCE of a whole minute."""
    if delta is None:
        return None
    total = int(round(delta.total_seconds()))
    sign = 1 if total >= 0 else -1
    abs_total = abs(total)
    remainder = abs_total % 60
    tol = int(_TIMESTAMP_TOLERANCE.total_seconds())
    if remainder <= tol:
        abs_total -= remainder
    elif remainder >= 60 - tol:
        abs_total += (60 - remainder)
    return timedelta(seconds=sign * abs_total)


def _is_plausible_utc_offset(delta):
    snapped = _snap_offset_to_minute(delta)
    if snapped is None:
        return False
    seconds = abs(int(snapped.total_seconds()))
    if seconds > _MAX_UTC_OFFSET.total_seconds():
        return False
    if seconds > 86400:
        return False
    # Whole-hour offsets and common fractional zones (e.g. :30 India, :45 Nepal).
    return (seconds % 60) == 0 and ((seconds // 60) % 15) == 0


def _db_modify_metrics(created_str, modified_str):
    created = _parse_db_datetime(created_str)
    modified = _parse_db_datetime(modified_str)
    if not created or not modified:
        return '', ''
    lag = modified - created
    drift = 'Yes' if lag > _DB_MODIFY_DRIFT_THRESHOLD else 'No'
    return _format_timedelta(lag), drift


def _file_vs_cache_metrics(file_dt_str, cache_dt_str):
    file_dt = _parse_exif_datetime(file_dt_str)
    cache_dt = _parse_exif_datetime(cache_dt_str)
    if not file_dt or not cache_dt:
        return '', ''
    delta = file_dt - cache_dt
    mismatch = 'Yes' if abs(delta) > _TIMESTAMP_TOLERANCE else 'No'
    return _format_timedelta(delta), mismatch


def _file_vs_db_metrics(file_dt_str, db_created_str):
    file_dt = _parse_exif_datetime(file_dt_str)
    db_dt = _parse_db_datetime(db_created_str)
    if not file_dt or not db_dt:
        return '', ''
    offset = file_dt - db_dt
    mismatch = 'No' if _is_plausible_utc_offset(offset) else 'Yes'
    return _format_utc_offset(offset), mismatch


def _coordinate_mismatch(db_lat, db_lon, file_lat, file_lon):
    norm_db_lat = _normalize_db_coord(db_lat)
    norm_db_lon = _normalize_db_coord(db_lon)
    # A latitude outside -90 to 90 cannot be a position, so such a stored
    # pair (for example -180, -180) is not compared with the file's GPS.
    has_db = (norm_db_lat is not None and norm_db_lon is not None
              and abs(norm_db_lat) <= _MAX_LATITUDE)
    has_file = file_lat != '' and file_lon != ''
    if not has_db and not has_file:
        return 'No'
    if has_db != has_file:
        return 'Yes'
    return 'No' if isclose(norm_db_lat, file_lat) and isclose(norm_db_lon, file_lon) else 'Yes'


def _exif_to_decimal(results, ref_key, val_key):
    direction = results[ref_key]
    parts = results[val_key].replace('(', '').replace(')', '').split(', ')
    decimal = float(parts[0]) + float(parts[1]) / 60 + float(parts[2]) / (60 * 60)
    return decimal * (-1 if direction in ['W', 'S'] else 1)


def _gps_from_ifd(gps_ifd):
    if not gps_ifd:
        return '', ''
    geo = {}
    gps_keys = ['GPSVersionID', 'GPSLatitudeRef', 'GPSLatitude', 'GPSLongitudeRef', 'GPSLongitude',
                'GPSAltitudeRef', 'GPSAltitude', 'GPSTimeStamp', 'GPSSatellites', 'GPSStatus', 'GPSMeasureMode',
                'GPSDOP', 'GPSSpeedRef', 'GPSSpeed', 'GPSTrackRef', 'GPSTrack', 'GPSImgDirectionRef',
                'GPSImgDirection', 'GPSMapDatum', 'GPSDestLatitudeRef', 'GPSDestLatitude', 'GPSDestLongitudeRef',
                'GPSDestLongitude', 'GPSDestBearingRef', 'GPSDestBearing', 'GPSDestDistanceRef', 'GPSDestDistance',
                'GPSProcessingMethod', 'GPSAreaInformation', 'GPSDateStamp', 'GPSDifferential']
    for key, val in gps_ifd.items():
        try:
            geo[gps_keys[key]] = str(val)
        except IndexError:
            pass
    if 'GPSLatitudeRef' not in geo or 'GPSLatitude' not in geo:
        return '', ''
    try:
        return (_exif_to_decimal(geo, 'GPSLatitudeRef', 'GPSLatitude'),
                _exif_to_decimal(geo, 'GPSLongitudeRef', 'GPSLongitude'))
    except _EXIF_ERRORS:
        return '', ''


def _gps_error_from_ifd(gps_ifd):
    """GPSHPositioningError (tag 31) as a number, or '' when the file has none that reads as one."""
    try:
        error = float(gps_ifd[31])
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return ''
    return error if math.isfinite(error) else ''  # Pillow reads 0/0 as nan


def _is_iso_media(path):
    """True when the file starts with an ISO base media file box of type ftyp."""
    with open(path, 'rb') as handle:
        return handle.read(8)[4:8] == b'ftyp'


def _read_file_exif(path):
    """Read EXIF once: timestamps, GPS, a formatted tag dump of the main image IFD, the two
    UTC offset tags and the GPS positioning error.

    The reader is chosen by content, not by the file name: a file whose bytes at offsets 4 to 7 are
    ``ftyp`` (an ISO base media file, which HEIC and HEIF are) has its Exif block read with
    heicreader, as stored: its Orientation is the value in the file. Any other file is opened
    with Pillow, so JPEG content under a .HEIC name is still read. DateTimeOriginal lives in
    the Exif sub-IFD, not the main one.
    """
    if _is_iso_media(path):
        exif = Image.Exif()
        raw = heicreader.raw_exif(path)
        if raw:
            exif.load(raw)
    else:
        with Image.open(path) as image:
            exif = image.getexif()
    if not exif:
        return '', '', '', '', '', '', '', ''

    file_datetime = ''
    file_datetime_original = ''
    tag_lines = []
    for tag_id, value in exif.items():
        tag_lines.append(f'{_EXIF_TAG_NAMES.get(tag_id, tag_id)}: {value}')
        if tag_id == 306:
            file_datetime = str(value)
        elif tag_id == 36867:
            file_datetime_original = str(value)

    exif_ifd = exif.get_ifd(0x8769)
    if not file_datetime_original and 36867 in exif_ifd:
        file_datetime_original = str(exif_ifd[36867])

    offset_time, offset_time_original = (str(exif_ifd.get(tag, '')) for tag in (36880, 36881))

    gps_ifd = exif.get_ifd(0x8825)
    file_lat, file_lon = _gps_from_ifd(gps_ifd)
    return (file_datetime, file_datetime_original, file_lat, file_lon, '\n'.join(tag_lines),
            offset_time, offset_time_original, _gps_error_from_ifd(gps_ifd))


def get_asset_table_name(db_path):
    if does_table_exist_in_db(db_path, 'ZASSET'):
        return 'ZASSET'
    if does_table_exist_in_db(db_path, 'ZGENERICASSET'):
        return 'ZGENERICASSET'
    return None


def _build_query(asset_table, has_additional, has_exif_cache, has_creator, has_imported, has_zkind, has_accuracy):
    exif_cache = ('ZADDITIONALASSETATTRIBUTES.ZEXIFTIMESTAMPSTRING'
                  if has_exif_cache else "''")
    creator = ('ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID'
               if has_creator else "''")
    imported = ('ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER'
                if has_imported else "''")
    accuracy = ('ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY'
                if has_accuracy else "''")
    join = (f'LEFT JOIN ZADDITIONALASSETATTRIBUTES ON '
            f'{asset_table}.ZADDITIONALATTRIBUTES = ZADDITIONALASSETATTRIBUTES.Z_PK'
            if has_additional else '')
    photo_filter = f'WHERE {asset_table}.ZKIND = 0' if has_zkind else ''
    return f'''
    SELECT
        DATETIME({asset_table}.ZDATECREATED+978307200,'UNIXEPOCH'),
        DATETIME({asset_table}.ZMODIFICATIONDATE+978307200,'UNIXEPOCH'),
        {asset_table}.ZDIRECTORY,
        {asset_table}.ZFILENAME,
        {asset_table}.ZLATITUDE,
        {asset_table}.ZLONGITUDE,
        {exif_cache},
        {creator},
        {imported},
        {accuracy}
    FROM {asset_table}
    {join}
    {photo_filter}
    '''


def _primary_file_datetime(file_datetime, file_datetime_original):
    return file_datetime_original or file_datetime


@artifact_processor
def photosDbexif(context):
    data_headers = (
        ('DB Created', 'datetime'),
        ('DB Modified', 'datetime'),
        ('Media', 'media'),
        'Directory',
        'Filename',
        'Bundle Creator',
        'Imported by Bundle ID',
        'DB Modify Lag',
        'DB Modify Drift',
        'File DateTime',
        'File DateTimeOriginal',
        'File Offset Time',
        'File Offset Time Original',
        'Cache DateTime (no zone recorded)',
        'File vs DB Delta',
        'File vs Cache Delta',
        'File vs Cache Mismatch',
        'File vs DB Mismatch',
        'DB Latitude',
        'DB Longitude',
        ('DB Horizontal Accuracy (as stored)', 'number'),
        'Latitude',
        'Longitude',
        ('File GPS Positioning Error (m)', 'number'),
        'Coordinate Mismatch',
        'File EXIF Tags',
    )
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found).endswith('.sqlite'):
            continue

        asset_table = get_asset_table_name(file_found)
        if not asset_table:
            logfunc("INFO: No asset table (ZASSET or ZGENERICASSET) found. Skipping Photos.sqlite Analysis.")
            continue

        has_additional = does_table_exist_in_db(file_found, 'ZADDITIONALASSETATTRIBUTES')
        has_exif_cache = (has_additional
                          and does_column_exist_in_db(file_found, 'ZADDITIONALASSETATTRIBUTES',
                                                      'ZEXIFTIMESTAMPSTRING'))
        has_creator = (has_additional
                       and does_column_exist_in_db(file_found, 'ZADDITIONALASSETATTRIBUTES',
                                                   'ZCREATORBUNDLEID'))
        has_imported = (has_additional
                        and does_column_exist_in_db(file_found, 'ZADDITIONALASSETATTRIBUTES',
                                                    'ZIMPORTEDBYBUNDLEIDENTIFIER'))
        has_accuracy = (has_additional
                        and does_column_exist_in_db(file_found, 'ZADDITIONALASSETATTRIBUTES',
                                                    'ZGPSHORIZONTALACCURACY'))
        has_zkind = does_column_exist_in_db(file_found, asset_table, 'ZKIND')

        try:
            rows = get_sqlite_db_records(file_found, _build_query(
                asset_table, has_additional, has_exif_cache, has_creator, has_imported, has_zkind,
                has_accuracy))
        except sqlite3.Error as ex:
            logfunc(f'Error processing Photos.sqlite Analysis: {ex}')
            continue

        skipped_non_image = 0
        skipped_no_file = 0
        skipped_no_exif = 0
        for row in rows:
            (zdatecreated, zmodificationdate, zdirectory, zfilename, zlatitude, zlongitude,
             cache_datetime, zbundlecreator, zimportedbybundleid, db_accuracy) = row

            if zfilename and not _is_exif_image_path(zfilename):
                skipped_non_image += 1
                continue

            media_path = _resolve_media_path(context, zdirectory, zfilename)
            if not media_path:
                skipped_no_file += 1
                continue

            if not _is_exif_image_path(media_path):
                skipped_non_image += 1
                continue

            file_datetime = file_datetime_original = file_lat = file_lon = exif_tags = ''
            offset_time = offset_time_original = gps_error = ''
            try:
                (file_datetime, file_datetime_original, file_lat, file_lon, exif_tags,
                 offset_time, offset_time_original, gps_error) = _read_file_exif(media_path)
            except _EXIF_ERRORS as ex:
                logfunc(f'Error getting exif on: {media_path}: {ex}')

            if not exif_tags:
                skipped_no_exif += 1
                continue

            # check_in_media attaches a HEIC as a JPEG copy the report can show.
            thumb = check_in_media(media_path) or ''

            db_modify_lag, db_modify_drift = _db_modify_metrics(zdatecreated, zmodificationdate)
            primary_file_dt = _primary_file_datetime(file_datetime, file_datetime_original)
            cache_dt = cache_datetime or ''
            file_vs_db_delta, file_vs_db_mismatch = _file_vs_db_metrics(primary_file_dt, zdatecreated)
            file_vs_cache_delta, file_vs_cache_mismatch = _file_vs_cache_metrics(primary_file_dt, cache_dt)
            coord_mismatch = _coordinate_mismatch(zlatitude, zlongitude, file_lat, file_lon)

            data_list.append((
                zdatecreated,
                zmodificationdate,
                thumb,
                zdirectory,
                zfilename,
                zbundlecreator or '',
                zimportedbybundleid or '',
                db_modify_lag,
                db_modify_drift,
                file_datetime,
                file_datetime_original,
                offset_time,
                offset_time_original,
                cache_dt,
                file_vs_db_delta,
                file_vs_cache_delta,
                file_vs_cache_mismatch,
                file_vs_db_mismatch,
                _format_db_coord(zlatitude),
                _format_db_coord(zlongitude),
                '' if db_accuracy is None else db_accuracy,
                file_lat,
                file_lon,
                gps_error,
                coord_mismatch,
                exif_tags,
            ))

        if skipped_non_image:
            logfunc(f'Photos.sqlite EXIF: skipped {skipped_non_image} non-image assets')
        if skipped_no_file:
            logfunc(f'Photos.sqlite EXIF: skipped {skipped_no_file} assets with no matching on-disk file')
        if skipped_no_exif:
            logfunc(f'Photos.sqlite EXIF: skipped {skipped_no_exif} assets with no readable file EXIF')

        sources.append(context.get_relative_path(file_found))

    order = (0, 1, 9, 10, 11, 12, 13, 2, 3, 4, 5, 6, 7, 8, *range(14, 26))
    data_headers = tuple(data_headers[i] for i in order)
    data_list = [tuple(row[i] for i in order) for row in data_list]
    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
