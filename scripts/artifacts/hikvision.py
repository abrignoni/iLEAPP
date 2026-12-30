"""
Developed by Evangelos D. (@theAtropos4n6)

Research for this artifact was conducted by Evangelos Dragonas, Costas Lambrinoudakis
and Michael Kotsis.

Hikvision is a well-known app used to remotely access/operate CCTV systems. The
following information can be interpreted:
- Hikvision - CCTV Channels: the available CCTV record channels.
- Hikvision - CCTV Info: information about the CCTV system.
- Hikvision - CCTV Activity: user interaction with the app. User actions are not easy
  to attribute but can indirectly indicate remote live view/play back of CCTV footage.
- Hikvision - CCTV Media: media files stored under Documents/YYYY/MM/DD where the same
  Documents folder holds database.hik.
"""
__artifacts_v2__ = {
    "hikvisionChannels": {
        "name": "Hikvision - CCTV Channels",
        "description": "Rows of the ChannelInfo table of the Hikvision app's database.hik",
        "author": "Evangelos D. (@theAtropos4n6)",
        "creation_date": "2023-03-27",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "nEnable (as stored) is the ChannelInfo.nEnable value reported as stored. What "
                 "each value means is not established here; earlier versions of this artifact "
                 "labelled 0 as Disabled and 1 as Enabled without a stated source and left any "
                 "other value blank.",
        "paths": ('*/Documents/database.hik*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "video"
    },
    "hikvisionInfo": {
        "name": "Hikvision - CCTV Info",
        "description": "Information about the CCTV system from the Hikvision app",
        "author": "Evangelos D. (@theAtropos4n6)",
        "creation_date": "2023-03-27",
        "last_update_date": "2026-06-24",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "",
        "paths": ('*/Documents/database.hik*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "info-circle"
    },
    "hikvisionActivity": {
        "name": "Hikvision - CCTV Activity",
        "description": "Log records from the Hikvision app's YSDCLogItem.sqlite, with the system "
                       "name and data of each as stored. The stored time is read as Unix "
                       "milliseconds; no sample data is recorded for this artifact, so that unit "
                       "is not validated against data",
        "author": "Evangelos D. (@theAtropos4n6)",
        "creation_date": "2023-03-27",
        "last_update_date": "2026-06-24",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "",
        "paths": ('*/Documents/DCLOG/YSDCLogItem.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "activity"
    },
    "hikvisionMedia": {
        "name": "Hikvision - CCTV Media",
        "description": "Media files found under Documents/YYYY/MM/DD where the same Documents "
                       "folder holds a file named database.hik, the database name this module "
                       "reads for the Hikvision app",
        "author": "Evangelos D. (@theAtropos4n6)",
        "creation_date": "2023-03-27",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "A file with a lowercase .jpg, .mov or .mp4 extension is reported when its path "
                 "has the shape Documents/YYYY/MM/DD/<file>, with digits in the three folder names, "
                 "and the same Documents folder holds database.hik. Other extensions, including "
                 "uppercase ones, are not reported, nor is media in folders of that shape when the "
                 "Documents folder does not hold that database. The database is matched by name and "
                 "is not opened by this artifact, and the app that owns the folder is not checked, "
                 "so check the File Path of each row. No image in sample_data holds database.hik, "
                 "so rows were seen on synthetic data only.",
        "paths": ('*/Documents/database.hik*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "movie",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | no database.hik | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | no database.hik | 0 rows",
            "iphone11_ios17": "iOS 17.3 | no database.hik | 0 rows",
            "abe_ios16": "iOS 16.5 | no database.hik | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | no database.hik | 0 rows",
            "hickman_ios14": "iOS 14.3 | no database.hik | 0 rows",
        }
    }
}

import glob
import os
import sqlite3

from scripts.ilapfuncs import artifact_processor, check_in_media, get_sqlite_db_records, logfunc

_DATED_FOLDER = '[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]'


def _find(context, filename):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) == filename:
            return file_found
    return ''


@artifact_processor
def hikvisionChannels(context):
    data_headers = ('Device ID', 'Channel No.', 'Channel Name', 'nEnable (as stored)')
    data_list = []
    source_path = _find(context, 'database.hik')
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        nDeviceID,
        nChannelNo,
        chChannelName,
        nEnable
    FROM ChannelInfo
    '''
    try:
        rows = get_sqlite_db_records(source_path, query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Hikvision channels: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    for row in rows:
        data_list.append(tuple(row))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def hikvisionInfo(context):
    data_headers = ('ID', 'Name/IP', 'Serial Number', 'Port', 'Channels', 'DDNS Address', 'DDNS Port')
    data_list = []
    source_path = _find(context, 'database.hik')
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        nDeviceID,
        chDeviceName,
        chDeviceSerialNo,
        nDevicePort,
        nChannelNum,
        chDDNSAddr,
        nDDNSPort
    FROM DeviceInfo
    '''
    try:
        rows = get_sqlite_db_records(source_path, query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Hikvision info: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    for row in rows:
        data_list.append(tuple(row))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def hikvisionActivity(context):
    data_headers = (('Timestamp', 'datetime'), 'Record Type', 'Activity')
    data_list = []
    source_path = _find(context, 'YSDCLogItem.sqlite')
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        datetime(time/1000, 'unixepoch'),
        systemName,
        data
    FROM YSDCLogItem
    '''
    try:
        rows = get_sqlite_db_records(source_path, query)
    except sqlite3.Error as ex:
        logfunc(f'Error reading Hikvision activity: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    for row in rows:
        data_list.append(tuple(row))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def hikvisionMedia(context):
    data_headers = ('File Path', 'File Name', ('File Content', 'media'))
    data_list = []
    sources = []
    seeker = context.get_seeker()

    for database in context.get_files_found():
        if os.path.basename(str(database)) != 'database.hik':
            continue
        sources.append(str(database))
        documents = os.path.dirname(context.get_relative_path(str(database)).replace('\\', '/'))
        # Other apps keep media in dated folders too, so only this app folder is searched.
        for extension in ('jpg', 'mov', 'mp4'):
            for file_found in seeker.search(f'*{glob.escape(documents)}/{_DATED_FOLDER}/*.{extension}'):
                file_found = str(file_found)
                rel_path = context.get_relative_path(file_found)
                folder, file_name = os.path.split(rel_path.replace('\\', '/'))
                # '*' also matches '/', so the folders are compared as well.
                if (os.path.dirname(os.path.dirname(os.path.dirname(folder))) != documents
                        or not os.path.isfile(file_found)):
                    continue
                data_list.append((rel_path, file_name, check_in_media(file_found, file_name)))
                sources.append(file_found)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
