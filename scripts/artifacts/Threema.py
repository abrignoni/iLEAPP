__artifacts_v2__ = {
    'threema_chats': {
        'name': 'Threema - Chats',
        'description': 'Messages from the ZMESSAGE table of ThreemaData.sqlite with their creation, sent, '
                       'delivery, read, edit and delete times, and the attachment where the store or its '
                       'external data folder holds it. System messages are not reported.',
        'author': '@C_Peter',
        'creation_date': '2026-01-03',
        'last_update_date': '2026-12-11',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "Date and flag meanings are from Threema's current iOS source (github.com/threema-ch/"
                 "threema-ios at 4942650177d25501641cb6d414a92917ec7d398e, ThreemaFramework/Persistence/"
                 "Entities/BaseMessageEntity/BaseMessageEntity.swift unless another file is named). Older "
                 "app versions may have written these fields differently. Created is ZDATE, the creation "
                 "date of the message in Core Data (line 80). Sent is ZREMOTESENTDATE: for an incoming "
                 "message the date the sender set; for an outgoing message, from app version 4.9, the date "
                 "the server acknowledged it, or with multi-device the reflected date (lines 187-198). It "
                 "can be empty: every outgoing row on hickman_ios14 has none. Delivered is ZDELIVERYDATE: "
                 "for an outgoing message the date in the recipient's delivery receipt (MessageProcessor.m "
                 "lines 889-892), for an incoming one the date set by the receiving device, or with "
                 "multi-device the reflected date (lines 105-114). Read is ZREADDATE: for an outgoing "
                 "message the date in the recipient's read receipt (MessageProcessor.m lines 893-898), for "
                 "an incoming one the date this app marked it read (UnreadMessages.swift lines 252-257), or "
                 "with multi-device the read date reported by the user's other device "
                 "(MediatorReflectedIncomingMessageUpdateProcessor.swift lines 96-100). Deleted and Last "
                 "Edited are ZDELETEDAT and ZLASTEDITEDAT, set to the local time when this user deletes or "
                 "edits a message (TaskExecutionSendDeleteEditMessage.swift lines 149-166) and to the date "
                 "of the incoming delete or edit message otherwise (EntityManager+Extension.swift lines "
                 "718-719, 815-820). A delete clears Last Edited. Deleted and Last Edited are blank on "
                 "every row of both images, so this is from source only. All six are Core Data Date attributes in the app's "
                 "model, converted here as seconds since 2001-01-01 UTC, and are blank where the store holds "
                 "none. The hickman_ios14 schema has no ZDELETEDAT, ZLASTEDITEDAT, ZPOIADDRESS or ZCAPTION "
                 "column, so those values are blank there. Delivered, Read, Sent and Send Failed (as stored) "
                 "are ZDELIVERED, ZREAD, ZSENT and ZSENDFAILED. Send Failed is set if sending failed "
                 "(BaseMessageEntity.swift line 200); both images hold only 0 or no value. "
                 "On both images Delivered (as stored) and Read (as stored) hold one value, 1, on all rows, "
                 "and Sent (as stored) is the same as From Me. Delivered and Read are kept because the app sets "
                 "them when a receipt arrives or a message is marked read (MessageProcessor.m lines "
                 "889-898, UnreadMessages.swift lines 252-257), so a 0 marks a row with no such record in "
                 "this store; what sets Sent is not traced here. hickman_ios14 holds one conversation, so Chat and Conversation Row ID hold one "
                 "value on all rows there. A group "
                 "message's receipts per member are not read. When the app uses its additionally encrypted "
                 "data model, the source keeps many fields in separate encrypted columns, among them message "
                 "text, caption, file name, coordinates, place fields, attachment data, the delivered, sent "
                 "and send-failed flags and the delivery, edit and delete dates (the @EncryptedField "
                 "properties; lines 68-75 for deletedAt). Those columns are not read, so these values can be "
                 "blank on such a store. Neither image uses that model. Message is ZTEXT, or ZCAPTION when "
                 "there is no text. Sender Name is 'local user' when ZISOWN is 1; otherwise it is built from "
                 "the ZCONTACT row ZSENDER points to (ZFIRSTNAME and ZLASTNAME, else ZPUBLICNICKNAME), or "
                 "from the conversation (group name, or its contact) when ZSENDER is empty. Both images have "
                 "only one-to-one chats with ZSENDER empty, so the ZSENDER and group paths are not "
                 "exercised. In a group, an incoming message with no ZSENDER shows the group name as "
                 "sender. Receiver is 'local user' when ZISOWN is 0, else built from the conversation the "
                 "same way. 'local user' is a label this parser supplies, not a stored name, and ZISOWN is "
                 "reported in From Me. Conversation Row ID and Message Row ID are the Core Data row keys "
                 "(Z_PK) of this database, not Threema identifiers; Message ID (ZID) is the message's own id "
                 "in hex. In these images, an attachment value starting with 0x01 held the file's bytes in "
                 "the database (3 rows) and one starting with 0x02 named a file in "
                 ".ThreemaData_SUPPORT/_EXTERNAL_DATA (3 rows). The app's model allows external storage for "
                 "this attribute. Both are shown when the bytes or the named file are present in the "
                 "extraction. For a file in _EXTERNAL_DATA the media type is set by this parser from the "
                 "entity name in Message Type (image as image/jpeg, video as video/mp4, audio as audio/m4a) "
                 "and is not read from the file; neither image has an image, video or audio message, so "
                 "that mapping is not exercised. A file message in _EXTERNAL_DATA uses the stored ZMIMETYPE "
                 "where there is one. For bytes held in the database the type is detected from the bytes. "
                 "Thumbnails, reactions and the deprecated userack fields (BaseMessageEntity.swift lines "
                 "223-245) are not reported. Place Name, Place Address and Reverse Geocoding Result are "
                 "ZPOINAME, ZPOIADDRESS and ZREVERSEGEOCODINGRESULT as stored, beside the coordinates of a "
                 "location message. Place Name, Place Address and Reverse Geocoding Result have no value on "
                 "all rows of one image or the other, and are kept for the location messages that carry "
                 "them.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ThreemaData.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/.ThreemaData_SUPPORT/_EXTERNAL_DATA/*',
        ),
        'output_types': 'all',
        'artifact_icon': 'message',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | group.ch.threema | 45 rows',
            'hickman_ios14': 'iOS 14.3 | group.ch.threema | 11 rows',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Conversation Row ID',
                'conversationLabelColumn': 'Chat',
                'textColumn': 'Message',
                'directionColumn': 'From Me',
                'directionSentValue': 1,
                'timeColumn': 'Created',
                'senderColumn': 'Sender Name',
                'mediaColumn': 'Attachment File'
            }
        }
    },
    'threema_users': {
        'name': 'Threema - Known Users',
        'description': 'Rows of the ZCONTACT table of ThreemaData.sqlite: the Threema identity, the names '
                       'and nickname, and ZCNCONTACTID as stored.',
        'author': '@C_Peter',
        'creation_date': '2026-01-03',
        'last_update_date': '2026-12-11',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': 'One row per ZCONTACT row, whether or not it is in a conversation. Identity is ZIDENTITY, '
                 'the Threema ID (ContactEntity.swift line 383 at the commit cited in Threema - Chats). CN Contact ID is ZCNCONTACTID as stored, an id separate from the '
                 'identity; what it points to is not traced here.',
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ThreemaData.sqlite*',
        ),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | group.ch.threema | 2 rows',
            'hickman_ios14': 'iOS 14.3 | group.ch.threema | 2 rows',
        },
    }
}

import datetime
from pathlib import Path
from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, null_absent_columns, \
    check_in_media, check_in_embedded_media

_COCOA_EPOCH = 978307200


def _cocoa(value):
    """A Core Data date (seconds since 2001-01-01 UTC) as a UTC datetime, or '' when unset."""
    if value is None or value == '':
        return ''
    try:
        return datetime.datetime.fromtimestamp(float(value) + _COCOA_EPOCH, tz=datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


@artifact_processor
def threema_chats(context):
    source_path = get_file_path(context.get_files_found(), 'ThreemaData.sqlite')
    data_list = []

    chat_query = '''
        SELECT
            m.Z_PK AS MID,
            m.ZDATE as COCOA,
            conv.Z_PK as C_ID,
            m.ZISOWN as OUT,
            CASE
                WHEN conv.ZGROUPNAME IS NOT NULL
                    THEN conv.ZGROUPNAME
                WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NULL
                    THEN cont.ZFIRSTNAME
                WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NOT NULL
                    THEN cont.ZFIRSTNAME || ' ' || cont.ZLASTNAME
                WHEN cont.ZFIRSTNAME IS NULL AND cont.ZLASTNAME IS NOT NULL
                    THEN cont.ZLASTNAME
                ELSE cont.ZPUBLICNICKNAME
            END AS CHAT,

            CASE
                WHEN m.ZISOWN = 1 THEN
                    'local user'

                WHEN m.ZSENDER IS NOT NULL THEN
                    CASE
                        WHEN sd.ZFIRSTNAME IS NOT NULL AND sd.ZLASTNAME IS NULL
                            THEN sd.ZFIRSTNAME
                        WHEN sd.ZFIRSTNAME IS NOT NULL AND sd.ZLASTNAME IS NOT NULL
                            THEN sd.ZFIRSTNAME || ' ' || sd.ZLASTNAME
                        WHEN sd.ZFIRSTNAME IS NULL AND sd.ZLASTNAME IS NOT NULL
                            THEN sd.ZLASTNAME
                        ELSE sd.ZPUBLICNICKNAME
                    END

                ELSE
                    CASE
                        WHEN conv.ZGROUPNAME IS NOT NULL
                            THEN conv.ZGROUPNAME
                        WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NULL
                            THEN cont.ZFIRSTNAME
                        WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NOT NULL
                            THEN cont.ZFIRSTNAME || ' ' || cont.ZLASTNAME
                        WHEN cont.ZFIRSTNAME IS NULL AND cont.ZLASTNAME IS NOT NULL
                            THEN cont.ZLASTNAME
                        ELSE cont.ZPUBLICNICKNAME
                    END
            END AS SENDER,
            CASE
                WHEN m.ZISOWN = 0 THEN
                    'local user'
                ELSE
                    CASE
                        WHEN conv.ZGROUPNAME IS NOT NULL
                            THEN conv.ZGROUPNAME
                        WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NULL
                            THEN cont.ZFIRSTNAME
                        WHEN cont.ZFIRSTNAME IS NOT NULL AND cont.ZLASTNAME IS NOT NULL
                            THEN cont.ZFIRSTNAME || ' ' || cont.ZLASTNAME
                        WHEN cont.ZFIRSTNAME IS NULL AND cont.ZLASTNAME IS NOT NULL
                            THEN cont.ZLASTNAME
                        ELSE cont.ZPUBLICNICKNAME
                    END 
                END AS RECEIVER,		
            m.ZREAD as "READ",
            m.ZID AS ZID,
            m.ZDELIVERED AS DELIVERED,
            m.ZSENT AS SENT,
            m.ZSENDFAILED AS SENDFAILED,
            m.ZREMOTESENTDATE AS REMOTESENT,
            m.ZDELIVERYDATE AS DELIVERYDATE,
            m.ZREADDATE AS READDATE,
            m.ZDELETEDAT AS DELETEDAT,
            m.ZLASTEDITEDAT AS EDITEDAT,
            m.ZPOINAME AS POINAME,
            m.ZPOIADDRESS AS POIADDRESS,
            m.ZREVERSEGEOCODINGRESULT AS GEOCODED,
            p.Z_NAME as "MTYPE",
            CASE 
                WHEN m.ZTEXT IS NOT NULL THEN m.ZTEXT
                WHEN m.ZCAPTION IS NOT NULL THEN m.ZCAPTION
                ELSE NULL
            END AS MESSAGE,
            CASE
                WHEN ad.ZDATA IS NOT NULL THEN ad.ZDATA
                WHEN vd.ZDATA IS NOT NULL THEN vd.ZDATA
                WHEN id.ZDATA IS NOT NULL THEN id.ZDATA
                WHEN fd.ZDATA IS NOT NULL THEN fd.ZDATA
                ELSE NULL
            END AS MEDIA,
            m.ZFILENAME AS FILENAME,
            m.ZMIMETYPE AS MIMETYPE,
            m.ZLATITUDE AS LATITUDE,
            m.ZLONGITUDE AS LONGITUDE,
            m.ZACCURACY AS ACCURACY
        FROM
            ZMESSAGE m
        JOIN
            Z_PRIMARYKEY p
            ON m.Z_ENT = p.Z_ENT
        LEFT JOIN ZAUDIODATA ad ON ad.Z_PK = m.ZAUDIO
        LEFT JOIN ZVIDEODATA vd ON vd.Z_PK = m.ZVIDEO
        LEFT JOIN ZIMAGEDATA id ON id.Z_PK = m.ZIMAGE
        LEFT JOIN ZFILEDATA fd ON fd.ZMESSAGE = m.Z_PK
        LEFT JOIN ZCONTACT sd ON sd.Z_PK = m.ZSENDER
        LEFT JOIN
            ZCONVERSATION conv
                ON m.ZCONVERSATION = conv.Z_PK
        LEFT JOIN
            ZCONTACT cont
                ON conv.ZCONTACT = cont.Z_PK;
        '''

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, chat_query))

    for record in db_records:
        m_type = record['MTYPE']
        # Core Data dates are seconds since 2001-01-01 UTC
        message_date = _cocoa(record['COCOA'])
        chat_id = record['C_ID']
        chat_name = record['CHAT']
        message_id = record['MID']
        sender = record['SENDER']
        receiver = record['RECEIVER']
        outgoing = record['OUT']
        message = record['MESSAGE']
        longitude = record['LONGITUDE']
        latitude = record['LATITUDE']
        accuracy = record['ACCURACY']
        attachment = record['MEDIA']
        filename = record['FILENAME']
        mimetype = record['MIMETYPE']
        mime = None
        if "image" in m_type.lower():
            mime = "image/jpeg"
        elif "video" in m_type.lower():
            mime = "video/mp4"
        elif "audio" in m_type.lower():
            mime = "audio/m4a"
        elif "file" in m_type.lower():
            if mimetype is not None:
                mime = mimetype
        attach_file = ''
        if attachment:
            if attachment[0] == 0x01:
                attach_blob = attachment[1:]
                attach_file_name = filename if filename else "embedded_file"
                attach_file = check_in_embedded_media("ThreemaData.sqlite", attach_blob, attach_file_name)
            elif attachment[0] == 0x02 and attachment[-1] == 0x00:
                try:
                    attach_uuid = str(attachment[1:-1].decode("ascii"))
                except UnicodeDecodeError:
                    attach_uuid = None
                if attach_uuid is not None:
                    media_local_path = f'.ThreemaData_SUPPORT/_EXTERNAL_DATA/{attach_uuid}'
                    if filename is not None:
                        attach_file_name = filename
                    else:
                        attach_file_name = Path(media_local_path).name
                    if mime is not None:
                        attach_file = check_in_media(media_local_path, attach_file_name, force_type=mime)
                    else:
                        attach_file = check_in_media(media_local_path, attach_file_name)

        if m_type == "SystemMessage":
            continue

        zid = record['ZID']
        data_list.append((
            message_date, _cocoa(record['REMOTESENT']), _cocoa(record['DELIVERYDATE']),
            _cocoa(record['READDATE']), _cocoa(record['EDITEDAT']), _cocoa(record['DELETEDAT']),
            outgoing, sender, chat_name, message, attach_file,
            record['DELIVERED'], record['READ'], record['SENT'], record['SENDFAILED'],
            chat_id, message_id, zid.hex() if isinstance(zid, bytes) else zid, receiver, m_type,
            latitude, longitude, accuracy, record['POINAME'], record['POIADDRESS'], record['GEOCODED']))

    data_headers = (
        ('Created', 'datetime'),
        ('Sent', 'datetime'),
        ('Delivered', 'datetime'),
        ('Read', 'datetime'),
        ('Last Edited', 'datetime'),
        ('Deleted', 'datetime'),
        'From Me',
        'Sender Name',
        'Chat',
        'Message',
        ('Attachment File', 'media'),
        'Delivered (as stored)',
        'Read (as stored)',
        'Sent (as stored)',
        'Send Failed (as stored)',
        'Conversation Row ID',
        'Message Row ID',
        'Message ID (ZID)',
        'Receiver',
        'Message Type',
        ('Latitude', 'latitude'),
        ('Longitude', 'longitude'),
        'Accuracy',
        'Place Name',
        'Place Address',
        'Reverse Geocoding Result',
    )

    return data_headers, data_list, source_path

@artifact_processor
def threema_users(context):
    source_path = get_file_path(context.get_files_found(), 'ThreemaData.sqlite')
    data_list = []

    user_query = '''
        SELECT
            ZCNCONTACTID AS CID,
            ZIDENTITY AS IDENTITY,
            ZFIRSTNAME AS FIRSTNAME,
            ZLASTNAME AS LASTNAME,
            ZPUBLICNICKNAME AS NICKNAME
        FROM
            ZCONTACT;
    '''

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, user_query))
    for record in db_records:
        c_id = record['CID']
        identity = record['IDENTITY']
        first_name = record['FIRSTNAME']
        last_name = record['LASTNAME']
        nickname = record['NICKNAME']

        data_list.append((identity, first_name, last_name, nickname, c_id))

    data_headers = (
        'Identity', 'First Name', 'Last Name', 'Nickname', 'CN Contact ID (as stored)')

    return data_headers, data_list, source_path
