""" Notifications an iPhone queued for its paired Apple Watch """
__artifacts_v2__ = {
    "appleWatchQueuedNotifications": {
        "name": "Apple Watch Queued Notifications",
        "description": "Notifications the iPhone queued to send to a paired Apple Watch, with the "
                       "app, title, message text, time and picture, read from the queue files "
                       "left in the BulletinDistributor folder.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "The iPhone writes each notification meant for the watch to a queue file named "
                 "bulletintmpdata, renames the file by adding an identifier when it sends it, "
                 "and removes it after sending. It also removes every file in the folder whose "
                 "name contains bulletintmpdata when it sets up the send queue. That is from the "
                 "decompiled iOS 18.2 BulletinDistributorCompanion framework "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/BulletinDistributorCompanion.framework/BLTSendQueueSerializer.m#L122-L300), "
                 "and so are the file layout "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/BulletinDistributorCompanion.framework/BulletinDistributorCompanion.m#L3694-L3702) "
                 "and the field names (same file, notification at line 710, request at line "
                 "5681, communication context at line 4277, contact at line 8346). "
                 "iphone11_ios17 holds a copy of both queue files in "
                 "mobile/Library/IdentityServices/files as well; that folder is read too, and a "
                 "request in both places is reported once. A row shows the notification was "
                 "queued. It does not show that the watch received it or that anyone read it. Of "
                 "the 24 sample_data images, one has a queue file. Notification Date is the "
                 "notification's own date, stored as Unix seconds. Request Date is the date "
                 "field of the add-bulletin request, stored as Unix seconds. The iOS 18.2 "
                 "framework sets it to the current time when it builds the request "
                 "(BLTRemoteGizmoClient.m lines 115 to 117 and 202 to 205, same folder and "
                 "commit); that was not checked on an iOS 17 build. Both are shown to the whole "
                 "second. Message is the field named messageTitle, which the framework copies to "
                 "the message of the notification. Bundle ID is sectionID, the notification's "
                 "section identifier, which on iphone11_ios17 has the form of a bundle ID, App "
                 "is sectionDisplayName, Notification ID is publisherBulletinID and Thread ID is "
                 "threadID, each as stored. Sender Handle is the handle of the sender in the "
                 "notification's communication context, as stored. Picture is the file the "
                 "notification's attachment URL names. On iphone11_ios17, the one sample_data "
                 "image with queue files, two files gave 99 rows, all from one app. Each of the "
                 "99 Notification ID values is also in a DeliveredNotifications.plist of that "
                 "image, which the Notifications artifact reads, so the rows there add no new "
                 "message. On this image the queue is a second copy of notifications that are "
                 "also in the delivered list. Whether a queue file can hold one the delivered "
                 "list lacks was not tested. On iphone11_ios17, App, Bundle ID, Sender Handle, "
                 "Thread ID and Device Registry ID each hold one value on all rows, Sender "
                 "Handle is equal to Thread ID, Subtitle has no value on any row, and 12 rows "
                 "have a Picture. The Request Date values fall within three seconds of each "
                 "other and are later than every Notification Date. Not reported, among other "
                 "fields: the sender's display name, the publication date (equal to Notification "
                 "Date on all 99), the request's updateType (1 on all 99), the action buttons, "
                 "sound and display settings, the app's own context data, a second picture "
                 "recorded for the 12 rows (its file has the same bytes as the one shown), and "
                 "the picture inside the communication context, which was the same on all 99. "
                 "Queued requests of other types are counted in the log. A cut file gives the "
                 "notifications before the cut, and the log says where it stopped. The path "
                 "mobile/Library/BulletinDistributor is the framework's fallback and is in none "
                 "of the sample_data images' file listings. The other images were checked by "
                 "file name in their file listings, and wilkerson_iphone16_ios26 and "
                 "cookbook_ios1751 were also run. Device Registry ID is the name of the "
                 "DeviceRegistry folder that holds the queue file; it is blank for a request "
                 "found only in IdentityServices/files.",
        "paths": ('*/mobile/Library/DeviceRegistry/*/BulletinDistributor/bulletintmpdata*',
                  '*/mobile/Library/BulletinDistributor/bulletintmpdata*',
                  '*/mobile/Library/IdentityServices/files/*/bulletintmpdata*',
                  '*/mobile/Library/DeviceRegistry/*/BulletinDistributor/attachments/*',
                  '*/mobile/Library/BulletinDistributor/attachments/*'),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 99 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
}

import os
import struct
from urllib.parse import unquote

from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_unix_ts_to_utc,
                               logfunc)

_QUEUE_FILE = 'bulletintmpdata'
_ADD_BULLETIN = 1  # the request type BLTBulletinSendQueue passes for a notification

# Field numbers from BLTPBAddBulletinRequestReadFrom, BLTPBBulletinReadFrom,
# BLTPBCommunicationContextReadFrom and BLTPBContactReadFrom.
_REQUEST_BULLETIN, _REQUEST_DATE = 1, 3
_SECTION_ID, _SECTION_NAME, _TITLE, _SUBTITLE, _MESSAGE, _DATE = 2, 3, 4, 5, 6, 7
_PUBLISHER_ID, _ATTACHMENT_URL, _THREAD_ID = 13, 33, 39
_COMMUNICATION = 58
_CONTEXT_SENDER, _CONTACT_HANDLE = 5, 1


def _varint(data, position):
    value = shift = 0
    while True:
        if position >= len(data) or shift > 63:
            raise ValueError('cut or oversized number')
        byte = data[position]
        position += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if byte < 0x80:
            return value, position


def _fields(data):
    """ {field number: [values]} of one protobuf message; ValueError when it does not parse. """
    out = {}
    position = 0
    while position < len(data):
        tag, position = _varint(data, position)
        wire = tag & 7
        if wire == 0:
            value, position = _varint(data, position)
        else:
            if wire == 2:
                size, position = _varint(data, position)
            elif wire in (1, 5):
                size = 8 if wire == 1 else 4
            else:
                raise ValueError(f'wire type {wire}')
            if position + size > len(data):
                raise ValueError('field runs past the end')
            value = data[position:position + size]
            position += size
        out.setdefault(tag >> 3, []).append(value)
    return out


def _bytes(fields, number):
    value = fields.get(number, [b''])[-1]
    return value if isinstance(value, bytes) else b''


def _text(fields, number):
    return _bytes(fields, number).decode('utf-8', 'replace')


def _date(fields, number):
    value = _bytes(fields, number)
    if len(value) != 8:
        return ''
    try:
        return convert_unix_ts_to_utc(struct.unpack('<d', value)[0]) or ''
    except (OverflowError, ValueError):
        return ''


def _chunks(data):
    """ Every chunk of a queue file: a 4-byte little-endian length, then that many bytes. """
    position = 0
    while position < len(data):
        end = position + 4
        if end <= len(data):
            end += struct.unpack_from('<I', data, position)[0]
        if end > len(data) or position + 4 > len(data):
            raise ValueError(f'cut at offset {position} of {len(data)}')
        yield data[position + 4:end]
        position = end


def _requests(path):
    """ [(type, message)] of a queue file. A cut file gives the requests before the cut. """
    with open(path, 'rb') as file:
        data = file.read()
    out = []
    kind = None
    try:
        for chunk in _chunks(data):
            if kind is None:
                if len(chunk) != 2:
                    raise ValueError(f'a request type of {len(chunk)} bytes')
                kind = struct.unpack('<H', chunk)[0]
            else:
                out.append((kind, chunk))
                kind = None
        if kind is not None:
            raise ValueError('the last request has a type and no message')
    except ValueError as error:
        logfunc(f'{path}: read {len(out)} queued requests, then stopped: {error}')
    return out


def _evidence_key(path):
    """ (DeviceRegistry folder, path inside BulletinDistributor), read from the end of path. """
    segments = path.replace('\\', '/').split('/')
    for index in range(len(segments) - 2, -1, -1):
        if segments[index] == 'BulletinDistributor':
            paired = index > 1 and segments[index - 2] == 'DeviceRegistry'
            return segments[index - 1] if paired else '', '/'.join(segments[index + 1:])
    return '', ''


def _read(context):
    """ (queue paths, [(registry id, request, bulletin)], {evidence key: picture path}) """
    queues, notifications, pictures = [], [], {}
    seen = set()
    seen_anywhere = set()
    # The copies in IdentityServices/files name no watch, so they are read last.
    for path in sorted((str(item) for item in context.get_files_found()),
                       key=lambda item: (not _evidence_key(item)[1], item)):
        name = os.path.basename(path)
        key = _evidence_key(context.get_relative_path(path))
        if not os.path.isfile(path) or name.startswith('._'):
            continue
        if key[1].startswith('attachments/'):
            pictures[key] = path
        if not name.startswith(_QUEUE_FILE):
            continue
        queues.append(path)
        other_types = {}
        for kind, message in _requests(path):
            if kind != _ADD_BULLETIN:
                other_types[kind] = other_types.get(kind, 0) + 1
                continue
            # iOS links the queue file to a new name before it removes the old one, so both
            # names can hold the same requests.
            if (key[0], message) in seen:
                continue
            if not key[1] and message in seen_anywhere:
                continue
            seen.add((key[0], message))
            seen_anywhere.add(message)
            try:
                request = _fields(message)
                bulletin = _fields(_bytes(request, _REQUEST_BULLETIN))
                if not bulletin:
                    raise ValueError('it holds no notification')
                notifications.append((key[0], request, bulletin))
            except ValueError as error:
                logfunc(f'{path}: a queued notification was not read: {error}')
        if other_types:
            logfunc(f'{path}: queued requests of other types, not reported: {other_types}')
    return queues, notifications, pictures


def _named_picture(registry_id, bulletin):
    """ The evidence key of the picture the notification's attachment URL names. """
    url = unquote(_text(bulletin, _ATTACHMENT_URL))
    named = _evidence_key(url)
    return registry_id or named[0], named[1]


def _sender_handle(bulletin):
    try:
        sender = _bytes(_fields(_bytes(bulletin, _COMMUNICATION)), _CONTEXT_SENDER)
        return _text(_fields(sender), _CONTACT_HANDLE)
    except ValueError:
        return ''


@artifact_processor
def appleWatchQueuedNotifications(context):
    """ See artifact description """
    data_headers = (('Notification Date', 'datetime'), ('Request Date', 'datetime'), 'App',
                    'Bundle ID', 'Title', 'Subtitle', 'Message', ('Picture', 'media'),
                    'Sender Handle', 'Thread ID', 'Notification ID', 'Device Registry ID')
    queues, notifications, pictures = _read(context)
    data_list = []
    for registry_id, request, bulletin in notifications:
        folder, name = _named_picture(registry_id, bulletin)
        picture = pictures.get((folder, name))
        media = check_in_media(picture, os.path.basename(picture)) if picture else None
        if name and not picture:
            logfunc(f'The picture {name} of a queued notification is not in the evidence')
        data_list.append((_date(bulletin, _DATE), _date(request, _REQUEST_DATE),
                          _text(bulletin, _SECTION_NAME), _text(bulletin, _SECTION_ID),
                          _text(bulletin, _TITLE), _text(bulletin, _SUBTITLE),
                          _text(bulletin, _MESSAGE), media or '', _sender_handle(bulletin),
                          _text(bulletin, _THREAD_ID), _text(bulletin, _PUBLISHER_ID),
                          registry_id))
    return data_headers, data_list, '\n'.join(queues)
