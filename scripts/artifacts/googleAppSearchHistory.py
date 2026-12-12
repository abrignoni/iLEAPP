__artifacts_v2__ = {
    "googleAppSearches": {
        "name": "Google App - Search History",
        "description": "Searches recorded by the Google app for iOS in its local search history",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads search_history in Library/GoogleMobile/searchhistory.db. A stored query "
                 "does not tell us whether someone typed it or selected a suggestion. Suggested URL "
                 "comes from suggestnav_url, which was empty on hc_ios17_2. The suggestion blob is not read. "
                 "Created and Last Accessed read created and accessed as Unix seconds in UTC. "
                 "This is measured. On hc_ios17_2 and iphone12_ios18 each Last Accessed time fell "
                 "within a day of a Google tab start or modification time in the same container. "
                 "Using 2001 as the epoch gave no matches. Zero times are left blank. "
                 "User (as stored) is the user column. It was empty in both samples, so an account "
                 "cannot be inferred. The run log names missing columns.",
        "paths": (
            '*/Library/GoogleMobile/searchhistory.db',
            '*/Library/GoogleMobile/searchhistory.db-wal',
            '*/Library/GoogleMobile/searchhistory.db-shm',
            '*/Library/GoogleMobile/searchhistory.db-journal'),
        "sample_data": {
            "hc_ios17_2": "iOS 17.2.1 | 5 rows",
            "iphone12_ios18": "iOS 18.7 | 3 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "hc_ios27": "iOS 27.2 | 0 rows",
        },
        "output_types": "standard",
        "artifact_icon": "search"
    },
    "googleAppBrowseHistory": {
        "name": "Google App - Web History",
        "description": "Web pages recorded by the Google app for iOS in its local browse history",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads browse_history_v2 in Library/GoogleMobile/searchhistory.db. The URL combines "
                 "scheme, host, port, path and query. It stays blank without a scheme or host. "
                 "On iphone12_ios18 the 14 nonempty queries included the question mark. "
                 "The tested stores declare port as INT32. The 20 web rows held -1, so no port is shown. "
                 "Created and Last Accessed read created and accessed as Unix seconds in UTC. "
                 "This is measured. On hc_ios17_2 and iphone12_ios18 each Last Accessed time fell "
                 "within a day of a Google tab start or modification time in the same container. "
                 "Using 2001 as the epoch gave no matches. Zero times are left blank. "
                 "User (as stored) is the user column. It was empty in both samples, so an account "
                 "cannot be inferred. The run log names missing columns.",
        "paths": (
            '*/Library/GoogleMobile/searchhistory.db',
            '*/Library/GoogleMobile/searchhistory.db-wal',
            '*/Library/GoogleMobile/searchhistory.db-shm',
            '*/Library/GoogleMobile/searchhistory.db-journal'),
        "sample_data": {
            "hc_ios17_2": "iOS 17.2.1 | 4 rows",
            "iphone12_ios18": "iOS 18.7 | 16 rows",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "hc_ios27": "iOS 27.2 | 0 rows",
        },
        "output_types": "standard",
        "artifact_icon": "globe"
    },
}

from ipaddress import IPv6Address

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_unix_ts_to_utc, null_absent_columns


def _dbs(context):
    return sorted(str(f) for f in context.get_files_found()
                  if str(f).replace('\\', '/').endswith('/Library/GoogleMobile/searchhistory.db'))


def _ts(value):
    return convert_unix_ts_to_utc(value) if value else ''


@artifact_processor
def googleAppSearches(context):
    data_headers = (('Created', 'datetime'), ('Last Accessed', 'datetime'), 'Query', 'Hit Count',
                    'Type (as stored)', 'Suggested URL', 'User (as stored)')
    data_list, sources = [], []
    for db in _dbs(context):
        before = len(data_list)
        rows = get_sqlite_db_records(db, null_absent_columns(db, '''
            SELECT created, accessed, query, hitcount, type, suggestnav_url, user
            FROM search_history ORDER BY created'''))
        data_list.extend((_ts(r[0]), _ts(r[1]), r[2], r[3], r[4], r[5] or '', r[6]) for r in rows)
        if len(data_list) > before:
            sources.append(db)
    return data_headers, data_list, '\n'.join(sources)


def _url(scheme, host, port, path, query):
    if not scheme or not host:
        return ''
    if ':' in host and not host.startswith('['):
        try:
            IPv6Address(host)
        except ValueError:
            return ''
        host = f'[{host}]'
    port_text = f':{port}' if isinstance(port, int) and 1 <= port <= 65535 else ''
    suffix = query or ''
    if suffix and not suffix.startswith('?'):
        suffix = '?' + suffix
    return f"{scheme}://{host}{port_text}{path or ''}{suffix}"


@artifact_processor
def googleAppBrowseHistory(context):
    data_headers = (('Created', 'datetime'), ('Last Accessed', 'datetime'), 'URL', 'Title', 'Hit Count',
                    'User (as stored)')
    data_list, sources = [], []
    for db in _dbs(context):
        before = len(data_list)
        rows = get_sqlite_db_records(db, null_absent_columns(db, '''
            SELECT created, accessed, scheme, host, port, path, query, title, hitcount, user
            FROM browse_history_v2 ORDER BY created'''))
        for created, accessed, scheme, host, port, path, query, title, hits, user in rows:
            url = _url(scheme, host, port, path, query)
            data_list.append((_ts(created), _ts(accessed), url, title or '', hits, user))
        if len(data_list) > before:
            sources.append(db)
    return data_headers, data_list, '\n'.join(sources)
