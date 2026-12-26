"""Instagram and Threads users stored in ranking and bootstrap caches."""

__artifacts_v2__ = {
    "instagram_cached_users": {
        "name": "Instagram - Cached Users",
        "description": (
            "Instagram and Threads account records stored in ranking entity caches and shared "
            "bootstrap plists. Cache entries may be synchronized from platform services and can "
            "change when cache data is refreshed."
        ),
        "author": "Bibiing",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Social Media",
        "notes": (
            "Cache contents can be volatile. App (bundle ID) is read from each container's "
            ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier) or, "
            "for iTunes backups, from a non-UUID container folder name; inside "
            "group.com.burbn.instagram, rows from a barcelona subfolder are labeled "
            "Shared Bootstrap (Threads, barcelona) in Source Type. "
            "Folder ID holds the numeric directory name immediately preceding ig-ranking-data "
            "or user_bootstrap and is not verified as an account ID; Folder ID held one value "
            "across all 26 rows on the tested image because only one cache directory held "
            "user entries (the Threads bootstrap plist held 0 users). Duplicate users across "
            "files are intentionally retained."
        ),
        "paths": (
            "*/Containers/Data/Application/*/Library/Caches/*/ig-ranking-data/"
            "ig-ranking-data-ig-ranking-entity-ids-to-entities-and-additional-user-info.plist",
            "*/Containers/Shared/AppGroup/*/*/user_bootstrap/shared_bootstraps.plist",
            "*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
            "*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist",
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

import posixpath
import re

from scripts.ilapfuncs import artifact_processor, get_plist_file_content

_MCM_PLIST = ".com.apple.mobile_container_manager.metadata.plist"
_CONTAINER_RE = re.compile(
    r"^(.*?/containers/(?:data/application|shared/appgroup)/([^/]+))/",
    re.IGNORECASE,
)
_UUID_RE = re.compile(
    r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
)


def _walk(value):
    """Yield every dictionary inside a decoded plist structure."""
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from _walk(child)


def _users(plist):
    """Return distinct (pk, username, full_name) tuples from a decoded plist."""
    seen = set()
    for candidate in _walk(plist):
        user_data = candidate.get("NSDictionary<NSString *, id>*userDict")
        if not isinstance(user_data, dict):
            user_data = candidate
        pk = user_data.get("pk", candidate.get("pk"))
        username = user_data.get("userName", user_data.get("username"))
        if pk is None or not username or isinstance(username, (dict, list)):
            continue
        pk, username = str(pk), str(username)
        full_name = str(user_data.get("fullName", user_data.get("full_name")) or "")
        key = (pk, username, full_name)
        if key in seen:
            continue
        seen.add(key)
        yield pk, username, full_name


def _folder_id(path):
    """Return the directory name immediately before ig-ranking-data or user_bootstrap."""
    normalized = path.replace("\\", "/")
    for marker in ("/ig-ranking-data/", "/user_bootstrap/"):
        if marker in normalized:
            return normalized.split(marker, 1)[0].rsplit("/", 1)[-1]
    return ""


def _container_info(relative_path):
    """Return (container_key, container_folder_name) for a container-relative path."""
    normalized = "/" + relative_path.replace("\\", "/").lstrip("/")
    match = _CONTAINER_RE.match(normalized)
    if not match:
        return None, ""
    return match.group(1).lower(), match.group(2)


def _source_type(normalized_path):
    """Classify a cache plist by its path segment."""
    if "/ig-ranking-data/" in normalized_path:
        return "Ranking Cache"
    if "/barcelona/" in normalized_path.lower():
        return "Shared Bootstrap (Threads, barcelona)"
    return "Shared Bootstrap"


@artifact_processor
def instagram_cached_users(context):
    """Parse Instagram and Threads ranking and shared bootstrap user caches."""
    metadata_paths = {}
    cache_files = []
    for file_found in sorted(context.get_files_found(), key=str):
        relative_path = context.get_relative_path(str(file_found))
        if not relative_path:
            continue
        container_key, container_name = _container_info(relative_path)
        name = posixpath.basename(relative_path.replace("\\", "/"))
        if name == _MCM_PLIST:
            if container_key:
                metadata_paths[container_key] = file_found
        else:
            cache_files.append((file_found, relative_path, container_key, container_name))

    bundles = {}
    for container_key in {item[2] for item in cache_files if item[2]}:
        meta_file = metadata_paths.get(container_key)
        if not meta_file:
            continue
        content = get_plist_file_content(meta_file)
        if isinstance(content, dict) and isinstance(content.get("MCMMetadataIdentifier"), str):
            bundles[container_key] = content["MCMMetadataIdentifier"]

    rows = []
    sources = []
    for file_found, relative_path, container_key, container_name in cache_files:
        sources.append(relative_path)
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue
        app_id = bundles.get(container_key, "")
        if not app_id and container_name and not _UUID_RE.fullmatch(container_name):
            app_id = container_name
        normalized_path = relative_path.replace("\\", "/")
        source_type = _source_type(normalized_path)
        folder_id = _folder_id(relative_path)
        for user_id, username, full_name in _users(plist):
            rows.append((user_id, username, full_name, folder_id, app_id, source_type))

    headers = ("User ID", "Username", "Full Name", "Folder ID", "App (bundle ID)", "Source Type")
    return headers, rows, "\n".join(sources)
