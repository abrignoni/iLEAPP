# Airbnb App (com.airbnb.app)
# Author:  Marco Neumann (kalinko@be-binary.de)
# Version: 0.0.1
# 
# Tested with the following versions:
# 2025-04-23: iOS 18.4.1, App: 24.50.2

__artifacts_v2__ = {
    "airbnb_messages": {
        "name": "Airbnb - Messages",
        "description": "Messages stored in the Airbnb app's messaging database",
        "author": "Marco Neumann {kalinko@be-binary.de}",
        "creation_date": "2024-04-29",
        "last_update_date": "2026-12-22",
        "requirements": "Path, re",
        "category": "Travel & Vehicles",
        "notes": "Sent is set by this module: it is 1 when the sender user id equals the number in "
                 "the database file name and 0 otherwise. It is not a stored value. For multipart "
                 "messages only the first part's body is reported, message types other than text "
                 "and multipart get no body, and only the first matching database is read.",
        "paths": ('*/Containers/Data/Application/*/Library/Application Support/user_*_messaging_core.sqlite3*'),
        "output_types": "standard",
        "artifact_icon": "message",
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Thread ID',
                'conversationLabelColumn': 'Thread ID',
                'textColumn': 'Original Message',
                'directionColumn': 'Sent',
                'directionSentValue': 1,
                'timeColumn': 'Created Timestamp',
                'senderColumn': 'Sender Display Name'
                }
        }
    }
}

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import re

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records


def _utc(value):
    """A Unix time as a UTC datetime that keeps its fraction of a second, or the value itself when it is not one.

    Seconds, milliseconds, microseconds and nanoseconds are told apart by size, at the same
    limits as convert_unix_ts_to_utc, which drops the fraction.
    """
    if not value:
        return value
    try:
        number = Decimal(str(value))
        for limit, scale in ((10**16, 10**9), (10**13, 10**6), (10**10, 10**3)):
            if abs(number) >= limit:
                number /= scale
                break
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=int(number * 10**6))
    except (ArithmeticError, ValueError):
        return value


@artifact_processor
def airbnb_messages(context):
    files_found = [x for x in context.get_files_found() if x.endswith('.sqlite3')]

    # The account id is embedded in the database filename as _<digits>_. A build
    # that names it differently is not a reason to lose the messages, so the id
    # is reported empty rather than raising out of the artifact: the exception
    # would be an AttributeError, which no except sqlite3.Error here would catch.
    stem = Path(files_found[0]).stem
    account_match = re.search(r'(?<=_)\d+(?=_)', stem)
    user_account_id = int(account_match.group()) if account_match else ''

    query = ('''
        SELECT
        messages__created_at [Created Timestamp],
        messages__updated_at [Updated Timestamp],
        messages__fetched_at [Fetched Timestamp],
        m.messages__thread_id [Thread ID],
        m.messages__user_id [Sender User ID],
        m.messages__user_type [Sender User Type],
        u.users__display_name [Sender User Display Name],
        CASE messages__type
                WHEN 'multipart' THEN json_extract(m.messages__content, '$.sub_messages[0].content.body')
                WHEN 'text' THEN json_extract(m.messages__content, '$.body')
        END [Original Message],
        CASE messages__type
                WHEN 'multipart' THEN json_extract(m.messages__trasnlated_content, '$.sub_messages[0].content.body')
                WHEN 'text' THEN json_extract(m.messages__trasnlated_content, '$.body')
        END [Translated Message]
        FROM messages m
        LEFT JOIN users u ON m.messages__user_id = u.users__user_id
        LEFT JOIN threads t ON m.messages__thread_id = t.threads__id
    ''')

    db_records = get_sqlite_db_records(str(files_found[0]), query)

    data_list = []
    for row in db_records:
        created = _utc(row[0])
        updated = _utc(row[1])
        fetched = _utc(row[2])
        thread_id = row[3]
        sender_user_id = row[4]
        sender_user_type = row[5]
        sender_display_name = row[6]
        orig_message = row[7]
        trans_message = row[8]
        # check if it was sent by local account or received
        if sender_user_id == user_account_id:
            sent = 1
        else:
            sent = 0

        data_list.append(   (
            created,
            updated,
            fetched,
            sent,
            sender_display_name,
            thread_id,
            orig_message,
            sender_user_id,
            sender_user_type,
            trans_message,
        )
                        )

    data_headers = (
        ('Created Timestamp', 'datetime'),
        ('Updated Timestamp', 'datetime'),
        ('Fetched Timestamp', 'datetime'),
        'Sent',
        'Sender Display Name',
        'Thread ID',
        'Original Message',
        'Sender User ID',
        'Sender User Type',
        'Translated Message',
                    )

    return data_headers, data_list, files_found[0]
