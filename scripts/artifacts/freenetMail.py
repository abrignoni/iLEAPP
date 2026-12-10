__artifacts_v2__ = {
    "freenetMailMessages": {
        "name": "freenet Mail - Messages",
        "description": "Mails stored by the freenet Mail iOS client, with sender, recipients, folder, "
                       "subject and body, and rows the write ahead log removed that the main database "
                       "file still holds",
        "author": "@AlexisBrignoni, Claude, @BrunoFischerGermany",
        "creation_date": "2026-12-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Email",
        "notes": (
            "mail.sqlite is the client's Core Data store in the app group container. A mail.sqlite is read "
            "when its Z_PRIMARYKEY table names the client's entities (MailOrAdRecord, MailRecord, Attachment, "
            "Folder, Account) and its container's metadata plist names group.de.freenet.mail. When that plist "
            'is missing or cannot be read, the store is read on its entities alone, and that is logged. The '
            'store is read twice, with the write ahead log applied (Record Origin Live) and from the database '
            'file alone; a mail present only in the database file alone is reported with Record Origin '
            "Recovered, Recovery Method WAL diff and Recovery Location naming the store's main file. When the "
            'read with the log applied holds no mail, every mail in the main file is reported as Recovered. '
            'Recovery Method and Recovery Location are empty on Live rows, and Record Origin holds one value '
            "when no row is recovered. Date is ZDATE, Cocoa seconds: the client's Core Data model (Mail.momd "
            'in the app bundle) declares MailRecord date as a date attribute. Folder is ZTITLE of the ZFOLDER '
            "row the mail points to, read from the same view as the mail, and Folder Type lists the folder's "
            'ZIS...FOLDER flags that are set (Inbox, Sent, Drafts, Outbox, Trash, Spam, Virus), and is empty '
            'when none is set; Folder and Folder Type hold one value when every mail is in one folder. '
            'Account is ZACCOUNTID as stored, and Account holds one value when every mail belongs to one '
            'account. From Name and From Email are ZREALNAME and ZEMAIL of the ZEMAILADDRESS row whose '
            'ZSENDERPARENTMAIL is the mail. To, Cc and Bcc are ZFULLNAME, or ZEMAIL when ZFULLNAME is empty, '
            'of the rows whose ZRECIPIENTPARENTMAIL, ZCCRECIPIENTPARENTMAIL or ZBCCRECIPIENTPARENTMAIL is the '
            'mail, in Z_FOK order; To holds one value when every mail went to the same address, and Cc and '
            'Bcc are empty when a mail has none. Subject, Preview and Body are ZSUBJECT, ZPREVIEW and ZBODY '
            'as stored; Body can be HTML or text. Is HTML is the ZISHTML flag, shown as Yes or No, and can be '
            'No on a body that contains HTML tags; Is HTML holds one value when no mail differs. Seen, Has '
            'Attachments, Answered, Forwarded and Draft are the ZISSEEN, ZHASATTACHMENT, ZISANSWERED, '
            'ZISFORWARDED and ZISDRAFT flags, shown as Yes or No, and each holds one value when no mail '
            'differs; Answered, Forwarded and Draft were not seen set, so their Yes value is unexercised. '
            'Record Type is the Core Data entity name from Z_PRIMARYKEY: MailRecord, or InboxAdRecord, the '
            'other subentity of MailOrAdRecord in the model; what an InboxAdRecord row holds is not '
            'established, and Record Type holds one value, MailRecord, when no InboxAdRecord row is present; '
            'no InboxAdRecord row was seen, so that value is unexercised. Mail ID is ZUNIQUEID, and a row is '
            'Recovered when its Mail ID is absent from the read with the log applied. Attachments holds the '
            "cached files of the mail's attachment rows, read from the same view as the mail and linked the "
            'same way as in freenet Mail - Attachments; a mail whose attachments have no cached file in the '
            "extraction has no Attachments. In LAVA's conversation view mails are grouped by Folder; the "
            'client records no thread for a mail. A table that cannot be read is logged with the failure, and '
            'its columns are then empty. Not reported, among other columns: ZACCOUNTALIAS (alias addresses of '
            "an account), ZACCOUNT's name and address, the reply address, the unsubscribe and affiliate "
            'columns, ZTRUSTEDDIALOGID and ZTRUSTEDDIALOGCHECKERID, ZPRIORITY, ZPENDING, '
            'ZISWAITINGFORDELETION, ZISSEENLOCAL, ZISDIRTYDRAFT, ZMAILID, ZFOLDERID and ZLOCALFOLDER. In the '
            "app's own container the SQLite files found were WebKit and in-app browser website data, Google "
            'SDK databases, and the URL and HTTP caches; none held mail tables, and other file formats there '
            'were not examined. Field mapped from private samples; no sample data is recorded for them.'),
        "paths": ('*/Containers/Shared/AppGroup/*/mail.sqlite*',
                  '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/Containers/Data/Application/*/Library/Caches/downloads/*/*'),
        "output_types": "standard",
        "artifact_icon": "mail",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Folder",
                "conversationLabelColumn": "Folder",
                "senderColumn": "From Email",
                "textColumn": "Body (as stored)",
                "timeColumn": "Date",
                "mediaColumn": "Attachments"
            }
        }
    },
    "freenetMailAttachments": {
        "name": "freenet Mail - Attachments",
        "description": "Attachments recorded by the freenet Mail iOS client, linked to the cached file "
                       "when the extraction holds one, and cached files with no attachment record in the store",
        "author": "@AlexisBrignoni, Claude, @BrunoFischerGermany",
        "creation_date": "2026-12-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Email",
        "notes": (
            "mail.sqlite is the client's Core Data store in the app group container. A mail.sqlite is read "
            "when its Z_PRIMARYKEY table names the client's entities (MailOrAdRecord, MailRecord, Attachment, "
            "Folder, Account) and its container's metadata plist names group.de.freenet.mail. When that plist "
            'is missing or cannot be read, the store is read on its entities alone, and that is logged. The '
            'store is read twice, with the write ahead log applied (Record Origin Live) and from the database '
            'file alone; an attachment present only in the database file alone is reported with Record Origin '
            "Recovered, Recovery Method WAL diff and Recovery Location naming the store's main file. Recovery "
            'Method and Recovery Location are empty on Live and Cached file only rows. Attachment is the file '
            'cached in Library/Caches/downloads of an app data container, in the folder whose name is the '
            "attachment's ZATTACHMENTID: the match is exact, on that recorded id as stored or after the "
            'character replacement iLEAPP applies to a folder name when it stages a file from an archive (a '
            'colon becomes an underscore). A folder in a container whose metadata plist names an app other '
            'than freenet Mail is not linked, and when folders in more than one container match, none is '
            'linked and that is logged. ZLOCALFILEURL is not used; it was empty on the samples. An attachment '
            'whose folder is not in the extraction has no Attachment. Mail Date, Mail Subject and Mail ID '
            "come from the ZMAILORADRECORD row the attachment's ZMAIL points to, in the same view. Size is "
            'ZSIZE as stored. A cached file in a container whose metadata plist names a de.freenet.mail '
            'identifier, in a folder that matches no attachment row in either view, is reported with Record '
            'Origin Cached file only and its folder name as Attachment ID; from an archive the folder name is '
            'the staged one, so a colon shows as an underscore. No attachment row in the store matches such a '
            "file, and whether it was deleted is not established. When the container's metadata plist is not "
            'in the extraction these files are not reported, and that is logged. Field mapped from private '
            'samples; no sample data is recorded for them.'),
        "paths": ('*/Containers/Shared/AppGroup/*/mail.sqlite*',
                  '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/Containers/Data/Application/*/Library/Caches/downloads/*/*'),
        "output_types": "standard",
        "artifact_icon": "paperclip"
    },
    "freenetMailContacts": {
        "name": "freenet Mail - Contacts",
        "description": "Contacts stored in the freenet Mail iOS client's mail store",
        "author": "@AlexisBrignoni, Claude, @BrunoFischerGermany",
        "creation_date": "2026-12-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Email",
        "notes": (
            "mail.sqlite is the client's Core Data store in the app group container. A mail.sqlite is read "
            "when its Z_PRIMARYKEY table names the client's entities (MailOrAdRecord, MailRecord, Attachment, "
            "Folder, Account) and its container's metadata plist names group.de.freenet.mail. When that plist "
            'is missing or cannot be read, the store is read on its entities alone, and that is logged. Read '
            "from ZCONTACT, the contact table in the client's store; where the client gets these contacts is "
            'not established. ZCONTACTMAIL, ZCONTACTPHONE, ZCONTACTADDRESS and ZCONTACTWEBPAGE are joined by '
            'ZCONTACT, each entry prefixed with its ZENTRYTYPE as stored. Birthday and Anniversary are '
            'reported as stored text. Company and Position are ZJOBCOMPANY and ZJOBPOSITION, and Company and '
            'Position have no value when the store holds none; no sample held one, so they are unexercised. '
            'Not reported: ZCONTACTGROUP, Z_6MAILADDRESSES and ZCONTACTMESSENGER (no rows on the samples), '
            "ZCONTACT's ZTITLE, ZSALUTATIONID, ZINITIAL, ZSORTNAME, ZUNIQUEID, ZIMAGEURL and ZIMAGE, and "
            'ZPHONETYPE. This artifact reads the store with its write ahead log only. Field mapped from '
            'private samples; no sample data is recorded for them.'),
        "paths": ('*/Containers/Shared/AppGroup/*/mail.sqlite*',
                  '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "users"
    },
}

import os
import plistlib
import re
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_cocoa_core_data_ts_to_utc,
                               logfunc, open_sqlite_db_readonly, sanitize_file_path)

GROUP_ID = 'group.de.freenet.mail'
APP_ID_PREFIX = 'de.freenet.mail'
# Entity names from the client's Core Data model; a store is the client's only when it has them.
ENTITIES = {'MailOrAdRecord', 'MailRecord', 'Attachment', 'Folder', 'Account'}
_METADATA = '.com.apple.mobile_container_manager.metadata.plist'
_CONTAINER = re.compile(r'^(?P<root>.*/Containers/(?:Shared/AppGroup|Data/Application)/[^/]+)/')
_DOWNLOADS = re.compile(r'/Library/Caches/downloads/(?P<folder>[^/]+)/[^/]+$')
_FOLDER_KINDS = (('ZISINBOXFOLDER', 'Inbox'), ('ZISSENTFOLDER', 'Sent'), ('ZISDRAFTSFOLDER', 'Drafts'),
                 ('ZISOUTBOXFOLDER', 'Outbox'), ('ZISTRASHFOLDER', 'Trash'), ('ZISSPAMFOLDER', 'Spam'),
                 ('ZISVIRUSFOLDER', 'Virus'))
_RECOVERED = ('Recovered', 'WAL diff')
_LIVE = ('Live', '', '')


def _norm(path):
    return str(path).replace('\\', '/')


def _identifiers(files):
    """Map container root to the identifier its metadata plist records."""
    found = {}
    for path in files:
        norm = _norm(path)
        match = _CONTAINER.match(norm)
        if not match or norm != match.group('root') + '/' + _METADATA:
            continue
        try:
            with open(path, 'rb') as handle:
                data = plistlib.load(handle)
        except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException):
            continue
        identifier = data.get('MCMMetadataIdentifier') if isinstance(data, dict) else None
        if isinstance(identifier, str):
            found[match.group('root')] = identifier
    return found


def _rows(path, query):
    """Rows of query through the read-only helper, or None if the read fails (logged)."""
    db = open_sqlite_db_readonly(path)
    if db is None:
        return None
    try:
        return db.execute(query).fetchall()
    except sqlite3.Error as error:
        table = re.search(r'FROM (\w+)', query)
        logfunc(f'freenet Mail: reading {table.group(1) if table else "a table"} from '
                f'{os.path.basename(path)} failed: {error}')
        return None
    finally:
        db.close()


def _date(value):
    """ZDATE (Cocoa seconds) as a UTC datetime, or '' when it is unset or not convertible."""
    if value is None:
        return ''
    converted = convert_cocoa_core_data_ts_to_utc(value)
    if isinstance(converted, datetime):
        return converted
    try:  # the helper passes a Unix time of 0 through as a number
        return datetime.fromtimestamp(float(value) + 978307200, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _by_date(row):
    return (row[0] == '', row[0].timestamp() if isinstance(row[0], datetime) else 0)


class _Store:
    """One mail.sqlite read twice: with its write ahead log, and the database file alone."""

    def __init__(self, path, folder):
        self.path = path
        self.temp = tempfile.TemporaryDirectory()
        self.main = os.path.join(self.temp.name, 'mail.sqlite')
        try:
            shutil.copyfile(path, self.main)
        except OSError:
            self.main = None
        self.folder = folder

    def close(self):
        self.temp.cleanup()

    def views(self, query):
        """(rows with the log applied or None if that read fails, rows of the database file alone)."""
        live = _rows(self.path, query)
        main = (_rows(self.main, query) or []) if self.main else []
        return live, main


def _stores(context):
    """The client's mail.sqlite files, by recorded container identity and Core Data entities."""
    files = [str(path) for path in context.get_files_found()]
    identifiers = _identifiers(files)
    stores = []
    for path in sorted(files):
        norm = _norm(path)
        if not norm.endswith('/mail.sqlite'):
            continue
        match = _CONTAINER.match(norm)
        identifier = identifiers.get(match.group('root')) if match else None
        if identifier is not None and identifier != GROUP_ID:
            continue
        entities = {row[0] for row in _rows(path, 'SELECT Z_NAME FROM Z_PRIMARYKEY') or []}
        if not ENTITIES <= entities:
            if identifier == GROUP_ID:
                logfunc('freenet Mail: mail.sqlite without the client\'s Core Data entities, skipped')
            continue
        if identifier is None:
            logfunc('freenet Mail: mail.sqlite with no readable container metadata, read by its entities')
        stores.append(_Store(path, match.group('root') if match else os.path.dirname(norm)))
    return stores


def _split(live, main, key):
    """Live rows, then rows of the database file alone whose key is not among the live rows."""
    seen = {key(row) for row in live}
    return [(row, _LIVE) for row in live], [row for row in main if key(row) not in seen]


def _yes_no(value):
    if value is None:
        return ''
    return 'Yes' if value else 'No'


_ADDRESS_QUERY = ('SELECT ZEMAIL, ZFULLNAME, ZREALNAME, ZSENDERPARENTMAIL, ZRECIPIENTPARENTMAIL, '
                  'ZCCRECIPIENTPARENTMAIL, ZBCCRECIPIENTPARENTMAIL, Z_FOK_RECIPIENTPARENTMAIL, '
                  'Z_FOK_CCRECIPIENTPARENTMAIL, Z_FOK_BCCRECIPIENTPARENTMAIL, Z_PK FROM ZEMAILADDRESS')
_FOLDER_QUERY = ('SELECT Z_PK, ZTITLE, ' + ', '.join(column for column, _ in _FOLDER_KINDS) + ' FROM ZFOLDER')
_MAIL_QUERY = ('SELECT m.Z_PK, m.ZDATE, m.ZFOLDER, m.ZACCOUNTID, m.ZSUBJECT, m.ZPREVIEW, m.ZBODY, m.ZISHTML, '
               'm.ZISSEEN, m.ZHASATTACHMENT, m.ZISANSWERED, m.ZISFORWARDED, m.ZISDRAFT, m.ZUNIQUEID, '
               'k.Z_NAME FROM ZMAILORADRECORD m LEFT JOIN Z_PRIMARYKEY k ON k.Z_ENT = m.Z_ENT')


def _addresses(rows):
    """Per mail Z_PK: sender (name, email) and To, Cc and Bcc lists in the order the store keeps."""
    sender, lists = {}, {}
    for email, full, real, sender_of, to_of, cc_of, bcc_of, to_order, cc_order, bcc_order, pk in rows or []:
        if sender_of is not None:
            sender[sender_of] = (real or '', email or '')
        for owner, order, kind in ((to_of, to_order, 0), (cc_of, cc_order, 1), (bcc_of, bcc_order, 2)):
            if owner is not None:
                lists.setdefault((owner, kind), []).append((order if order is not None else 0, pk,
                                                            full or email or ''))
    joined = {key: ', '.join(text for _, _, text in sorted(values)) for key, values in lists.items()}
    return sender, joined


def _folders(rows):
    folders = {}
    for row in rows or []:
        kinds = [name for (_, name), flag in zip(_FOLDER_KINDS, row[2:]) if flag]
        folders[row[0]] = (row[1] or '', ', '.join(kinds))
    return folders


def _mail_rows(store, mails, origin, addresses, folders, media, context):
    sender, lists = _addresses(addresses)
    folder_names = _folders(folders)
    out = []
    for (pk, date, folder, account, subject, preview, body, is_html, seen, has_att, answered, forwarded,
         draft, unique_id, entity) in mails:
        name, email = sender.get(pk, ('', ''))
        title, kind = folder_names.get(folder, ('', ''))
        out.append((_date(date), email, title, body or '', _cell(media.get(unique_id)), kind, account or '',
                    name, lists.get((pk, 0), ''), lists.get((pk, 1), ''), lists.get((pk, 2), ''),
                    subject or '', preview or '', _yes_no(is_html), _yes_no(seen), _yes_no(has_att),
                    _yes_no(answered), _yes_no(forwarded), _yes_no(draft), entity or '', unique_id or '')
                   + origin + (context.get_relative_path(store.path),))
    return out


_ATTACHMENT_QUERY = ('SELECT a.ZATTACHMENTID, a.ZNAME, a.ZMIMETYPE, a.ZSIZE, a.ZINDEX, m.ZDATE, m.ZSUBJECT, '
                     'm.ZUNIQUEID FROM ZATTACHMENT a LEFT JOIN ZMAILORADRECORD m ON m.Z_PK = a.ZMAIL')


class _Cache:
    """Files in Library/Caches/downloads of app data containers, by folder name as found.

    Each file keeps its own container and whether that container's metadata plist names a
    freenet Mail identifier. A folder name is matched as recorded and as iLEAPP stages it.
    """

    def __init__(self, context):
        files = [str(path) for path in context.get_files_found()]
        identifiers = _identifiers(files)
        self.by_folder = {}
        for path in sorted(files):
            norm = _norm(path)
            found = _DOWNLOADS.search(norm)
            match = _CONTAINER.match(norm)
            if not found or not match or '/Containers/Data/Application/' not in match.group('root') + '/':
                continue
            identifier = identifiers.get(match.group('root'))
            owned = None if identifier is None else identifier.startswith(APP_ID_PREFIX)
            self.by_folder.setdefault(found.group('folder'), []).append((path, match.group('root'), owned))
        self.used = set()

    def files_for(self, attachment_id):
        """The cached files of one recorded attachment id, from one container, or []."""
        if not attachment_id:
            return []
        entries = []
        for folder in {attachment_id, sanitize_file_path(attachment_id)}:
            entries += [(folder,) + entry for entry in self.by_folder.get(folder, []) if entry[2] is not False]
        preferred = [entry for entry in entries if entry[3]] or entries
        roots = {entry[2] for entry in preferred}
        if len(roots) > 1:
            logfunc('freenet Mail: an attachment id matched cached folders in more than one container; '
                    'none was linked')
            return []
        for folder, *_ in preferred:
            self.used.add(folder)
        return [entry[1] for entry in preferred]

    def orphans(self):
        """Files in freenet Mail containers whose folder matched no attachment row."""
        rows, unknown = [], 0
        for folder in sorted(set(self.by_folder) - self.used):
            for path, _, owned in self.by_folder[folder]:
                if owned:
                    rows.append((folder, path))
                elif owned is None:
                    unknown += 1
        if unknown:
            logfunc(f'freenet Mail: {unknown} cached download file(s) in containers with no readable '
                    'metadata matched no attachment row and were not reported')
        return rows


def _media(cache, attachment_id, name):
    files = cache.files_for(attachment_id)
    if not files:
        return ''
    return check_in_media(files[0], name or os.path.basename(files[0])) or ''


def _media_by_mail(cache, rows):
    """Per Mail ID, the media references of its attachments' cached files."""
    media = {}
    for attachment_id, name, *_, mail_id in rows or []:
        ref = _media(cache, attachment_id, name)
        if ref and mail_id:
            media.setdefault(mail_id, []).append(ref)
    return media


def _cell(refs):
    if not refs:
        return ''
    return refs[0] if len(refs) == 1 else refs


@artifact_processor
def freenetMailMessages(context):
    data_headers = (
        ('Date', 'datetime'), 'From Email', 'Folder', 'Body (as stored)', ('Attachments', 'media'),
        'Folder Type', 'Account', 'From Name', 'To', 'Cc', 'Bcc', 'Subject', 'Preview', 'Is HTML', 'Seen',
        'Has Attachments', 'Answered', 'Forwarded', 'Draft', 'Record Type', 'Mail ID', 'Record Origin',
        'Recovery Method',
        'Recovery Location', 'Source File')
    data_list, sources = [], []
    cache = _Cache(context)
    for store in _stores(context):
        try:
            live, main = store.views(_MAIL_QUERY)
            if live is None:
                logfunc(f'freenet Mail: could not read {context.get_relative_path(store.path)}')
                continue
            kept, recovered = _split(live, main, key=lambda row: row[13])
            location = (f'{context.get_relative_path(store.path)} (main file, without the write ahead log)',)
            live_addresses, main_addresses = store.views(_ADDRESS_QUERY)
            live_folders, main_folders = store.views(_FOLDER_QUERY)
            live_media, main_media = (_media_by_mail(cache, rows) for rows in store.views(_ATTACHMENT_QUERY))
            data_list += _mail_rows(store, [row for row, _ in kept], _LIVE, live_addresses, live_folders,
                                    live_media, context)
            data_list += _mail_rows(store, recovered, _RECOVERED + location, main_addresses, main_folders,
                                    main_media, context)
            sources.append(store.path)
        finally:
            store.close()
    data_list.sort(key=_by_date)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def freenetMailAttachments(context):
    data_headers = (
        ('Mail Date', 'datetime'), ('Attachment', 'media'), 'Name', 'MIME Type', 'Size (as stored)',
        'Mail Subject', 'Attachment ID', 'Mail ID', 'Record Origin', 'Recovery Method', 'Recovery Location',
        'Source File')
    cache = _Cache(context)
    data_list, sources = [], []
    for store in _stores(context):
        try:
            live, main = store.views(_ATTACHMENT_QUERY)
            if live is None:
                logfunc(f'freenet Mail: could not read {context.get_relative_path(store.path)}')
                continue
            kept, recovered = _split(live, main, key=lambda row: row[0])
            location = (f'{context.get_relative_path(store.path)} (main file, without the write ahead log)',)
            rows = kept + [(row, _RECOVERED + location) for row in recovered]
            for (attachment_id, name, mime, size, _, date, subject, mail_id), origin in rows:
                data_list.append((_date(date), _media(cache, attachment_id, name), name or '', mime or '',
                                  '' if size is None else size, subject or '', attachment_id or '',
                                  mail_id or '') + origin + (context.get_relative_path(store.path),))
            sources.append(store.path)
        finally:
            store.close()
    for folder, path in cache.orphans():
        data_list.append(('', check_in_media(path, os.path.basename(path)) or '', os.path.basename(path),
                          '', '', '', folder, '', 'Cached file only', '', '', context.get_relative_path(path)))
        sources.append(path)
    data_list.sort(key=_by_date)
    return data_headers, data_list, '\n'.join(sources)


_CONTACT_QUERY = ('SELECT Z_PK, ZDISPLAYNAME, ZFIRSTNAME, ZMIDDLENAME, ZLASTNAME, ZNICKNAME, ZJOBCOMPANY, '
                  'ZJOBPOSITION, ZBIRTHDAY, ZANNIVERSARY, ZNOTES FROM ZCONTACT')


def _by_contact(path, query):
    values = {}
    for contact, *parts in _rows(path, query) or []:
        text = ' '.join(str(part) for part in parts if part not in (None, ''))
        if contact is not None and text:
            values.setdefault(contact, []).append(text)
    return {key: '; '.join(items) for key, items in values.items()}


@artifact_processor
def freenetMailContacts(context):
    data_headers = (
        'Display Name', 'First Name', 'Middle Name', 'Last Name', 'Nickname', 'Email Addresses',
        'Phone Numbers', 'Postal Addresses', 'Web Pages', 'Company', 'Position', 'Birthday (as stored)',
        'Anniversary (as stored)', 'Notes', 'Source File')
    data_list, sources = [], []
    for store in _stores(context):
        try:
            contacts = _rows(store.path, _CONTACT_QUERY)
            if contacts is None:
                logfunc(f'freenet Mail: could not read {context.get_relative_path(store.path)}')
                continue
            mails = _by_contact(store.path, 'SELECT ZCONTACT, ZENTRYTYPE, ZEMAILADDRESS FROM ZCONTACTMAIL')
            phones = _by_contact(store.path, 'SELECT ZCONTACT, ZENTRYTYPE, ZPHONENUMBER FROM ZCONTACTPHONE')
            places = _by_contact(store.path, 'SELECT ZCONTACT, ZENTRYTYPE, ZSTREET, ZPOSTCODE, ZTOWN, ZSTATE, '
                                             'ZCOUNTRY FROM ZCONTACTADDRESS')
            pages = _by_contact(store.path, 'SELECT ZCONTACT, ZENTRYTYPE, ZURL FROM ZCONTACTWEBPAGE')
            for pk, display, first, middle, last, nick, company, position, birthday, anniversary, notes in contacts:
                data_list.append((display or '', first or '', middle or '', last or '', nick or '',
                                  mails.get(pk, ''), phones.get(pk, ''), places.get(pk, ''), pages.get(pk, ''),
                                  company or '', position or '', birthday or '', anniversary or '', notes or '',
                                  context.get_relative_path(store.path)))
            if contacts:
                sources.append(store.path)
        finally:
            store.close()
    return data_headers, data_list, '\n'.join(sources)
