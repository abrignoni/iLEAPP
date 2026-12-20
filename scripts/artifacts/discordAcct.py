__artifacts_v2__ = {
    "get_discordAcct": {
        "name": "Discord - Account",
        "description": "The Discord user records in the app's MMKV store, with the "
                       "user name, discriminator, email address, verification state, "
                       "two-factor state, legacy user name and profile fetch time where "
                       "the store holds them.",
        "author": "@abrignoni, Claude",
        "creation_date": "2020-09-15",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the app's MMKV store (Documents/mmkv/mmkv.default) with the vendored "
                 "mmkv_parser. The path pattern matches every app's mmkv.default because an iOS data container is "
                 "named by a GUID, so every matched store is parsed, and one is reported only when "
                 "it holds a key named user_id_cache, MultiAccountStore or UserStore-snapshot. "
                 "One row per user id found in MultiAccountStore, UserStore-snapshot, "
                 "UserProfileStore-snapshot or the user_id_cache key; records that share an "
                 "id are merged into one row, and the email_cache value is used for the "
                 "user_id_cache id when no UserStore-snapshot record for that id carries an email "
                 "field. The code does not "
                 "require a snapshot id to be listed in MultiAccountStore, so a row is a user "
                 "record the store holds and is not by itself proof that the id is an account on "
                 "the device. On dexter_ios18, felix_ios17, hc_ios18_7, hc_ios26, iphone11_ios17 "
                 "and magnet_ios16 each store held 1 id and no id was held only in a snapshot "
                 "key. On hickman_ios13 and hickman_ios14 the 1 row came from user_id_cache "
                 "alone. The branch that adds a row for a snapshot-only id ran on none of those 8 "
                 "corpora. "
                 "Token Status is reported as stored. The store also holds keys named token or "
                 "tokens, DEVICE_TOKEN and DEVICE_VOIP_TOKEN, and a pushSyncToken field in "
                 "MultiAccountStore; none of them is reported. Email is what the app "
                 "cached, not a verified identifier. Profile Fetched At and Legacy Username come "
                 "from UserProfileStore-snapshot and are present only where that key is. Profile "
                 "Fetched At is the profile's lastFetched, or its fetchEndedAt where lastFetched is "
                 "absent, in Unix milliseconds. Of the Discord stores on "
                 "dexter_ios18, felix_ios17, hc_ios18_7, hc_ios26, hickman_ios13, hickman_ios14, iphone11_ios17 and magnet_ios16"
                 ", the key was present on dexter_ios18, hc_ios18_7, hc_ios26 and iphone11_ios17. "
                 "lastFetched was held on iphone11_ios17 only; the other three held fetchStartedAt "
                 "and fetchEndedAt instead, under a second apart, and the later one is shown.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/mmkv/mmkv.default',),
        "output_types": "standard",
        "artifact_icon": "brand-discord",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Discord - Talk, Play, Hang Out 298.0, NFL 60.0.12, TikTok - Videos, Shop & LIVE 41.8.0 | 1 row",
            "felix_ios17": "iOS 17.6.1 | Discord – Talk, Play, Hang Out 244.0 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | TikTok 28.4.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Discord - Talk, Play, Hang Out 324.0 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Discord - Talk, Play, Hang Out 238.0, TikTok 35.1.0 | 1 row",
            "iphone12_ios18": "iOS 18.7 | Evernote - Notes Organizer 10.167.1, Discord - Talk, Play, Hang Out 306.1, TikTok - Videos, Shop & LIVE 42.7.0 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | Untappd: Find Drinks You Love 4.7.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "felix23_ios16": "iOS 16.5 | Discord - Chat, Talk & Hangout 183.0 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | Discord 15.0, TikTok - Make Your Day 15.4.0 | 1 row",
            "hickman_ios14": "iOS 14.3 | Discord - Talk, Chat, Hang Out 58.1, TikTok 18.4.5 | 1 row",
            "jess_ios15": "iOS 15.0.2 | Discord - Talk, Chat & Hangout 109.0 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | Discord - Chat, Talk & Hangout 156.0, TikTok 27.0.1 | 1 row",
        },
    },
    "discordDevice": {
        "name": "Discord - Device and Sessions",
        "description": "The device and app identity Discord recorded, the times stored under its "
                       "first-run, last-sync and latest-session keys, and the preferred region "
                       "value in RTCRegionStore.",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the app's MMKV store. One row per store. First Run is the "
                 "first_run_date_key value and First Use the firstUse value of "
                 "RequestReviewStore, both Unix milliseconds. Last Sync is lastSyncTime; what is "
                 "synced is not established. Session "
                 "Started is LATEST_SESSION_INITIALIZED_TIMESTAMP, or "
                 "LATEST_HEARTBEAST_INITIALIZED_TIMESTAMP where the first is absent or empty, and "
                 "Session UUID is LATEST_SESSION_UUID or LATEST_HEARTBEAST_UUID in the same way. "
                 "Newest Session Timestamp is the largest of the LATEST_SESSION_TIMESTAMP and "
                 "LATEST_HEARTBEAST_TIMESTAMP values; what event these values mark is not "
                 "established. MMKV appends each write and does a full "
                 "rewrite from its current keys when a write does not fit, so these keys "
                 "can carry many superseded writes; Session Timestamp Writes is the number of "
                 "writes of LATEST_HEARTBEAST_TIMESTAMP and LATEST_SESSION_TIMESTAMP still in the "
                 "file. Reference: Tencent MMKV, Core/MMKV_IO.cpp at tag v1.3.9 (commit cc8565b), "
                 "https://github.com/Tencent/MMKV/blob/cc8565b997a65ae66eb1d8e5f8feaeaf11cba449/Core/MMKV_IO.cpp#L393-L411 (the "
                 "MMKV version this app ships was not checked). Session "
                 "UUID, Session Started and Newest Session Timestamp are present only where the "
                 "app wrote those keys. Of the Discord stores on dexter_ios18, felix_ios17, hc_ios18_7, hc_ios26, hickman_ios13, hickman_ios14, iphone11_ios17 and magnet_ios16, only "
                 "iphone11_ios17 held them, all under the LATEST_SESSION_ names. "
                 "Device fields come from the deviceProperties JSON as stored: OS, client, device "
                 "model, system locale, client version, release channel and the device vendor "
                 "identifier; Client is the browser key. Preferred RTC Regions and Region Test "
                 "At come from RTCRegionStore. Preferred RTC Regions is its preferredRegion "
                 "value, or its preferredRegions list in stored order where the app wrote a list "
                 "(dexter_ios18, hc_ios18_7, hc_ios26 and iphone11_ios17); the values are "
                 "reported as stored and are not a location. The store's lastGeoRankedOrder list "
                 "is not reported. Camera and Microphone Permission are the camera and audio "
                 "permission states as stored. Strings are shown without their surrounding "
                 "quotes, and times are Unix milliseconds shown in UTC.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/mmkv/mmkv.default',),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Discord - Talk, Play, Hang Out 298.0, NFL 60.0.12, TikTok - Videos, Shop & LIVE 41.8.0 | 1 row",
            "felix_ios17": "iOS 17.6.1 | Discord – Talk, Play, Hang Out 244.0 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | TikTok 28.4.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Discord - Talk, Play, Hang Out 324.0 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Discord - Talk, Play, Hang Out 238.0, TikTok 35.1.0 | 1 row",
            "iphone12_ios18": "iOS 18.7 | Evernote - Notes Organizer 10.167.1, Discord - Talk, Play, Hang Out 306.1, TikTok - Videos, Shop & LIVE 42.7.0 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | Untappd: Find Drinks You Love 4.7.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "felix23_ios16": "iOS 16.5 | Discord - Chat, Talk & Hangout 183.0 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | Discord 15.0, TikTok - Make Your Day 15.4.0 | 1 row",
            "hickman_ios14": "iOS 14.3 | Discord - Talk, Chat, Hang Out 58.1, TikTok 18.4.5 | 1 row",
            "jess_ios15": "iOS 15.0.2 | Discord - Talk, Chat & Hangout 109.0 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | Discord - Chat, Talk & Hangout 156.0, TikTok 27.0.1 | 1 row",
        },
    },
    "discordSessions": {
        "name": "Discord - App Sessions",
        "description": "Times the Discord app recorded a session start, by day.",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the UsageStatisticsStore JSON in the app's MMKV store, whose _state "
                 "holds a sessions map from a calendar day to a list of entries, each holding a "
                 "startTimestamp in Unix milliseconds. One row per start. The day string is the "
                 "app's own bucket and is reported as stored beside the rendered UTC time; "
                 "whether the day is a UTC or a local date is not established. Of the Discord stores on "
                 "dexter_ios18, felix_ios17, hc_ios18_7, hc_ios26, hickman_ios13, hickman_ios14, iphone11_ios17 and magnet_ios16"
                 ", this key was present on dexter_ios18 and iphone11_ios17; where it is "
                 "absent the artifact reports nothing for that store.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/mmkv/mmkv.default',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Discord - Talk, Play, Hang Out 298.0, NFL 60.0.12, TikTok - Videos, Shop & LIVE 41.8.0 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | Discord – Talk, Play, Hang Out 244.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | TikTok 28.4.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Discord - Talk, Play, Hang Out 324.0 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Discord - Talk, Play, Hang Out 238.0, TikTok 35.1.0 | 1 row",
            "iphone12_ios18": "iOS 18.7 | Evernote - Notes Organizer 10.167.1, Discord - Talk, Play, Hang Out 306.1, TikTok - Videos, Shop & LIVE 42.7.0 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | Untappd: Find Drinks You Love 4.7.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "felix23_ios16": "iOS 16.5 | Discord - Chat, Talk & Hangout 183.0 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Discord 15.0, TikTok - Make Your Day 15.4.0 | 0 rows",
            "hickman_ios14": "iOS 14.3 | Discord - Talk, Chat, Hang Out 58.1, TikTok 18.4.5 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | Discord - Talk, Chat & Hangout 109.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Discord - Chat, Talk & Hangout 156.0, TikTok 27.0.1 | 0 rows",
        },
    },
    "discordDrafts": {
        "name": "Discord - Message Drafts",
        "description": "Draft text held in the app's DraftStore key for each channel, with the "
                       "timestamp stored beside it, including superseded saves.",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from every write of the DraftStore key still present in the app's MMKV "
                 "store, not only the current one. MMKV appends each write and does a full "
                 "rewrite from its current keys when a write does not fit, so each save still in "
                 "the file is a separate entry and earlier saves can be absent. Reference: "
                 "Tencent MMKV, Core/MMKV_IO.cpp at tag v1.3.9 (commit cc8565b), "
                 "https://github.com/Tencent/MMKV/blob/cc8565b997a65ae66eb1d8e5f8feaeaf11cba449/Core/MMKV_IO.cpp#L393-L411 (the "
                 "MMKV version this app ships was not checked). Rows were produced on "
                 "magnet_ios16 (120), hc_ios18_7 (8) and hc_ios26 (8). They hold successive saves "
                 "of a channel's text (two channels on magnet_ios16, one on each of the others): "
                 "on magnet_ios16, 94 of the 118 steps from one save to the "
                 "next for a channel added 1 to 8 characters, and the rest kept, shortened or "
                 "changed the text. On the Discord stores of dexter_ios18, felix_ios17, hc_ios18_7, "
                 "hc_ios26, hickman_ios13, hickman_ios14, iphone11_ios17 and magnet_ios16 the newest DraftStore write held no "
                 "draft, so it gave no row and every reported row is marked superseded. Draft "
                 "Timestamp is the timestamp value stored beside the draft text, read as Unix "
                 "milliseconds; what it marks is not established. Each write's _state maps an "
                 "account id to a channel id to a draft type to a timestamp and the draft text; "
                 "one row per (write, account, channel, type). Superseded Write is True for every "
                 "entry except the newest, and Write Index is that entry's position in the store. "
                 "Draft Type is reported as stored. Channel IDs are reported as stored and are "
                 "not resolved to names here.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/mmkv/mmkv.default',),
        "output_types": "standard",
        "artifact_icon": "edit",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Discord - Talk, Play, Hang Out 298.0, NFL 60.0.12, TikTok - Videos, Shop & LIVE 41.8.0 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | Discord – Talk, Play, Hang Out 244.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | TikTok 28.4.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Discord - Talk, Play, Hang Out 324.0 | 8 rows",
            "iphone11_ios17": "iOS 17.3 | Discord - Talk, Play, Hang Out 238.0, TikTok 35.1.0 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | Evernote - Notes Organizer 10.167.1, Discord - Talk, Play, Hang Out 306.1, TikTok - Videos, Shop & LIVE 42.7.0 | 3 rows",
            "iphone14plus_ios18": "iOS 18.0 | Untappd: Find Drinks You Love 4.7.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "felix23_ios16": "iOS 16.5 | Discord - Chat, Talk & Hangout 183.0 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Discord 15.0, TikTok - Make Your Day 15.4.0 | 0 rows",
            "hickman_ios14": "iOS 14.3 | Discord - Talk, Chat, Hang Out 58.1, TikTok 18.4.5 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | Discord - Talk, Chat & Hangout 109.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Discord - Chat, Talk & Hangout 156.0, TikTok 27.0.1 | 120 rows",
        },
    },
    "discordSelected": {
        "name": "Discord - Selected Guilds and Channels",
        "description": "The guilds and channels the app recorded as selected, with the "
                       "selectedGuildTimestampMillis time stored for each guild and the store's "
                       "lastConnectedTime, including "
                       "superseded values.",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from every write of SelectedGuildStore and SelectedChannelStore still "
                 "present in the app's MMKV store. MMKV appends each write and does a full "
                 "rewrite from its current keys when a write does not fit, so earlier writes "
                 "can be absent. Reference: Tencent MMKV, Core/MMKV_IO.cpp at tag v1.3.9 (commit cc8565b), "
                 "https://github.com/Tencent/MMKV/blob/cc8565b997a65ae66eb1d8e5f8feaeaf11cba449/Core/MMKV_IO.cpp#L393-L411 (the "
                 "MMKV version this app ships was not checked). From SelectedGuildStore, one "
                 "row per guild in "
                 "selectedGuildTimestampMillis, with lastSelectedGuildId flagged. From "
                 "SelectedChannelStore, one row per guild-to-channel pair in selectedChannelIds "
                 "and mostRecentSelectedTextChannelIds, plus the top-level selectedChannelId and "
                 "lastConnectedTime, which share one row with Record top-level selection, and "
                 "selectedVoiceChannelId on a row of its own. That the time belongs to that channel is not established, "
                 "and what lastConnectedTime marks is not established. Timestamp is "
                 "selectedGuildTimestampMillis on guild rows and lastConnectedTime on the "
                 "top-level row, both Unix milliseconds shown in UTC. Superseded Write is True for "
                 "entries older than the newest write of that key. A guild id of null in the "
                 "store is reported as stored; its meaning is not established here. Guild and "
                 "channel ids are reported as stored and are not resolved to names here.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/mmkv/mmkv.default',),
        "output_types": "standard",
        "artifact_icon": "hash",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.zhiliaoapp.musically | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Discord - Talk, Play, Hang Out 298.0, NFL 60.0.12, TikTok - Videos, Shop & LIVE 41.8.0 | 8 rows",
            "felix_ios17": "iOS 17.6.1 | Discord – Talk, Play, Hang Out 244.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | TikTok 28.4.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Discord - Talk, Play, Hang Out 324.0 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | Discord - Talk, Play, Hang Out 238.0, TikTok 35.1.0 | 15 rows",
            "iphone12_ios18": "iOS 18.7 | Evernote - Notes Organizer 10.167.1, Discord - Talk, Play, Hang Out 306.1, TikTok - Videos, Shop & LIVE 42.7.0 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | Untappd: Find Drinks You Love 4.7.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 0 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 0 rows",
            "felix23_ios16": "iOS 16.5 | Discord - Chat, Talk & Hangout 183.0 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Discord 15.0, TikTok - Make Your Day 15.4.0 | 27 rows",
            "hickman_ios14": "iOS 14.3 | Discord - Talk, Chat, Hang Out 58.1, TikTok 18.4.5 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | Discord - Talk, Chat & Hangout 109.0 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | Discord - Chat, Talk & Hangout 156.0, TikTok 27.0.1 | 4 rows",
        },
    },
}

import json
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.mmkv_parser import MMKVError, decode_value, read_entries

# Keys only Discord writes. The glob is cross-app, so these decide attribution.
_MARKERS = ('user_id_cache', 'MultiAccountStore', 'UserStore-snapshot')


def _ms(value):
    """Unix milliseconds (int or digit string) as an aware UTC datetime, or ''."""
    try:
        text = str(value).strip().strip('"')
        if not text or text in ('null', 'None'):
            return ''
        return datetime.fromtimestamp(int(text) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _json(value):
    """A decoded MMKV string parsed as JSON, or None when it is not JSON."""
    if isinstance(value, (bytes, bytearray)):
        try:
            value = value.decode('utf-8')
        except UnicodeDecodeError:
            return None
    if not isinstance(value, str) or value[:1] not in '{[':
        return None
    try:
        return json.loads(value)
    except ValueError:
        return None


def _text(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return value
    if isinstance(value, (list, tuple)):
        return ', '.join(str(v) for v in value)
    if isinstance(value, str):
        return value.strip('"')
    return value


def _stores(files_found):
    """Each Discord MMKV store as (path, entries in file order, live dict)."""
    found = []
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.isdir(file_found) or not file_found.endswith('mmkv.default'):
            continue
        try:
            entries = read_entries(file_found)
        except MMKVError as error:
            logfunc(f'Discord: {os.path.basename(os.path.dirname(os.path.dirname(file_found)))}/mmkv.default not read: {error}')
            continue
        except OSError as error:
            logfunc(f'Discord: could not read {file_found}: {error}')
            continue
        live = {}
        for key, raw in entries:
            live[key] = decode_value(raw)
        if not any(marker in live for marker in _MARKERS):
            continue
        found.append((file_found, entries, live))
    return found


def _writes(entries, key):
    """Every write of ``key``: (write index, decoded value), oldest first."""
    return [(i, decode_value(raw)) for i, (k, raw) in enumerate(entries) if k == key]


@artifact_processor
def get_discordAcct(context):
    data_headers = (
        ('Profile Fetched At', 'datetime'),
        'Username',
        'Discriminator',
        'Email',
        'User ID',
        'Verified',
        'MFA Enabled',
        'Mobile',
        'Desktop',
        'Token Status (as stored)',
        'Legacy Username',
        'Source File',
    )
    data_list = []
    sources = []
    for store, _entries, live in _stores(context.get_files_found()):
        users = {}
        multi = _json(live.get('MultiAccountStore')) or {}
        for u in (multi.get('_state') or {}).get('users') or []:
            if isinstance(u, dict) and u.get('id'):
                users.setdefault(str(u['id']), {}).update(
                    {'username': u.get('username'), 'discriminator': u.get('discriminator'),
                     'tokenStatus': u.get('tokenStatus')})
        snap = _json(live.get('UserStore-snapshot')) or {}
        for u in (snap.get('data') or {}).get('users') or []:
            if isinstance(u, dict) and u.get('id'):
                users.setdefault(str(u['id']), {}).update(u)
        prof = _json(live.get('UserProfileStore-snapshot')) or {}
        for entry in prof.get('data') or []:
            if isinstance(entry, dict) and entry.get('userId'):
                p = entry.get('profile') or {}
                users.setdefault(str(entry['userId']), {}).update(
                    {'legacyUsername': p.get('legacyUsername'),
                     'lastFetched': p.get('lastFetched') or p.get('fetchEndedAt')})
        # the older user_id_cache and email_cache keys
        cached_id = _text(live.get('user_id_cache'))
        if cached_id and cached_id != 'null':
            users.setdefault(cached_id, {})
            email = _text(live.get('email_cache'))
            if email and email != 'null':
                users[cached_id].setdefault('email', email)
        for account_id, u in users.items():
            data_list.append((
                _ms(u.get('lastFetched')),
                _text(u.get('username')),
                _text(u.get('discriminator')),
                _text(u.get('email')),
                account_id,
                _text(u.get('verified')),
                _text(u.get('mfaEnabled')),
                _text(u.get('mobile')),
                _text(u.get('desktop')),
                _text(u.get('tokenStatus')),
                _text(u.get('legacyUsername')),
                context.get_relative_path(store),
            ))
        if users:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordDevice(context):
    data_headers = (
        ('First Run', 'datetime'),
        ('First Use', 'datetime'),
        ('Last Sync', 'datetime'),
        ('Session Started', 'datetime'),
        ('Newest Session Timestamp', 'datetime'),
        ('Region Test At', 'datetime'),
        'Session Timestamp Writes',
        'Session UUID',
        'OS',
        'Client',
        'Device',
        'System Locale',
        'Client Version',
        'Release Channel',
        'Device Vendor ID',
        'Preferred RTC Regions',
        'Camera Permission',
        'Microphone Permission',
        'Theme',
        'Source File',
    )
    data_list = []
    sources = []
    for store, entries, live in _stores(context.get_files_found()):
        dev = _json(live.get('deviceProperties')) or {}
        review = _json(live.get('RequestReviewStore')) or {}
        rtc = (_json(live.get('RTCRegionStore')) or {}).get('_state') or {}
        perms = ((_json(live.get('NativePermissionsStore')) or {}).get('_state') or {}).get('permissionStates') or {}
        theme = ((_json(live.get('ThemeStore')) or {}).get('_state') or {}).get('theme')
        beats = [v for _i, v in _writes(entries, 'LATEST_HEARTBEAST_TIMESTAMP')] + \
                [v for _i, v in _writes(entries, 'LATEST_SESSION_TIMESTAMP')]
        newest_beat = max((int(str(b).strip('"')) for b in beats if str(b).strip('"').isdigit()), default=None)
        data_list.append((
            _ms(live.get('first_run_date_key')),
            _ms(review.get('firstUse')),
            _ms(live.get('lastSyncTime')),
            _ms(live.get('LATEST_SESSION_INITIALIZED_TIMESTAMP') or live.get('LATEST_HEARTBEAST_INITIALIZED_TIMESTAMP')),
            _ms(newest_beat),
            _ms(rtc.get('lastTestTimestamp')),
            len(beats),
            _text(live.get('LATEST_SESSION_UUID') or live.get('LATEST_HEARTBEAST_UUID')),
            _text(dev.get('os')),
            _text(dev.get('browser')),
            _text(dev.get('device')),
            _text(dev.get('system_locale')),
            _text(dev.get('client_version')),
            _text(dev.get('release_channel')),
            _text(dev.get('device_vendor_id')),
            _text(rtc.get('preferredRegion') or rtc.get('preferredRegions')),
            _text(perms.get('camera')),
            _text(perms.get('audio')),
            _text(theme),
            context.get_relative_path(store),
        ))
        sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordSessions(context):
    data_headers = (
        ('Session Started', 'datetime'),
        'Day (as stored)',
        'Source File',
    )
    data_list = []
    sources = []
    for store, _entries, live in _stores(context.get_files_found()):
        usage = (_json(live.get('UsageStatisticsStore')) or {}).get('_state') or {}
        rows = 0
        for day, starts in (usage.get('sessions') or {}).items():
            for s in starts or []:
                if isinstance(s, dict) and s.get('startTimestamp'):
                    data_list.append((_ms(s['startTimestamp']), _text(day), context.get_relative_path(store)))
                    rows += 1
        if rows:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordDrafts(context):
    data_headers = (
        ('Draft Timestamp', 'datetime'),
        'Draft Text',
        'Account ID',
        'Channel ID',
        'Draft Type (as stored)',
        'Superseded Write',
        'Write Index',
        'Source File',
    )
    data_list = []
    sources = []
    for store, entries, _live in _stores(context.get_files_found()):
        writes = _writes(entries, 'DraftStore')
        if not writes:
            continue
        newest = writes[-1][0]
        rows = 0
        for index, value in writes:
            state = (_json(value) or {}).get('_state') or {}
            for account_id, channels in state.items():
                if not isinstance(channels, dict):
                    continue
                for channel_id, kinds in channels.items():
                    if not isinstance(kinds, dict):
                        continue
                    for draft_type, d in kinds.items():
                        if not isinstance(d, dict):
                            continue
                        data_list.append((
                            _ms(d.get('timestamp')),
                            _text(d.get('draft')),
                            _text(account_id),
                            _text(channel_id),
                            _text(draft_type),
                            index != newest,
                            index,
                            context.get_relative_path(store),
                        ))
                        rows += 1
        if rows:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordSelected(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        'Record',
        'Guild ID',
        'Channel ID',
        'Last Selected Guild',
        'Superseded Write',
        'Write Index',
        'Source File',
    )
    data_list = []
    sources = []
    for store, entries, _live in _stores(context.get_files_found()):
        rows = 0
        gw = _writes(entries, 'SelectedGuildStore')
        newest = gw[-1][0] if gw else None
        for index, value in gw:
            state = (_json(value) or {}).get('_state') or {}
            last = str(state.get('lastSelectedGuildId') or '')
            for guild_id, ts in (state.get('selectedGuildTimestampMillis') or {}).items():
                data_list.append((_ms(ts), 'guild selected', _text(guild_id), '', str(guild_id) == last,
                                  index != newest, index, context.get_relative_path(store)))
                rows += 1
        cw = _writes(entries, 'SelectedChannelStore')
        newest = cw[-1][0] if cw else None
        for index, value in cw:
            j = _json(value) or {}
            for label, mapping in (('selected channel', j.get('selectedChannelIds')),
                                   ('most recent text channel', j.get('mostRecentSelectedTextChannelIds'))):
                for guild_id, channel_id in (mapping or {}).items():
                    data_list.append(('', label, _text(guild_id), _text(channel_id), '',
                                      index != newest, index, context.get_relative_path(store)))
                    rows += 1
            if j.get('selectedChannelId') or j.get('selectedVoiceChannelId') or j.get('lastConnectedTime'):
                data_list.append((_ms(j.get('lastConnectedTime')), 'top-level selection',
                                  '', _text(j.get('selectedChannelId')), '',
                                  index != newest, index, context.get_relative_path(store)))
                if j.get('selectedVoiceChannelId'):
                    data_list.append(('', 'selected voice channel', '', _text(j.get('selectedVoiceChannelId')), '',
                                      index != newest, index, context.get_relative_path(store)))
                    rows += 1
                rows += 1
        if rows:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)
