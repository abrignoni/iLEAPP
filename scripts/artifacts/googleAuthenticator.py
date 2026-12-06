__artifacts_v2__ = {
    "googleAuthenticatorAccounts": {
        "name": "Google Authenticator - Accounts",
        "description": "Two-step verification entries held by Google Authenticator: the service and account each "
                       "code was set up for, the code type, and the account ID the app files the entries under. "
                       "The secret itself is in Google Authenticator - OTP Secrets.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "A keychain for the entries' details: the one carried by the extraction or one supplied "
                        "with --keychain.",
        "category": "Accounts & Credentials",
        "notes": "One row per entry. An entry is a keychain item of access group "
                 "<team>.com.google.Authenticator and service com.google.otp.authentication, or a "
                 "uniqueID listed in OTPKeychainEntriesDictionary of the app's preferences plist when "
                 "no keychain item carries it. The keychain item's gena attribute holds an otpauth:// "
                 "URL without the secret, the layout of the archived open-source iOS app "
                 "(google/google-authenticator 51781910, mobile/ios/Classes/OTPAuthURL.m lines 238 "
                 "and 253), and the archived app writes the secret to its data (line 253). No code "
                 "generated from that data was checked against a known code. Type is the URL host, "
                 "Label its path, and Issuer, Unique ID, Deleted (as stored) and Entry Timestamp (as "
                 "stored) its issuer, uniqueID, deleted and timestamp parameters. Values are "
                 "URL-decoded. The uniqueID, deleted and timestamp parameters are named in the app "
                 "binary (4.2.1 and 5.0.3) but not in the archived open-source app (51781910) or the "
                 "Key Uri Format (8ba6e793), and what deleted and timestamp mark is not established. "
                 "Read as Unix seconds, Entry Timestamp was 0.8 milliseconds before Keychain Created "
                 "on wilkerson_iphone16_ios26 and 8 to 11 days before it on both dexter_ios18 rows. "
                 "Digits, Period, Algorithm and Counter are the URL's digits, period, algorithm and "
                 "counter parameters and show 'not stored' when the URL has none; Counter is filled "
                 "only for an hotp entry. Digits, Period and Algorithm held 'not stored' on all 3 "
                 "keychain rows read, all totp. The archived app leaves a parameter out when it "
                 "equals the default (OTPAuthURL.m lines 455 to 466) and the Key Uri Format "
                 "(google/google-authenticator wiki 8ba6e793) gives 6 digits, 30 seconds and SHA1 as "
                 "the defaults; whether the current app follows the same rule is not established. "
                 "Issuer held no value on the wilkerson_iphone16_ios26 row, whose URL has no issuer "
                 "parameter. The item's acct attribute is not used, because the archived app appends "
                 "a random number to it when two entries share a name (OTPAuthURL.m line 267). "
                 "Account ID is the item's labl attribute, or, when labl is empty or there is no "
                 "keychain item, the OTPKeychainEntriesDictionary key that lists the entry. On "
                 "dexter_ios18 and wilkerson_iphone16_ios26 labl held the 21-digit value the app's "
                 "own log calls accountID and its identitykit ActiveAccountIDsFile stores as a "
                 "GIPGaiaAccountID. On belkactf6_tar the key was NO_ACCOUNT, and that image's "
                 "identitykit files hold a GIPNoAccountID object instead of an account ID. Last Sync "
                 "is the entry's date in OTPLastSyncDateDictionary of the preferences plist, in UTC; "
                 "its meaning comes from the key's name only. Last Sync held no value on the "
                 "belkactf6_tar row, whose preferences have no OTPLastSyncDateDictionary. Keychain "
                 "Created and Keychain Modified are the item's cdat and mdat, in UTC; Keychain "
                 "Modified equalled Keychain Created on both dexter_ios18 rows. Keychain Entry says "
                 "whether a keychain item was found for the entry, and Secret Present whether the "
                 "item holds data, with its length. Without a keychain dump iLEAPP can read, as on "
                 "belkactf6_tar, an entry listed in the preferences is still reported with its "
                 "Account ID and Unique ID, and Keychain Created, Keychain Modified, Entry Timestamp "
                 "(as stored), Issuer, Label, Type, Digits, Period, Algorithm, Counter, Deleted (as "
                 "stored) and Secret Present held no value. When the extraction carries a keychain "
                 "dump and no app container, entries are still reported (unit test with synthetic "
                 "data, not seen on an image). A keychain supplied with --keychain is read only when "
                 "the preferences plist or a carried keychain dump is found, and the source line then "
                 "names those files, since the supplied file lies outside the extraction. Whether the "
                 "app's keychain items remain after the app is deleted was not tested. The secret is "
                 "in Google Authenticator - OTP Secrets. Not reported: the device check-in item "
                 "(service com.google.otp.authentication.checkin, 39 bytes of data on both keychains "
                 "read, content not decoded), the GetAppIdentifierPrefix items (no data), items in "
                 "the com.google.common.SSO and com.google.common.folsom keychain groups, which the "
                 "app's entitlements list (folsom on 5.0.3 only) and which cannot be tied to one app, "
                 "the app's "
                 "Phenotype and Clearcut configuration and logging files, and its SplashBoard "
                 "screenshots, which App Snapshots reads. On the three images read, apart from the "
                 "preferences plist and the app's own log, no file in the app's Data container held "
                 "an entry's uniqueID in plain text; the StoreKit "
                 "receipt, saved application state and identitykit files are not reported. The app's "
                 "own log is reported in Google Authenticator - Log.",
        "paths": (
            '*/Library/Preferences/com.google.Authenticator.plist',
            '*/extra/KeychainDump/backup_keychain_v2.plist',
            '*/keychain-backup.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "shield-lock",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2, Google Authenticator 4.2.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2, Google Authenticator 5.0.3 (app bundle) | 1 row",
            "belkactf6_tar": "Google Authenticator 4.1.1 (preferences OTPVersionNumber), no keychain dump in the extraction | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1, no Authenticator app in the extraction, keychain carried | 0 rows",
        },
    },
    "googleAuthenticatorSecrets": {
        "name": "Google Authenticator - OTP Secrets",
        "description": "The data of each Google Authenticator OTP keychain item, where the archived open-source "
                       "app keeps the one-time-password secret, in Base32. This is credential material. Handle it "
                       "like a password.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "A keychain: the one carried by the extraction or one supplied with --keychain.",
        "category": "Accounts & Credentials",
        "notes": "One row per keychain item of access group <team>.com.google.Authenticator and "
                 "service com.google.otp.authentication that holds data. The archived open-source iOS "
                 "app writes the secret to the item's data (google/google-authenticator 51781910, "
                 "mobile/ios/Classes/OTPAuthURL.m line 253); the item's data was 20 bytes on all 3 "
                 "items read. Secret (Base32) is that data Base32-encoded without padding, the form "
                 "an otpauth:// URL's secret parameter takes (Key Uri Format, "
                 "google/google-authenticator wiki 8ba6e793). This is credential material; handle it "
                 "like a password. No code generated from these values was checked against a known "
                 "code. The artifact is kept apart from Google Authenticator - Accounts so it can be "
                 "left out of a report that is shared. Issuer, Label, Type and Unique ID are read "
                 "from the item's otpauth:// URL as in Google Authenticator - Accounts, and Unique ID "
                 "matches a row there. Issuer held no value on the wilkerson_iphone16_ios26 row, "
                 "whose URL has no issuer parameter. Keychain Created is the item's cdat, in UTC. "
                 "Nothing is reported without a keychain dump iLEAPP can read, as on belkactf6_tar. "
                 "With a keychain supplied by --keychain, the source line names the files the "
                 "artifact matched, since the supplied file lies outside the extraction.",
        "paths": (
            '*/Library/Preferences/com.google.Authenticator.plist',
            '*/extra/KeychainDump/backup_keychain_v2.plist',
            '*/keychain-backup.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2, Google Authenticator 4.2.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2, Google Authenticator 5.0.3 (app bundle) | 1 row",
            "belkactf6_tar": "Google Authenticator 4.1.1 (preferences OTPVersionNumber), no keychain dump in the extraction | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1, no Authenticator app in the extraction, keychain carried | 0 rows",
        },
    },
    "googleAuthenticatorLog": {
        "name": "Google Authenticator - Log",
        "description": "The app's own log. Its lines say entries were saved in the keychain, uniqueIDs were "
                       "saved in NSUserDefaults and entries were loaded into the store, each with an account ID "
                       "and a list of uniqueIDs, which can be empty.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "Reads Library/Caches/com.google.Authenticator.log in the app's Data container. On "
                 "the three images read, each event starts with a line of the form <date time> "
                 "Authenticator[...] [lvl=N] (unknown) <message>, followed by a list in parentheses. "
                 "One row per uniqueID the event lists, in file order; an event whose list is empty "
                 "keeps one row with Unique ID empty and Entries Listed 0. A dated line whose message "
                 "opens no list has Entries Listed empty, and a line that is not a dated line, list "
                 "punctuation, a uniqueID line or a single value inside a list still open (one ends "
                 "at a line holding only a closing parenthesis) is kept as a row "
                 "with the line in Event and Logged empty; blank lines are skipped (unit test with "
                 "synthetic data, neither seen on an image). Logged (as stored) is the date and time "
                 "at the start of the event's line, as text: the line carries no time zone. On "
                 "dexter_ios18 and wilkerson_iphone16_ios26 it was 7 hours and under half a second "
                 "before the entries' Last Sync in the preferences plist (UTC). That is what a clock 7 "
                 "hours behind UTC would show if both values mark the same moment, which is not "
                 "established, so which zone it is in is not established. Event is the message with "
                 "its first 'for accountID <id>' phrase and any trailing colon, space or opening "
                 "parenthesis taken out, and Account ID is that id. On dexter_ios18 and "
                 "wilkerson_iphone16_ios26 it was the 21-digit value Google Authenticator - Accounts "
                 "shows as Account ID. On belkactf6_tar it was the text NO_ACCOUNT; what NO_ACCOUNT "
                 "marks is taken from its wording only. Three Event values were seen: 'OTPAuthURLs "
                 "saved in the keychain', 'UniqueIDs saved in NSUserDefaults' and 'OTPAuthURLs loaded "
                 "into the store'. Their meaning comes from their wording only. Line is the line "
                 "number of the event's first line in its file, and Source File is the path of the "
                 "log file the row came from, since the line numbers restart in each file when an "
                 "extraction holds more than one log (unit test with synthetic data, not seen on an "
                 "image). On dexter_ios18 and wilkerson_iphone16_ios26 the "
                 "log held one moment, 3 events within the same millisecond, listing the same "
                 "uniqueIDs the preferences list. On belkactf6_tar it held 9 events in 3 bursts, the "
                 "last about 15.7 days after the first; every event that lists an entry names the same "
                 "uniqueID, which the preferences do not list, and the uniqueID the preferences list "
                 "does not appear in the log. So the log as found does not name every entry the "
                 "preferences list, and why an entry it names is missing from the preferences is not "
                 "established; do not read it as a deleted entry without other support. Whether the "
                 "app appends to, trims or rewrites this file is not established.",
        "paths": ('*/Library/Caches/com.google.Authenticator.log',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2, Google Authenticator 4.2.1 | 6 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2, Google Authenticator 5.0.3 (app bundle) | 3 rows",
            "belkactf6_tar": "Google Authenticator 4.1.1 (preferences OTPVersionNumber) | 9 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1, no Authenticator log matched | 0 rows",
        },
    },
}

import base64
import plistlib
import re
from datetime import datetime, timezone
from urllib.parse import parse_qsl, unquote, urlsplit
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.ios_keychain import active_keychain_path, load_keychain_entries

APP_GROUP_SUFFIX = 'com.google.Authenticator'
OTP_SERVICE = 'com.google.otp.authentication'
PREFS_NAME = 'com.google.Authenticator.plist'
NOT_STORED = 'not stored'


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode('utf-8', 'replace').rstrip('\x00')
    return '' if value is None else str(value)


def _keychain_time(value):
    """cdat and mdat: a datetime from a plain dump, or text such as 20240101120000.123456Z."""
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    text = _text(value)
    if not text:
        return ''
    whole, _, fraction = text.rstrip('Z').partition('.')
    try:
        stamp = datetime.strptime(whole, '%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
    except ValueError:
        logfunc(f'Google Authenticator: keychain time {text!r} not understood, reported as stored')
        return text
    if fraction.isdigit():
        stamp = stamp.replace(microsecond=int(fraction[:6].ljust(6, '0')))
    return stamp


def _otp_items(keychain):
    """The app's OTP keychain items, each with its otpauth:// URL parsed."""
    items = []
    for entry in load_keychain_entries(keychain):
        group = _text(entry.get('agrp'))
        if not (group == APP_GROUP_SUFFIX or group.endswith('.' + APP_GROUP_SUFFIX)):
            continue
        if _text(entry.get('svce')) != OTP_SERVICE:
            continue
        entry_type, label, query = '', '', {}
        try:
            url = urlsplit(_text(entry.get('gena')))
        except ValueError:
            url = None
        if url is None or url.scheme != 'otpauth':
            logfunc('Google Authenticator: a keychain item holds no otpauth URL that can be read; '
                    'reported with the URL fields empty')
        else:
            entry_type = url.netloc
            label = unquote(url.path[1:]) if url.path.startswith('/') else unquote(url.path)
            query = dict(parse_qsl(url.query, keep_blank_values=True))
        data = entry.get('v_Data')
        items.append({
            'entry': entry,
            'type': entry_type,
            'label': label,
            'query': query,
            'unique_id': query.get('uniqueID', ''),
            'account_id': _text(entry.get('labl')),
            'secret': bytes(data) if isinstance(data, (bytes, bytearray)) else None,
        })
    return items


def _preferences(files_found):
    """uniqueID -> (account key, last sync date), from every preferences plist found."""
    listed, synced, sources = {}, {}, []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith(PREFS_NAME):
            continue
        sources.append(file_found)
        try:
            with open(file_found, 'rb') as handle:
                prefs = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException, ValueError, ExpatError) as error:
            logfunc(f'Google Authenticator: could not read {file_found}: {error}')
            continue
        if not isinstance(prefs, dict):
            continue
        entries = prefs.get('OTPKeychainEntriesDictionary')
        for account, unique_ids in (entries.items() if isinstance(entries, dict) else ()):
            for unique_id in (unique_ids if isinstance(unique_ids, list) else ()):
                listed.setdefault(_text(unique_id), _text(account))
        sync_dates = prefs.get('OTPLastSyncDateDictionary')
        for unique_id, date in (sync_dates.items() if isinstance(sync_dates, dict) else ()):
            if isinstance(date, datetime):
                date = date if date.tzinfo else date.replace(tzinfo=timezone.utc)
                if _text(unique_id) not in synced or date > synced[_text(unique_id)]:
                    synced[_text(unique_id)] = date
    return listed, synced, sources


def _keychain_source(keychain, files_found):
    """The keychain path for the source line, only when it is a file the extraction carries.

    A keychain supplied with --keychain lies outside the extraction, so its path would name
    the examiner's own folders; the files the artifact matched are named instead.
    """
    return keychain if keychain and keychain in {str(path) for path in files_found} else None


def _matched_files(files_found):
    return [str(path) for path in files_found]


def _param(query, name):
    return query.get(name, NOT_STORED)


@artifact_processor
def googleAuthenticatorAccounts(context):
    data_headers = (('Keychain Created', 'datetime'), ('Keychain Modified', 'datetime'),
                    ('Last Sync', 'datetime'), 'Entry Timestamp (as stored)', 'Issuer', 'Label', 'Type',
                    'Digits', 'Period', 'Algorithm', 'Counter', 'Deleted (as stored)', 'Account ID',
                    'Unique ID', 'Keychain Entry', 'Secret Present')
    files_found = context.get_files_found()
    listed, synced, sources = _preferences(files_found)
    keychain = active_keychain_path()
    items = _otp_items(keychain) if keychain else []
    keychain_source = _keychain_source(keychain, files_found)
    if items and keychain_source:
        sources.append(keychain_source)
    elif items and not sources:
        sources = _matched_files(files_found)

    data_list = []
    seen = set()
    for item in items:
        entry, query, unique_id = item['entry'], item['query'], item['unique_id']
        seen.add(unique_id)
        secret = item['secret']
        data_list.append((
            _keychain_time(entry.get('cdat')), _keychain_time(entry.get('mdat')), synced.get(unique_id, ''),
            query.get('timestamp', ''), query.get('issuer', ''), item['label'], item['type'],
            _param(query, 'digits'), _param(query, 'period'), _param(query, 'algorithm'),
            query.get('counter', NOT_STORED) if item['type'] == 'hotp' else '',
            query.get('deleted', ''), item['account_id'] or listed.get(unique_id, ''), unique_id, 'Found',
            f'Yes ({len(secret)} bytes)' if secret else 'No'))

    missing = 'Not found in the keychain in use' if keychain else 'No keychain available'
    for unique_id, account in listed.items():
        if unique_id in seen:
            continue
        data_list.append(('', '', synced.get(unique_id, ''), '', '', '', '', '', '', '', '', '', account,
                          unique_id, missing, ''))
    if listed and not keychain:
        logfunc('Google Authenticator: entries are listed in the preferences but no keychain is available; '
                'supply the extraction\'s keychain with --keychain for their details')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleAuthenticatorSecrets(context):
    data_headers = (('Keychain Created', 'datetime'), 'Issuer', 'Label', 'Type', 'Secret (Base32)', 'Unique ID')
    files_found = context.get_files_found()
    keychain = active_keychain_path()
    items = [item for item in (_otp_items(keychain) if keychain else []) if item['secret']]
    data_list = [(_keychain_time(item['entry'].get('cdat')), item['query'].get('issuer', ''), item['label'],
                  item['type'], base64.b32encode(item['secret']).decode('ascii').rstrip('='), item['unique_id'])
                 for item in items]
    if not data_list:
        return data_headers, data_list, ''
    keychain_source = _keychain_source(keychain, files_found)
    return data_headers, data_list, keychain_source or '\n'.join(_matched_files(files_found))


LOG_HEADER = re.compile(r'^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d(?:\.\d+)?) \S+\[[^\]]*\] \[lvl=\d+\] \([^)]*\) (.*)$')
LOG_ACCOUNT = re.compile(r'\s*\bfor accountID (\S+?)(?=\s|:|$)')
LOG_UNIQUE_ID = re.compile(r'^uniqueID = ([^;\s]+);?$')
LOG_BARE_VALUE = re.compile(r'^([^\s=(){},;]+),?$')
LOG_LIST_PUNCTUATION = {'(', ')', '{', '}', '},', '),'}


def _log_events(text):
    """(line number, time, message, [listed values]) per event.

    After a header whose message ends with '(', and until a line that is only ')', a line is part
    of that event's list when it is list punctuation, a 'uniqueID = <id>;' line or a single value.
    Any other non-blank line becomes an event of its own with no time, so nothing in the file is
    dropped.
    """
    events = []
    list_open = False
    for number, line in enumerate(text.split('\n'), 1):
        line = line.rstrip('\r')
        header = LOG_HEADER.match(line)
        if header:
            events.append((number, header.group(1), header.group(2), []))
            list_open = header.group(2).rstrip().endswith('(')
            continue
        stripped = line.strip()
        if not stripped:
            continue
        if list_open and stripped == ')':
            list_open = False
            continue
        if list_open and stripped in LOG_LIST_PUNCTUATION:
            continue
        value = LOG_UNIQUE_ID.match(stripped) or LOG_BARE_VALUE.match(stripped)
        if list_open and value:
            events[-1][3].append(value.group(1))
            continue
        list_open = False
        events.append((number, '', line, []))
    return events


def _log_message(message):
    """Event text without its 'for accountID <id>' phrase, and the id."""
    account = LOG_ACCOUNT.search(message)
    if not account:
        return message.rstrip(' :('), ''
    event = (message[:account.start()] + message[account.end():]).rstrip()
    return event.rstrip(' :('), account.group(1)


@artifact_processor
def googleAuthenticatorLog(context):
    data_headers = ('Logged (as stored)', 'Event', 'Account ID', 'Unique ID', 'Entries Listed', 'Line',
                    'Source File')
    data_list, sources = [], []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('com.google.Authenticator.log'):
            continue
        try:
            with open(file_found, 'rb') as handle:
                text = handle.read().decode('utf-8', 'replace')
        except OSError as error:
            logfunc(f'Google Authenticator: could not read {file_found}: {error}')
            continue
        sources.append(file_found)
        relative = context.get_relative_path(file_found)
        for number, logged, message, listed in _log_events(text):
            if not logged:
                data_list.append(('', message, '', '', '', number, relative))
                continue
            event, account = _log_message(message)
            count = len(listed) if listed or message.rstrip().endswith('(') else ''
            for unique_id in listed or ['']:
                data_list.append((logged, event, account, unique_id, count, number, relative))
    return data_headers, data_list, '\n'.join(sources)
