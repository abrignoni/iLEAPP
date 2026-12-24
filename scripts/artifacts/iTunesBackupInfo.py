""" See artifact description below """

__artifacts_v2__ = {
    "itunes_backup_info": {
        "name": "iTunes Backup Information",
        "description": "Extract information from the Info.plist file of an iTunes backup",
        "author": "@AlexisBrignoni - @johannplw, Claude",
        "creation_date": "2023-10-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Lists the top-level Info.plist values stored as text, whole numbers, true or "
                 "false, or dates. Entries stored as lists, dictionaries or binary data, such as "
                 "Applications, Installed Applications and iTunes Files, are not shown. The apps "
                 "are in iTunes Backup - Installed Applications. Last Backup Date is a plist "
                 "date, which is in UTC. It is shown here without a zone.",
        "sample_data": {
            "hickman_ios13_itunes_backup": "iOS 13.3.1 | 18 rows",
            "hickman_ios14_itunes_backup": "iOS 14.3 | 18 rows",
        },
        "paths": ("info.plist",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "refresh"
    },
    "itunes_backup_installed_applications": {
        "name": "iTunes Backup - Installed Applications",
        "description": "Extract information about installed applications from the "
                       "Info.plist file of an iTunes backup. The AppleID (as stored) column "
                       "is the AppleID value of the app's download information as "
                       "stored, and the storeCohort Date (decoded) is the ten characters after "
                       "date= read as Unix seconds.",
        "author": "@johannplw, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2023-10-11",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": ("storeCohort Date is shown as a UTC calendar day and its time of day is dropped. Purchase"
                 " Date is the purchaseDate under com.apple.iTunesStore.downloadInfo in the app's "
                 "iTunesMetadata, and Release Date is the top-level releaseDate. In the two corpus backups"
                 " checked (hickman_ios13_itunes_backup and hickman_ios14_itunes_backup) both are stored "
                 "as ISO 8601 text ending in Z, which is read as UTC; a plist date is also read as UTC. A "
                 "value that carries no offset, or that does not parse as a date, is left blank. What "
                 "event each of the three dates marks is not established, so none should be read as the "
                 "install date. Those two backups are of the same device, 313 days apart, and 32 apps are "
                 "in both. On all 32 the three dates are the same in both backups, while Version differs "
                 "and Purchased Redownload goes from False to True. So Release Date should not be read as "
                 "the date of the listed Version. Side Loaded Device Based VPP is the stored "
                 "sideLoadedDeviceBasedVPP value. Its meaning is not established, and False does not show "
                 "where an app came from. Rows come from the Applications dictionary. If that dictionary "
                 "or the Installed Applications list is missing or empty, there are no rows. When both are"
                 " present and the list is longer, an app found in only one of the two is listed with its "
                 "Bundle ID alone. Otherwise an app that is only in the list is not shown, and neither is "
                 "an app that has no iTunesMetadata. An app in both that has no iTunesMetadata is never "
                 "shown. So a missing app was not necessarily absent from the device. In both backups the "
                 "list and the dictionary hold the same apps and every app has iTunesMetadata."),
        "sample_data": {
            "hickman_ios13_itunes_backup": "iOS 13.3.1 | 38 rows",
            "hickman_ios14_itunes_backup": "iOS 14.3 | 42 rows",
        },
        "paths": ("info.plist",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "package"
    }
}


import datetime
import os
import plistlib
from scripts.ilapfuncs import artifact_processor, get_plist_file_content, \
    check_in_embedded_media, convert_plist_date_to_utc, device_info, logfunc, iOS


def _backup_info_plist(context):
    """Return the path to read the backup's Info.plist from, and the path to record.

    The runner hands these artifacts the Info.plist at the root of the backup folder,
    which the seeker never stages, so the path it gives is the backup's location on the
    examiner's machine. The file is recorded by where it sits in the backup: at its root.
    """
    data_source = context.get_source_file_path('Info.plist')
    return data_source, os.path.basename(data_source)


@artifact_processor
def itunes_backup_info(context):
    """ See artifact description """
    data_source, recorded_source = _backup_info_plist(context)
    data_list = []
    installed_apps = None
    apps = None

    pl = get_plist_file_content(data_source)
    for key, val in pl.items():
        if isinstance(val, str) or isinstance(val, int) or isinstance(val, datetime.datetime):
            data_list.append((key, val))
            if key == ('Product Version'):
                iOS.set_version(val)
                context.set_installed_os_version(val)
                logfunc(f"iOS version: {val}")
        elif key == "Applications":
            apps = val
        elif key == "Installed Applications":
            installed_apps = set(val)

    if not installed_apps and apps:
        data_list.append(("Installed Applications", ', '.join(installed_apps)))

    # Device details
    keys = [data[0] for data in data_list]
    dev_info = ('Product Name', 'Product Type', 'Device Name', 'Product Version',
                'Build Version', 'Serial Number', 'MEID', 'IMEI', 'IMEI 2', 'ICCID',
                'Phone Number', 'Unique Identifier', 'Last Backup Date')
    for info in dev_info:
        if info in keys:
            index = keys.index(info)
            info_key = data_list[index][0]
            value_key = data_list[index][1]
            device_info("iTunes Backup Information", info_key, value_key, recorded_source)

    data_headers = ('Property', 'Property Value')
    return data_headers, data_list, recorded_source


def _metadata_date(value):
    """UTC datetime for an iTunesMetadata purchaseDate or releaseDate, or '' when no instant is stated.

    Both are ISO 8601 text ending in Z in the two corpus backups checked. purchaseDate was a
    plist <date>, which plistlib loads as a datetime, in the backup reported in #1950. Slicing the
    datetime as text raised TypeError and stopped the artifact.
    """
    if isinstance(value, datetime.datetime):
        return convert_plist_date_to_utc(value)  # a plist <date> is UTC
    try:
        parsed = datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return ''
    return parsed.astimezone(datetime.timezone.utc) if parsed.tzinfo else ''


@artifact_processor
def itunes_backup_installed_applications(context):
    """ See artifact description """
    data_source, recorded_source = _backup_info_plist(context)
    data_list = []
    installed_apps = None
    apps = None

    pl = get_plist_file_content(data_source)
    for key, val in pl.items():
        if key == "Applications":
            apps = val
        if key == "Installed Applications":
            installed_apps = set(val)

    if installed_apps and apps:
        apps_bundle_ids = set(apps)
        if len(installed_apps) > len(apps_bundle_ids):
            installed_apps = installed_apps.symmetric_difference(apps_bundle_ids)
            for installed_app in installed_apps:
                apps[installed_app] = {'info_plist_bundle_id': installed_app}
        for bundle_id, app_data in apps.items():
            install_date = ''
            apple_id = ''
            purchase_date = ''
            if 'iTunesMetadata' in app_data.keys():
                itunes_metadata = plistlib.loads(app_data['iTunesMetadata'])
                item_name = itunes_metadata.get('itemName', '')
                artist_name = itunes_metadata.get('artistName', '')
                version = itunes_metadata.get('bundleShortVersionString', '')
                genre = itunes_metadata.get('genre', '')
                store_cohort = itunes_metadata.get('storeCohort', '')
                if 'date=' in store_cohort:
                    date_start = store_cohort.find('date=') + 5
                    unix_install_timestamp = store_cohort[date_start:date_start + 10]
                    install_date = datetime.datetime.fromtimestamp(
                        int(unix_install_timestamp), datetime.timezone.utc).strftime('%Y-%m-%d')
                download_info = itunes_metadata.get('com.apple.iTunesStore.downloadInfo', '')
                if download_info:
                    account_info = download_info.get('accountInfo', '')
                    if account_info:
                        apple_id = account_info.get('AppleID')
                    purchase_date = _metadata_date(download_info.get('purchaseDate'))
                release_date = _metadata_date(itunes_metadata.get('releaseDate'))
                source_app = itunes_metadata.get('sourceApp', '')
                auto_download = itunes_metadata.get('is-auto-download', '')
                purchased_redownload = itunes_metadata.get('is-purchased-redownload', '')
                factory_install = itunes_metadata.get('isFactoryInstall', '')
                side_loaded = itunes_metadata.get('sideLoadedDeviceBasedVPP', '')
                game_center_enabled = itunes_metadata.get('gameCenterEnabled', '')
                game_center_ever_enabled = itunes_metadata.get('gameCenterEverEnabled', '')
                messages_extension = itunes_metadata.get('hasMessagesExtension', '')
                icon = app_data.get('PlaceholderIcon', '')
                if icon:
                    icon_item = check_in_embedded_media(recorded_source, icon, item_name)
                else:
                    icon_item = ''

                data_list.append((bundle_id, icon_item, item_name, artist_name,
                                  version, genre, install_date, apple_id, purchase_date,
                                  release_date, source_app, auto_download, purchased_redownload,
                                  factory_install, side_loaded, game_center_enabled,
                                  game_center_ever_enabled, messages_extension))
            elif 'info_plist_bundle_id' in app_data.keys():
                app_info = (bundle_id, )
                app_info += ('',) * 17
                data_list.append(app_info)

    data_headers = (('storeCohort Date (decoded)', 'date'),
                    ('Purchase Date', 'datetime'), ('Release Date', 'datetime'),
                    'Bundle ID', ('App Icon', 'media', 'width: 60px;'), 'Item Name',
                    'Artist Name', 'Version', 'Genre', 'AppleID (as stored)',
                    'Source App', 'Auto Download', 'Purchased Redownload', 'Factory Install',
                    'Side Loaded Device Based VPP', 'Game Center Enabled',
                    'Game Center Ever Enabled', 'Messages Extension')
    data_list = [tuple(row[i] for i in (6, 8, 9, 0, 1, 2, 3, 4, 5, 7, 10, 11, 12,
                                       13, 14, 15, 16, 17)) for row in data_list]

    return data_headers, data_list, recorded_source
