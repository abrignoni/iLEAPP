__artifacts_v2__ = {
    "jamiRegisteredNames": {
        "name": "Jami - Registered Names",
        "description": "Account identifiers and registered names paired in Jami's iOS preferences.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "category": "Messaging",
        "notes": "Each entry in REGISTERED_NAMES_KEY links a local account ID to a name. "
                 "NameService.swift saves the name under the response's account ID on success "
                 "(https://github.com/savoirfairelinux/jami-client-ios/blob/405bb370baf24a07f6e571cfe2542046ccc8851b/"
                 "Ring/Ring/Services/NameService.swift#L240-L246). "
                 "The mapping alone gives no time of registration or account selection. "
                 "Source identified in the Cellebrite CTF 2026 walkthrough, Wilkerson question 16.",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Preferences/com.savoirfairelinux.ring.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | Jami 4.20 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Jami 4.20 | 1 row",
        },
    },
    "jamiLocationSharingPreferences": {
        "name": "Jami - Location Sharing Preferences",
        "description": "The saved location-sharing limit flag and duration in minutes.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "category": "Messaging",
        "notes": "A plist with one of the two preferences produces a row with the other field blank. "
                 "A plist with neither preference produces no row. Both sample images held values "
                 "matching the defaults in jami-client-ios commit 405bb370. When there are no accounts, "
                 "AppDelegate.swift sets each missing preference to its default "
                 "(https://github.com/savoirfairelinux/jami-client-ios/blob/405bb370baf24a07f6e571cfe2542046ccc8851b/"
                 "Ring/Ring/AppDelegate.swift#L272-L287). A stored value alone "
                 "cannot establish that a user chose it. ConversationViewController.swift multiplies "
                 "the saved minutes by 60 when starting a duration-limited share "
                 "(https://github.com/savoirfairelinux/jami-client-ios/blob/405bb370baf24a07f6e571cfe2542046ccc8851b/"
                 "Ring/Ring/Features/Conversations/Conversation/ConversationViewController.swift#L516-L523). "
                 "Evidence of an actual "
                 "sharing session must come from another source. See also the Cellebrite CTF 2026 "
                 "walkthrough, Wilkerson question 16.",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Preferences/com.savoirfairelinux.ring.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | Jami 4.20 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Jami 4.20 | 1 row",
        },
    },
}

from pathlib import Path

from scripts.ilapfuncs import artifact_processor, get_plist_file_content, logfunc


def _preferences(context):
    for file_found in context.get_files_found():
        path = Path(file_found)
        source = context.get_relative_path(str(path))
        # Single-file input keeps only the matched plist's basename. When a
        # container path is available, exclude nested copies of the preferences.
        if source != path.name and path.parts[-8:-4] != ('mobile', 'Containers', 'Data', 'Application'):
            continue
        prefs = get_plist_file_content(str(path))
        if not isinstance(prefs, dict):
            logfunc(f"Expected a Jami preferences dictionary in {source}")
            prefs = {}
        yield str(path), source, prefs


@artifact_processor
def jamiRegisteredNames(context):
    sources = []
    rows = []
    for path, source, prefs in _preferences(context):
        sources.append(path)
        names = prefs.get('REGISTERED_NAMES_KEY', {})
        if not isinstance(names, dict):
            logfunc(f"Expected a Jami registered-name dictionary in {source}")
            continue
        for account_id, name in names.items():
            if isinstance(name, str):
                rows.append((account_id, name, source))
            else:
                logfunc(f"Skipped a non-text Jami registered name in {source}")
    return ('Local Account ID', 'Registered Name', 'Source File'), rows, '\n'.join(sources)


@artifact_processor
def jamiLocationSharingPreferences(context):
    sources = []
    rows = []
    for path, source, prefs in _preferences(context):
        sources.append(path)
        limit = prefs.get('LIMIT_LOCATION_SHARING_DURATION_KEY')
        duration = prefs.get('LOCATION_SHARING_DURATION_KEY')
        if limit is None and duration is None:
            continue
        if isinstance(limit, bool):
            limit = 'Yes' if limit else 'No'
        rows.append((limit, duration, source))
    return ('Limit Enabled', ('Duration (Minutes)', 'number'), 'Source File'), rows, '\n'.join(sources)
