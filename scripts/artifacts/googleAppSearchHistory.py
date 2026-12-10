__artifacts_v2__ = {
    "googleAppSearches": {
        "name": "Google App - Search History",
        "description": "Searches recorded by the Google app for iOS in its local search history",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from the search_history table of Library/GoogleMobile/searchhistory.db. "
                 "Created and Last Accessed are the created and accessed columns read as Unix "
                 "seconds in UTC; Hit Count, Type and Account are the hitcount, type and user "
                 "columns as stored. Type values seen are com.google.mobile.history and "
                 "com.google.mobile.historynavsuggest, the latter on rows that also hold a "
                 "Suggested URL; the suggestion blob is not decoded. A row records that the app "
                 "stored the query; whether it was typed or picked from a suggestion is not "
                 "established. Every matched database is read and Source File names it. The "
                 "columns were seen on a private sample; "
                 "googleAppTabs reads a different store of the same app (tabs.sqlite3).",
        "paths": ('*/Library/GoogleMobile/searchhistory.db*',),
        "output_types": "standard",
        "artifact_icon": "search"
    },
    "googleAppBrowseHistory": {
        "name": "Google App - Web History",
        "description": "Web pages recorded by the Google app for iOS in its local browse history",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-09",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from the browse_history_v2 table of Library/GoogleMobile/searchhistory.db. "
                 "URL is rebuilt from the scheme, host, port, path and query columns, and is blank "
                 "when the scheme or the host is not stored. Created and "
                 "Last Accessed are the created and accessed columns read as Unix seconds in UTC; "
                 "Hit Count and Account are the hitcount and user columns as stored. Every matched "
                 "database is read and Source File names it. The columns were seen on a private "
                 "sample.",
        "paths": ('*/Library/GoogleMobile/searchhistory.db*',),
        "output_types": "standard",
        "artifact_icon": "globe"
    },
}

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_unix_ts_to_utc


def _dbs(context):
    return sorted(str(f) for f in context.get_files_found()
                  if str(f).replace('\\', '/').endswith('/Library/GoogleMobile/searchhistory.db'))


def _ts(value):
    return convert_unix_ts_to_utc(value) if value else ''


@artifact_processor
def googleAppSearches(context):
    data_headers = (('Created', 'datetime'), ('Last Accessed', 'datetime'), 'Query', 'Hit Count',
                    'Type (as stored)', 'Suggested URL', 'Account', 'Source File')
    data_list, sources = [], []
    for db in _dbs(context):
        sources.append(db)
        relative = context.get_relative_path(db)
        rows = get_sqlite_db_records(db, '''
            SELECT created, accessed, query, hitcount, type, suggestnav_url, user
            FROM search_history ORDER BY created''')
        data_list.extend((_ts(r[0]), _ts(r[1]), r[2], r[3], r[4], r[5] or '', r[6], relative) for r in rows)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleAppBrowseHistory(context):
    data_headers = (('Created', 'datetime'), ('Last Accessed', 'datetime'), 'URL', 'Title', 'Hit Count',
                    'Account', 'Source File')
    data_list, sources = [], []
    for db in _dbs(context):
        sources.append(db)
        relative = context.get_relative_path(db)
        rows = get_sqlite_db_records(db, '''
            SELECT created, accessed, scheme, host, port, path, query, title, hitcount, user
            FROM browse_history_v2 ORDER BY created''')
        for created, accessed, scheme, host, port, path, query, title, hits, user in rows:
            # a port stored as text: ASCII digits only, at most five after leading zeroes
            if isinstance(port, str) and port.isascii() and port.isdigit() and len(port.lstrip('0')) <= 5:
                port = int(port)
            port_text = f':{port}' if isinstance(port, int) and port > 0 else ''
            url = f"{scheme}://{host}{port_text}{path or ''}{f'?{query}' if query else ''}" if scheme and host else ''
            data_list.append((_ts(created), _ts(accessed), url, title or '', hits, user, relative))
    return data_headers, data_list, '\n'.join(sources)
