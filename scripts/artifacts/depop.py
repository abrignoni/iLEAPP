"""Parse Depop activity from ``Documents/atevents.sqlite``.

The events table stores a JSON baseEvent and JSON properties alongside SQLite
columns. The three reports below expose event metadata, one row per product in
properties.productImpressions, and session metadata respectively. SQLite reads
committed transactions in a colocated ``atevents.sqlite-wal`` automatically;
this parser does not carve deleted records or uncommitted WAL frames.
"""

__artifacts_v2__ = {
    "depop_events": {
        "name": "Depop - Events",
        "description": (
            "Depop activity from the events table in Documents/atevents.sqlite, "
            "including event metadata and the baseEvent and properties JSON."
        ),
        "author": "@gungardaa",
        "creation_date": "2026-12-06",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": (
            "Keep atevents.sqlite and atevents.sqlite-wal together: SQLite reads "
            "committed WAL transactions when the sidecar is present. Event Time, "
            "Event Type, Event Identifier and User Identifier come from baseEvent; "
            "Database Record Identifier, Properties Schema Version, Attribution "
            "Event and Session Identifier come from events columns. App Page comes "
            "from properties. Timestamps are shown in UTC and a time with no zone "
            "is left empty rather than assumed to be UTC. On the "
            "iphone14plus_ios18 image the table held one ProductImpressions event "
            "(carrying six impressions) and one session; whether the table is a "
            "long-lived history or an upload queue the app empties is not "
            "established from the data. An event records app telemetry; it does "
            "not by itself prove a purchase or completed user action. Deleted or "
            "uncommitted WAL records are not recovered."
        ),
        "paths": ('*/Containers/Data/Application/*/Documents/atevents.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "iphone14plus_ios18": "iOS 18.0 | Depop 2.375 | 1 row"
        },
    },
    "depop_product_impressions": {
        "name": "Depop - Product Impressions",
        "description": (
            "One row per productImpressions item in a Depop event, with event "
            "identifiers for correlation to the Events report."
        ),
        "author": "@gungardaa",
        "creation_date": "2026-12-06",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": (
            "Rows are expanded from events.properties.productImpressions. The "
            "Event Identifier and Database Record Identifier link each item to its "
            "source event, and the event-level columns (Event Time, Event Type, "
            "User Identifier, App Page, Transition From, Session Identifier) repeat "
            "on every impression row of that event. Position, prices and "
            "impression time are reported as recorded; a product impression is "
            "telemetry about a displayed item, not proof that the user opened, "
            "liked or bought it."
        ),
        "paths": ('*/Containers/Data/Application/*/Documents/atevents.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
        "sample_data": {
            "iphone14plus_ios18": "iOS 18.0 | Depop 2.375 | 6 rows"
        },
    },
    "depop_sessions": {
        "name": "Depop - Sessions",
        "description": "Depop session metadata from the sessions table in Documents/atevents.sqlite.",
        "author": "@gungardaa",
        "creation_date": "2026-12-06",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": (
            "Session start and end are stored as REAL and interpreted as Unix "
            "seconds since 1970. The unit is not established by the synthetic "
            "fixture alone: it was cross-checked on the iphone14plus_ios18 image, "
            "where the start value 1765477016.5703049 resolves to "
            "2025-12-11T18:16:56Z, "
            "inside the same session as the event at 2025-12-11T18:59:05Z. Session "
            "Identifier can be compared with the value in event and "
            "product-impression rows. A recorded session interval does not prove "
            "continuous foreground use."
        ),
        "paths": ('*/Containers/Data/Application/*/Documents/atevents.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "iphone14plus_ios18": "iOS 18.0 | Depop 2.375 | 1 row"
        },
    },
}

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.ilapfuncs import (
    artifact_processor,
    does_table_exist_in_db,
    get_sqlite_db_records,
    logfunc,
    null_absent_columns,
    sqlite_databases,
)


def _source_databases(context):
    """Return every matching main database, excluding WAL/SHM sidecars."""
    try:
        files_found = context.get_files_found()
    except (ValueError, OSError):
        return []
    return [
        path for path in sqlite_databases(files_found)
        if Path(path).name.lower() == "atevents.sqlite"
    ]


def _row_value(row, name, default=None):
    """Read a named SQLite column while tolerating schema differences."""
    try:
        return row[name]
    except (IndexError, KeyError, TypeError):
        return default


def _decode_json(value):
    """Decode JSON stored as TEXT, BLOB, or memoryview."""
    if value is None:
        return {}
    if isinstance(value, memoryview):
        value = value.tobytes()
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    if isinstance(value, dict):
        return value
    if not isinstance(value, str):
        return {}
    try:
        decoded = json.loads(value)
    except (json.JSONDecodeError, TypeError, ValueError):
        return {}
    return decoded if isinstance(decoded, dict) else {}


def _json_text(value):
    """Return JSON in a report-friendly string without discarding source content."""
    if value is None:
        return ""
    if isinstance(value, memoryview):
        value = value.tobytes()
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    if isinstance(value, str):
        try:
            return json.dumps(json.loads(value), ensure_ascii=False, sort_keys=True)
        except (json.JSONDecodeError, TypeError, ValueError):
            return value
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    except (TypeError, ValueError):
        return str(value)


def _iso_timestamp(value):
    """Return a UTC instant only from an offset-bearing ISO-8601 string.

    A value that does not parse, or that carries no zone, is reported as empty
    rather than promoted to UTC, which would label an unknown offset as UTC
    under a "(UTC)" column.
    """
    if not value:
        return ""
    if isinstance(value, datetime):
        parsed = value
    else:
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return ""
    if parsed.tzinfo is None:
        return ""
    return parsed.astimezone(timezone.utc)


def _unix_seconds_timestamp(value):
    """Convert Unix seconds; return '' rather than place a non-numeric in a datetime column."""
    if value in (None, ""):
        return ""
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=float(value))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def _event_rows(database_path):
    """Read events through iLEAPP's read-only SQLite helper, including a colocated WAL.

    Columns are named explicitly and passed through ``null_absent_columns`` so an
    older store missing one reports it empty instead of failing the whole query.
    """
    query = (
        "SELECT identifier, schemaVersion, properties, baseEvent, "
        "isAttributionEvent, sessionIdentifier FROM events ORDER BY rowid"
    )
    return get_sqlite_db_records(database_path, null_absent_columns(database_path, query))


def _session_rows(database_path):
    """Read sessions columns explicitly, replacing columns an older store lacks."""
    query = (
        'SELECT identifier, schemaVersion, persistentIdentifier, platform, '
        'platformModifier, appVersion, "end", start, referrals, location '
        'FROM sessions ORDER BY start'
    )
    return get_sqlite_db_records(database_path, null_absent_columns(database_path, query))


@artifact_processor
def depop_events(context):
    """Extract top-level Depop application events."""
    data_sources = _source_databases(context)
    data_headers = (
        ("Event Time (UTC)", "datetime"),
        "Event Type",
        "Event Identifier",
        "Database Record Identifier",
        "User Identifier",
        "Event Schema Version",
        "Properties Schema Version",
        "App Page",
        "Transition From",
        "Attribution Event",
        "Session Identifier",
        "Base Event (JSON)",
        "Properties (JSON)",
    )
    data_list = []

    if not data_sources:
        return data_headers, data_list, ""
    for data_source in data_sources:
        if not does_table_exist_in_db(data_source, "events"):
            logfunc(f"Depop atevents.sqlite: events table not found in {data_source}")
            continue
        for record in _event_rows(data_source):
            base_event_raw = _row_value(record, "baseEvent")
            properties_raw = _row_value(record, "properties")
            base_event = _decode_json(base_event_raw)
            properties = _decode_json(properties_raw)
            data_list.append((
                _iso_timestamp(base_event.get("eventTime")),
                base_event.get("eventType", ""),
                base_event.get("identifier", ""),
                _row_value(record, "identifier", ""),
                base_event.get("userId", ""),
                base_event.get("schemaVersion", ""),
                _row_value(record, "schemaVersion", ""),
                properties.get("page", ""),
                base_event.get("transitionFrom", ""),
                _row_value(record, "isAttributionEvent", ""),
                _row_value(record, "sessionIdentifier", ""),
                _json_text(base_event_raw),
                _json_text(properties_raw),
            ))

    return data_headers, data_list, "\n".join(data_sources)


@artifact_processor
def depop_product_impressions(context):
    """Expand productImpressions arrays into one row per displayed product."""
    data_sources = _source_databases(context)
    data_headers = (
        ("Event Time (UTC)", "datetime"),
        "Event Type",
        "Event Identifier",
        "Database Record Identifier",
        "User Identifier",
        "Depop Search Identifier",
        "App Page",
        "Transition From",
        "Product Identifier",
        "Tile Type",
        "Position",
        "Component",
        ("Impression Time (UTC)", "datetime"),
        "Impression Page",
        "Currency",
        "Original Price",
        "Discounted Price",
        "Is End",
        "Session Identifier",
    )
    data_list = []

    if not data_sources:
        return data_headers, data_list, ""
    for data_source in data_sources:
        if not does_table_exist_in_db(data_source, "events"):
            logfunc(f"Depop atevents.sqlite: events table not found in {data_source}")
            continue
        for record in _event_rows(data_source):
            base_event = _decode_json(_row_value(record, "baseEvent"))
            properties = _decode_json(_row_value(record, "properties"))
            impressions = properties.get("productImpressions", [])
            if not isinstance(impressions, list):
                continue

            for impression in impressions:
                if not isinstance(impression, dict):
                    continue
                prices = impression.get("prices")
                if not isinstance(prices, dict):
                    prices = {}
                data_list.append((
                    _iso_timestamp(base_event.get("eventTime")),
                    base_event.get("eventType", ""),
                    base_event.get("identifier", ""),
                    _row_value(record, "identifier", ""),
                    base_event.get("userId", ""),
                    properties.get("depopSearchId", ""),
                    properties.get("page", ""),
                    base_event.get("transitionFrom", ""),
                    impression.get("productId", ""),
                    impression.get("tileType", ""),
                    impression.get("position", ""),
                    impression.get("component", ""),
                    _iso_timestamp(impression.get("impressionTime")),
                    impression.get("page", ""),
                    prices.get("currency", ""),
                    prices.get("originalPrice", ""),
                    prices.get("discountedPrice", ""),
                    impression.get("isEnd", ""),
                    _row_value(record, "sessionIdentifier", ""),
                ))

    return data_headers, data_list, "\n".join(data_sources)


@artifact_processor
def depop_sessions(context):
    """Extract Depop application session metadata."""
    data_sources = _source_databases(context)
    data_headers = (
        ("Session Start (UTC)", "datetime"),
        ("Session End (UTC)", "datetime"),
        "Session Identifier",
        "Persistent Identifier",
        "Platform",
        "Platform Modifier",
        "App Version",
        "Referrals (JSON)",
        "Location",
    )
    data_list = []

    if not data_sources:
        return data_headers, data_list, ""
    for data_source in data_sources:
        if not does_table_exist_in_db(data_source, "sessions"):
            logfunc(f"Depop atevents.sqlite: sessions table not found in {data_source}")
            continue
        for record in _session_rows(data_source):
            data_list.append((
                _unix_seconds_timestamp(_row_value(record, "start")),
                _unix_seconds_timestamp(_row_value(record, "end")),
                _row_value(record, "identifier", ""),
                _row_value(record, "persistentIdentifier", ""),
                _row_value(record, "platform", ""),
                _row_value(record, "platformModifier", ""),
                _row_value(record, "appVersion", ""),
                _json_text(_row_value(record, "referrals")),
                _row_value(record, "location", ""),
            ))

    return data_headers, data_list, "\n".join(data_sources)
