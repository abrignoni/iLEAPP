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
        'last_update_date': '2026-12-24',
        'requirements': 'none', 'category': 'Browsers',
        'notes': ("WebKit tracking-prevention statistics, not a complete browsing history; a domain may be "
                 "observed only as a subresource of another site's page. WebKit rounds Last Seen down to a"
                 " 5-second step before storing it. Interaction flags do not establish a particular link "
                 "click, and 0 in Had User Interaction (False in the plist) does not show that the user "
                 "never interacted with the domain: WebKit clears the flag, for example when the "
                 "interaction expires, and writes 0 as its time. The default time is -1. Times are stored "
                 "in Unix seconds and shown in UTC. Zero, negative and invalid times are left blank and "
                 "stay in Stored Values. Most Recent Web Push Interaction is blank on every row of "
                 "dexter_ios18, hickman_ios14 and otto_ios17. Web Data Store is filled only for stores "
                 "under SystemData/com.apple.SafariViewService. Outside an app container, a folder "
                 "starting with com. under Library/WebKit or Library/Caches is given as Identifier, with "
                 "Container Type System service. Other stores there have blank owner columns. In "
                 "full_browsing_session_resourceLog.plist (WebKit source at tag Safari-606.1.36), Domain "
                 "is PrevalentResourceOrigin, Is Prevalent and Is Very Prevalent are isPrevalentResource "
                 "and isVeryPrevalentResource, and fields the file lacks are blank. In the later form of "
                 "that file (tag Safari-608.2.11), as on hickman_ios13, Domain is PrevalentResourceDomain."
                 " Sources: "
                 "https://github.com/WebKit/WebKit/blob/47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp#L2113-L2156"
                 " and Source/WebCore/loader/ResourceLoadStatistics.cpp#L38 and #L555 (database); "
                 "https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e3098ef7417f30115b137/Source/WebCore/loader/ResourceLoadStatistics.cpp#L62-L95"
                 " and "
                 "https://github.com/WebKit/WebKit/blob/450acf6f7e3a7c323949624700554cf2131cb9c7/Source/WebCore/loader/ResourceLoadStatistics.cpp#L79-L113"
                 " (plist)."),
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
            'abe_ios16': 'iOS 16.5 | 1054 rows',
            'adams_iphone12mini': 'iOS 17.1.1 | 172 rows',
            'belkactf6_tar': 'iOS 16.3 | 193 rows',
            'cookbook_ios1751': 'iOS 17.5.1 | 357 rows',
            'ctf2020_ios12': 'iOS 12.4 | 312 rows',
            'dexter_ios18': 'iOS 18.3.2 | 867 rows',
            'falken_ios26': 'iOS 26.2.1 | 311 rows',
            'felix23_ios16': 'iOS 16.5 | 49 rows',
            'felix_ios17': 'iOS 17.6.1 | 199 rows',
            'fsfull002_ios17': 'iOS 17.1 | 103 rows',
            'hc_ios17_2': 'iOS 17.2.1 | 408 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 373 rows',
            'hc_ios26': 'iOS 26.5.2 | 426 rows',
            'hexordia_ios1651': 'iOS 16.5.1 | 364 rows',
            'hickman_ios13': 'iOS 13.3.1 | 69 rows',
            'hickman_ios14': 'iOS 14.3 | 154 rows',
            'hickman_ios15': 'iOS 15.3.1 | 396 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 559 rows',
            'iphone11_ios17': 'iOS 17.3 | 368 rows',
            'iphone12_ios18': 'iOS 18.7 | 161 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 59 rows',
            'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 83 rows',
            'jess_ios15': 'iOS 15.0.2 | 133 rows',
            'magnet_ios16': 'iOS 16.1.1 | 145 rows',
            'otto_ios17': 'iOS 17.5.1 | 747 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 2396 rows',
        },
    },
    'webkit_operating_dates': {
        'name': 'WebKit - Operating Dates',
        'description': 'Calendar dates retained by the WebKit statistics store and by '
                       'full_browsing_session_resourceLog.plist.',
        'author': '@ForensikITGmbH, @G33KF, Claude', 'creation_date': '2026-10-11',
        'last_update_date': '2026-12-24',
        'requirements': 'none', 'category': 'Browsers',
        'notes': ("Dates kept by the WebKit tracking-prevention store of an app or service. WebKit adds the"
                 " current date when the store is opened and in a daily task, if it is later than the "
                 "newest one stored. A date does not prove foreground app use, and a missing date does not"
                 " show that the app was not used: WebKit also removes the oldest dates. The cited source "
                 "keeps 30, but one database on otto_ios17 holds 94, so the limit on a given device is not"
                 " established. The date is a UTC day and can differ from the local date. Month "
                 "(Zero-Based) is as stored: 0 is January. In full_browsing_session_resourceLog.plist "
                 "(WebKit source at tag Safari-606.1.36), an entry holds the day as seconds since 1970 at "
                 "UTC midnight; Year, Month and Month Day are blank. Date Status reads Invalid stored date"
                 " when the fields do not form a date or the plist value is zero, negative or not a whole "
                 "day; no row of ctf2020_ios12, dexter_ios18 or otto_ios17 has one. Web Data Store is "
                 "filled only for stores under SystemData/com.apple.SafariViewService. Outside an app "
                 "container, a folder starting with com. under Library/WebKit or Library/Caches is given "
                 "as Identifier, with Container Type System service. Other stores there have blank owner "
                 "columns. Sources: "
                 "https://github.com/WebKit/WebKit/blob/47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp#L73,"
                 " #L292-L305, #L362 and #L3299-L3334, and WebResourceLoadStatisticsStore.cpp#L148 and "
                 "#L875-L885 in the same folder (database); "
                 "https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e3098ef7417f30115b137/Source/WebKit/UIProcess/ResourceLoadStatisticsMemoryStore.cpp#L72-L91,"
                 " #L820-L837 and #L1104-L1116 (plist)."),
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
            'abe_ios16': 'iOS 16.5 | 406 rows',
            'adams_iphone12mini': 'iOS 17.1.1 | 19 rows',
            'belkactf6_tar': 'iOS 16.3 | 13 rows',
            'cookbook_ios1751': 'iOS 17.5.1 | 19 rows',
            'ctf2020_ios12': 'iOS 12.4 | 30 rows',
            'dexter_ios18': 'iOS 18.3.2 | 218 rows',
            'falken_ios26': 'iOS 26.2.1 | 52 rows',
            'felix23_ios16': 'iOS 16.5 | 27 rows',
            'felix_ios17': 'iOS 17.6.1 | 78 rows',
            'fsfull002_ios17': 'iOS 17.1 | 41 rows',
            'hc_ios17_2': 'iOS 17.2.1 | 78 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 81 rows',
            'hc_ios26': 'iOS 26.5.2 | 114 rows',
            'hexordia_ios1651': 'iOS 16.5.1 | 51 rows',
            'hickman_ios13': 'iOS 13.3.1 | 2 rows',
            'hickman_ios14': 'iOS 14.3 | 78 rows',
            'hickman_ios15': 'iOS 15.3.1 | 99 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 88 rows',
            'iphone11_ios17': 'iOS 17.3 | 212 rows',
            'iphone12_ios18': 'iOS 18.7 | 36 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 29 rows',
            'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 29 rows',
            'jess_ios15': 'iOS 15.0.2 | 24 rows',
            'magnet_ios16': 'iOS 16.1.1 | 36 rows',
            'otto_ios17': 'iOS 17.5.1 | 368 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 432 rows',
        },
    },
    'webkit_domain_relationships': {
        'name': 'WebKit - Domain Relationships',
        'description': ("Domain references in statistics tables, resolved using declared foreign keys to "
                 "ObservedDomains while retaining original fields, and the origin or domain lists of "
                 "full_browsing_session_resourceLog.plist."),
        'author': '@ForensikITGmbH, @G33KF, Claude', 'creation_date': '2026-10-11',
        'last_update_date': '2026-12-24',
        'requirements': 'none', 'category': 'Browsers',
        'notes': ("WebKit tracking-prevention statistics, not a complete browsing history. A row links two "
                 "domains; it holds no page address and does not show a link click. Last Updated is the "
                 "device time when WebKit last wrote the row, in Unix seconds, shown in UTC. Only "
                 "SubframeUnderTopFrameDomains, SubresourceUnderTopFrameDomains, "
                 "SubresourceUniqueRedirectsTo and TopFrameLinkDecorationsFrom store it; it is blank for "
                 "the other tables. Web Data Store is filled only for stores under "
                 "SystemData/com.apple.SafariViewService. Outside an app container, a folder starting with"
                 " com. under Library/WebKit or Library/Caches is given as Identifier, with Container Type"
                 " System service. Other stores there have blank owner columns. In "
                 "full_browsing_session_resourceLog.plist (WebKit source at tag Safari-606.1.36), each "
                 "origin in the seven origin lists of an entry gives a row: Relationship Table is the "
                 "list's key, Domain 1 the entry's PrevalentResourceOrigin and Domain 2 the listed origin."
                 " Last Updated is blank. Stored Values keeps the origin and the count WebKit stored for "
                 "it; storageAccessUnderTopFrameOrigins has no count. The later form of that file (tag "
                 "Safari-608.2.11), as on hickman_ios13, names the entry's domain PrevalentResourceDomain "
                 "and the listed one domain, stores no count, and adds topFrameLinkDecorationsFrom. Its "
                 "lists ending in UnderTopFrameOrigins end in UnderTopFrameDomains. Sources: "
                 "https://github.com/WebKit/WebKit/blob/47b1bf884eb5adb28e9f3316c4930f5367bac470/Source/WebKit/NetworkProcess/Classifier/ResourceLoadStatisticsStore.cpp#L97-L101"
                 " and #L1291-L1309 (database); "
                 "https://github.com/WebKit/WebKit/blob/d966ad321a1f276b765e3098ef7417f30115b137/Source/WebCore/loader/ResourceLoadStatistics.cpp#L41-L95"
                 " and "
                 "https://github.com/WebKit/WebKit/blob/450acf6f7e3a7c323949624700554cf2131cb9c7/Source/WebCore/loader/ResourceLoadStatistics.cpp#L42-L105"
                 " (plist)."),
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
            'abe_ios16': 'iOS 16.5 | 3004 rows',
            'adams_iphone12mini': 'iOS 17.1.1 | 458 rows',
            'belkactf6_tar': 'iOS 16.3 | 515 rows',
            'cookbook_ios1751': 'iOS 17.5.1 | 978 rows',
            'ctf2020_ios12': 'iOS 12.4 | 922 rows',
            'dexter_ios18': 'iOS 18.3.2 | 2819 rows',
            'falken_ios26': 'iOS 26.2.1 | 496 rows',
            'felix23_ios16': 'iOS 16.5 | 66 rows',
            'felix_ios17': 'iOS 17.6.1 | 342 rows',
            'fsfull002_ios17': 'iOS 17.1 | 164 rows',
            'hc_ios17_2': 'iOS 17.2.1 | 1023 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 655 rows',
            'hc_ios26': 'iOS 26.5.2 | 739 rows',
            'hexordia_ios1651': 'iOS 16.5.1 | 740 rows',
            'hickman_ios13': 'iOS 13.3.1 | 127 rows',
            'hickman_ios14': 'iOS 14.3 | 273 rows',
            'hickman_ios15': 'iOS 15.3.1 | 723 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 1717 rows',
            'iphone11_ios17': 'iOS 17.3 | 593 rows',
            'iphone12_ios18': 'iOS 18.7 | 247 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 80 rows',
            'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 132 rows',
            'jess_ios15': 'iOS 15.0.2 | 336 rows',
            'magnet_ios16': 'iOS 16.1.1 | 306 rows',
            'otto_ios17': 'iOS 17.5.1 | 2422 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 11389 rows',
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


# WebKit wrote the plist with two sets of names. Origins and 'origin' items: tag Safari-606.1.36. Domains and
# 'domain' items, with topFrameLinkDecorationsFrom added: tag Safari-608.2.11.
DOMAIN_KEYS = ('PrevalentResourceDomain', 'PrevalentResourceOrigin')
DOMAIN_LISTS = ('storageAccessUnderTopFrameDomains', 'storageAccessUnderTopFrameOrigins',
                'subframeUnderTopFrameDomains', 'subframeUnderTopFrameOrigins',
                'subresourceUnderTopFrameDomains', 'subresourceUnderTopFrameOrigins',
                'subresourceUniqueRedirectsFrom', 'subresourceUniqueRedirectsTo', 'topFrameLinkDecorationsFrom',
                'topFrameUniqueRedirectsFrom', 'topFrameUniqueRedirectsTo')


def _first(entry, keys):
    """The first key the entry holds with a value, and that value."""
    return next(((key, entry[key]) for key in keys if entry.get(key)), (keys[-1], None))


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
                None, _first(entry, DOMAIN_KEYS)[1], None,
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
                        and math.isfinite(seconds) and seconds > 0 and seconds % 86400 == 0):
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
            domain_key, domain = _first(entry, DOMAIN_KEYS)
            for key in DOMAIN_LISTS:
                for item in _dicts(entry, key):
                    item_key, value = _first(item, ('domain', 'origin'))
                    if isinstance(value, str):
                        result.add_row((None, key, domain_key, domain, item_key, value, '')
                                       + owner + (_stored_values(item), relative))
    result.set_source_path('\n'.join(sorted(sources)))
    return result
