__artifacts_v2__ = {
    "nytimes_recently_viewed": {
        "name": "New York Times - Recently Viewed Articles",
        "description": "Entries of the New York Times app's recently viewed list, with the "
                       "stored time and headline of each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": ("One row per entry of the app's recently viewed list, which it keeps in "
                 "Library/Application Support/productionNewsreaderDatabase.sqlite. That file is a "
                 "YapDatabase, which stores each record under a collection name and a key. The list is "
                 "read from the RecentlyViewedList collection, which held one row on ctf2020_ios12; the "
                 "value is an NSKeyedArchiver archive and is resolved with the nska_deserialize Python "
                 "package. Each entry carries a stored date (the readDate key, shown as Read Date; the "
                 "column takes the key's name and what the app does to set it is not established) along "
                 "with the headline, byline, summary and address held in the entry itself; a row records "
                 "an entry in the app's recently viewed list with that date. The Article collection can "
                 "hold another version of the same article, which is not reported: on ctf2020_ios12 its "
                 "headline, byline and summary differ from the ones in the entry. Last Updated (entry "
                 "copy) is the lastUpdateDate key of the entry's own copy. On ctf2020_ios12 the version in"
                 " the Article collection holds a later lastUpdateDate, by more than 9 hours, so on that "
                 "image this column is not the latest lastUpdateDate the app stored. The column takes the "
                 "key's name, and what the app does to set it is not established. The stored dates are "
                 "NSDate values, which are seconds since 2001 in UTC, and are reported as UTC. List "
                 "Capacity is the archive's maximumNumberOfRecentEntries value, repeated on each row; it "
                 "was 200 on ctf2020_ios12. ctf2020_ios12 held one entry, so this artifact has been run on"
                 " a single row. The entry also holds fields that are not reported: two image crops, and a"
                 " kind value and a fingerprint date in the asset identifier record. What the fingerprint "
                 "date marks is not established. Content Source Kind is the number stored under the kind "
                 "key of the entry's contentSource record; what its values mean is not established. Kicker"
                 " held a null on the single entry and is shown blank; a stored empty string would look "
                 "the same. Nothing else in the same database is reported here. On ctf2020_ios12 the "
                 "Article collection held 250 rows. The sibling userSettingsDatabase.sqlite is not read "
                 "either."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/productionNewsreaderDatabase.sqlite*',),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "book-open",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | New York Times | 1 row",
        },
    },
}

import io
import os
from datetime import datetime, timezone

import nska_deserialize as nd

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records,
                               logfunc)

_STORE_NAME = 'productionNewsreaderDatabase.sqlite'
_COLLECTION = 'RecentlyViewedList'


def _stores(files_found):
    '''Every newsreader database among the matched files, directories skipped.'''
    seen = []
    for found in files_found:
        path = str(found)
        if os.path.isdir(path):
            continue
        if os.path.basename(path) == _STORE_NAME and path not in seen:
            seen.append(path)
    return seen


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _utc(value):
    '''An NSDate the archive resolved to a naive datetime, as an aware UTC datetime.'''
    if not isinstance(value, datetime):
        return ''
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def _url(value):
    '''The address an archived NSURL holds, joined from its base and relative parts.'''
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return ''
    base = _text(value.get('NS.base'))
    relative = _text(value.get('NS.relative'))
    return (base + relative) if base else relative


def _asset_id(value):
    '''The asset identifier an archived content-source record carries, or ''.

    The record is a dictionary rather than a URL, so it is read by its own key instead of
    being joined the way the address fields are.
    '''
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return _text(value.get('assetID'))
    return ''


def _entries(path):
    '''The items the recently viewed list holds, or nothing when it cannot be read.'''
    if not does_table_exist_in_db(path, 'database2'):
        logfunc('New York Times: database2 is not in this productionNewsreaderDatabase.sqlite')
        return []
    try:
        rows = list(get_sqlite_db_records(
            path, f"SELECT data FROM database2 WHERE collection = '{_COLLECTION}'"))
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'New York Times: could not read the recently viewed list: {error}')
        return []
    items = []
    for (blob,) in rows:
        if not blob:
            continue
        try:
            archive = nd.deserialize_plist(io.BytesIO(bytes(blob)))
        except Exception as error:               # pylint: disable=broad-except
            logfunc(f'New York Times: the recently viewed list did not resolve: {error}')
            continue
        if not isinstance(archive, dict):
            continue
        cap = archive.get('maximumNumberOfRecentEntries')
        for item in archive.get('items') or []:
            if isinstance(item, dict):
                items.append((item, cap))
    return items


@artifact_processor
def nytimes_recently_viewed(context):
    data_list = []
    sources = _stores(context.get_files_found())

    for source_path in sources:
        for item, cap in _entries(source_path):
            short = item.get('shortForm') if isinstance(item.get('shortForm'), dict) else {}
            source = (item.get('contentSource')
                      if isinstance(item.get('contentSource'), dict) else {})
            data_list.append((
                _utc(item.get('readDate')), _text(short.get('headline')),
                _text(short.get('byline')), _text(short.get('summary')),
                _text(short.get('kicker')), _text(short.get('tone')),
                _utc(short.get('lastUpdateDate')), _url(item.get('url')),
                _url(source.get('url')), _text(source.get('kind')),
                _asset_id(source.get('nytIdentifier')), '' if cap is None else _text(cap),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)

    data_headers = (
        ('Read Date', 'datetime'), 'Headline', 'Byline', 'Summary', 'Kicker (as stored)',
        'Tone (as stored)', ('Last Updated (entry copy)', 'datetime'), 'Article URL',
        'Content Source URL', 'Content Source Kind (as stored)', 'Article Identifier',
        'List Capacity (as stored)',
    )
    return data_headers, data_list, '\n'.join(sources)
