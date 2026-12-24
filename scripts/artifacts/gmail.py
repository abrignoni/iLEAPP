__artifacts_v2__ = {
    "gmailOfflineSearch": {
        "name": "Gmail - Offline Search",
        "description": "Parses Gmail offline search content",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-10-15",
        "version": "0.0.2",
        "date": "2024-03-20",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Email",
        "notes": ("Rows come from offline_search_content, the content table of the app's offline_search "
                 "FTS5 table. The CREATE statement of offline_search in the same store names its columns "
                 "in order: score, itemServerPermId, messageServerPermId, from, to, cc, bcc, subject, "
                 "body, has. Thread ID is itemServerPermId and Message ID is messageServerPermId. "
                 "Timestamp is the score value read as Unix milliseconds, in UTC to the whole second. The "
                 "score equals a display_timestamp_ms of the same thread in the account's sqlitedb on 665 "
                 "of the 683 rows that could be matched on abe_ios16, dexter_ios18, iphone11_ios17 and "
                 "otto_ios17; which event it marks, such as sending or receipt, is not established. Has is"
                 " the has value as stored: the word attachment on 6 of 321 rows on iphone11_ios17, 5 of "
                 "206 on hickman_ios15, 3 of 18 on iphone14plus_ios18 and 1 of 21 on magnet_ios16, and "
                 "blank on every row on the other listed images. Whether a blank means the message had no "
                 "attachment is not established. The stored sender is split at its last comma when an "
                 "email address follows it: the text before it is Sender Name and the address is Sender "
                 "Email. A sender that is only an address is reported in Sender Email, and any other text,"
                 " such as the stored (unknown sender), is reported whole in Sender Name. An account "
                 "directory under Library/Application Support/data/ can carry its own searchsqlitedb; "
                 "every matched store is read, in sorted path order. The Account column reports the name "
                 "of the account directory the row's store sits under. On adams_iphone12mini and "
                 "hill_iphone15pro_ios26 that name is an identifier, not an email address; on the other "
                 "listed images it is shaped like an email address. Not every account directory holds one:"
                 " on magnet_ios16, which has two accounts, only one had an offline search store. A store "
                 "that cannot be opened or queried is logged and skipped without dropping the other "
                 "accounts' rows."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/data/*/searchsqlitedb*',),
        "multiline_columns": ["Body"],
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "search",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Gmail - Email by Google 6.0.250915 | 176 rows",
            "iphone11_ios17": "iOS 17.3 | Gmail - Email by Google 6.0.231127 | 321 rows",
            "iphone14plus_ios18": "iOS 18.0 | Gmail - Email by Google 6.0.251201 | 18 rows",
            "otto_ios17": "iOS 17.5.1 | Gmail - Email by Google 6.0.240729 | 305 rows",
            "abe_ios16": "iOS 16.5 | Gmail - Email by Google 6.0.230528 | 430 rows",
            "jess_ios15": "iOS 15.0.2 | Gmail - Email by Google 6.0.211226 | 81 rows",
            "magnet_ios16": "iOS 16.1.1 | Gmail - Email by Google 6.0.221127 | 21 rows",
            "adams_iphone12mini": "iOS 17.1.1 | com.google.Gmail | 218 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | com.google.Gmail | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | com.google.Gmail | 206 rows",
        }
    },
    "gmailLabelDetails": {
        "name": "Gmail - Label Details",
        "description": "Parses Gmail label details",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-10-15",
        "last_update_date": "2026-12-24",
        "version": "0.0.2",
        "date": "2024-03-20",
        "requirements": "none",
        "category": "Email",
        "notes": ("One row per label per account store. Label is label_server_perm_id as stored: an "
                 "identifier, such as ^i, whose meaning is not established here and for which no display "
                 "name is reported. Unread Count, Total Count and Unseen Count are the stored values, and "
                 "a blank means the store holds no value, not zero. Whether they count messages or threads"
                 " is not established, and Total Count can be larger than the number of messages the store"
                 " holds: the largest was over five times the number of item_messages rows in the same "
                 "store on abe_ios16 and iphone11_ios17. An account directory under Library/Application "
                 "Support/data/ can hold its own sqlitedb; every matched store is read, in sorted path "
                 "order, and the Account column reports the name of the account directory the row's store "
                 "sits under. On adams_iphone12mini and hill_iphone15pro_ios26 that name is an identifier,"
                 " not an email address; on the other listed images it is shaped like an email address. A "
                 "store that cannot be opened or queried is logged and skipped without dropping the other "
                 "accounts' rows. On magnet_ios16, which has two accounts, one account's label rows were "
                 "entirely in the WAL sidecar, so the sidecars must travel with the evidence."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/data/*/sqlitedb*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "tag",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.google.Gmail | 30 rows",
            "dexter_ios18": "iOS 18.3.2 | Gmail - Email by Google 6.0.250915 | 35 rows",
            "iphone11_ios17": "iOS 17.3 | Gmail - Email by Google 6.0.231127 | 31 rows",
            "iphone14plus_ios18": "iOS 18.0 | Gmail - Email by Google 6.0.251201 | 33 rows",
            "otto_ios17": "iOS 17.5.1 | Gmail - Email by Google 6.0.240729 | 33 rows",
            "abe_ios16": "iOS 16.5 | Gmail - Email by Google 6.0.230528 | 31 rows",
            "jess_ios15": "iOS 15.0.2 | Gmail - Email by Google 6.0.211226 | 30 rows",
            "magnet_ios16": "iOS 16.1.1 | Gmail - Email by Google 6.0.221127 | 59 rows across 2 account stores",
            "adams_iphone12mini": "iOS 17.1.1 | com.google.Gmail | 35 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | com.google.Gmail | 29 rows",
            "hickman_ios15": "iOS 15.3.1 | com.google.Gmail | 31 rows",
        }
    }
}

import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, convert_ts_human_to_utc, \
    null_absent_columns


def _read_account_stores(context, store_name, query, label):
    """Yields (account, store path, rows) for every matched Gmail store.

    The Gmail container keeps one store per account directory under
    Library/Application Support/data/, so files_found can hold several,
    plus their -wal/-shm sidecars. Stores are read in sorted path order so
    the output cannot depend on the platform's directory listing order, and
    each store is attributed to the account directory it sits under. A store
    that cannot be opened or queried is logged and skipped so it cannot cost
    the other accounts their rows.
    """
    stores = sorted(str(p) for p in context.get_files_found()
                    if os.path.basename(str(p)) == store_name)
    for store_path in stores:
        account = os.path.basename(os.path.dirname(store_path))
        db = open_sqlite_db_readonly(store_path)
        if db is None:
            logfunc(f'Unable to open Gmail {label} store for account {account}')
            continue
        try:
            cursor = db.cursor()
            cursor.execute(null_absent_columns(store_path, query))
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read Gmail {label} store for account {account}: {ex}')
            continue
        finally:
            db.close()
        yield account, store_path, rows


@artifact_processor
def gmailOfflineSearch(context):
    data_list = []
    source_paths = []

    query = '''
    SELECT
        datetime(c0/1000,'unixepoch'),
        c3 AS 'Sender',
        c4 AS 'Receiver',
        c5 AS 'CC',
        c6 AS 'BCC',
        c7 AS 'Subject',
        c8 AS 'Body',
        c1 AS 'Thread ID',
        c2 AS 'Message ID',
        c9 AS 'Has'
    FROM offline_search_content
    '''

    for account, store_path, rows in _read_account_stores(
            context, 'searchsqlitedb', query, 'offline search'):
        source_paths.append(store_path)
        for row in rows:
            timestamp = convert_ts_human_to_utc(row[0])

            sender = (row[1] or '').strip()
            sender_title, _, sender_email = (part.strip() for part in sender.rpartition(','))
            if not re.fullmatch(r'[^@\s]+@[^@\s]+', sender_email):
                sender_title, sender_email = sender, ''

            data_list.append((timestamp, account, sender_title, sender_email, row[2],
                              row[3], row[4], row[5], row[6], row[9], row[7], row[8]))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Account',
        'Sender Name',
        'Sender Email',
        'Receiver',
        'CC',
        'BCC',
        'Subject',
        'Body',
        'Has (as stored)',
        'Thread ID',
        'Message ID'
    )

    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def gmailLabelDetails(context):
    data_list = []
    source_paths = []

    query = '''
    SELECT
        label_server_perm_id,
        unread_count,
        total_count,
        unseen_count
    FROM label_counts
    ORDER BY label_server_perm_id
    '''

    for account, store_path, rows in _read_account_stores(
            context, 'sqlitedb', query, 'label'):
        source_paths.append(store_path)
        for row in rows:
            data_list.append((account, row[0], row[1], row[2], row[3]))

    data_headers = ('Account', 'Label', 'Unread Count', 'Total Count', 'Unseen Count')

    return data_headers, data_list, '\n'.join(source_paths)
