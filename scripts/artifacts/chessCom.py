__artifacts_v2__ = {
    "chessComAccount": {
        "name": "Chess.com - Account",
        "description": "The account the Chess.com iOS app holds as its current user, with the "
                       "sign-in flags and app version from its preferences.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from Documents/CHCURRENTUSER, an NSKeyedArchiver plist of the app's "
                 "CHCurrentUser object, paired with Library/Preferences/com.chess.iphone.plist and "
                 "Library/com.amplitude.database from the same app container. A CHCURRENTUSER "
                 "without the userName and userId keys is skipped, and the Amplitude database is "
                 "only read from a container that also holds CHCURRENTUSER or the Chess.com "
                 "preferences plist, because other apps ship the same Amplitude SDK. Member Since "
                 "and Last Login are stored as Unix seconds. On the tested image Last Login was "
                 "one second from the last_login_date in the cached /v1/users/login response, and "
                 "Member Since equalled member_since there. Premium Status Type and Skill Level are "
                 "integers whose mapping is not established, so they are reported as stored. The "
                 "Signed In With columns are the app's own kCHUserLoggedInWith... preference keys "
                 "as stored; a missing key is reported blank, not as false. Marketing SDK Email is "
                 "the itbl_email key the Iterable SDK writes to the same preferences. The two "
                 "Amplitude columns are the previous_session_id and previous_session_time values "
                 "of the SDK's long_store table, read as Unix milliseconds; the names are the "
                 "SDK's and what event each marks is not established here. The loginToken and "
                 "liveChessSessionID values are not reported. One row per container.",
        "paths": ('*/Documents/CHCURRENTUSER',
                  '*/Library/Preferences/com.chess.iphone.plist',
                  '*/Library/com.amplitude.database'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 1 row",
        },
    },
    "chessComSettings": {
        "name": "Chess.com - App Settings",
        "description": "Settings the Chess.com iOS app keeps for the device and for each "
                       "account that used it, one row per setting.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from Documents/global-settings.xx and Documents/user-<name>-settings.xx, "
                 "text files of Section::Setting=type::value::flag lines. Settings File Owner is "
                 "global for the first file and the name between user- and -settings.xx for the "
                 "others, as the file is named; a file named for a username records that the app "
                 "kept settings for that name on this device, and on the tested image one such "
                 "file was named for a guest user. The last field of each line is reported as "
                 "Flag (as stored) because its meaning is not established. Time Value is filled "
                 "only for a setting whose name contains Date, Time or Timestamp and whose value "
                 "is a number of at least 946684800 (2000-01-01), read as Unix seconds; smaller "
                 "numbers, such as the engine time limit, are durations or counts and are left "
                 "unconverted. On the tested image the Install Date value "
                 "fell in the same second as the earliest response in the app's Cache.db. A "
                 "setting absent from a file is not reported, and absence does not establish "
                 "that the app default applied.",
        "paths": ('*/Documents/global-settings.xx',
                  '*/Documents/user-*-settings.xx'),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 74 rows "
                                "from 3 files",
        },
    },
    "chessComComputerOpponents": {
        "name": "Chess.com - Computer Opponents",
        "description": "Game settings the Chess.com iOS app saved for play against its computer "
                       "opponents (bots), with the last opponent it recorded.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the Documents/Personalities-game-settings_<user id>, "
                 "Personalities-last-opponent-info_<user id> and Personalities-game-state_<user "
                 "id> stores. Each is an NSKeyedArchiver plist whose root is a JSON array. Their "
                 "sidecar files, named with :deleted, :indexes and :noDBId (or _deleted and so on "
                 "where the extraction renamed the colon), are not parsed; they were empty or held "
                 "only index bookkeeping on the tested image. One row per game-settings record. "
                 "Is Last Opponent is true when the record's bot id equals a botId in the "
                 "last-opponent store of the same user id; a last-opponent bot with no settings "
                 "record gets a row of its own. Piece Color and Mode are integers whose mapping is "
                 "not established and are reported as stored. Saved Game State is the game-state "
                 "store's JSON as stored; that store was an empty array on the tested image, so "
                 "its record layout is not established. The stores carry no timestamp. A row shows "
                 "the app saved settings for a computer game; it does not establish that a game "
                 "was played or finished.",
        "paths": ('*/Documents/Personalities-game-settings_*',
                  '*/Documents/Personalities-last-opponent-info_*',
                  '*/Documents/Personalities-game-state_*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "cpu",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 1 row; "
                                "game-state store empty",
        },
    },
    "chessComInbox": {
        "name": "Chess.com - Message Inbox",
        "description": "Conversations in the Chess.com message inbox, with each conversation's "
                       "last message, recovered from server responses the iOS app cached.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the app's NSURLCache at Library/Caches/com.chess.iphone: "
                 "cfurl_cache_response and cfurl_cache_receiver_data in Cache.db, and the "
                 "fsCachedData folder for bodies the cache stored as files. Every cached "
                 "api.chess.com JSON body is searched for inbox entries, the objects carrying "
                 "other_user_username and last_message_id, so entries inside /v1/batch/ responses "
                 "are found as well as those in /v1/messages/inbox. The inbox lists one entry per "
                 "conversation with only its last message, so this is not a message history. An "
                 "entry seen in more than one cached response is reported once per conversation "
                 "and last message id, with the first and last cache timestamps and the number of "
                 "responses it was seen in. Cache timestamps are the cache's own time_stamp "
                 "column, read as UTC. Last Message Created is the last_message_created_at value, "
                 "read as Unix seconds. Last Message is the cached HTML with the markup removed; "
                 "the cached body keeps the markup. New Messages Count is as the server reported "
                 "it when the response was cached.",
        "paths": ('*/Library/Caches/com.chess.iphone/Cache.db*',
                  '*/Library/Caches/com.chess.iphone/fsCachedData/*'),
        "output_types": "standard",
        "multiline_columns": ['Last Message'],
        "artifact_icon": "message",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 1 row, "
                                "seen in 3 cached responses",
        },
    },
    "chessComRatings": {
        "name": "Chess.com - Ratings",
        "description": "Ratings and game counts for the account, per game type, from "
                       "/v1/users/stats responses the Chess.com iOS app cached.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the app's NSURLCache at Library/Caches/com.chess.iphone (Cache.db and "
                 "fsCachedData). One row per game type in each cached /v1/users/stats response, "
                 "so each response time gives a snapshot of what the server reported then. Game "
                 "Type is the response's own key. Rows for the tactics key carry its current and "
                 "highest rating and its attempt_count, passed_count and failed_count values in "
                 "the Puzzle columns; the Games, Wins, Losses and Draws columns are blank for it. "
                 "Values are as the server returned them; a null is reported blank. On the tested "
                 "image the account had no finished games, so the game count columns held zero "
                 "or were blank. Cached is the "
                 "cache's own time_stamp column, read as UTC.",
        "paths": ('*/Library/Caches/com.chess.iphone/Cache.db*',
                  '*/Library/Caches/com.chess.iphone/fsCachedData/*'),
        "output_types": "standard",
        "artifact_icon": "trophy",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 12 rows "
                                "from 2 responses",
        },
    },
    "chessComApiRequests": {
        "name": "Chess.com - Cached API Requests",
        "description": "Requests the Chess.com iOS app made to chess.com servers whose responses "
                       "it cached, with a short summary of each response.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the app's NSURLCache at Library/Caches/com.chess.iphone (Cache.db and "
                 "fsCachedData). One row per cached response whose request host ends in chess.com. "
                 "Requests to advertising, analytics and push services in the same cache are left "
                 "out. Cached is the cache's own time_stamp column, read as UTC; a cached response "
                 "records that the app made the request, not that a person opened the screen it "
                 "serves, and the cache keeps only the latest response for each request URL. "
                 "Username Parameter is the username query parameter of the request URL. Response "
                 "Summary gives the status field and, when present, the count field or the "
                 "games_total_count field of the response, so game list requests that came back "
                 "empty can be told apart from ones that did not. Response bodies are not "
                 "reported in full: theme, board, piece, sound, video and daily puzzle catalogues "
                 "are served to every user. The request URL is reported as stored and can carry "
                 "the account's loginToken. Inbox and ratings responses are parsed by the Message "
                 "Inbox and Ratings artifacts of this module.",
        "paths": ('*/Library/Caches/com.chess.iphone/Cache.db*',
                  '*/Library/Caches/com.chess.iphone/fsCachedData/*'),
        "output_types": "standard",
        "artifact_icon": "world-www",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 37 rows",
        },
    },
    "chessComBoardThumbnails": {
        "name": "Chess.com - Board Thumbnails",
        "description": "Board images the Chess.com iOS app cached, with the position each one "
                       "shows read from its file name.",
        "author": "@adieos, Claude",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per file in Library/Caches/miniboards. Each file is a PNG named with "
                 "fields separated by | (or _ where the extraction renamed the |), then the board "
                 "ranks separated by _, then the rest of a FEN record separated by %. Position "
                 "(FEN) rebuilds the FEN record from the name; it is checked to have eight ranks "
                 "of eight squares and is left blank, with the name still reported, when it does "
                 "not. The fields before the ranks are reported as Name Prefix (as stored) because "
                 "their meaning is not established. A file shows that the app drew that position "
                 "as a thumbnail; which screen drew it, and when, is not recorded in the name. On "
                 "the tested image one thumbnail position equalled the FEN of a daily puzzle "
                 "cached in the app's Cache.db.",
        "paths": ('*/Library/Caches/miniboards/*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "chess",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 4 rows",
        },
    },
}

import json
import os
import re
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from scripts.ilapfuncs import (
    artifact_processor,
    check_in_media,
    get_plist_file_content,
    get_sqlite_db_records,
    get_txt_file_content,
    logfunc,
)

_PERSONALITIES = re.compile(
    r'^Personalities-(?P<store>game-settings|last-opponent-info|game-state)_(?P<user>\d+)$')
_SETTING_LINE = re.compile(
    r'^(?P<section>.*?)::(?P<name>.*?)=(?P<type>[A-Za-z]+)::(?P<value>.*)::(?P<flag>-?\d+)$')
_FEN_RANK = re.compile(r'^[pnbrqkPNBRQK1-8]+$')
_CHESS_MARKERS = ('CHCURRENTUSER', 'com.chess.iphone.plist')


def _normal(path):
    return str(path).replace('\\', '/')


def _container_of(path):
    """The app data container a staged file sits in, or its parent directory."""
    found = re.match(r'(?P<root>.*/Data/Application/[^/]+)/', _normal(path))
    if found:
        return found.group('root')
    parts = _normal(path).split('/')
    for marker in ('Documents', 'Library'):
        if marker in parts:
            return '/'.join(parts[:len(parts) - 1 - parts[::-1].index(marker)])
    return os.path.dirname(_normal(path))


def _unix_to_utc(value):
    """Unix seconds, as an int, float or numeric string, to an aware datetime."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return ''
    if number <= 0:
        return ''
    try:
        return datetime.fromtimestamp(number, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _ms_to_utc(value):
    try:
        return _unix_to_utc(int(value) / 1000)
    except (TypeError, ValueError):
        return ''


def _cache_stamp_to_utc(value):
    """The cache's own time_stamp column, recorded in UTC."""
    if not value:
        return ''
    try:
        return datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return ''


def _as_stored(value):
    return '' if value is None else value


# ---------------------------------------------------------------- Account

@artifact_processor
def chessComAccount(context):
    data_headers = (
        ('Last Login', 'datetime'),
        ('Member Since', 'datetime'),
        ('Amplitude previous_session_id', 'datetime'),
        ('Amplitude previous_session_time', 'datetime'),
        'User ID',
        'Username',
        'Email',
        'Account UUID',
        'Country',
        'Is Guest',
        'Premium Status Type (as stored)',
        'Skill Level (as stored)',
        'Agreed To Fair Play',
        'Signed In With Apple',
        'Signed In With Google',
        'Signed In With Facebook',
        'Marketing SDK Email',
        'App Version',
        'Source File',
    )
    containers = {}
    for file_found in sorted(str(path) for path in context.get_files_found()):
        name = os.path.basename(_normal(file_found))
        entry = containers.setdefault(_container_of(file_found), {})
        if name == 'CHCURRENTUSER':
            entry['user'] = file_found
        elif name == 'com.chess.iphone.plist':
            entry['prefs'] = file_found
        elif name == 'com.amplitude.database':
            entry['amplitude'] = file_found

    data_list = []
    source_paths = []
    for _, entry in sorted(containers.items()):
        if not any(key in entry for key in ('user', 'prefs')):
            continue  # another app's Amplitude database
        user = get_plist_file_content(entry['user']) if 'user' in entry else {}
        if not isinstance(user, dict):
            user = {}
        if user and not ('userName' in user and 'userId' in user):
            logfunc(f'Chess.com: {entry["user"]} has no userName or userId key, skipped')
            user = {}
        prefs = get_plist_file_content(entry['prefs']) if 'prefs' in entry else {}
        if not isinstance(prefs, dict):
            prefs = {}
        if not user and not prefs:
            continue

        session_start = session_last = ''
        if 'amplitude' in entry:
            for key, value in get_sqlite_db_records(
                    entry['amplitude'], 'SELECT key, value FROM long_store'):
                if key == 'previous_session_id':
                    session_start = _ms_to_utc(value)
                elif key == 'previous_session_time':
                    session_last = _ms_to_utc(value)

        country = user.get('country')
        country = country.get('name', '') if isinstance(country, dict) else _as_stored(country)
        premium = user.get('premiumStatus')
        premium = premium.get('premiumStatusType', '') if isinstance(premium, dict) else ''

        source = entry.get('user') or entry.get('prefs')
        data_list.append((
            _unix_to_utc(user.get('lastLoginTime')),
            _unix_to_utc(user.get('memberSince')),
            session_start,
            session_last,
            _as_stored(user.get('userId')),
            _as_stored(user.get('userName')),
            _as_stored(user.get('email')),
            _as_stored(user.get('UUID')),
            country,
            _as_stored(user.get('isGuest')),
            premium,
            _as_stored(user.get('skillLevel')),
            _as_stored(user.get('agreedToFairPlay')),
            _as_stored(prefs.get('kCHUserLoggedInWithAppleIdUserDefaultsKey')),
            _as_stored(prefs.get('kCHUserLoggedInWithGoogleUserDefaultsKey')),
            _as_stored(prefs.get('kCHUserLoggedInWithFacebookUserDefaultsKey')),
            _as_stored(prefs.get('itbl_email')),
            _as_stored(prefs.get('CHUserCurrentVersionStringUserDefaultsKey')),
            context.get_relative_path(source),
        ))
        source_paths.extend(entry[key] for key in ('user', 'prefs', 'amplitude') if key in entry)

    return data_headers, data_list, '\n'.join(source_paths)


# ---------------------------------------------------------------- Settings

def _is_epoch_seconds(value):
    """A number large enough to be Unix seconds from 2000 on, not a duration or count."""
    try:
        return float(value) >= 946684800
    except (TypeError, ValueError):
        return False


def _settings_owner(name):
    if name == 'global-settings.xx':
        return 'global'
    if name.startswith('user-') and name.endswith('-settings.xx'):
        return name[len('user-'):-len('-settings.xx')]
    return ''


@artifact_processor
def chessComSettings(context):
    data_headers = (
        ('Time Value', 'datetime'),
        'Settings File Owner',
        'Section',
        'Setting',
        'Setting Type',
        'Setting Value',
        'Flag (as stored)',
        'Source File',
    )
    data_list = []
    source_paths = []
    for file_found in sorted(str(path) for path in context.get_files_found()):
        owner = _settings_owner(os.path.basename(_normal(file_found)))
        if not owner:
            continue
        rows = 0
        for line in get_txt_file_content(file_found):
            match = _SETTING_LINE.match(line.strip())
            if not match:
                continue
            setting = match.group('name')
            value = match.group('value')
            time_value = ''
            if re.search(r'Date|Time|Timestamp', setting) and _is_epoch_seconds(value):
                time_value = _unix_to_utc(value)
            data_list.append((
                time_value,
                owner,
                match.group('section'),
                setting,
                match.group('type'),
                value,
                match.group('flag'),
                context.get_relative_path(file_found),
            ))
            rows += 1
        if rows:
            source_paths.append(file_found)
    return data_headers, data_list, '\n'.join(source_paths)


# ---------------------------------------------------------------- Computer opponents

def _json_root(path):
    """The JSON array an NSKeyedArchiver Personalities store wraps, or None."""
    content = get_plist_file_content(path)
    root = content.get('root') if isinstance(content, dict) else None
    if isinstance(root, (bytes, bytearray)):
        root = bytes(root).decode('utf-8', errors='replace')
    if not isinstance(root, str):
        logfunc(f'Chess.com: {os.path.basename(path)} does not wrap a JSON body, skipped')
        return None
    try:
        loaded = json.loads(root)
    except ValueError as error:
        logfunc(f'Chess.com: {os.path.basename(path)} is not JSON: {error}')
        return None
    return loaded if isinstance(loaded, list) else None


@artifact_processor
def chessComComputerOpponents(context):
    data_headers = (
        'User ID (from file name)',
        'Bot Name',
        'Bot Rating',
        'Bot Classification',
        'Bot ID',
        'Bot Country Code',
        'Is Last Opponent',
        'Piece Color (as stored)',
        'Mode (as stored)',
        'Hints On',
        'Takebacks On',
        'Evaluation On',
        'Warn On Mistakes On',
        'Threats On',
        'Suggestions On',
        'Analysis On',
        'Engine On',
        'Saved Game State (as stored)',
        'Source File',
    )
    stores = {}
    for file_found in sorted(str(path) for path in context.get_files_found()):
        match = _PERSONALITIES.match(os.path.basename(_normal(file_found)))
        if not match:
            continue  # :deleted, :indexes and :noDBId sidecars
        key = (_container_of(file_found), match.group('user'))
        stores.setdefault(key, {})[match.group('store')] = file_found

    data_list = []
    source_paths = []
    for (_, user_id), store in sorted(stores.items()):
        settings = _json_root(store['game-settings']) if 'game-settings' in store else None
        opponents = _json_root(store['last-opponent-info']) \
            if 'last-opponent-info' in store else None
        state = _json_root(store['game-state']) if 'game-state' in store else None
        last_bots = {record.get('botId') for record in opponents or []
                     if isinstance(record, dict) and record.get('botId')}
        state_text = json.dumps(state, ensure_ascii=False) if state else ''
        relative = context.get_relative_path(
            store.get('game-settings') or store.get('last-opponent-info')
            or store.get('game-state'))

        seen_bots = set()
        for record in settings or []:
            if not isinstance(record, dict):
                continue
            bot = record.get('bot') if isinstance(record.get('bot'), dict) else {}
            seen_bots.add(bot.get('id'))
            data_list.append((
                user_id,
                _as_stored(bot.get('name')),
                _as_stored(bot.get('rating')),
                _as_stored(bot.get('classificationText') or bot.get('classification')),
                _as_stored(bot.get('id')),
                _as_stored(bot.get('countryCode')),
                bot.get('id') in last_bots,
                _as_stored(record.get('pieceColor')),
                _as_stored(record.get('mode')),
                _as_stored(record.get('isHintsOn')),
                _as_stored(record.get('isTakebacksOn')),
                _as_stored(record.get('isEvaluationOn')),
                _as_stored(record.get('isWarnOnMistakesOn')),
                _as_stored(record.get('isThreatsOn')),
                _as_stored(record.get('isSuggestionsOn')),
                _as_stored(record.get('isAnalysisOn')),
                _as_stored(record.get('isEngineOn')),
                state_text,
                relative,
            ))
        for bot_id in sorted(last_bots - seen_bots):
            data_list.append((user_id, '', '', '', bot_id, '', True, '', '', '', '', '', '', '',
                              '', '', '', state_text, relative))
        if settings or last_bots or state:
            source_paths.extend(store.values())

    return data_headers, data_list, '\n'.join(source_paths)


# ---------------------------------------------------------------- NSURLCache readers

def _cached_responses(context):
    """Yield (database, cache stamp, request url, body text) for every chess.com response."""
    files = sorted(str(path) for path in context.get_files_found())
    bodies = {}
    for file_found in files:
        normal = _normal(file_found)
        relative = '/' + _normal(context.get_relative_path(file_found))
        if '/fsCachedData/' in relative and not os.path.isdir(file_found):
            bodies[(_container_of(file_found), os.path.basename(normal))] = file_found
    for database in files:
        if os.path.basename(_normal(database)) != 'Cache.db':
            continue
        container = _container_of(database)
        query = '''
        SELECT r.time_stamp, r.request_key, d.isDataOnFS, d.receiver_data
        FROM cfurl_cache_response r
        LEFT JOIN cfurl_cache_receiver_data d ON d.entry_ID = r.entry_ID
        ORDER BY r.time_stamp, r.entry_ID
        '''
        for stamp, url, on_fs, data in get_sqlite_db_records(database, query):
            host = re.match(r'^[a-z]+://([^/?#]+)', url or '')
            if not host or not (host.group(1) == 'chess.com'
                                or host.group(1).endswith('.chess.com')):
                continue
            body = b''
            location = 'Cache.db'
            if on_fs:
                name = data.decode('utf-8', 'replace') if isinstance(data, bytes) else str(data)
                body_path = bodies.get((container, name.strip()))
                location = f'fsCachedData/{name.strip()}'
                if body_path:
                    with open(body_path, 'rb') as handle:
                        body = handle.read()
                else:
                    location += ' (not found)'
            elif isinstance(data, bytes):
                body = data
            elif isinstance(data, str):
                body = data.encode('utf-8')
            yield database, stamp, url, body, location


def _load_json(body):
    try:
        return json.loads(body.decode('utf-8'))
    except (UnicodeDecodeError, ValueError, AttributeError):
        return None


def _walk(node):
    """Every dict nested anywhere in a decoded JSON body."""
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


def _endpoint(url):
    return re.sub(r'^[a-z]+://[^/]+', '', url.split('?')[0])


def _html_to_text(markup):
    if not markup:
        return ''
    text = BeautifulSoup(str(markup), 'html.parser').get_text('\n')
    return '\n'.join(line.strip() for line in text.splitlines() if line.strip())


@artifact_processor
def chessComInbox(context):
    data_headers = (
        ('Last Message Created', 'datetime'),
        ('First Cached', 'datetime'),
        ('Last Cached', 'datetime'),
        'Other User',
        'Other User ID',
        'Last Message Sender',
        'Last Message',
        'Last Message ID',
        'New Messages Count',
        'Other User Is Friend',
        'Cached Responses',
        'Source File',
    )
    collected = {}
    sources = set()
    for database, stamp, _, body, _ in _cached_responses(context):
        decoded = _load_json(body)
        if decoded is None:
            continue
        seen_here = set()
        for item in _walk(decoded):
            if 'other_user_username' not in item or 'last_message_id' not in item:
                continue
            key = (database, item.get('other_user_id'), item.get('last_message_id'))
            if key in seen_here:
                continue
            seen_here.add(key)
            entry = collected.get(key)
            if entry is None:
                collected[key] = {'item': item, 'first': stamp, 'last': stamp, 'count': 1}
            else:
                entry['last'] = stamp
                entry['count'] += 1
            sources.add(database)

    data_list = []
    for (database, _, _), entry in collected.items():
        item = entry['item']
        data_list.append((
            _unix_to_utc(item.get('last_message_created_at')),
            _cache_stamp_to_utc(entry['first']),
            _cache_stamp_to_utc(entry['last']),
            _as_stored(item.get('other_user_username')),
            _as_stored(item.get('other_user_id')),
            _as_stored(item.get('last_message_sender_username')),
            _html_to_text(item.get('last_message_content')),
            _as_stored(item.get('last_message_id')),
            _as_stored(item.get('new_messages_count')),
            _as_stored(item.get('other_user_is_friend')),
            entry['count'],
            context.get_relative_path(database),
        ))
    return data_headers, data_list, '\n'.join(sorted(sources))


@artifact_processor
def chessComRatings(context):
    data_headers = (
        ('Cached', 'datetime'),
        'Game Type',
        'Rating',
        'Highest Rating',
        'Games',
        'Wins',
        'Losses',
        'Draws',
        'Average Opponent Rating',
        'Best Win Rating',
        'Best Win Username',
        'Puzzle Attempts',
        'Puzzles Passed',
        'Puzzles Failed',
        'Request URL',
        'Source File',
    )
    data_list = []
    sources = set()
    for database, stamp, url, body, _ in _cached_responses(context):
        if not _endpoint(url).rstrip('/').endswith('/users/stats'):
            continue
        decoded = _load_json(body)
        data = decoded.get('data') if isinstance(decoded, dict) else None
        if not isinstance(data, dict):
            continue
        for game_type, stats in data.items():
            if not isinstance(stats, dict):
                continue
            if game_type == 'tactics':
                highest = stats.get('highest')
                highest = highest.get('rating') if isinstance(highest, dict) else highest
                row = (stats.get('current'), highest, None, None, None, None, None, None, None,
                       stats.get('attempt_count'), stats.get('passed_count'),
                       stats.get('failed_count'))
            else:
                row = (stats.get('rating'), stats.get('highest_rating'),
                       stats.get('total_games'), stats.get('wins'), stats.get('losses'),
                       stats.get('draws'), stats.get('avg_oponent_rating'),
                       stats.get('best_win_rating'), stats.get('best_win_username'),
                       None, None, None)
            data_list.append((_cache_stamp_to_utc(stamp), game_type)
                             + tuple(_as_stored(value) for value in row)
                             + (url, context.get_relative_path(database)))
            sources.add(database)
    return data_headers, data_list, '\n'.join(sorted(sources))


def _response_summary(decoded):
    if not isinstance(decoded, dict):
        return ''
    parts = []
    if 'status' in decoded:
        parts.append(f"status={decoded['status']}")
    if 'count' in decoded:
        parts.append(f"count={decoded['count']}")
    data = decoded.get('data')
    if isinstance(data, dict) and 'games_total_count' in data:
        parts.append(f"games_total_count={data['games_total_count']}")
    return ', '.join(parts)


@artifact_processor
def chessComApiRequests(context):
    data_headers = (
        ('Cached', 'datetime'),
        'Endpoint',
        'Username Parameter',
        'Response Summary',
        'Body Location',
        'Request URL',
        'Source File',
    )
    data_list = []
    sources = set()
    for database, stamp, url, body, location in _cached_responses(context):
        username = re.search(r'[?&]username=([^&]*)', url)
        data_list.append((
            _cache_stamp_to_utc(stamp),
            _endpoint(url),
            username.group(1) if username else '',
            _response_summary(_load_json(body)),
            location,
            url,
            context.get_relative_path(database),
        ))
        sources.add(database)
    return data_headers, data_list, '\n'.join(sorted(sources))


# ---------------------------------------------------------------- Board thumbnails

def _fen_from_name(name):
    """(prefix, FEN, side to move) rebuilt from a miniboards file name."""
    head, _, rest = name.partition('%')
    tokens = re.split(r'[|_]', head)
    if len(tokens) < 8:
        return '', '', ''
    ranks = tokens[-8:]
    # The prefix as it appears in the name, separators included.
    prefix = head[:len(head) - len('_'.join(ranks))].rstrip('|_')
    for rank in ranks:
        if not _FEN_RANK.match(rank):
            return prefix, '', ''
        if sum(int(char) if char.isdigit() else 1 for char in rank) != 8:
            return prefix, '', ''
    fields = rest.split('%') if rest else []
    fen = ' '.join(['/'.join(ranks)] + fields)
    side = {'w': 'White', 'b': 'Black'}.get(fields[0], '') if fields else ''
    return prefix, fen, side


@artifact_processor
def chessComBoardThumbnails(context):
    data_headers = (
        'Position (FEN)',
        'Side To Move',
        'Name Prefix (as stored)',
        ('Thumbnail', 'media', 'max-width:131px; max-height:131px;'),
        'File Name',
        'Source File',
    )
    data_list = []
    source_paths = []
    for file_found in sorted(str(path) for path in context.get_files_found()):
        relative = '/' + _normal(context.get_relative_path(file_found))
        if os.path.isdir(file_found) or '/miniboards/' not in relative:
            continue
        name = os.path.basename(_normal(file_found))
        prefix, fen, side = _fen_from_name(name)
        media = check_in_media(file_found, name=name)
        data_list.append((fen, side, prefix, media, name, context.get_relative_path(file_found)))
        source_paths.append(file_found)
    return data_headers, data_list, '\n'.join(source_paths)
