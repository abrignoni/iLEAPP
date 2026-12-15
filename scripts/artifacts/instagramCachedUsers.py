"""Instagram users stored in ranking and bootstrap caches."""

__artifacts_v2__ = {
    "instagram_cached_users": {
        "name": "Instagram - Cached Users",
        "description": (
            "Instagram account records stored in ranking entity caches and shared bootstrap "
            "plists. Cache entries may be synchronized from Instagram services and can change "
            "when cache data is refreshed."
        ),
        "author": "Bibiing",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Social Media",
        "notes": (
            "Cache contents can be volatile. Owner/Account ID identifies the container path "
            "and is not necessarily the logged-in account; Owner/Account ID held one value "
            "across all 26 rows on the tested image because only one Instagram account cache "
            "held user entries (the Threads bootstrap plist held 0 users). Source Type and "
            "Source File preserve each occurrence so duplicate users across files are retained, "
            "and Source File distinguishes which plist file each row came from on multi-account "
            "devices even where Source Type separates the two files on the tested image."
        ),
        "paths": (
            "*/mobile/Containers/Data/Application/*/Library/Caches/*/ig-ranking-data/"
            "ig-ranking-data-ig-ranking-entity-ids-to-entities-and-additional-user-info.plist",
            "*/mobile/Containers/Shared/AppGroup/*/*/user_bootstrap/shared_bootstraps.plist",
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "brand-instagram",
        "sample_data": {
            "iphone14plus_ios18": (
                "iOS 18.0 | Instagram 409.1.0 | 26 rows (13 Ranking Cache, 13 Shared "
                "Bootstrap; 0 from Threads bootstrap)"
            ),
        },
    },
}

import os
import plistlib

from scripts.ilapfuncs import artifact_processor, get_plist_file_content


def _resolve(value, objects, active=None):
    """Resolve NSKeyedArchiver values, including collection proxy objects."""
    active = set() if active is None else active
    if isinstance(value, plistlib.UID):
        index = value.data
        if index in active or index < 0 or index >= len(objects):
            return None
        active.add(index)
        result = _resolve(objects[index], objects, active)
        active.remove(index)
        return result
    if isinstance(value, dict):
        keys = value.get("NS.keys")
        values = value.get("NS.objects")
        if isinstance(keys, list) and isinstance(values, list):
            resolved_keys = [_resolve(item, objects, active) for item in keys]
            resolved_values = [_resolve(item, objects, active) for item in values]
            return {str(key): item for key, item in zip(resolved_keys, resolved_values)
                    if key is not None}
        return {key: _resolve(item, objects, active) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_resolve(item, objects, active) for item in value]
    return value


def _walk(value, objects=None, active=None):
    """Yield dictionaries in decoded data and, as fallback, raw archive objects."""
    if isinstance(value, plistlib.UID) and objects is not None:
        active = set() if active is None else active
        if value.data in active or value.data >= len(objects):
            return
        active.add(value.data)
        yield from _walk(objects[value.data], objects, active)
        active.remove(value.data)
    elif isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child, objects, active)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from _walk(child, objects, active)


def _users(plist):
    """Return user records from decoded archives, falling back to $objects."""
    candidates = list(_walk(plist))
    objects = plist.get("$objects", []) if isinstance(plist, dict) else []
    if objects:
        candidates.extend(_walk(plist.get("$top", {}), objects))
        candidates.extend(_walk(objects))

    seen = set()
    for candidate in candidates:
        user_data = candidate.get("NSDictionary<NSString *, id>*userDict")
        if objects:
            user_data = _resolve(user_data, objects)
        if not isinstance(user_data, dict):
            user_data = candidate
        pk = user_data.get("pk", candidate.get("pk"))
        username = user_data.get("userName", user_data.get("username"))
        if objects:
            pk = _resolve(pk, objects)
            username = _resolve(username, objects)
        if pk is None or not username or isinstance(username, (dict, list)):
            continue
        pk, username = str(pk), str(username)
        full_name = user_data.get("fullName", user_data.get("full_name"))
        if objects:
            full_name = _resolve(full_name, objects)
        key = (pk, username, str(full_name or ""))
        if key in seen:
            continue
        seen.add(key)
        yield pk, username, str(full_name or "")


def _owner_id(path):
    """Extract the account or container marker immediately before cache data."""
    normalized = path.replace("\\", "/")
    for marker in ("/ig-ranking-data/", "/user_bootstrap/"):
        if marker in normalized:
            return normalized.split(marker, 1)[0].rsplit("/", 1)[-1]
    return ""


def _read_users(file_found, plist):
    """Read users from the decoded plist, then retry from its raw archive."""
    users = list(_users(plist))
    if users:
        return users
    try:
        path = str(file_found)
        if os.name == "nt" and not path.startswith("\\\\?\\"):
            path = "\\\\?\\" + os.path.abspath(path)
        with open(path, "rb") as source:
            raw_plist = plistlib.load(source)
        return list(_users(raw_plist))
    except (OSError, ValueError, TypeError, plistlib.InvalidFileException):
        return []


@artifact_processor
def instagram_cached_users(context):
    """Parse Instagram ranking and shared bootstrap user caches."""
    rows = []
    sources = []
    for file_found in context.get_files_found():
        relative_path = context.get_relative_path(file_found)
        if not relative_path:
            continue
        sources.append(relative_path)
        try:
            plist = get_plist_file_content(file_found)
        except (OSError, ValueError, TypeError, plistlib.InvalidFileException):
            continue
        if not isinstance(plist, dict):
            continue
        users = _read_users(file_found, plist)
        normalized_path = relative_path.replace("\\", "/")
        source_type = (
            "Ranking Cache"
            if "/ig-ranking-data/" in normalized_path
            else "Shared Bootstrap"
        )
        for user_id, username, full_name in users:
            rows.append(
                (
                    user_id,
                    username,
                    full_name,
                    _owner_id(relative_path),
                    source_type,
                    relative_path,
                )
            )

    headers = ("User ID", "Username", "Full Name", "Owner/Account ID", "Source Type", "Source File")
    return headers, rows, "\n".join(sources)
