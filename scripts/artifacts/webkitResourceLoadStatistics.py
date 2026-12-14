"""WebKit Intelligent Tracking Prevention domain statistics and relationships."""

import json
import math
import plistlib
import sqlite3
from datetime import date, timedelta

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.webkit_helpers import (
    OWNER_HEADERS, WebKitOwnerResolver, evidence_path, unix_timestamp,
)


__artifacts_v2__ = {
    'webkit_observed_domains': {
        'name': 'WebKit - Observed Domains',
        'description': 'Observed domain statistics from each acquired observations.db and '
                       'full_browsing_session_resourceLog.plist.',
        'author': '@ForensikITGmbH, @G33KF, Claude', 'creation_date': '2026-10-11',
        'last_update_date': '2026-12-07',
        'requirements': 'none', 'category': 'Browsers',
        'notes': 'These are WebKit tracking-prevention statistics, not a complete browsing history. '
                 'A domain may be observed as a subresource. Interaction flags do not establish a '
                 'particular link click. Zero, negative and invalid time values remain in Stored Values '
                 'and are not rendered as dates. Database reads include acquired WAL files. '
                 'Shared-group identifiers and plugin identifiers are reported as stored; no host app '
                 'is inferred. '
                 'Most Recent Web Push Interaction held no value on any of the 1,753 rows in '
                 'the four tested images with data; the stored value was 0 on every row. '
                 'ctf2020_ios12 (iOS 12.4) held no observations.db and one '
                 'full_browsing_session_resourceLog.plist, of com.apple.mobilesafari, with 312 entries. '
                 'full_browsing_session_resourceLog.plist, the file the WebKit source at tag '
                 'Safari-606.1.36 writes, is read too; it does not hold the same fields as the database. '
                 'Each browsingStatistics entry that is a dictionary gives a row, Domain from '
                 'PrevalentResourceOrigin, Last Seen and Most '
                 'Recent User Interaction from lastSeen and mostRecentUserInteraction (Unix '
                 'seconds), the flags and counts from the keys of the same name, Domain ID, Most '
                 'Recent Web Push Interaction and Scheduled For All-But-Cookie Data Removal blank, '
                 'and each key of the entry kept in Stored Values. Source: '
                 'https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e30'
                 '98ef7417f30115b137/Source/WebCore/loader/ResourceLoadStatistics.cpp#L62-L95. '
                 'Source of the database fields: https://github.com/WebKit/WebKit/blob/'
                 '47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/'
                 'NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp.',
        'paths': (
            '*/ResourceLoadStatistics/observations.db*',
            '*/WebKit/*observations.db*',
            '*/ResourceLoadStatistics/full_browsing_session_resourceLog.plist',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/[Cc]ontainers/Bundle/Application/*/*.app/Info.plist',
            '*/[Cc]ontainers/Bundle/Application/*/iTunesMetadata.plist',
        ),
        'output_types': 'standard', 'artifact_icon': 'world',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 312 rows',
            'magnet_ios16': 'iOS 16.1.1 | 145 rows',
            'iphone11_ios17': 'iOS 17.3 | 368 rows',
            'dexter_ios18': 'iOS 18.3.2 | 867 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 373 rows',
        },
    },
    'webkit_operating_dates': {
        'name': 'WebKit - Operating Dates',
        'description': 'Calendar dates retained by the WebKit statistics store and by '
                       'full_browsing_session_resourceLog.plist.',
        'author': '@ForensikITGmbH, @G33KF, Claude', 'creation_date': '2026-10-11',
        'last_update_date': '2026-12-07',
        'requirements': 'none', 'category': 'Browsers',
        'notes': 'These are WebKit tracking-prevention statistics, not a complete browsing history. '
                 'A domain may be observed as a subresource. Interaction flags do not establish a '
                 'particular link click. Zero, negative and invalid time values remain in Stored Values '
                 'and are not rendered as dates. Database reads include acquired WAL files. '
                 'Shared-group identifiers and plugin identifiers are reported as stored; no host app '
                 'is inferred. Source: https://github.com/WebKit/WebKit/blob/'
                 '47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/'
                 'NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp. '
                 'OperatingDates.month is zero-based: stored months ran 0 to 11 in the '
                 'tested images. Dates are date-only values with no time. WebKit '
                 'derives them from the UTC wall clock (OperatingDate::fromWallTime), so a '
                 'date near local midnight can differ from the local date on the device. '
                 'They do not prove foreground app use. In full_browsing_session_resourceLog.plist, the '
                 'file the WebKit source at tag Safari-606.1.36 writes, each operatingDates entry holds '
                 'date, the day as seconds since 1970 at UTC midnight (all 30 on ctf2020_ios12); '
                 'Operating Date is that day, Year, '
                 'Month and Month Day are blank, and the entry is kept in Stored Values. Source: '
                 'https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e30'
                 '98ef7417f30115b137/Source/WebKit/UIProcess/ResourceLoadStatisticsMemoryStore.cpp#L820-L837.',
        'paths': (
            '*/ResourceLoadStatistics/observations.db*',
            '*/WebKit/*observations.db*',
            '*/ResourceLoadStatistics/full_browsing_session_resourceLog.plist',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/[Cc]ontainers/Bundle/Application/*/*.app/Info.plist',
            '*/[Cc]ontainers/Bundle/Application/*/iTunesMetadata.plist',
        ),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'calendar',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 30 rows',
            'magnet_ios16': 'iOS 16.1.1 | 36 rows',
            'iphone11_ios17': 'iOS 17.3 | 212 rows',
            'dexter_ios18': 'iOS 18.3.2 | 218 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 81 rows',
        },
    },
    'webkit_domain_relationships': {
        'name': 'WebKit - Domain Relationships',
        'description': 'Domain references in statistics tables, resolved using declared '
                       'foreign keys to ObservedDomains while retaining original fields, and the '
                       'origin lists of full_browsing_session_resourceLog.plist.',
        'author': '@ForensikITGmbH, @G33KF, Claude', 'creation_date': '2026-10-11',
        'last_update_date': '2026-12-07',
        'requirements': 'none', 'category': 'Browsers',
        'notes': 'These are WebKit tracking-prevention statistics, not a complete browsing history. '
                 'A domain may be observed as a subresource. Interaction flags do not establish a '
                 'particular link click. Zero, negative and invalid time values remain in Stored Values '
                 'and are not rendered as dates. Database reads include acquired WAL files. '
                 'Shared-group identifiers and plugin identifiers are reported as stored; no host app '
                 'is inferred. Source: https://github.com/WebKit/WebKit/blob/'
                 '47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/'
                 'NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp. '
                 'In full_browsing_session_resourceLog.plist, the file the WebKit source at tag '
                 'Safari-606.1.36 writes, the seven origin lists of an entry (storageAccessUnderTopFrameOrigins, '
                 'topFrameUniqueRedirectsTo, topFrameUniqueRedirectsFrom, subframeUnderTopFrameOrigins, '
                 'subresourceUnderTopFrameOrigins, subresourceUniqueRedirectsTo and '
                 'subresourceUniqueRedirectsFrom) give one row per listed origin: Relationship Table is the '
                 'list\'s key, Domain 1 the entry\'s PrevalentResourceOrigin, Domain 2 the '
                 'listed origin, with no Last Updated and no Resolved Domain Fields. Other keys of an entry '
                 'are not read here. Source: '
                 'https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e30'
                 '98ef7417f30115b137/Source/WebCore/loader/ResourceLoadStatistics.cpp#L62-L95.',
        'paths': (
            '*/ResourceLoadStatistics/observations.db*',
            '*/WebKit/*observations.db*',
            '*/ResourceLoadStatistics/full_browsing_session_resourceLog.plist',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/[Cc]ontainers/Bundle/Application/*/*.app/Info.plist',
            '*/[Cc]ontainers/Bundle/Application/*/iTunesMetadata.plist',
        ),
        'output_types': 'standard', 'artifact_icon': 'arrows-exchange',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 922 rows',
            'magnet_ios16': 'iOS 16.1.1 | 306 rows',
            'iphone11_ios17': 'iOS 17.3 | 593 rows',
            'dexter_ios18': 'iOS 18.3.2 | 2819 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 655 rows',
        },
    },
}


def _quote(name):
    return '"' + name.replace('"', '""') + '"'


def _json_value(value):
    if isinstance(value, bytes):
        return {'hex': value.hex()}
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    return value


def _stored_values(row):
    return json.dumps({key: _json_value(row[key]) for key in row.keys()},
                      ensure_ascii=False, sort_keys=True, allow_nan=False)


def _found(context):
    """The files found, as strings, each once."""
    files = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found not in files:
            files.append(file_found)
    return tuple(files)


def _databases(context):
    files = _found(context)
    resolver = WebKitOwnerResolver(context, files)
    for path in sorted(files):
        if path.replace('\\', '/').rsplit('/', 1)[-1] != 'observations.db':
            continue
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        db.row_factory = sqlite3.Row
        try:
            tables = {row[0].lower(): row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            yield path, db, tables, resolver.resolve(path)
        except sqlite3.DatabaseError as error:
            # The SQLite result code (SQLITE_NOTADB, SQLITE_CORRUPT...) tells the causes apart without the
            # message text; sqlite_errorname exists on Python 3.11 and later, earlier versions log the class only.
            code = getattr(error, 'sqlite_errorname', None)
            logfunc(f'Could not read WebKit statistics {evidence_path(context, path)}: {type(error).__name__}'
                    + (f' ({code})' if code else ''))
        finally:
            db.close()


ORIGIN_LISTS = ('storageAccessUnderTopFrameOrigins', 'subframeUnderTopFrameOrigins', 'subresourceUnderTopFrameOrigins',
                'subresourceUniqueRedirectsFrom', 'subresourceUniqueRedirectsTo', 'topFrameUniqueRedirectsFrom',
                'topFrameUniqueRedirectsTo')


def _dicts(value, key):
    items = value.get(key) if isinstance(value, dict) else None
    return [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []


def _resource_logs(context):
    """Each full_browsing_session_resourceLog.plist: its browsingStatistics and operatingDates entries, and owner."""
    files = _found(context)
    resolver = WebKitOwnerResolver(context, files)
    for path in sorted(files):
        if path.replace('\\', '/').rsplit('/', 1)[-1] != 'full_browsing_session_resourceLog.plist':
            continue
        try:
            with open(path, 'rb') as handle:
                value = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException) as error:
            logfunc(f'Could not read WebKit statistics {evidence_path(context, path)}: {type(error).__name__}')
            continue
        yield path, _dicts(value, 'browsingStatistics'), _dicts(value, 'operatingDates'), resolver.resolve(path)


def _get(row, field):
    fields = {key.lower(): key for key in row.keys()}
    key = fields.get(field.lower())
    return row[key] if key is not None else None


@artifact_processor
def webkit_observed_domains(context):
    headers = (
        ('Last Seen', 'datetime'), ('Most Recent User Interaction', 'datetime'),
        ('Most Recent Web Push Interaction', 'datetime'), 'Domain', 'Domain ID',
        'Had User Interaction', 'Is Prevalent', 'Is Very Prevalent', 'Grandfathered',
        'Data Records Removed', 'First Party Accesses Due To User Interaction',
        'First Party Accesses Due To Storage Access API', 'Scheduled For All-But-Cookie Data Removal',
    ) + OWNER_HEADERS + ('Stored Values', 'Source File')
    result = context.create_artifact_result(headers=headers)
    sources = set()
    for path, db, tables, owner in _databases(context):
        table = tables.get('observeddomains')
        if not table:
            continue
        relative = evidence_path(context, path)
        sources.add(relative)
        for row in db.execute(f'SELECT * FROM {_quote(table)}'):
            result.add_row((
                unix_timestamp(_get(row, 'lastSeen')),
                unix_timestamp(_get(row, 'mostRecentUserInteractionTime')),
                unix_timestamp(_get(row, 'mostRecentWebPushInteractionTime')),
                _get(row, 'registrableDomain'), _get(row, 'domainID'),
                _get(row, 'hadUserInteraction'), _get(row, 'isPrevalent'),
                _get(row, 'isVeryPrevalent'), _get(row, 'grandfathered'),
                _get(row, 'dataRecordsRemoved'),
                _get(row, 'timesAccessedAsFirstPartyDueToUserInteraction'),
                _get(row, 'timesAccessedAsFirstPartyDueToStorageAccessAPI'),
                _get(row, 'isScheduledForAllButCookieDataRemoval'),
            ) + owner + (_stored_values(row), relative))
    for path, entries, _, owner in _resource_logs(context):
        relative = evidence_path(context, path)
        sources.add(relative)
        for entry in entries:
            result.add_row((
                unix_timestamp(entry.get('lastSeen')), unix_timestamp(entry.get('mostRecentUserInteraction')),
                None, entry.get('PrevalentResourceOrigin'), None,
                entry.get('hadUserInteraction'), entry.get('isPrevalentResource'),
                entry.get('isVeryPrevalentResource'), entry.get('grandfathered'),
                entry.get('dataRecordsRemoved'), entry.get('timesAccessedAsFirstPartyDueToUserInteraction'),
                entry.get('timesAccessedAsFirstPartyDueToStorageAccessAPI'), None,
            ) + owner + (_stored_values(entry), relative))
    result.set_source_path('\n'.join(sorted(sources)))
    return result


@artifact_processor
def webkit_operating_dates(context):
    headers = (('Operating Date', 'date'), 'Year', 'Month (Zero-Based)', 'Month Day',
               'Date Status') + OWNER_HEADERS + ('Stored Values', 'Source File')
    result = context.create_artifact_result(headers=headers)
    sources = set()
    for path, db, tables, owner in _databases(context):
        table = tables.get('operatingdates')
        if not table:
            continue
        relative = evidence_path(context, path)
        sources.add(relative)
        for row in db.execute(f'SELECT * FROM {_quote(table)}'):
            year, month, day = (_get(row, field) for field in ('year', 'month', 'monthDay'))
            converted = None
            try:
                if all(isinstance(value, int) and not isinstance(value, bool)
                       for value in (year, month, day)):
                    converted = date(year, month + 1, day).isoformat()
            except ValueError:
                pass
            result.add_row((converted, year, month, day,
                            'Valid' if converted else 'Invalid stored date')
                           + owner + (_stored_values(row), relative))
    for path, _, dates, owner in _resource_logs(context):
        relative = evidence_path(context, path)
        sources.add(relative)
        for entry in dates:
            seconds, converted = entry.get('date'), None
            try:
                if (isinstance(seconds, (int, float)) and not isinstance(seconds, bool)
                        and math.isfinite(seconds) and seconds % 86400 == 0):
                    converted = (date(1970, 1, 1) + timedelta(days=int(seconds // 86400))).isoformat()
            except (OverflowError, ValueError):
                pass
            result.add_row((converted, None, None, None, 'Valid' if converted else 'Invalid stored date')
                           + owner + (_stored_values(entry), relative))
    result.set_source_path('\n'.join(sorted(sources)))
    return result


@artifact_processor
def webkit_domain_relationships(context):
    headers = (('Last Updated', 'datetime'), 'Relationship Table',
               'Domain 1 Field', 'Domain 1', 'Domain 2 Field', 'Domain 2',
               'Resolved Domain Fields') + OWNER_HEADERS + ('Stored Values', 'Source File')
    result = context.create_artifact_result(headers=headers)
    sources = set()
    for path, db, tables, owner in _databases(context):
        observed = tables.get('observeddomains')
        if not observed:
            continue
        domains = {}
        for row in db.execute(f'SELECT * FROM {_quote(observed)}'):
            domains[_get(row, 'domainID')] = _get(row, 'registrableDomain')
        relative = evidence_path(context, path)
        for table in sorted(tables.values()):
            if table.lower() in ('observeddomains', 'operatingdates'):
                continue
            references = {row['from'] for row in db.execute(
                f'PRAGMA foreign_key_list({_quote(table)})')
                if row['table'].lower() == 'observeddomains'
                and (row['to'] is None or row['to'].lower() == 'domainid')}
            if not references:
                continue
            sources.add(relative)
            for row in db.execute(f'SELECT * FROM {_quote(table)}'):
                resolved = {key: domains.get(row[key]) for key in row.keys() if key in references}
                fields = list(resolved)
                pairs = tuple(value for key in fields[:2] for value in (key, resolved[key]))
                pairs += ('',) * (4 - len(pairs))
                result.add_row((unix_timestamp(_get(row, 'lastUpdated')), table)
                               + pairs + (json.dumps(resolved, ensure_ascii=False, sort_keys=True),)
                               + owner + (_stored_values(row), relative))
    for path, entries, _, owner in _resource_logs(context):
        relative = evidence_path(context, path)
        sources.add(relative)
        for entry in entries:
            for key in ORIGIN_LISTS:
                for item in (i for i in _dicts(entry, key) if isinstance(i.get('origin'), str) and i['origin']):
                    result.add_row((None, key, 'PrevalentResourceOrigin', entry.get('PrevalentResourceOrigin'),
                                    'origin', item.get('origin'), '') + owner + (_stored_values(item), relative))
    result.set_source_path('\n'.join(sorted(sources)))
    return result
