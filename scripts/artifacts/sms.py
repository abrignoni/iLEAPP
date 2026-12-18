__artifacts_v2__ = {
    "sms": {
        "name": "SMS",
        "description": "Messages from the message table in sms.db with their chat, handle and "
                       "attachments, with no filter on the service (SMS, iMessage, RCS).",
        "author": "@AlexisBrignoni, @XperyLab, @ydkhatri, @tobraha, @snoop168",
        "creation_date": "2020-04-30",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Messaging",
        "notes": "A message with more than one attachment is reported once per attachment, so rows can "
                 "outnumber messages. An attachment row that no message_attachment_join row links to a "
                 "message is not reported. Message is message.text, or the text decoded from "
                 "attributedBody where text is empty. Message Timestamp, Read Timestamp and Delivered "
                 "Timestamp are message.date, date_read and date_delivered, stored in nanoseconds since "
                 "2001-01-01 UTC and shown in UTC (imessage-database/src/util/dates.rs at commit "
                 "4d90fc8d, lines 4 and 25). That file says older databases store seconds (lines "
                 "54-55). None of the eight images held a value in seconds. imessage-exporter documents "
                 "them as when the message was written to the database, when it was read and when it "
                 "was delivered (imessage-database/src/tables/messages/message.rs at commit 4d90fc8d, "
                 "lines 196-201). A stored 0 is shown as blank. Attachment Created Date is "
                 "attachment.created_date, stored in seconds since 2001-01-01 on the eight images and "
                 "shown in UTC. Which event it marks is not established. Is Sent, Is Delivered and Is "
                 "Read are message.is_sent, is_delivered and is_read as stored, shown as Yes for 1 and "
                 "blank for 0. Is Delivered is set on most received rows, where its meaning is not "
                 "established. On a sent message Is Read can be set with no Read Timestamp: 110 of 275 "
                 "sent messages with the flag set on the eight images, all on dexter_ios18, "
                 "fsfull002_ios17 and hickman_ios14. imessage-exporter documents is_read as true when "
                 "the message was read by the recipient (message.rs at commit 4d90fc8d, lines 204-205). "
                 "What the flag means on a sent message with no Read Timestamp is not established. "
                 "Service is message.service as stored (SMS, iMessage and RCS were seen on the tested "
                 "images). Sender is the handle joined to a received row through message.handle_id, "
                 "which imessage-exporter documents as the sender handle row ID (message.rs at commit "
                 "4d90fc8d, line 190). It is left blank on sent rows and on received rows that record "
                 "no handle. Account is message.account as stored and can be empty on a sent row (69 "
                 "of 115 sent messages on dexter_ios18). On eight images "
                 "(abe_ios16, dexter_ios18, fsfull002_ios17, hc_ios18_7, hickman_ios14, "
                 "hill_iphone15pro_ios26, iphone11_ios17, wilkerson_iphone16_ios26) the received "
                 "messages that record no handle were 37 rows with item_type 1 to 4: 23 group changes "
                 "(participant removed or name change, "
                 "https://github.com/ReagentX/imessage-exporter/blob/"
                 "4d90fc8d20a745c0a8acc1e01c0631c4bab89cb4/imessage-database/src/tables/messages/models/"
                 "group_action.rs#L41-L51), 5 with item_type 3 and group_action_type 3, which that code does not name, and 9 "
                 "shared location starts or stops (item_type 4, "
                 "https://github.com/ReagentX/imessage-exporter/blob/"
                 "4d90fc8d20a745c0a8acc1e01c0631c4bab89cb4/imessage-database/src/tables/messages/"
                 "message.rs#L819-L828). Chat Participants lists the handles joined to the message's "
                 "chat through chat_handle_join, comma separated. Chat Contact ID is "
                 "chat.chat_identifier as stored, read from a different table, and the query does not "
                 "compare the two. In a group chat, Chat Contact ID holds the chat identifier as stored "
                 "and Chat Participants is where a phone number or email is found. Chat Name is "
                 "chat.display_name as stored. The chat of a message is read from chat_message_join. "
                 "When a message has no chat_message_join row, its chat is read from "
                 "chat_recoverable_message_join, which imessage-exporter documents as the recently "
                 "deleted messages table (imessage-database/src/tables/table.rs at commit 4d90fc8d, "
                 "lines 269-270), and Recoverable delete_date is that row's delete_date (nanoseconds since 2001-01-01, "
                 "shown in UTC). It is blank on every other row. If a message had more than one such "
                 "row, the one with the latest delete_date is used. This was not seen on the eight "
                 "images. Which event delete_date marks is not established: on dexter_ios18 (25 "
                 "messages) and hill_iphone15pro_ios26 (34) it equals message.date on every such "
                 "message, and on the three other images that hold such messages (abe_ios16, "
                 "hc_ios18_7, iphone11_ios17, 7 messages) it is 1.6 to 107 seconds after it. On the "
                 "eight images, every message with a chat_recoverable_message_join row had no "
                 "chat_message_join row and had one chat_recoverable_message_join row (66 messages); "
                 "the same messages are listed in SMS & iMessage - Recently Deleted Messages. A "
                 "message in neither table has blank chat columns (2 messages on dexter_ios18). Sender "
                 "still resolves for it where a handle is recorded (the one received message of the "
                 "two). Attachment Stored Path is attachment.filename as stored. Attachment File is "
                 "filled only where the stored path names a file found under Library/SMS/Attachments "
                 "or Library/SMS/StickerCache. Where it does not, the stored path is still shown. "
                 "imessage-exporter documents attachment.filename as the path to the file on disk "
                 "(imessage-database/src/tables/attachment.rs at commit 4d90fc8d, lines 161-162). An "
                 "HEIC attachment is shown as a JPEG or PNG copy when it can be converted, and the "
                 "media source path still names the stored file. When it cannot be converted "
                 "(heicreader is not available, or decoding fails), the original HEIC file is "
                 "attached and the run log says so. "
                 "Destination Caller ID is message.destination_caller_id as "
                 "stored, documented by Josh Hickman as the number of the account used to send or "
                 "receive the message, which is what separates the lines on a dual SIM device "
                 "(thebinaryhick.blog, Mo' SIMs, Mo' Problems: Examining Phones with Dual SIMs, 6 "
                 "December 2022). On the eight images it was filled on all 495 sent messages and on 966 "
                 "of 995 received messages. An image can hold more than one line in this column "
                 "(dexter_ios18 and hickman_ios14 hold two). One line can appear in more than one "
                 "spelling, as bare digits, +E.164, or with a tel: prefix, so two values that differ as "
                 "text can be the same line: count lines after removing the tel: prefix and the plus "
                 "sign.",
        "paths": ('*/Library/SMS/sms.db*',
                  '*/Library/SMS/Attachments/*',
                  '*/Library/SMS/StickerCache/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 107 rows",
            "dexter_ios18": "iOS 18.3.2 | 300 rows",
            "fsfull002_ios17": "iOS 17.1 | 253 rows",
            "hc_ios18_7": "iOS 18.7.8 | 126 rows",
            "iphone11_ios17": "iOS 17.3 | 99 rows",
            "iphone12_ios18": "iOS 18.7 | 27 rows",
            "iphone14plus_ios18": "iOS 18.0 | 13 rows",
            "otto_ios17": "iOS 17.5.1 | 223 rows",
            "felix_ios17": "iOS 17.6.1 | 69 rows",
            "abe_ios16": "iOS 16.5 | 211 rows",
            "felix23_ios16": "iOS 16.5 | 57 rows",
            "hickman_ios13": "iOS 13.3.1 | 42 rows",
            "hickman_ios14": "iOS 14.3 | 106 rows",
            "jess_ios15": "iOS 15.0.2 | 13 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 185 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 245 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Chat ID",
                "conversationLabelColumn": "Chat Contact ID",
                "textColumn": "Message",
                "directionColumn": "From Me",
                "directionSentValue": 1,
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sender",
                "sentMessageLabelColumn": "Destination Caller ID",
                "mediaColumn": "Attachment File"
            }
        }
    }
}

import os

import pandas as pd

from scripts.artifact_report import ArtifactHtmlReport
from scripts.chat_rendering import render_chat, chat_HTML
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, \
    convert_cocoa_core_data_ts_to_utc, check_in_media, lava_get_full_media_info, logfunc

import typedstream


def parse_typedstream(buffer):
    """Parse NSAttributedString from typedstream format.
    
    Args:
        buffer: The attributedBody buffer from the database (bytes)
        
    Returns:
        str or None: The parsed text string, or None if parsing fails
    """
    try:
        root = typedstream.unarchive_from_data(buffer)
    except (ValueError, TypeError, OSError):
        return None

    # Handle GenericArchivedObject with contents list (NSMutableAttributedString)
    if hasattr(root, 'contents') and root.contents:
        # First item typically contains the string value (NSMutableString)
        first_item = root.contents[0]
        if hasattr(first_item, 'value') and hasattr(first_item.value, 'value'):
            return first_item.value.value

    return None

@artifact_processor
def sms(context):
    """ see artifact description """
    source_path = get_file_path(context.get_files_found(), "sms.db")
    data_list = []

    query = '''
    select
    message.date,
    message.date_read,
    message.text as "Message",
    message.service as "Service",
    case
        when message.is_from_me = 0
        then 'Incoming'
        when message.is_from_me = 1
        then 'Outgoing'
    end as "Message Direction",
    case 
        when message.is_sent = 0
        then ''
        when message.is_sent = 1
        then 'Yes'
    end as "Message Sent",
    case
        when message.is_delivered = 0
        then ''
        when message.is_delivered = 1
        then 'Yes'
    end as "Message Delivered",
    case
        when message.is_read = 0
        then ''
        when message.is_read = 1
        then 'Yes'
    end as "Message Read",
    message.account as "Account",
    chat.account_login as "Account Login",
    chat.chat_identifier as "Chat Contact ID",
    attachment.transfer_name as "Attachment Name",
    attachment.filename as "Attachment Path",
    attachment.created_date,
    attachment.mime_type as "Attachment Mimetype",
    attachment.total_bytes as "Attachment Size",
    message.rowid as "Message Row ID",
    coalesce(chat_message_join.chat_id, {rec_chat}) as "Chat ID",
    message.is_from_me as "From Me",
    message.attributedBody,
    message.date_delivered,
    message.guid as "Message GUID",
    case when message.is_from_me = 0 then handle.id end as "Sender",
    chat.display_name as "Chat Name",
    (select group_concat(id) from
        (select distinct handle.id as id from chat_handle_join
         join handle on handle.ROWID = chat_handle_join.handle_id
         where chat_handle_join.chat_id = chat.ROWID
         order by id)) as "Chat Participants",
    message.destination_caller_id as "Destination Caller ID",
    {rec_delete} as "Recoverable delete_date"
    from message
    left join handle on message.handle_id = handle.ROWID
    left join message_attachment_join on message.ROWID = message_attachment_join.message_id
    left join attachment on message_attachment_join.attachment_id = attachment.ROWID
    left join chat_message_join on message.ROWID = chat_message_join.message_id
    {rec_join}
    left join chat on chat.ROWID = coalesce(chat_message_join.chat_id, {rec_chat})
    '''

    # A message whose chat_message_join row is gone can still name its chat in
    # chat_recoverable_message_join (recently deleted). Read it only for such a
    # message, and pick one row per message so a message never gets two rows.
    rec_table = list(get_sqlite_db_records(
        source_path,
        "select name from sqlite_master where type = 'table' "
        "and name = 'chat_recoverable_message_join'"))
    if rec_table:
        query = query.format(
            rec_chat='rec.chat_id', rec_delete='rec.delete_date',
            rec_join='''left join chat_recoverable_message_join rec
        on chat_message_join.message_id is null
        and rec.ROWID = (select r2.ROWID from chat_recoverable_message_join r2
                         where r2.message_id = message.ROWID
                         order by r2.delete_date desc, r2.chat_id limit 1)''')
    else:
        query = query.format(rec_chat='NULL', rec_delete='NULL', rec_join='')

    data_headers = (
        ('Message Timestamp', 'datetime'),
        ('Read Timestamp', 'datetime'),
        ('Delivered Timestamp', 'datetime'),
        ('Attachment Created Date', 'datetime'),
        ('Recoverable delete_date', 'datetime'),
        'From Me',
        'Sender',
        'Chat Contact ID',
        'Message',
        ('Attachment File', 'media'),
        'Chat Name',
        'Chat Participants',
        'Service',
        'Message Direction',
        'Is Sent',
        'Is Delivered',
        'Is Read',
        'Account',
        'Account Login',
        'Destination Caller ID',
        'Attachment Name',
        'Attachment Stored Path',
        'Attachment Mimetype',
        'Attachment Size (Bytes)',
        'Message Row ID',
        'Message GUID',
        'Chat ID',
    )


    # NOTE: moved the definition outside to avoid creating a new function object
    #   on every turn of the loop
    def fix_cocoa_date(ts):
        if not ts or ts == '': return ''
        if ts > 1000000000000000: # Nanoseconds
            ts = ts / 1000000000
        return convert_cocoa_core_data_ts_to_utc(ts)
    
    db_records = get_sqlite_db_records(source_path, query)
    
    for record in db_records:

        message_timestamp = fix_cocoa_date(record[0])
        read_timestamp = fix_cocoa_date(record[1])
        attachment_timestamp = fix_cocoa_date(record[13])
        delivered_timestamp = fix_cocoa_date(record[20])
        delete_date = fix_cocoa_date(record[26])
        
        # Use message.text if available, otherwise try to parse from attributedBody
        message_text = record[2]
        if not message_text and record[19]:
            message_text = parse_typedstream(record[19])

        attachment_path = record[12]
        media_ref_id = None
        if attachment_path:
            clean_path = '*' + attachment_path.replace('~', '', 1)
            # Some attachments are directories (e.g. bundle-style payloads);
            # check_in_media can only ingest regular files.
            extraction_path = context.get_source_file_path(clean_path)
            if extraction_path and os.path.isdir(extraction_path):
                logfunc(f'Skipped media check-in for "{record[11]}": attachment is a directory')
            else:
                media_ref_id = check_in_media(clean_path, record[11])

        data_list.append((
            message_timestamp,
            read_timestamp,
            delivered_timestamp,
            attachment_timestamp,
            delete_date,
            record[18],
            record[22],
            record[10],
            message_text,
            media_ref_id,
            record[23],
            record[24],
            record[3],
            record[4],
            record[5],
            record[6],
            record[7],
            record[8],
            record[9],
            record[25],
            record[11],
            record[12],
            record[14],
            record[15],
            record[16],
            record[21],
            record[17],
        ))

    def copy_attachments(rec):
        media_ref_id = rec["Attachment File"]
        if media_ref_id:
            media_item = lava_get_full_media_info(media_ref_id)
            if media_item:
                return media_item['extraction_path']
        return None

    # The threaded chat view is only rendered when there are messages;
    # an empty DataFrame breaks the pandas apply in render_chat.
    if data_list:
        sms_df = pd.DataFrame(data_list,
                              columns=['data-time',
                                       'Read Timestamp',
                                       'Delivered Timestamp',
                                       'Attachment Created Date',
                                       'Recoverable delete_date',
                                       'from_me',
                                       'Sender',
                                       'data-name',
                                       'message',
                                       'Attachment File',
                                       'Chat Name',
                                       'Chat Participants',
                                       'Service',
                                       'Message Direction',
                                       'Is Sent',
                                       'Is Delivered',
                                       'Is Read',
                                       'Account',
                                       'Account Login',
                                       'Destination Caller ID',
                                       'Attachment Name',
                                       'Attachment Stored Path',
                                       'content-type',
                                       'Attachment Size (Bytes)',
                                       'message-id',
                                       'Message GUID',
                                       'Chat ID'])

        sms_df["file-path"] = sms_df.apply(copy_attachments, axis=1)

        report = ArtifactHtmlReport('SMS & iMessage - Messages (Threaded)')
        report.start_artifact_report(context.get_report_folder(), 'SMS & iMessage - Messages (Threaded)')
        report.add_script()
        report.write_lead_text(
            f'SMS & iMessage Messages (Threaded) located at: {context.get_relative_path(source_path)}')
        report.write_raw_html(chat_HTML)
        report.add_script(render_chat(sms_df))
        report.end_artifact_report()

    return data_headers, data_list, source_path
