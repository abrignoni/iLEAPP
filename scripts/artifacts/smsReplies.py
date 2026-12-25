__artifacts_v2__ = {
    "smsReplies": {
        "name": "SMS & iMessage - Inline Replies",
        "description": (
            "Messages, sent or received, stored as an inline reply (message.thread_originator_guid "
            "is set in sms.db), with the message that started the thread where it is found."),
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("One row per message row whose thread_originator_guid is set, or one per chat if the "
                 "message is linked to more than one. Originator is the message row whose guid equals that"
                 " value. The imessage-exporter project describes it as the first message in a thread of "
                 "replies "
                 "(https://github.com/ReagentX/imessage-exporter/blob/714e6e7a87600e75e6cef8a9c8785554251c06bf/imessage-database/src/tables/messages/message.rs#L281-L282)."
                 " It is not necessarily the message directly above the reply, and several replies can "
                 "name the same originator. Originator Found is No when no message row with that guid was "
                 "read. That does not show why the row is missing or that it was ever in this database. "
                 "Originator Text, Originator Sender and Originator Timestamp are then blank. Yes means "
                 "only that the row exists: a message in Recently Deleted can still have its row. Reply "
                 "Timestamp and Originator Timestamp are message.date converted to UTC. imessage-exporter "
                 "describes message.date as the time the message was written to the database "
                 "(https://github.com/ReagentX/imessage-exporter/blob/714e6e7a87600e75e6cef8a9c8785554251c06bf/imessage-database/src/tables/messages/message.rs#L246-L247)."
                 " Whether it equals the time the message was sent is not established. Sender is the "
                 "handle of a received reply and is blank when From Me is 1. Originator Sender is Me when "
                 "the originator has is_from_me set. Chat Identifier is chat.chat_identifier, which in a "
                 "group chat identifies the chat and not a person. A reply with no chat_message_join row, "
                 "as in Recently Deleted, has blank chat columns. Destination Caller ID is "
                 "message.destination_caller_id as stored. On the listed images it did not match the other"
                 " party's handle on any message that has both, so do not read it as the recipient of a "
                 "sent reply. Reply Text and Originator Text are message.text, or the text decoded from "
                 "attributedBody where text is empty. Reply Attachment Flag and Originator Attachment Flag"
                 " are message.cache_has_attachments of those two messages, as stored. How Messages sets "
                 "it is not established. On the listed images it is 1 on every message linked to an "
                 "attachment, 1 on one message linked to none (the same message on hc_ios18_7 and "
                 "hc_ios26), and 0 on the rest. A 1 does not show that someone sent a file: the one reply "
                 "with a 1 (on abe_ios16) is linked only to the files of a link preview. Originator "
                 "Attachment Flag is blank when Originator Found is No. The attachments are not listed "
                 "here. The object replacement character (U+FFFC) in a text marks the place of an "
                 "attachment "
                 "(https://github.com/ReagentX/imessage-exporter/blob/714e6e7a87600e75e6cef8a9c8785554251c06bf/imessage-database/src/tables/messages/body.rs#L44-L45)"
                 " and can be the whole text. Originator Part is thread_originator_part as stored, three "
                 "numbers separated by colons. imessage-exporter reads the first as the body part the "
                 "reply targets "
                 "(https://github.com/ReagentX/imessage-exporter/blob/714e6e7a87600e75e6cef8a9c8785554251c06bf/imessage-database/src/tables/messages/message.rs#L945-L954)."
                 " The meaning of the other two is not established. The images listed in sample_data hold "
                 "17 replies (16 distinct GUIDs) on 7 images. The rows do not establish that the sender "
                 "read the originator message before replying. A database with no thread_originator_guid "
                 "column gives no rows, as on the iOS 12.4 and 13.3.1 images listed."),
        "paths": ('*/Library/SMS/sms.db*',),
        "output_types": "standard",
        "artifact_icon": "corner-down-right",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 2 rows",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
        },
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, open_sqlite_db_readonly, null_absent_columns
from scripts.sms_deep import time_first, cocoa_to_utc, message_columns, message_text, messages_by_guid


@artifact_processor
def smsReplies(context):
    """ see artifact description """
    source_path = get_file_path(context.get_files_found(), "sms.db")
    data_headers = (
        ('Reply Timestamp', 'datetime'), 'From Me', 'Sender', 'Chat Identifier', 'Chat Name',
        'Reply Text', 'Reply Attachment Flag (as stored)', 'Originator Text',
        'Originator Attachment Flag (as stored)', 'Originator Sender', ('Originator Timestamp', 'datetime'),
        'Originator Found', 'Originator Part (as stored)', 'Service', 'Destination Caller ID',
        'Chat ID', 'Message Row ID', 'Message GUID', 'Originator GUID')
    data_list = []

    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return data_headers, data_list, source_path
    try:
        if 'thread_originator_guid' not in message_columns(db):
            return data_headers, data_list, source_path
        query = null_absent_columns(source_path, '''
            SELECT m.date, m.is_from_me, CASE WHEN m.is_from_me = 0 THEN h.id END,
                   c.chat_identifier, c.display_name, m.text, m.attributedBody,
                   m.thread_originator_guid, m.thread_originator_part, m.service,
                   m.destination_caller_id, cmj.chat_id, m.ROWID, m.guid, m.cache_has_attachments,
                   (SELECT o.cache_has_attachments FROM message o WHERE o.guid = m.thread_originator_guid)
            FROM message m
            LEFT JOIN handle h ON h.ROWID = m.handle_id
            LEFT JOIN chat_message_join cmj ON cmj.message_id = m.ROWID
            LEFT JOIN chat c ON c.ROWID = cmj.chat_id
            WHERE m.thread_originator_guid IS NOT NULL AND m.thread_originator_guid != ''
            ORDER BY m.date, m.ROWID
        ''')
        rows = db.execute(query).fetchall()
        originators = messages_by_guid(db, {row[7] for row in rows})
    finally:
        db.close()

    for (date, from_me, sender, chat_identifier, chat_name, text, body, originator_guid,
         originator_part, service, caller_id, chat_id, rowid, guid, attachment_flag,
         originator_attachment_flag) in rows:
        originator = originators.get(originator_guid)
        if originator:
            _rowid, o_date, o_from_me, o_sender, o_text = originator
            found = ('Yes', o_text or '', 'Me' if o_from_me else (o_sender or ''),
                     cocoa_to_utc(o_date))
        else:
            found = ('No', '', '', '')
        data_list.append((
            cocoa_to_utc(date), from_me, sender or '', chat_identifier or '', chat_name or '',
            message_text(text, body) or '', attachment_flag, found[1], originator_attachment_flag,
            found[2], found[3], found[0],
            originator_part or '', service or '', caller_id or '', chat_id, rowid, guid,
            originator_guid))
    return time_first(data_headers, data_list) + (source_path,)
