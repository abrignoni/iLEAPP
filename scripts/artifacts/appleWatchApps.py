__artifacts_v2__ = {
    "get_appleWatchApps": {
        "name": "Apple Watch Apps",
        "description": "Apps in the list the iPhone keeps for a paired Apple Watch, with the version, the "
                       "companion app and, for App Store apps, the purchase date and account",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per app in the appList of ACXRemoteAppList.plist (named "
                 "com.apple.AppConduit.ACXRemoteAppList.plist on the tested iOS 13.3.1 and 14.3 images, "
                 "where the list is archived inside AppListData), in the AppConduit folder of a folder "
                 "under mobile/Library/DeviceRegistry. That a listed app was installed on the watch, and "
                 "when, is not established by this file: it holds no date for the list, and its "
                 "isLocallyAvailable value was false for every app on all five images. App Name, Version "
                 "(bundleShortVersion), Build (bundleVersion), Companion App Bundle ID "
                 "(companionAppBundleID) and Developer Team ID (teamID) are shown as stored and are "
                 "blank where the stored value is empty. Bundle ID is the appList key. Apps whose bundle "
                 "ID starts with com.apple are listed too. App Purchase Date and Account Apple ID are "
                 "purchaseDate and appleID in the app's storeMetadata, which only the 10 apps without a "
                 "com.apple bundle ID hold on the tested images. App Purchase Date is text ending in Z, "
                 "read as UTC; some values are years before the image, so it is not when the app reached "
                 "the watch. Device Registry ID is the name of the folder under DeviceRegistry that "
                 "holds the list. On all five sample_data images this folder name is the Device ID of an "
                 "Apple Watch in the Apple Watch Registry Devices artifact.",
        "paths": ('*/mobile/Library/DeviceRegistry/*/AppConduit/*ACXRemoteAppList.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "device-watch",
        "sample_data": {
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 53 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 46 rows",
            "iphone11_ios17": "iOS 17.3 | 47 rows",
            "hickman_ios14": "iOS 14.3 | 36 rows",
            "hickman_ios13": "iOS 13.3.1 | 35 rows",
        },
    },
}

from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, get_plist_content, get_plist_file_content, logfunc


def _app_lists(value):
    """Every appList dictionary of a list file. iOS 13 and 14 archive it inside AppListData."""
    if isinstance(value, list):
        for item in value:
            yield from _app_lists(item)
    elif isinstance(value, dict):
        if isinstance(value.get('AppListData'), bytes):
            yield from _app_lists(get_plist_content(value['AppListData']))
        elif isinstance(value.get('appList'), dict):
            yield value['appList']


def _purchase_date(text):
    """The stored ISO 8601 text ending in Z as a UTC time; any other text is returned as stored."""
    try:
        return datetime.strptime(text, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return text or ''


@artifact_processor
def get_appleWatchApps(context):
    data_list = []
    sources = []
    for path in sorted({str(found) for found in context.get_files_found()}):
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        if relative.rpartition('/')[2].startswith('._'):
            continue
        app_lists = list(_app_lists(get_plist_file_content(path)))
        sources.append(path)
        if not app_lists:
            logfunc(f'Apple Watch Apps: no app list in {relative}')
        registry_id = relative.rpartition('/DeviceRegistry/')[2].split('/')[0]
        for apps in app_lists:
            for bundle_id, app in apps.items():
                if not isinstance(app, dict):
                    logfunc(f'Apple Watch Apps: the entry for {bundle_id} is not readable in {relative}')
                    continue
                store = app.get('storeMetadata')
                store = store if isinstance(store, dict) else {}
                data_list.append((
                    app.get('applicationName', ''), bundle_id, app.get('bundleShortVersion', ''),
                    app.get('bundleVersion', ''), app.get('companionAppBundleID', ''),
                    _purchase_date(store.get('purchaseDate')), store.get('appleID', ''), app.get('teamID', ''),
                    registry_id))

    data_headers = ('App Name', 'Bundle ID', 'Version', 'Build', 'Companion App Bundle ID',
                    ('App Purchase Date', 'datetime'), 'Account Apple ID', 'Developer Team ID', 'Device Registry ID')
    return data_headers, data_list, '\n'.join(sources)
