__artifacts_v2__ = {
    "photo_vault_ios_albums": {
        "name": "Private Photo Vault - Albums",
        "description": "Albums held in the Private Photo Vault app, with the title and settings "
                       "stored against each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of ZALBUM in Library/Application Support/PPVCoreData.sqlite. "
                 "Created and Last Modified are Core Data times, seconds since 2001, reported in "
                 "UTC. ctf2020_ios12 holds 2 rows and hickman_ios14 holds 3. On both, two rows "
                 "are titled Main Album and exactly one of that pair has Decoy Album set to Yes; "
                 "the third row on hickman_ios14 is a separate album with its own title. Decoy "
                 "Album, Biometric Login Allowed and Marked Deleted are the app's own flags, "
                 "stored as numbers and shown as No for 0, Yes for any other number and blank "
                 "for a null. Biometric Login Allowed and Marked Deleted read No on every row of "
                 "both images. Password Stored says only whether the row carries a stored "
                 "password value, and it was Yes on one row of five across both images. The "
                 "value is not reported. Album Type, Cover Type and Sort Position are reported "
                 "as stored.",
        "paths": ('*/Containers/Data/Application/*/Library/Application Support/PPVCoreData.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "folder",
        "sample_data": {
                           "ctf2020_ios12": "iOS 12.4 | Private Photo Vault | 2 rows",
                           "hickman_ios14": "iOS 14.3 | Private Photo Vault | 3 rows",
                       },
    },
    "photo_vault_ios_media": {
        "name": "Private Photo Vault - Stored Media",
        "description": "Media item records of the Private Photo Vault app, with "
                       "the album and the file names it stored them under.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": ("One row per row of ZMEDIAITEM in Library/Application Support/PPVCoreData.sqlite, with "
                 "the album title from ZALBUM. Two albums can have the same title, one of them the decoy "
                 "album. Decoy Album is the flag of the album the item is in. It is blank when that flag "
                 "is null, when the item names no album, when the album has no row in ZALBUM, or when "
                 "ZALBUM has no ZISDECOY column. It reads No on all four rows of ctf2020_ios12 and "
                 "hickman_ios14. Created, Last Modified and Trashed are Core Data times, seconds since "
                 "2001, reported in UTC. Which event Created marks is not established, so it should not be"
                 " read as the time a picture was taken. On hickman_ios14 it is within one second of the "
                 "modification time of the stored files on both rows. Trashed was empty on all four rows "
                 "of ctf2020_ios12 and hickman_ios14. Large File, Medium File and Thumbnail File are the "
                 "names stored in ZLARGEFILE, ZMEDIUMFILE and ZTHUMBFILE; which of them is the original is"
                 " not established. Each name is looked for in Library/PPV_Pics inside the same app "
                 "container, and every name on the four rows was found there, so the byte sizes reported "
                 "are of the files themselves. One row, on ctf2020_ios12, holds a medium file name. Medium"
                 " File Present is blank when the row holds no medium file name. No picture is shown. "
                 "Encrypted reads Yes on all four rows. None of the nine files those rows name (five on "
                 "ctf2020_ios12, four on hickman_ios14) begins with the signature of the format its name "
                 "claims. Files in Library/PPV_Pics that no row names are not reported. felix23_ios16 and "
                 "felix_ios17 each have 12 such files, six in the container of "
                 "com.enchantedcloud.photovault and six in the container of "
                 "com.enchantedcloud.photovaultpro. hickman_ios15 and iphone11_ios17 each have 4. None of "
                 "these four images has a PPVCoreData.sqlite, so they give no rows. Decoy Album, "
                 "Encrypted, Downloaded, Thumbnail Downloaded, Uploaded and Marked Deleted are the app's "
                 "own flags, stored as numbers and shown as No for 0, Yes for any other number and blank "
                 "for a null."),
        "paths": ('*/Containers/Data/Application/*/Library/Application Support/PPVCoreData.sqlite*',
                  '*/Containers/Data/Application/*/Library/PPV_Pics/*'),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
                           "ctf2020_ios12": "iOS 12.4 | Private Photo Vault | 2 rows",
                           "felix23_ios16": "iOS 16.5 | Private Photo Vault | 0 rows",
                           "felix_ios17": "iOS 17.6.1 | Private Photo Vault | 0 rows",
                           "hickman_ios14": "iOS 14.3 | Private Photo Vault | 2 rows",
                           "hickman_ios15": "iOS 15.3.1 | Private Photo Vault | 0 rows",
                           "iphone11_ios17": "iOS 17.3 | Private Photo Vault | 0 rows",
                       },
    },
    "photo_vault_ios_break_in_attempts": {
        "name": "Private Photo Vault - Trespass Records",
        "description": "Rows of the Private Photo Vault app's trespass table, with the date, login "
                       "type, coordinates and file names stored in each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of ZTRESSPASSRECORD in Library/Application "
                 "Support/PPVCoreData.sqlite. The columns read are a date, a login type, a "
                 "device name, a latitude, a longitude, two file names, an encrypted flag, a "
                 "sync ID and a UDID. The table was empty on ctf2020_ios12 and hickman_ios14, so "
                 "this reader is code present and was not exercised, and its columns are the "
                 "ones the table declares rather than ones observed carrying values. File Name "
                 "is the name stored in ZFILENAME; what kind of file it names is not "
                 "established. Date is read as a Core Data time, seconds since 2001, in UTC, "
                 "with no row to confirm it. An empty table shows only that the table holds no "
                 "rows; it says nothing about unlock attempts, and what a row would record is "
                 "not established. Login Type, Latitude and Longitude are reported as stored. A "
                 "row with a blank coordinate, or with both at zero, has no point in the KML "
                 "output.",
        "paths": ('*/Containers/Data/Application/*/Library/Application Support/PPVCoreData.sqlite*',),
        "output_types": "all",
        "artifact_icon": "alert-triangle",
        "sample_data": {
                           "ctf2020_ios12": "iOS 12.4 | Private Photo Vault | 0 rows",
                           "hickman_ios14": "iOS 14.3 | Private Photo Vault | 0 rows",
                       },
    },
}

import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (artifact_processor, is_sqlite_sidecar, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_CORE_DATA_EPOCH_UTC = datetime(2001, 1, 1, tzinfo=timezone.utc)
_CONTAINER = re.compile(r'(.*/Containers/Data/Application/[^/]+)/', re.I)


def _stores(files_found):
    '''Every PPVCoreData.sqlite among the matches, directories and sidecars skipped.'''
    seen = []
    for found in files_found:
        path = str(found)
        if os.path.isdir(path) or is_sqlite_sidecar(path):
            continue
        if os.path.basename(path) == 'PPVCoreData.sqlite' and path not in seen:
            seen.append(path)
    return seen


def _container(path):
    '''The app data container a file sits in, or '' when it is not under one.'''
    match = _CONTAINER.match(str(path).replace('\\', '/'))
    return match.group(1) if match else ''


def _vault_files(files_found):
    '''{(container, file name): path} for every file staged from a vault picture folder.'''
    index = {}
    for found in files_found:
        path = str(found)
        if os.path.isdir(path):
            continue
        if '/PPV_Pics/' in path.replace('\\', '/'):
            index.setdefault((_container(path), os.path.basename(path)), path)
    return index


def _rows(path, table, columns):
    '''Rows of a table, or nothing when the store does not have it.'''
    if not does_table_exist_in_db(path, table):
        return []
    try:
        return list(get_sqlite_db_records(path, f'SELECT {columns} FROM {table}'))
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'Private Photo Vault: could not read {table}: {error}')
        return []


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _core_data_to_utc(value):
    '''Core Data seconds since 2001 to an aware UTC datetime, or ''.'''
    if value in (None, '', 0):
        return ''
    try:
        return _CORE_DATA_EPOCH_UTC + timedelta(seconds=float(value))
    except (TypeError, ValueError, OverflowError):
        return ''


def _flag(value):
    '''A stored boolean as Yes, No or blank, reported as the store holds it.'''
    if value in (None, ''):
        return ''
    return 'Yes' if str(value) not in ('0', '0.0', 'False') else 'No'


def _file_state(index, container, name):
    '''(present, size) for a named vault file, without reading its contents.'''
    if not name:
        return '', ''
    path = index.get((container, name))
    if not path:
        return 'No', ''
    try:
        return 'Yes', str(os.path.getsize(path))
    except OSError:
        return 'Yes', ''


@artifact_processor
def photo_vault_ios_albums(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (created, modified, title, album_type, cover_type, decoy, biometric,
             deleted, sort_position, udid, password) in _rows(
                source_path, 'ZALBUM',
                'ZCREATIONDATE, ZLASTMODIFICATIONDATE, ZTITLE, ZALBUMTYPE, ZCOVERTYPE, '
                'ZISDECOY, ZALLOWBIOMETRICLOGIN, ZDIDDELETE, ZSORTPOSITION, ZUDID, '
                'ZPASSWORDDATA'):
            data_list.append((
                _core_data_to_utc(created), _core_data_to_utc(modified), _text(title),
                _text(album_type), _text(cover_type), _flag(decoy), _flag(biometric),
                _flag(deleted), _text(sort_position),
                'Yes' if password else 'No', _text(udid),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Created', 'datetime'), ('Last Modified', 'datetime'), 'Title',
        'Album Type (as stored)', 'Cover Type (as stored)', 'Decoy Album',
        'Biometric Login Allowed', 'Marked Deleted', 'Sort Position (as stored)',
        'Password Stored', 'Album UDID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def photo_vault_ios_media(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    on_disk = _vault_files(files_found)
    for source_path in _stores(files_found):
        sources.append(source_path)
        container = _container(source_path)
        albums = {}
        for (pk, title) in _rows(source_path, 'ZALBUM', 'Z_PK, ZTITLE'):
            albums[pk] = _text(title)
        # Read apart from the title, so a store without the flag keeps its album titles.
        decoys = {pk: _flag(decoy)
                  for (pk, decoy) in _rows(source_path, 'ZALBUM', 'Z_PK, ZISDECOY')}
        for (created, modified, trashed, file_type, large, medium, thumb, album,
             encrypted, downloaded, thumb_downloaded, uploaded, deleted, udid) in _rows(
                source_path, 'ZMEDIAITEM',
                'ZCREATIONDATE, ZLASTMODIFICATIONDATE, ZTRASHEDDATE, ZFILETYPE, ZLARGEFILE, '
                'ZMEDIUMFILE, ZTHUMBFILE, ZALBUM, ZISENCRYPTED, ZISDOWNLOADED, '
                'ZISTHUMBDOWNLOADED, ZUPLOADED, ZDIDDELETE, ZUDID'):
            present, size = _file_state(on_disk, container, _text(large))
            medium_present, medium_size = _file_state(on_disk, container, _text(medium))
            thumb_present, thumb_size = _file_state(on_disk, container, _text(thumb))
            data_list.append((
                _core_data_to_utc(created), _core_data_to_utc(modified),
                _core_data_to_utc(trashed), albums.get(album, ''), decoys.get(album, ''),
                _text(file_type), _text(large), present, size, _text(medium), medium_present, medium_size,
                _text(thumb), thumb_present,
                thumb_size, _flag(encrypted), _flag(downloaded), _flag(thumb_downloaded),
                _flag(uploaded), _flag(deleted), _text(udid),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Created', 'datetime'), ('Last Modified', 'datetime'), ('Trashed', 'datetime'),
        'Album', 'Decoy Album', 'File Type (as stored)', 'Large File', 'Large File Present',
        'Large File Bytes', 'Medium File', 'Medium File Present', 'Medium File Bytes',
        'Thumbnail File', 'Thumbnail Present',
        'Thumbnail Bytes', 'Encrypted', 'Downloaded', 'Thumbnail Downloaded', 'Uploaded',
        'Marked Deleted', 'Media UDID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def photo_vault_ios_break_in_attempts(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (date, login_type, device, latitude, longitude, photo, thumb,
             encrypted, sync_id, udid) in _rows(
                source_path, 'ZTRESSPASSRECORD',
                'ZDATE, ZLOGINTYPE, ZDEVICENAME, ZLATITUDE, ZLONGITUDE, ZFILENAME, '
                'ZTHUMBFILENAME, ZISENCRYPTED, ZSYNCID, ZUDID'):
            data_list.append((
                _core_data_to_utc(date), _text(login_type), _text(device),
                _text(latitude), _text(longitude), _text(photo), _text(thumb),
                _flag(encrypted), _text(sync_id), _text(udid),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Date', 'datetime'), 'Login Type (as stored)', 'Device Name', 'Latitude', 'Longitude',
        'File Name', 'Thumbnail File', 'Encrypted', 'Sync ID', 'Record UDID',
    )
    return data_headers, data_list, '\n'.join(sources)
