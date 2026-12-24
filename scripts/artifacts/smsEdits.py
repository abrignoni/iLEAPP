__artifacts_v2__ = {
    "smsEditHistory": {
        "name": "SMS & iMessage - Edit History",
        "description": "The versions stored for an edited message part, read from the edit history in "
                       "message.message_summary_info (key ec), with the time of each version.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per stored version of one edited part of a message whose "
                 "message_summary_info holds an ec (edit history) entry, whether or not date_edited "
                 "is set. Version is the position in the stored list (1 is the first stored version) "
                 "and Versions in Part is the list length. Version Timestamp is the d value stored "
                 "with the version, Cocoa seconds converted to UTC. Last Edited Timestamp is "
                 "date_edited, converted to UTC, and is blank when date_edited is 0. On the images "
                 "listed in sample_data, 31 stored messages (28 distinct GUIDs) hold an edit "
                 "history. On 9 of them (8 on fsfull002_ios17 and 1 on dexter_ios18) date_edited is "
                 "0, and why is not established. On the other 22 it equals the time of the last "
                 "stored version to within 2 ms. On all 31 the first version's time equals the "
                 "message date, also to within 2 ms. Version Text is the text of the "
                 "NSAttributedString (typedstream) stored with the version. It is blank when the "
                 "stored text is empty or cannot be decoded. The keys ec, otr, d and t, and the "
                 "order of the list (the first item is the original text and the last is the current "
                 "text), follow the imessage-exporter project "
                 "(https://github.com/ReagentX/imessage-exporter/blob/4d90fc8d20a745c0a8acc1e01c0631c4bab89cb4/imessage-database/src/message_types/edited.rs#L81-L96). "
                 "Current Version marks the last stored version, whose text equals the one in "
                 "attributedBody on all 31 messages. Edit Count is Versions in Part minus 1 and "
                 "relies on that list order. Original Text Length is the le value of the otr entry "
                 "for the part, as stored. The source does not define le. It equalled the length of "
                 "the first version's text, counted in UTF-16 units, on all 31 messages. Part is the "
                 "number of the edited part and was 0 on all 31. The ep (edited parts) list is not "
                 "reported because it repeated Part. Service is message.service as stored and can be "
                 "SMS: one edited message on dexter_ios18 has Service SMS and was_downgraded 1. The "
                 "rows do not establish who edited or from which device. The euh key is not decoded. "
                 "A database with no date_edited column gives no rows.",
        "paths": ('*/Library/SMS/sms.db*',),
        "output_types": "standard",
        "artifact_icon": "edit",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 8 rows",
            "dexter_ios18": "iOS 18.3.2 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 2 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 14 rows",
            "felix_ios17": "iOS 17.6.1 | 2 rows",
            "fsfull002_ios17": "iOS 17.1 | 21 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
    "smsUnsentMessages": {
        "name": "SMS & iMessage - Unsent Message Parts",
        "description": ("Message parts marked retracted (unsent) in message.message_summary_info (key rp), with "
                 "the time stored in date_edited and the length stored for the part (key otr, value le)."),
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per part listed in the rp (retracted parts) list of message_summary_info, "
                 "whether or not date_edited is set, and one row with a blank Unsent Part for a "
                 "message whose date_retracted is set and that has no rp entry. The rp and otr keys "
                 "follow the imessage-exporter project "
                 "(https://github.com/ReagentX/imessage-exporter/blob/4d90fc8d20a745c0a8acc1e01c0631c4bab89cb4/imessage-database/src/message_types/edited.rs#L81-L96). "
                 "date_edited (message has an unsent part) is date_edited, converted to UTC. It is one time per message, "
                 "edits set it too, and it does not name the action, so it is the unsend time only "
                 "when the unsend was the last change to the message. It is blank when date_edited "
                 "is 0, and the unsend then has no time in this report. On the images listed in "
                 "sample_data, 19 stored messages (17 distinct GUIDs) hold an rp entry, one part "
                 "each. On 3 of them (all on fsfull002_ios17) date_edited is 0, and why is not "
                 "established. On the other 16 it is 3.9 to 83.7 seconds after the message date. The "
                 "19 messages hold no text and no attributedBody. Original Text Length is the le "
                 "value of the otr entry for the part, as stored. No source consulted defines le. On "
                 "the 31 edited messages of the same images, which keep the first version, it "
                 "equalled the length of that version in UTF-16 units. On an unsent part it cannot "
                 "be checked, because the text is gone. Remaining Text is the text still stored on "
                 "the message. It is blank when none is left, and also when the stored text cannot "
                 "be decoded. Parts Remaining (as stored) is message.part_count. Its meaning is not "
                 "established: it was 0 on the 19 messages and also on 11 that still hold text (9 "
                 "distinct GUIDs, on felix23_ios16, felix_ios17 and iphone11_ios17), so a 0 does not "
                 "show that nothing remains. Retracted Timestamp is date_retracted, converted to UTC "
                 "on the assumption that it is stored like the other message dates, and blank when "
                 "0. It was 0 on all 2,410 stored messages of the 21 images that have the column, so "
                 "neither its unit nor its meaning is confirmed. A message that was deleted from the "
                 "database leaves no row, so an empty result is not evidence that nothing was "
                 "unsent. The rows do not establish who unsent the message or from which device. A "
                 "database with no date_edited column gives no rows.",
        "paths": ('*/Library/SMS/sms.db*',),
        "output_types": "standard",
        "artifact_icon": "message-off",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "abe_ios16": "iOS 16.5 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 8 rows",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, get_file_path, open_sqlite_db_readonly, null_absent_columns
from scripts.sms_deep import (time_first, cocoa_to_utc, message_columns, message_text, summary_info,
                              typedstream_text)

MESSAGE_CONTEXT = '''
        SELECT m.ROWID, m.guid, m.date, m.date_edited, {retracted}, m.is_from_me,
               CASE WHEN m.is_from_me = 0 THEN h.id END, c.chat_identifier, c.display_name,
               cmj.chat_id, m.service, m.destination_caller_id, m.text, m.attributedBody,
               m.message_summary_info, {part_count}
        FROM message m
        LEFT JOIN handle h ON h.ROWID = m.handle_id
        LEFT JOIN chat_message_join cmj ON cmj.message_id = m.ROWID
        LEFT JOIN chat c ON c.ROWID = cmj.chat_id
        WHERE {where}
        ORDER BY m.date, m.ROWID
'''


def read_rows(source_path, key, or_retracted=False):
    """Rows of the messages whose message_summary_info has the given key, with their context, and
    with or_retracted also those whose date_retracted is set; [] when the columns are absent.

    The key decides, not date_edited, which can be 0 on a message that holds an edit history. The
    summaries are read on their own first, so the wide query runs on the matching messages only.
    """
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    try:
        columns = message_columns(db)
        if 'message_summary_info' not in columns or 'date_edited' not in columns:
            return []
        retracted = 'm.date_retracted' if 'date_retracted' in columns else 'NULL'
        part_count = 'm.part_count' if 'part_count' in columns else 'NULL'
        rowids = [str(rowid) for rowid, blob in db.execute(
            'SELECT ROWID, message_summary_info FROM message WHERE message_summary_info IS NOT NULL')
                  if summary_info(blob).get(key)]
        where = f'm.ROWID IN ({",".join(rowids)})'
        if or_retracted:
            where = f'({where} OR {retracted} > 0)'
        query = null_absent_columns(source_path, MESSAGE_CONTEXT.format(
            retracted=retracted, part_count=part_count, where=where))
        return db.execute(query).fetchall()
    finally:
        db.close()


def part_sort_key(part):
    return (0, int(part)) if str(part).isdigit() else (1, str(part))


@artifact_processor
def smsEditHistory(context):
    """ see artifact description """
    source_path = get_file_path(context.get_files_found(), "sms.db")
    data_headers = (
        ('Version Timestamp', 'datetime'), 'Part', 'Version', 'Versions in Part', 'Current Version',
        'Version Text', 'Edit Count', ('Message Timestamp', 'datetime'),
        ('Last Edited Timestamp', 'datetime'), 'Original Text Length',
        'From Me', 'Sender', 'Chat Contact ID', 'Chat Name', 'Service', 'Destination Caller ID',
        'Chat ID', 'Message Row ID', 'Message GUID')
    data_list = []
    rows = read_rows(source_path, 'ec')
    for row in rows:
        (rowid, guid, date, edited, _retracted, from_me, sender, chat_identifier, chat_name,
         chat_id, service, caller_id, _text, _body, summary_blob, _parts) = row
        info = summary_info(summary_blob)
        history = info.get('ec')
        if not isinstance(history, dict):
            continue
        original_range = info.get('otr') if isinstance(info.get('otr'), dict) else {}
        for part in sorted(history, key=part_sort_key):
            versions = history[part]
            if not isinstance(versions, list):
                continue
            span = original_range.get(part) if isinstance(original_range.get(part), dict) else {}
            for number, version in enumerate(versions, start=1):
                if not isinstance(version, dict):
                    continue
                data_list.append((
                    cocoa_to_utc(version.get('d')), part, number, len(versions),
                    'Yes' if number == len(versions) else '',
                    typedstream_text(version.get('t')) or '', len(versions) - 1,
                    cocoa_to_utc(date), cocoa_to_utc(edited),
                    span.get('le', ''), from_me, sender or '',
                    chat_identifier or '', chat_name or '', service or '', caller_id or '',
                    chat_id, rowid, guid))
    return time_first(data_headers, data_list) + (source_path,)


@artifact_processor
def smsUnsentMessages(context):
    """ see artifact description """
    source_path = get_file_path(context.get_files_found(), "sms.db")
    data_headers = (
        ('date_edited (message has an unsent part)', 'datetime'), 'Unsent Part', 'Original Text Length',
        'Remaining Text', 'Parts Remaining (as stored)', ('Message Timestamp', 'datetime'),
        ('Retracted Timestamp', 'datetime'), 'From Me', 'Sender', 'Chat Contact ID',
        'Chat Name', 'Service', 'Destination Caller ID', 'Chat ID', 'Message Row ID',
        'Message GUID')
    data_list = []
    rows = read_rows(source_path, 'rp', or_retracted=True)
    for row in rows:
        (rowid, guid, date, edited, retracted, from_me, sender, chat_identifier, chat_name,
         chat_id, service, caller_id, text, body, summary_blob, part_count) = row
        info = summary_info(summary_blob)
        retracted_parts = info.get('rp')
        if not isinstance(retracted_parts, list):
            retracted_parts = []
        if not retracted_parts and not retracted:
            continue
        original_range = info.get('otr') if isinstance(info.get('otr'), dict) else {}
        remaining = message_text(text, body) or ''
        parts = retracted_parts or ['']
        for part in parts:
            span = original_range.get(str(part)) if isinstance(original_range.get(str(part)), dict) else {}
            data_list.append((
                cocoa_to_utc(edited), part, span.get('le', ''), remaining,
                '' if part_count is None else part_count, cocoa_to_utc(date),
                cocoa_to_utc(retracted), from_me, sender or '', chat_identifier or '',
                chat_name or '', service or '', caller_id or '', chat_id, rowid, guid))
    return time_first(data_headers, data_list) + (source_path,)
