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
- Hikvision - CCTV Media: media files stored under Documents/YYYY/MM/DD in the app container.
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
        "description": "Media files found under a Documents/YYYY/MM/DD folder of any app "
                       "container. The artifact does not confirm that the container belongs to the "
                       "Hikvision app, so check the File Path of each row",
        "author": "Evangelos D. (@theAtropos4n6)",
        "creation_date": "2023-03-27",
        "last_update_date": "2026-08-01",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "A file is reported when its path has the shape Documents/YYYY/MM/DD/<file>, with "
                 "digits in the three folder names. No other test ties the file to the Hikvision "
                 "app.",
        "paths": ('*/Documents/*/*/*/*.jpg', '*/Documents/*/*/*/*.mov', '*/Documents/*/*/*/*.mp4'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "movie",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.disney.playdisneyparks, com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | TikTok - Videos, Shop & LIVE 41.8.0 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0, Gmail - Email by Google 6.0.231127, Zoom Workplace 6.1.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | TikTok - Make Your Day 15.4.0, ZOOM Cloud Meetings 4.6.9 | 0 rows",
            "hickman_ios14": "iOS 14.3 | TikTok 18.4.5, ZOOM Cloud Meetings 5.4.10 | 0 rows",
        }
    }
}

import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, check_in_media, get_sqlite_db_records, logfunc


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

    for file_found in context.get_files_found():
        file_found = str(file_found)
        file_name = os.path.basename(file_found)
        if not file_name.endswith(('.jpg', '.mov', '.mp4')):
            continue

        # Ensure the media file belongs to the app: Documents/YYYY/MM/DD/<file>
        parts = re.split(r'[\\/]', file_found)
        if len(parts) <= 5:
            continue
        if (parts[-5] != 'Documents'
                or not (parts[-4].isdigit() and len(parts[-4]) == 4)
                or not (parts[-3].isdigit() and len(parts[-3]) == 2)
                or not (parts[-2].isdigit() and len(parts[-2]) == 2)):
            continue

        media_ref = check_in_media(file_found, file_name)
        rel_path = context.get_relative_path(file_found)
        data_list.append((rel_path, file_name, media_ref))
        sources.append(rel_path)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
