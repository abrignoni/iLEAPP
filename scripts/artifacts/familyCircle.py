__artifacts_v2__ = {
    "familySharingMembers": {
        "name": "Family Sharing - Members",
        "description": "Family Sharing members and pending members in the FamilyCircle cache, with "
                       "names, Apple IDs, phone numbers, birth and join dates, the member type and "
                       "the organizer, parent and child flags each record stores.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per record in the family-members and pending-members lists of "
                 "CircleCache.plist. The file is a cached copy: Cache Timestamp is its timestamp "
                 "entry, one value for every row of a file. What that entry marks is not "
                 "sourced; if it is when the copy was saved, the list may have changed after it. "
                 "A file with no members gives no rows and a log line, which does not show that "
                 "no family group ever existed. The member and list key names were read from "
                 "FamilyCircle.framework on macOS 27.2.1 (26B131). The timestamp entry and the "
                 "JFamilyCircle.plist key names were read from the files. Its FAFamilyMember "
                 "class, given a made-up record, read member-join-date-epoch and "
                 "member-date-of-birth as milliseconds since 1970, and its FAFamilyCircle class "
                 "read pending-members with FAFamilyMember. No iOS copy of the framework was "
                 "read. Join Date is left empty when the stored value is 0 or 1; ctf2020_ios12 "
                 "stores 1. Birth Date is the UTC calendar date of the stored value. The stored "
                 "values also hold a time of day, which is not shown: on iphone11_ios17 and "
                 "hickman_ios15 it equals the row's Join Date time to the second on 5 of 6 rows "
                 "and is within 1 second of the Cache Timestamp time on the other, so it is not "
                 "evidence of a time of birth. Age is the stored member-age, not calculated "
                 "here, and is absent on ctf2020_ios12. This Account is the stored is-me value. "
                 "Purchase Account is linked-itunes-account-appleid. Shares Purchases is "
                 "sharingPurchases of the record with the same DSID (ICloudDsid) in "
                 "com.apple.appstored/JFamilyCircle.plist of the same Caches folder, a separate "
                 "cache with its own time, and is empty when that file is absent, as on "
                 "ctf2020_ios12, or has no such record. Members only in that file are counted in "
                 "the log and give no row. On the images in sample_data that have rows: Status "
                 "held Accepted on all rows; List held family-members on all rows, so pending "
                 "rows were tested only on made-up data; Invite Email was empty on all rows; "
                 "Organizer and Parent were identical on all rows; Apple ID and Purchase Account "
                 "were identical on all rows; Child Account and Ask to Buy were identical on all "
                 "rows. DuetExpertCenter/caches/familyCircleCache is not read; on iphone11_ios17 "
                 "it held the same 6 members by DSID.",
        "paths": ('*/mobile/Library/Caches/FamilyCircle/CircleCache.plist',
                  '*/mobile/Library/Caches/com.apple.appstored/JFamilyCircle.plist'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 6 rows",
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "mvs2021_ios14": "iOS 14.4 | 0 rows, file lists no members",
            "otto_ios17": "iOS 17.5.1 | 0 rows, file lists no members",
            "hc_ios26": "iOS 26.5.2 | 0 rows, file lists no members",
        },
    },
}


import os
import plistlib
from datetime import datetime, timedelta, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, logfunc

_PLIST_ERRORS = (OSError, ValueError, TypeError, OverflowError, KeyError, IndexError, ExpatError,
                 plistlib.InvalidFileException)


def _load(path):
    try:
        with open(path, 'rb') as file:
            content = plistlib.load(file)
    except _PLIST_ERRORS as error:
        logfunc(f'Family Sharing: could not read {os.path.basename(path)} ({type(error).__name__})')
        return None
    return _dict(content)


def _dict(value):
    return value if isinstance(value, dict) else {}


def _caches(path):
    """The Library/Caches folder both files sit under, so one phone's rows never use another's."""
    return os.path.dirname(os.path.dirname(path))


def _records(value):
    return [record for record in value if isinstance(record, dict)] if isinstance(value, list) else []


def _date(value, label):
    """Milliseconds since 1970 as UTC, or '' when absent or out of range."""
    if value is None or value == '':
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=int(value))
    except (ValueError, TypeError, OverflowError) as error:
        logfunc(f'Family Sharing: a {label} could not be converted ({type(error).__name__}); left empty')
        return ''


def _flag(value):
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    return _text(value)


def _text(value):
    if isinstance(value, list):
        return ', '.join(str(item) for item in value)
    return '' if value is None else str(value)


@artifact_processor
def familySharingMembers(context):
    files = [str(found) for found in context.get_files_found()]
    circles = [path for path in files if os.path.basename(path) == 'CircleCache.plist']
    purchases, used, sources, data_list = {}, set(), [], []
    for path in files:
        if os.path.basename(path) == 'JFamilyCircle.plist':
            family = _dict(_dict((_load(path) or {}).get('circle')).get('family'))
            for record in _records(family.get('members')):
                if record.get('ICloudDsid'):
                    purchases[(_caches(path), _text(record['ICloudDsid']))] = record.get('sharingPurchases')
                    sources.append(path)
    for path in circles:
        cache = _load(path)
        if cache is None:
            continue
        circle = cache.get('circle')
        if not isinstance(circle, dict):
            logfunc('Family Sharing: CircleCache.plist has no circle entry')
            continue
        cached = cache.get('timestamp')
        cached = cached.replace(tzinfo=timezone.utc) if isinstance(cached, datetime) else ''
        sources.append(path)
        rows = len(data_list)
        for name in ('family-members', 'pending-members'):
            for member in _records(circle.get(name)):
                dsid = _text(member.get('member-dsid'))
                used.add((_caches(path), dsid))
                joined = member.get('member-join-date-epoch')
                born = _date(member.get('member-date-of-birth'), 'birth date')
                data_list.append((
                    '' if joined in (0, 1) else _date(joined, 'join date'),
                    born.date() if born else '',
                    cached, _text(member.get('member-first-name')),
                    _text(member.get('member-last-name')), _text(member.get('member-apple-id')),
                    _text(member.get('member-appleID-aliases')),
                    _text(member.get('member-phone-numbers')), _text(member.get('member-age')),
                    _text(member.get('member-type')), _flag(member.get('member-is-organizer')),
                    _flag(member.get('member-is-parent-account')),
                    _flag(member.get('member-is-child-account')), _flag(member.get('is-me')),
                    _flag(member.get('is-ask-to-buy-enabled')), _text(member.get('member-status')),
                    name, _text(member.get('member-invite-email')),
                    _text(member.get('linked-itunes-account-appleid')), _flag(purchases.get((_caches(path), dsid))),
                    dsid, _text(member.get('member-altDSID'))))
        if len(data_list) == rows:
            logfunc('Family Sharing: CircleCache.plist lists no members')
    unmatched = len(set(purchases) - used)
    if unmatched:
        logfunc(f'Family Sharing: {unmatched} member(s) only in JFamilyCircle.plist, not reported')
    data_headers = (('Join Date', 'datetime'), ('Birth Date', 'date'), ('Cache Timestamp', 'datetime'),
                    'First Name', 'Last Name', 'Apple ID', 'Apple ID Aliases', 'Phone Numbers', 'Age',
                    'Member Type', 'Organizer', 'Parent', 'Child Account', 'This Account', 'Ask to Buy',
                    'Status', 'List', 'Invite Email', 'Purchase Account', 'Shares Purchases', 'DSID',
                    'Alternate DSID')
    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
