__artifacts_v2__ = {
    "unitedInternetMailMessages": {
        "name": "GMX, WEB.DE and 1&1 Mail - Messages",
        "description": "Email messages held by the GMX, WEB.DE and 1&1 Mail iOS apps",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Email",
        "notes": "The three apps keep mail in Core Data stores with the same tables, under "
                 "mail/Mails/<id>/<id>.sqlite in their app group: group.de.gmx for GMX, "
                 "group.de.web.mobilenavigator for WEB.DE and group.de.1and1 for 1&1, the groups "
                 "each app's own code signature lists. App is named from the group identifier in "
                 "the container's metadata plist or, in an iTunes backup, from the container "
                 "folder, which the backup names by the group identifier; the backup layout was "
                 "not exercised on a sample. A store in any other group, or in a container whose "
                 "group cannot be identified, is not reported. Account is ZACCOUNTEMAIL.ZEMAIL of "
                 "the same store; on the sample each store held one ZACCOUNTEMAIL row, and a "
                 "store with several shows them all, joined with a comma. A row is a ZMAIL row "
                 "joined to its ZMAILBODY row. Sorting Date is ZSORTINGDATE, Cocoa seconds from "
                 "2001; the app's model names it a sorting date, and whether it is the sent or "
                 "the received time is not established. Folder is ZFOLDERFULLNAME as stored. "
                 "Sender, To, CC, BCC and Reply To come from ZMAILCONTACT, where ZTYPERAW is the "
                 "app's MailContactType (0 none, 1 cc, 2 to, 3 bcc, 4 replyTo, 5 sender), read "
                 "from the GMX app's MailDomain code; only the GMX build was read, and the same "
                 "values are applied to WEB.DE and 1&1. Each contact is shown as name and "
                 "address when both are stored and differ, otherwise as the one stored, and "
                 "several are joined with a comma. ZMAILCONTACT rows not tied to a message are "
                 "not reported. Preview is ZMAILBODY.ZPREVIEW and Body Text is ZMAILBODY.ZTEXT, "
                 "the plain text part; the HTML part, ZMAILBODY.ZHTML, is not reported here, so "
                 "a message with only an HTML part has an empty Body Text. A message with no "
                 "ZMAILBODY row has an empty Preview and Body Text. Read, Replied, Forwarded and "
                 "Favorite are the app's ZISREAD, ZISREPLIED, ZISFORWARDED and ZISFAVORITE flags "
                 "as stored. On the sample BCC was empty on every row, and Forwarded and Favorite "
                 "held 0 on every row; they are kept because a store with a blind copy, a "
                 "forwarded message or a favorite would show it. Size is ZSIZE as stored; its "
                 "unit is not established, and stores written under a model version before 2.12 "
                 "have no ZSIZE column, so Size is empty for them. Mail Identifier is "
                 "ZMAILIDENTIFIER as stored; what assigns it is not established. The write-ahead "
                 "log is read with the store. Field mapped from a private sample; no sample data "
                 "is recorded for it.",
        "paths": (
            '*/Containers/Shared/AppGroup/*/mail/Mails/*/*.sqlite*',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "mail"
    },
    "unitedInternetMailAttachments": {
        "name": "GMX, WEB.DE and 1&1 Mail - Attachments",
        "description": "Email attachments recorded by the GMX, WEB.DE and 1&1 Mail iOS apps",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Email",
        "notes": "Read from the ZATTACHMENT table of the same per-account stores as the Messages "
                 "artifact, joined to its message's sorting date and subject through ZMAIL. File "
                 "Name, Content Type and Estimated Size are ZFILENAME, ZCONTENTTYPE and "
                 "ZESTIMATEDSIZE as stored. Inline is ZISINLINE as stored, and Inline held 0 on "
                 "every row of the sample. Attachment URI is ZURI "
                 "as stored. The attachment file is not linked: ZURI and ZTEMPORARYURIFACTORYURI "
                 "hold relative values with no scheme, and whether either points to a file on "
                 "the device is not established. Field mapped from a private sample; no sample "
                 "data is recorded for it.",
        "paths": (
            '*/Containers/Shared/AppGroup/*/mail/Mails/*/*.sqlite*',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "paperclip"
    },
}

import os
import plistlib
import re
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records,
                               convert_cocoa_core_data_ts_to_utc, logfunc)

# App group -> app, from the com.apple.security.application-groups entitlement of each app.
_GROUPS = {
    'group.de.gmx': 'GMX',
    'group.de.web.mobilenavigator': 'WEB.DE',
    'group.de.1and1': '1&1',
}
_METADATA = '.com.apple.mobile_container_manager.metadata.plist'
_GROUP_RX = re.compile(r'^(.*?/Containers/Shared/AppGroup/[^/]+)/', re.I)
_STORE_RX = re.compile(r'/mail/Mails/([^/]+)/\1\.sqlite$')
# The store is generically named. It is this model's only when it carries these tables.
_REQUIRED_TABLES = {'ZMAIL', 'ZMAILBODY', 'ZMAILCONTACT', 'ZACCOUNTEMAIL'}
# MailDomain.MailContactType raw values (MailDomainLibrary, GMX 10.4.1).
_CONTACT_TYPES = {1: 'cc', 2: 'to', 3: 'bcc', 4: 'replyTo', 5: 'sender'}


def _norm(path):
    return str(path).replace('\\', '/')


def _group_ids(files):
    """Map each app group container prefix to the identifier in its metadata plist."""
    ids = {}
    for path in files:
        norm = _norm(path)
        if not norm.endswith('/' + _METADATA):
            continue
        match = _GROUP_RX.match(norm)
        if not match or norm.rsplit('/', 1)[0] != match.group(1):
            continue
        try:
            with open(path, 'rb') as handle:
                data = plistlib.load(handle)
        except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException):
            logfunc(f'United Internet Mail: unreadable container metadata; '
                    f'container={os.path.basename(match.group(1))}')
            continue
        identifier = data.get('MCMMetadataIdentifier') if isinstance(data, dict) else None
        if isinstance(identifier, str):
            ids[match.group(1)] = identifier
    return ids


def _tables(db_path):
    return {row[0] for row in get_sqlite_db_records(
        db_path, "SELECT name FROM sqlite_master WHERE type='table'")}


def _columns(db_path, table):
    return {row[1] for row in get_sqlite_db_records(db_path, f'PRAGMA table_info({table})')}


def _stores(context):
    """Yield (store path, app name) for every mail store in one of the three apps' groups."""
    files = sorted({str(p) for p in context.get_files_found()})
    ids = _group_ids(files)
    for path in files:
        norm = _norm(path)
        if not _STORE_RX.search(norm):
            continue
        match = _GROUP_RX.match(norm)
        if not match:
            continue
        # An iTunes backup is staged with the group identifier as the container folder name.
        group = ids.get(match.group(1)) or os.path.basename(match.group(1))
        app = _GROUPS.get(group)
        if not app:
            continue
        if not _REQUIRED_TABLES <= _tables(path):
            logfunc(f'United Internet Mail: {app} store without the mail tables skipped')
            continue
        yield path, app


def _account(db_path):
    return ', '.join(row[0] for row in get_sqlite_db_records(
        db_path, 'SELECT ZEMAIL FROM ZACCOUNTEMAIL ORDER BY Z_PK') if row[0])


def _contacts(db_path):
    """Map ZMAIL primary key -> {contact type: [name <address>, ...]}."""
    contacts = {}
    query = 'SELECT ZMAIL, ZTYPERAW, ZNAME, ZEMAIL FROM ZMAILCONTACT ORDER BY Z_PK'
    for mail, kind, name, email in get_sqlite_db_records(db_path, query):
        label = _CONTACT_TYPES.get(kind)
        if mail is None or not label:
            continue
        if name and email and name != email:
            shown = f'{name} <{email}>'
        else:
            shown = email or name or ''
        if shown:
            contacts.setdefault(mail, {}).setdefault(label, []).append(shown)
    return contacts


def _flag(value):
    return value if value is not None else ''


@artifact_processor
def unitedInternetMailMessages(context):
    data_headers = (
        ('Sorting Date', 'datetime'),
        'App',
        'Account',
        'Folder',
        'Sender',
        'To',
        'CC',
        'BCC',
        'Reply To',
        'Subject',
        'Preview',
        'Body Text',
        'Read',
        'Replied',
        'Forwarded',
        'Favorite',
        'Size',
        'Mail Identifier',
    )
    data_list = []
    source_paths = []

    for db_path, app in _stores(context):
        # ZSIZE is absent from older stores of the same model.
        size = 'm.ZSIZE' if 'ZSIZE' in _columns(db_path, 'ZMAIL') else 'NULL'
        query = f'''
            SELECT m.Z_PK, m.ZSORTINGDATE, m.ZFOLDERFULLNAME, m.ZSUBJECT, b.ZPREVIEW, b.ZTEXT,
                   m.ZISREAD, m.ZISREPLIED, m.ZISFORWARDED, m.ZISFAVORITE, {size},
                   m.ZMAILIDENTIFIER
            FROM ZMAIL m
            LEFT JOIN ZMAILBODY b ON b.ZMAIL = m.Z_PK
            ORDER BY m.ZSORTINGDATE
        '''
        account = _account(db_path)
        contacts = _contacts(db_path)
        rows = 0
        for row in get_sqlite_db_records(db_path, query):
            people = contacts.get(row[0], {})
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(row[1]) if row[1] else '',
                app,
                account,
                row[2] or '',
                ', '.join(people.get('sender', [])),
                ', '.join(people.get('to', [])),
                ', '.join(people.get('cc', [])),
                ', '.join(people.get('bcc', [])),
                ', '.join(people.get('replyTo', [])),
                row[3] or '',
                row[4] or '',
                row[5] or '',
                _flag(row[6]),
                _flag(row[7]),
                _flag(row[8]),
                _flag(row[9]),
                _flag(row[10]),
                row[11] or '',
            ))
            rows += 1
        if rows:
            source_paths.append(db_path)

    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def unitedInternetMailAttachments(context):
    data_headers = (
        ('Message Sorting Date', 'datetime'),
        'App',
        'Account',
        'Message Subject',
        'File Name',
        'Content Type',
        'Estimated Size',
        'Inline',
        'Attachment URI',
        'Mail Identifier',
    )
    data_list = []
    source_paths = []

    query = '''
        SELECT m.ZSORTINGDATE, m.ZSUBJECT, a.ZFILENAME, a.ZCONTENTTYPE, a.ZESTIMATEDSIZE,
               a.ZISINLINE, a.ZURI, m.ZMAILIDENTIFIER
        FROM ZATTACHMENT a
        LEFT JOIN ZMAIL m ON m.Z_PK = a.ZMAIL
        ORDER BY m.ZSORTINGDATE
    '''
    for db_path, app in _stores(context):
        if 'ZATTACHMENT' not in _tables(db_path):
            continue
        account = _account(db_path)
        rows = 0
        for row in get_sqlite_db_records(db_path, query):
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(row[0]) if row[0] else '',
                app,
                account,
                row[1] or '',
                row[2] or '',
                row[3] or '',
                _flag(row[4]),
                _flag(row[5]),
                row[6] or '',
                row[7] or '',
            ))
            rows += 1
        if rows:
            source_paths.append(db_path)

    return data_headers, data_list, '\n'.join(source_paths)
