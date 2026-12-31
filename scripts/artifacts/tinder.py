__artifacts_v2__ = {
    "tinderMessages": {
        "name": "Tinder - Messages",
        "description": "Messages from the ZMESSAGE table of the Tinder Core Data store "
                       "Tinder2.sqlite, with the sender, the match and the media fields",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Dating",
        "notes": ("Timestamps are Core Data (Cocoa) seconds and are converted to UTC. ZCREATED is shown in "
                 "Created and ZCLIENTCREATED in Client Created; what each records is not established. In "
                 "the tested image 10 of the 12 rows shared one ZCLIENTCREATED value, and it was later "
                 "than ZCREATED on every row, so it should not be read as the time a message was written.\n"
                 "Sender is ZFROMUSERID, resolved to a first name through the ZUSER table where a matching"
                 " row exists. Direction is computed by this module: Outgoing when ZFROMUSERID equals the "
                 "user id of the ZUSER row flagged ZISCURRENTUSER, Incoming for any other sender id (and "
                 "for every sender id when no row carries that flag), blank when there is no sender id. In"
                 " the tested image every message row carried the literal sender id com.tinder.inbox.user "
                 "and is therefore labelled Incoming. That id has its own ZUSER row with a stored first "
                 "name, which fills Sender Name and Match Name; what it represents is not established. The"
                 " tested image held no messages between two people, so rows of that kind have not been "
                 "checked.\nZTYPE and ZSUBTYPE are reported as stored and are blank when the stored value "
                 "is NULL or an empty string. Both were NULL on all 12 rows of the tested image. A column "
                 "that the store does not have is also shown blank, and the run log names it.\nZMEDIAURL, "
                 "ZPHOTOURL and ZLOCALIMAGEURL are reported as stored; they were empty on all 12 rows of "
                 "the tested image, so what they hold is not established. This artifact renders no media. "
                 "See the Tinder - Cached Photos artifact for the images present on disk.\nLink URL is "
                 "ZLINKURL only, which was NULL on all 12 rows of the tested image. Link Target is each "
                 "different url value in the NSKeyedArchiver list ZFORMATTINGDATA, separated by a "
                 "semicolon. In the tested image 11 of the 12 rows held at least one: tinder:// addresses "
                 "on 10 and an https:// address on 1. What a tinder:// address opens is not established, "
                 "and a target does not show that the link was followed. Link Target is blank when the "
                 "list holds no url, when the column is empty, or when its data cannot be parsed or is not"
                 " a list. Data that cannot be parsed leaves an error in the run log. Of that list only "
                 "the url values are reported. The ZVERSIONINGDATA and ZANALYTICSINFO columns also hold "
                 "NSKeyedArchiver plists and are not decoded here.\nThe WAL sidecar must travel with the "
                 "database: in the tested image the committed file held 10 message rows and the "
                 "WAL-applied read held 12."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/Tinder/Tinder2.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Tinder 14.11.0 | 12 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Match ID",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Created",
                "senderColumn": "Sender Name",
            }
        },
    },
    "tinderMatches": {
        "name": "Tinder - Matches",
        "description": "Matches from the ZMATCH table of the Tinder Core Data store "
                       "Tinder2.sqlite, joined to the ZUSER row each match links to",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Dating",
        "notes": ("One row per ZMATCH entry. Timestamps are Core Data (Cocoa) seconds. The boolean-shaped "
                 "columns (ZISSUPERLIKEMATCH, ZISFASTMATCH, ZISBOOSTMATCH, ZISEXPIRED, ZMATCHSEEN and the "
                 "rest) are reported as stored; a blank in those columns is a NULL as stored. Subscription"
                 " Tier is reported as stored and is blank for NULL or an empty string. A column that the "
                 "store does not have is also shown blank, and the run log names it.\nThe only match in the"
                 " tested image has the literal ZMATCHID com.tinder.inbox.match. It joins to the ZUSER row"
                 " whose id is the literal com.tinder.inbox.user, so Matched Person and Matched Person ID "
                 "are filled from that row; what either literal represents is not established. The tested "
                 "image held no match with a person, so rows of that kind have not been checked.\nBirth "
                 "Date is ZUSER.ZBIRTHDATE, stored as Core Data seconds and converted to UTC. It is not "
                 "established as a real date of birth; see the Tinder - Recommendations notes for what the"
                 " tested image showed.\nThe WAL sidecar must travel with the database; see the Tinder - "
                 "Messages notes."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/Tinder/Tinder2.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "heart",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Tinder 14.11.0 | 1 row",
        },
    },
    "tinderRecommendations": {
        "name": "Tinder - Recommendations",
        "description": "Profiles in the ZRECOMMENDATION table of the Tinder Core "
                       "Data store Tinder2.sqlite, joined to each profile's ZUSER row",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Dating",
        "notes": ("Each row is a ZRECOMMENDATION entry with the name, user id, bio, city, distance, school,"
                 " job title and company of the joined ZUSER row where stored. The table can hold the "
                 "account holder's own profile: in the tested image 1 of the 18 rows joined to the ZUSER "
                 "row flagged ZISCURRENTUSER, with a Rec Source of profile where the other 17 held core. "
                 "Compare User ID with the Tinder - Account artifact before treating a row as another "
                 "person.\nPresence of a row records that the app held the profile locally. It does not "
                 "establish that the profile was displayed to the user, that the user viewed it, or that "
                 "the user acted on it.\nSchool is the name in the linked ZSCHOOL row. Where that gives no "
                 "name, it is the names in the NSKeyedArchiver list ZUSER.ZSCHOOLS, separated by a "
                 "semicolon. A list that cannot be read shows blank and leaves an error in the run log. In"
                 " the tested image ZSCHOOL had no rows and 9 of the 18 profiles held a name in ZSCHOOLS. "
                 "Job Title and Company are the title and company names in the NSKeyedArchiver list "
                 "ZUSER.ZJOBS, joined the same way, so the two need not line up where there are several "
                 "jobs. A blank means that no such name is stored or that the list could not be read. In "
                 "the tested image 5 of the 18 profiles held a title and 1 of those also a company.\n"
                 "ZRECTYPE, ZRECSOURCE and ZSUBSOURCE are reported as stored; a blank in those columns is "
                 "a NULL or an empty string, and what the values mean is not established. The same holds "
                 "for Gender, which was -1 on 15 of the 18 rows of the tested image. ZLIKED and "
                 "ZSUPERLIKED come from the joined ZUSER row. In the tested image they were NULL on 17 of "
                 "the 18 rows; the other row is the account holder's own profile and held 1 in both, and "
                 "what that records is not established. A blank is an unset column, not a negative answer."
                 " A column that the store does not have is also shown blank, and the run log names it.\n"
                 "Birth Date is ZBIRTHDATE, stored as Core Data seconds and converted to UTC, and is not "
                 "established as a real date of birth. In the tested image the 17 profiles other than the "
                 "account holder's shared one month, day and time of day to the second, that time of day "
                 "was within half a second of the time of day in the profile's ZDOWNLOADED value, and only"
                 " the year differed.\nExpiration Date is ZEXPIRATIONDATE; what expires is not established."
                 " In the tested image 17 of the 18 values matched the profile's ZDOWNLOADED value to the "
                 "second, and the other was the Core Data distant future placeholder, which is shown "
                 "blank.\nZDISTANCEMILES is reported as stored; the column name indicates miles, and the "
                 "point the distance is measured from is not established. It is not a location."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/Tinder/Tinder2.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Tinder 14.11.0 | 18 rows",
        },
    },
    "tinderAccount": {
        "name": "Tinder - Account",
        "description": "The account recorded in the Tinder preferences plist "
                       "com.cardify.tinder.plist and the current-user row of the Core Data "
                       "store Tinder2.sqlite",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Dating",
        "notes": ("Account Created is the preferences plist key Profile.accountCreated. First Consecutive "
                 "Login and Last Consecutive Login are the keys Session.firstConsecutiveLoginDate and "
                 "Session.lastConsecutiveLoginDate. What the app counts as consecutive is not established,"
                 " and First Consecutive Login should not be read as the first login to the account: in "
                 "the tested image a separate firstLogin key, not reported here, was about six weeks "
                 "earlier.\nThe Profile.account key holds a JSON document whose apple_id_linked, "
                 "facebook_id_linked, google_id_linked and line_id_linked values are reported as stored. "
                 "Phone Number is that document's account_phone_number. Email is Profile.email, or that "
                 "document's account_email when Profile.email is absent or empty; the row does not say "
                 "which one supplied it.\nThe name, user id, birth date, gender, city, bio and Instagram "
                 "name come from the ZUSER row flagged ZISCURRENTUSER. Birth Date is ZBIRTHDATE, stored as"
                 " Core Data seconds and converted to UTC. It is not established as a real date of birth. "
                 "In the tested image the value was midnight UTC, so a viewer set to a zone west of UTC "
                 "shows the day before. See the Tinder - Recommendations notes for what other profiles "
                 "held. Gender is reported as stored; what its values mean is not established.\nA blank can"
                 " mean that a plist key was absent or empty, or that the plist or its Profile.account "
                 "document was absent or could not be read. For the ZUSER columns it can mean that the "
                 "value was NULL or empty, that no row was flagged, that the store does not have the "
                 "column, or that the store was absent or could not be read. The run log names a read "
                 "failure and a missing column. A blank is not a negative finding.\nThe plist can also hold"
                 " location data that is not reported here. In the tested image the latestPing key held a "
                 "latitude, a longitude and two time values, and the Session.lastKnownPlaceMark key held "
                 "rounded coordinates with place names. Review those keys in com.cardify.tinder.plist; "
                 "what each location records is not established."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Preferences/com.cardify.tinder.plist',
                  '*/mobile/Containers/Data/Application/*/Library/Application Support/Tinder/Tinder2.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Tinder 14.11.0 | 1 row",
        },
    },
    "tinderCachedPhotos": {
        "name": "Tinder - Cached Photos",
        "description": "Images in the Tinder PINRemoteImage disk cache, checked in as media, "
                       "with the owning profile where the cache name matches a photo URL "
                       "stored in Tinder2.sqlite",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Dating",
        "notes": ("The cache file name is the cache key with '.', ':', '/' and '%' percent-encoded by "
                 "PINCache "
                 "(https://github.com/pinterest/PINCache/blob/00733305a8a808f1adb0e001428e494e10fe03ee/Source/PINDiskCache.m#L477-L487)."
                 " The key is the image URL, with a processor key added where the app used one, and "
                 "PINRemoteImage replaces a key longer than 200 characters with its MD5 in hex (limit: "
                 "https://github.com/pinterest/PINRemoteImage/blob/58f6a4342aad64ad6e4b74a0ceee6def22adb50a/Source/Classes/PINRemoteImageManager.m#L53"
                 " method: "
                 "https://github.com/pinterest/PINRemoteImage/blob/58f6a4342aad64ad6e4b74a0ceee6def22adb50a/Source/Classes/PINRemoteImageManager.m#L1560-L1595),"
                 " though the releases the app embeds are not established.\nEach name is decoded and "
                 "compared with the photo URLs in the ZPHOTO and ZPROCESSEDPHOTO tables of Tinder2.sqlite,"
                 " and then with the MD5 of each of those URLs that is longer than 200 characters. On a "
                 "match, Source reads Profile photo in Tinder2.sqlite and the owning profile's name and "
                 "user id are reported. The owner is the profile that the matching photo row links to. "
                 "Where the rows for one URL link to different profiles, no owner is shown and the run log"
                 " says so; where no row links to a profile, the owner is blank. The tested image had "
                 "neither case. For a name that is an MD5, Source URL is the matching URL from the "
                 "database, since the name does not hold it. Cache only means that no match was found. It "
                 "does not show that the image is not a profile photo: the URL may no longer be stored, "
                 "the app may have used a processor key, or Tinder2.sqlite may be missing or its photo "
                 "tables not readable; the run log records a failed read. Source URL is then the decoded "
                 "name, which for a hashed name is the 32-character hash and not a URL.\nIn the tested "
                 "image the Tinder container held 79 cache files. 30 matched a stored photo URL: 4 by URL,"
                 " all of them the account holder's own photos, and 26 by MD5, which belong to 17 other "
                 "profiles, all of them in Tinder - Recommendations. The other 49 names decode to URLs on "
                 "static-assets, marketing-images and inboxcrm hosts and matched no stored photo URL; they"
                 " are reported too rather than dropped. The 18 static-assets names are icon URLs stored "
                 "in the ZDESCRIPTOR table.\nA cached photo does not establish that it was displayed to the"
                 " user or that the user acted on the profile. This artifact lists cache files only, and a"
                 " stored photo URL with no row here does not establish that the image was never on the "
                 "device.\nThe com.pinterest.PINDiskCache directory name is not specific to Tinder, so its "
                 "name does not say which application wrote a file: at least ten other images hold this "
                 "directory and no Tinder files. Rows are therefore restricted to files sitting under a "
                 "container that also holds Tinder2.sqlite or com.cardify.tinder.plist, files named for "
                 "Tinder. Cache files under any other container are skipped and counted in the run log "
                 "rather than reported here, and where no Tinder container is identified no rows are "
                 "produced and that is logged. An empty result is not evidence that the cache was empty."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.pinterest.PINDiskCache.PINRemoteImageManagerCache/*',
                  '*/mobile/Containers/Data/Application/*/Library/Application Support/Tinder/Tinder2.sqlite*',
                  '*/mobile/Containers/Data/Application/*/Library/Preferences/com.cardify.tinder.plist'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Tinder 14.11.0 | 79 rows",
            "jess_ios15": "iOS 15.0.2 | no Tinder files in the image | 0 rows",
            "iphone12_ios18": "iOS 18.7 | no Tinder files in the image | 0 rows",
        },
    },
}

import hashlib
import json
import os
import plistlib
import re
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, check_in_media, \
    convert_cocoa_core_data_ts_to_utc, convert_plist_date_to_utc, get_file_path, \
    get_plist_content, get_sqlite_db_records, logfunc, null_absent_columns

_STORE = 'Tinder2.sqlite'

# The image cache directory is named for PINRemoteImage, Pinterest's open source
# image library, which other applications embed as well, so the directory carries
# the com.pinterest.PINDiskCache prefix inside their containers too and the name
# alone does not say which application wrote a file.
_IMAGE_CACHE_DIR = 'com.pinterest.PINDiskCache.PINRemoteImageManagerCache'

# Files only the Tinder application writes, used to tell its container from any
# other container in the same extraction. Both are matched by this artifact's own
# path patterns, so the set is built from the files handed to it rather than from
# the filesystem, which holds only what has been copied out so far.
_CONTAINER_MARKERS = (
    'Library/Application Support/Tinder/Tinder2.sqlite',
    'Library/Preferences/com.cardify.tinder.plist',
)


def _store_path(files_found):
    return get_file_path(files_found, _STORE)


def _containers(files_found):
    """Container directories holding a file only the Tinder app writes."""
    roots = set()
    for path in sorted(str(f) for f in files_found):
        normalized = path.replace('\\', '/')
        for marker in _CONTAINER_MARKERS:
            index = normalized.rfind('/' + marker)
            if index > 0:
                roots.add(normalized[:index])
                break
    return roots


def _container_of(path, roots):
    """The Tinder container a path sits under, or '' when it is outside them.

    The longest match wins, so a container nested inside another cannot be
    attributed to the outer one.
    """
    normalized = path.replace('\\', '/')
    matches = [root for root in roots if normalized.startswith(root + '/')]
    return max(matches, key=len) if matches else ''


def _cached_photo_files(files_found):
    """The image cache files that sit inside a Tinder container.

    A file matched in another application's container is skipped and counted, and
    when no Tinder container is identified nothing is reported, so a run that
    reports fewer rows says why rather than reporting a bare zero.
    """
    roots = _containers(files_found)
    candidates = [path for path in sorted(str(f) for f in files_found)
                  if '/' + _IMAGE_CACHE_DIR + '/' in path.replace('\\', '/')
                  and os.path.isfile(path)]
    if not candidates:
        return []
    if not roots:
        logfunc(f'Tinder: {len(candidates)} {_IMAGE_CACHE_DIR} file(s) were found but no '
                f'Tinder container was identified, so none are reported. This cache '
                f'directory is named for a shared library and is not evidence of Tinder.')
        return []
    kept = [path for path in candidates if _container_of(path, roots)]
    skipped = len(candidates) - len(kept)
    if skipped:
        logfunc(f'Tinder: skipped {skipped} {_IMAGE_CACHE_DIR} file(s) found outside a '
                f'Tinder container; this cache directory is named for a shared library.')
    return kept


def _records(files_found, query):
    source_path = _store_path(files_found)
    if not source_path:
        return '', []
    # ZUSER.ZSCHOOLS or another column may be absent from a store written by another release.
    return source_path, list(get_sqlite_db_records(
        source_path, null_absent_columns(source_path, query)))


_CACHE_NAME_DECODED = {'%2E': '.', '%3A': ':', '%2F': '/', '%25': '%'}
_CACHE_NAME_ESCAPE = re.compile(r'%(?:2E|3A|2F|25)', re.I)

# PINRemoteImageManagerCacheKeyMaxLength in PINRemoteImageManager.m: a longer key
# is replaced by its MD5.
_CACHE_KEY_MAX_LENGTH = 200


def _stored(value):
    '''A column value as stored; only NULL becomes a blank cell.'''
    return '' if value is None else value


def _decode_cache_name(name):
    '''The PINRemoteImage cache stores a file under its source URL with '.', ':',
    '/' and '%' percent-encoded (PINDiskCache.m). Decode those four back in a single
    pass, so a '%25' becomes '%' and what follows it is not decoded a second time,
    leaving any other percent escape from the URL itself untouched.'''
    return _CACHE_NAME_ESCAPE.sub(
        lambda match: _CACHE_NAME_DECODED[match.group(0).upper()], name)


def _archived_entries(blob):
    '''The dictionaries in an NSKeyedArchiver list, or none when it cannot be read.'''
    entries = get_plist_content(blob) if blob else []
    if not isinstance(entries, list):
        return []
    return [entry for entry in entries if isinstance(entry, dict)]


def _texts(entries, key):
    '''The texts the entries hold under a key.'''
    return [entry[key] for entry in entries if entry.get(key) and isinstance(entry[key], str)]


def _job_names(jobs, part):
    '''The names of one part of the ZUSER.ZJOBS entries: title or company.'''
    return '; '.join(_texts([job[part] for job in jobs if isinstance(job.get(part), dict)], 'name'))


def _sniffed_extension(path):
    try:
        with open(path, 'rb') as f:
            magic = f.read(16)
    except OSError:
        return None
    if magic.startswith(b'\xff\xd8\xff'):
        return '.jpg'
    if magic.startswith(b'\x89PNG'):
        return '.png'
    if magic.startswith(b'RIFF') and b'WEBP' in magic:
        return '.webp'
    if magic.startswith(b'GIF8'):
        return '.gif'
    if b'ftyp' in magic:
        return '.mp4'
    return None


@artifact_processor
def tinderMessages(context):
    files_found = context.get_files_found()
    data_list = []
    source_path, records = _records(files_found, '''
        SELECT MESSAGE.ZCREATED, MESSAGE.ZCLIENTCREATED, MESSAGE.ZFROMUSERID,
               SENDER.ZFIRSTNAME AS SENDER_NAME, MESSAGE.ZTEXT, MESSAGE.ZTYPE,
               MESSAGE.ZSUBTYPE, MESSAGE.ZLIKED, MESSAGE.ZVIEWED, MESSAGE.ZISHIDDEN,
               MESSAGE.ZMEDIAURL, MESSAGE.ZPHOTOURL, MESSAGE.ZLOCALIMAGEURL,
               MESSAGE.ZLINKURL, MESSAGE.ZFORMATTINGDATA, MESSAGE.ZMESSAGEID, MATCH.ZMATCHID,
               OTHER.ZFIRSTNAME AS MATCH_NAME
        FROM ZMESSAGE MESSAGE
        LEFT JOIN ZUSER SENDER ON MESSAGE.ZFROMUSERID = SENDER.ZUSERID
        LEFT JOIN ZMATCH MATCH ON MESSAGE.ZMATCH = MATCH.Z_PK
        LEFT JOIN ZUSER OTHER ON MATCH.ZUSER = OTHER.Z_PK
        ORDER BY MESSAGE.ZCREATED
    ''')

    own_id = ''
    if source_path:
        for record in get_sqlite_db_records(
                source_path, 'SELECT ZUSERID FROM ZUSER WHERE ZISCURRENTUSER = 1'):
            own_id = record['ZUSERID'] or ''

    for record in records:
        sender_id = record['ZFROMUSERID'] or ''
        if own_id and sender_id == own_id:
            direction = 'Outgoing'
        elif sender_id:
            direction = 'Incoming'
        else:
            direction = ''
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATED']),
            convert_cocoa_core_data_ts_to_utc(record['ZCLIENTCREATED']),
            direction,
            record['SENDER_NAME'] or '',
            record['ZTEXT'] or '',
            record['MATCH_NAME'] or '',
            _stored(record['ZTYPE']),
            _stored(record['ZSUBTYPE']),
            record['ZLIKED'],
            record['ZVIEWED'],
            record['ZISHIDDEN'],
            record['ZMEDIAURL'] or '',
            record['ZPHOTOURL'] or '',
            record['ZLOCALIMAGEURL'] or '',
            record['ZLINKURL'] or '',
            '; '.join(dict.fromkeys(_texts(_archived_entries(record['ZFORMATTINGDATA']), 'url'))),
            sender_id,
            record['ZMESSAGEID'] or '',
            record['ZMATCHID'] or '',
        ))

    data_headers = (
        ('Created', 'datetime'),
        ('Client Created', 'datetime'),
        'Direction',
        'Sender Name',
        'Message',
        'Match Name',
        'Type (as stored)',
        'Subtype (as stored)',
        'Liked (as stored)',
        'Viewed (as stored)',
        'Is Hidden (as stored)',
        'Media URL',
        'Photo URL',
        'Local Image URL',
        'Link URL',
        'Link Target',
        'Sender ID',
        'Message ID',
        'Match ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def tinderMatches(context):
    files_found = context.get_files_found()
    data_list = []
    source_path, records = _records(files_found, '''
        SELECT MATCH.ZCREATED, MATCH.ZLASTACTIVITY, MATCH.ZEXPIRATIONDATE,
               MATCH.ZTOUCHED, USER.ZFIRSTNAME, USER.ZUSERID, USER.ZBIO,
               USER.ZCITYNAME, USER.ZBIRTHDATE, USER.ZGENDER, USER.ZDISTANCEMILES,
               MATCH.ZSERVERMESSAGECOUNT, MATCH.ZISSUPERLIKEMATCH, MATCH.ZISFASTMATCH,
               MATCH.ZISBOOSTMATCH, MATCH.ZISTOPPICKSMATCH, MATCH.ZISEXPIRED,
               MATCH.ZMATCHSEEN, MATCH.ZVIEWED, MATCH.ZFOLLOWING,
               MATCH.ZSUBSCRIPTIONTIER, MATCH.ZMESSAGEDRAFT, MATCH.ZMATCHID
        FROM ZMATCH MATCH
        LEFT JOIN ZUSER USER ON MATCH.ZUSER = USER.Z_PK
        ORDER BY MATCH.ZCREATED
    ''')

    for record in records:
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATED']),
            convert_cocoa_core_data_ts_to_utc(record['ZLASTACTIVITY']),
            convert_cocoa_core_data_ts_to_utc(record['ZTOUCHED']),
            convert_cocoa_core_data_ts_to_utc(record['ZEXPIRATIONDATE']),
            record['ZFIRSTNAME'] or '',
            convert_cocoa_core_data_ts_to_utc(record['ZBIRTHDATE']),
            record['ZBIO'] or '',
            record['ZCITYNAME'] or '',
            record['ZGENDER'],
            record['ZDISTANCEMILES'],
            record['ZSERVERMESSAGECOUNT'],
            record['ZISSUPERLIKEMATCH'],
            record['ZISFASTMATCH'],
            record['ZISBOOSTMATCH'],
            record['ZISTOPPICKSMATCH'],
            record['ZISEXPIRED'],
            record['ZMATCHSEEN'],
            record['ZVIEWED'],
            record['ZFOLLOWING'],
            _stored(record['ZSUBSCRIPTIONTIER']),
            record['ZMESSAGEDRAFT'] or '',
            record['ZUSERID'] or '',
            record['ZMATCHID'] or '',
        ))

    data_headers = (
        ('Match Created', 'datetime'),
        ('Last Activity', 'datetime'),
        ('Touched', 'datetime'),
        ('Expiration Date', 'datetime'),
        'Matched Person',
        ('Birth Date (ZBIRTHDATE)', 'datetime'),
        'Bio',
        'City',
        'Gender (as stored)',
        'Distance (miles, as stored)',
        'Server Message Count',
        'Is Super Like Match (as stored)',
        'Is Fast Match (as stored)',
        'Is Boost Match (as stored)',
        'Is Top Picks Match (as stored)',
        'Is Expired (as stored)',
        'Match Seen (as stored)',
        'Viewed (as stored)',
        'Following (as stored)',
        'Subscription Tier (as stored)',
        'Message Draft',
        'Matched Person ID',
        'Match ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def tinderRecommendations(context):
    files_found = context.get_files_found()
    data_list = []
    source_path, records = _records(files_found, '''
        SELECT USER.ZBIRTHDATE, USER.ZFIRSTNAME, USER.ZUSERID, USER.ZBIO,
               USER.ZCITYNAME, USER.ZUSERLOCATIONNAME, USER.ZDISTANCEMILES,
               USER.ZGENDER, USER.ZCUSTOMGENDER, USER.ZVERIFIED, USER.ZLIKED,
               USER.ZSUPERLIKED, USER.ZINSTAGRAMNAME, USER.ZPUBLICUSERNAME,
               SCHOOL.ZNAME AS SCHOOL_NAME, USER.ZSCHOOLS, USER.ZJOBS, REC.ZRECTYPE,
               REC.ZRECSOURCE, REC.ZSUBSOURCE, REC.ZISNEW, REC.ZDIDREWIND, REC.ZSWIPENOTE,
               REC.ZEXPIRATIONDATE, REC.ZRECOMMENDATIONID
        FROM ZRECOMMENDATION REC
        LEFT JOIN ZUSER USER ON REC.ZUSER = USER.Z_PK
        LEFT JOIN ZSCHOOL SCHOOL ON USER.ZSCHOOL = SCHOOL.Z_PK
        ORDER BY REC.Z_PK
    ''')

    for record in records:
        jobs = _archived_entries(record['ZJOBS'])
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZBIRTHDATE']),
            convert_cocoa_core_data_ts_to_utc(record['ZEXPIRATIONDATE']),
            record['ZFIRSTNAME'] or '',
            record['ZBIO'] or '',
            record['ZCITYNAME'] or '',
            record['ZUSERLOCATIONNAME'] or '',
            record['ZDISTANCEMILES'],
            record['ZGENDER'],
            record['ZCUSTOMGENDER'] or '',
            record['SCHOOL_NAME'] or '; '.join(_texts(_archived_entries(record['ZSCHOOLS']), 'name')),
            _job_names(jobs, 'title'),
            _job_names(jobs, 'company'),
            record['ZINSTAGRAMNAME'] or '',
            record['ZPUBLICUSERNAME'] or '',
            record['ZVERIFIED'],
            record['ZLIKED'],
            record['ZSUPERLIKED'],
            record['ZRECTYPE'],
            _stored(record['ZRECSOURCE']),
            _stored(record['ZSUBSOURCE']),
            record['ZISNEW'],
            record['ZDIDREWIND'],
            record['ZSWIPENOTE'] or '',
            record['ZUSERID'] or '',
            record['ZRECOMMENDATIONID'] or '',
        ))

    data_headers = (
        ('Birth Date (ZBIRTHDATE)', 'datetime'),
        ('Expiration Date', 'datetime'),
        'Name',
        'Bio',
        'City',
        'User Location Name',
        'Distance (miles, as stored)',
        'Gender (as stored)',
        'Custom Gender',
        'School',
        'Job Title',
        'Company',
        'Instagram Name',
        'Public Username',
        'Verified (as stored)',
        'Liked (as stored)',
        'Super Liked (as stored)',
        'Rec Type (as stored)',
        'Rec Source (as stored)',
        'Sub Source (as stored)',
        'Is New (as stored)',
        'Did Rewind (as stored)',
        'Swipe Note',
        'User ID',
        'Recommendation ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def tinderAccount(context):
    files_found = context.get_files_found()
    data_list = []
    plist_path = get_file_path(files_found, 'com.cardify.tinder.plist')
    store_path = _store_path(files_found)

    prefs = {}
    if plist_path:
        try:
            with open(plist_path, 'rb') as f:
                prefs = plistlib.load(f)
        except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException) as ex:
            logfunc(f'Tinder: could not read {plist_path}: {ex}')

    account = {}
    raw_account = prefs.get('Profile.account')
    if isinstance(raw_account, bytes):
        try:
            account = json.loads(raw_account)
        except ValueError as ex:
            logfunc(f'Tinder: could not read Profile.account in {plist_path}: {ex}')
    elif isinstance(raw_account, dict):
        account = raw_account

    user = {}
    for record in _records(files_found, '''
            SELECT ZUSERID, ZFIRSTNAME, ZBIRTHDATE, ZGENDER, ZBIO, ZCITYNAME,
                   ZINSTAGRAMNAME
            FROM ZUSER WHERE ZISCURRENTUSER = 1''')[1]:
        user = record

    if prefs or user:
        data_list.append((
            convert_plist_date_to_utc(prefs.get('Profile.accountCreated')),
            convert_plist_date_to_utc(prefs.get('Session.firstConsecutiveLoginDate')),
            convert_plist_date_to_utc(prefs.get('Session.lastConsecutiveLoginDate')),
            user['ZFIRSTNAME'] if user else '',
            user['ZUSERID'] if user else '',
            prefs.get('Profile.email', '') or account.get('account_email', ''),
            account.get('account_phone_number', ''),
            convert_cocoa_core_data_ts_to_utc(user['ZBIRTHDATE']) if user else '',
            user['ZGENDER'] if user else '',
            (user['ZBIO'] or '') if user else '',
            (user['ZCITYNAME'] or '') if user else '',
            (user['ZINSTAGRAMNAME'] or '') if user else '',
            account.get('apple_id_linked', ''),
            account.get('facebook_id_linked', ''),
            account.get('google_id_linked', ''),
            account.get('line_id_linked', ''),
            prefs.get('Session.hasAnyUserPreviouslyLoggedIn', ''),
        ))

    data_headers = (
        ('Account Created', 'datetime'),
        ('First Consecutive Login', 'datetime'),
        ('Last Consecutive Login', 'datetime'),
        'Name',
        'User ID',
        'Email',
        'Phone Number',
        ('Birth Date (ZBIRTHDATE)', 'datetime'),
        'Gender (as stored)',
        'Bio',
        'City',
        'Instagram Name',
        'Apple ID Linked (as stored)',
        'Facebook ID Linked (as stored)',
        'Google ID Linked (as stored)',
        'Line ID Linked (as stored)',
        'Has Any User Previously Logged In (as stored)',
    )
    return data_headers, data_list, plist_path or store_path


@artifact_processor
def tinderCachedPhotos(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    # The profiles each stored photo URL belongs to. The owning profile is on
    # ZPHOTO.ZMEDIAUSER; ZPHOTO.ZUSER was NULL on every row of the tested image, so
    # both are tried. The tables are read apart, so one that is absent does not lose
    # the matches of the other.
    owners = {}
    for query in ('''
            SELECT PHOTO.ZIMAGEURL AS URL, USER.ZFIRSTNAME AS NAME, USER.ZUSERID AS USER_ID
            FROM ZPHOTO PHOTO
            LEFT JOIN ZUSER USER ON USER.Z_PK = COALESCE(PHOTO.ZMEDIAUSER, PHOTO.ZUSER)
            WHERE PHOTO.ZIMAGEURL IS NOT NULL''', '''
            SELECT PROCESSED.ZIMAGEURL AS URL, USER.ZFIRSTNAME AS NAME, USER.ZUSERID AS USER_ID
            FROM ZPROCESSEDPHOTO PROCESSED
            LEFT JOIN ZPHOTO PHOTO ON PROCESSED.ZPHOTO = PHOTO.Z_PK
            LEFT JOIN ZUSER USER ON USER.Z_PK = COALESCE(PHOTO.ZMEDIAUSER, PHOTO.ZUSER)
            WHERE PROCESSED.ZIMAGEURL IS NOT NULL'''):
        for record in _records(files_found, query)[1]:
            profiles = owners.setdefault(record['URL'], {})
            name, user_id = record['NAME'] or '', record['USER_ID'] or ''
            if name or user_id:
                profiles.setdefault(user_id or name, (name, user_id))
    hashed_urls = {hashlib.md5(url.encode('utf-8'), usedforsecurity=False).hexdigest(): url
                   for url in owners if len(url) > _CACHE_KEY_MAX_LENGTH}

    for file_found in _cached_photo_files(files_found):
        source_path = os.path.dirname(file_found)
        name = os.path.basename(file_found)
        url = _decode_cache_name(name)
        if url not in owners:
            url = hashed_urls.get(name, url)
        profiles = list(owners.get(url, {}).values())
        owner_name, owner_id = profiles[0] if len(profiles) == 1 else ('', '')
        if len(profiles) > 1:
            logfunc(f'Tinder: the URL of cached photo {name} is stored for {len(profiles)} '
                    f'profiles, so no owner is reported for it.')
        media_ref = check_in_media(file_found, name,
                                   force_extension=_sniffed_extension(file_found))
        data_list.append((
            media_ref or '',
            owner_name,
            'Profile photo in Tinder2.sqlite' if url in owners else 'Cache only',
            url,
            os.path.getsize(file_found),
            owner_id,
            name,
        ))

    data_headers = (
        ('Photo', 'media'),
        'Owner Name',
        'Source',
        'Source URL',
        'File Size (bytes)',
        'Owner User ID',
        'Cache File Name',
    )
    return data_headers, data_list, source_path
