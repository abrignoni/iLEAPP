''' applicationStateDB.py - artifact plugin for applicationState.db

This artifact plugin analyses applicationState.db files. The original plugin by
Alexis Brignoni had basic support for applicationState.db files by extracting
bundleIdentifier, bundlePath and sandboxPath. This new version includes a
refactored version of the original plugin and adds support for
XBApplicationSnapshotManifest BLOBs in applicationState.db records.

SplashBoard names the two persisted timestamp properties creationDate and
lastUsedDate. Runtime-derived SplashBoard headers expose both properties but do
not document their forensic meaning. Where source file timestamps were available
in the tested iOS 18 and iOS 26 extractions, creationDate agreed with the
corresponding snapshot file's UTC modified time to the precision available in
the extraction ZIP. In contrast, lastUsedDate is sparse and may be updated well
after creationDate. Neither field by itself proves that the application was
active in the foreground or that the user viewed the image contents at that
time.

The XBApplicationSnapshotManifest BLOBs in applicationState.db are
related to .ktx files, for which support is also already available in iLEAPP in
the appSnapshots.py artifact script. However, in absence of .ktx files (i.e.
with a Logical dump), parsing the relevant timestamps from applicationState.db
can still be beneficial. Thus this additional artifact plugin.

Related work:

    https://abrignoni.blogspot.com/2019/09/ios-snapshots-triage-parser-working.html
    https://gforce4n6.blogspot.com/2019/09/a-quick-look-into-ios-snapshots.html
    https://github.com/nst/iOS-Runtime-Headers/blob/fbb634c78269b0169efdead80955ba64eaaa2f21/PrivateFrameworks/SplashBoard.framework/XBApplicationSnapshot.h
    https://developer.apple.com/documentation/uikit/preparing-your-ui-to-run-in-the-background
'''


__artifacts_v2__ = {
    "get_installed_apps": {
        "name": "Application State",
        "description": "Bundle identifier, bundle path and sandbox path from each compatibilityInfo record in applicationState.db",
        "author": "@AlexisBrignoni - @mxkrt",
        "creation_date": "2025-08-27",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "The bundle identifier is read from each application identifier's compatibilityInfo blob, "
                 "so an application identifier whose compatibilityInfo is absent, or is an archive that does "
                 "not deserialize, is logged and left out of this table; no blob failed to deserialize on the 15 tested images, so that path is not exercised. Absence of a bundle identifier here "
                 "therefore means the mapping this parser needs was not available in applicationState.db. It "
                 "is not evidence that the application was never installed, and other sources such as the "
                 "Mobile Installation logs may still carry its install and uninstall history. Bundle Path is "
                 "the compatibilityInfo bundlePath value; the separate bundleContainerPath value is not "
                 "read.",
        "paths": ('*/mobile/Library/FrontBoard/applicationState.db*'),
        "output_types": ["html","tsv","lava"],
        "artifact_icon": "package",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 109 rows",
            "dexter_ios18": "iOS 18.3.2 | 190 rows",
            "felix_ios17": "iOS 17.6.1 | 158 rows",
            "fsfull002_ios17": "iOS 17.1 | 78 rows",
            "hc_ios18_7": "iOS 18.7.8 | 145 rows",
            "iphone11_ios17": "iOS 17.3 | 144 rows",
            "iphone12_ios18": "iOS 18.7 | 187 rows",
            "iphone14plus_ios18": "iOS 18.0 | 156 rows",
            "otto_ios17": "iOS 17.5.1 | 168 rows",
            "abe_ios16": "iOS 16.5 | 99 rows",
            "felix23_ios16": "iOS 16.5 | 92 rows",
            "hickman_ios13": "iOS 13.3.1 | 87 rows",
            "hickman_ios14": "iOS 14.3 | 102 rows",
            "jess_ios15": "iOS 15.0.2 | 84 rows",
            "magnet_ios16": "iOS 16.1.1 | 120 rows",
        }
    },
    "get_snapshot_creationDate": {
        "name": "Application Snapshot",
        "description": "Extract XBApplicationSnapshotManifest records from applicationState.db, "
                       "using the stored creationDate as the primary timestamp. The value is the "
                       "creationDate property of SplashBoard's snapshot object; no source "
                       "consulted here describes the event that sets it. It does not by itself prove foreground "
                       "application use or that the user viewed the image contents.",
        "author": "@mxkrt - @AlexisBrignoni",
        "creation_date": "2025-08-04",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per snapshot in each snapshot group's list of each application's XBApplicationSnapshotManifest. A snapshot can hold variant snapshots under its variants key. A variant that is also in the group's list (every variant on the 14 tested images from iOS 13.3.1 to 18.7.8) is reported once, as that list entry, with Variant Of naming its parent snapshot's identifier; a variant not in the list (all 82 on the iOS 12.4 image) gets a row of its own with its stored identifier, relative path and dates. Variant Of was filled on 1,309 of 7,295 rows in the creation date artifact on the 15 tested images. Bundle ID is the bundleIdentifier from the application's compatibilityInfo; where "
                 "that blob is absent or does not deserialize, the application identifier from "
                 "application_identifier_tab is shown instead. Snapshot Index (position) is not stored: it "
                 "is the snapshot's position in its group's list as read; a variant row of its own carries its parent's position. The dates are NSDate values (seconds since 2001-01-01 00:00:00 UTC) shown in UTC. Expiration Date was set on 2 of 7,295 rows on the tested images, both on abe_ios16. The snapshot properties compatibilityMode, "
                 "classicMode, userInterfaceStyle, statusBarSettings, contentFrame, customSafeAreaInsets, "
                 "scheme and extendedData are not reported. SplashBoard runtime headers expose creationDate "
                 "and lastUsedDate properties on XBApplicationSnapshot. Apple documents that UIKit creates "
                 "app-switcher snapshots after a scene enters the background and that applications may hide "
                 "sensitive content before capture. Sources: "
                 "https://github.com/nst/iOS-Runtime-Headers/blob/fbb634c78269b0169efdead80955ba64eaaa2f21/PrivateFrameworks/SplashBoard.framework/XBApplicationSnapshot.h "
                 "; "
                 "https://developer.apple.com/documentation/uikit/preparing-your-ui-to-run-in-the-background",
        "paths": ('*/mobile/Library/FrontBoard/applicationState.db*'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 339 rows",
            "dexter_ios18": "iOS 18.3.2 | 733 rows",
            "felix_ios17": "iOS 17.6.1 | 323 rows",
            "fsfull002_ios17": "iOS 17.1 | 240 rows",
            "hc_ios18_7": "iOS 18.7.8 | 362 rows",
            "iphone11_ios17": "iOS 17.3 | 658 rows",
            "iphone12_ios18": "iOS 18.7 | 621 rows",
            "iphone14plus_ios18": "iOS 18.0 | 536 rows",
            "otto_ios17": "iOS 17.5.1 | 747 rows",
            "abe_ios16": "iOS 16.5 | 625 rows",
            "felix23_ios16": "iOS 16.5 | 484 rows",
            "hickman_ios13": "iOS 13.3.1 | 353 rows",
            "hickman_ios14": "iOS 14.3 | 497 rows",
            "jess_ios15": "iOS 15.0.2 | 290 rows",
            "magnet_ios16": "iOS 16.1.1 | 487 rows",
        }
    },
    "get_snapshot_lastUsedDate": {
        "name": "Application Snapshot lastUsedDate",
        "description": "Extract XBApplicationSnapshotManifest records with a lastUsedDate from "
                       "applicationState.db. The property belongs to SplashBoard's snapshot "
                       "object; no source consulted here describes the event that updates it. A "
                       "record whose lastUsedDate is a null reference is left out. The value must not be "
                       "treated as proof that the application was in the foreground or that the "
                       "user viewed the image contents at that time.",
        "author": "@mxkrt - @AlexisBrignoni",
        "creation_date": "2025-08-04",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per snapshot in each snapshot group's list of each application's XBApplicationSnapshotManifest. A snapshot can hold variant snapshots under its variants key. A variant that is also in the group's list (every variant on the 14 tested images from iOS 13.3.1 to 18.7.8) is reported once, as that list entry, with Variant Of naming its parent snapshot's identifier; a variant not in the list (all 82 on the iOS 12.4 image) gets a row of its own with its stored identifier, relative path and dates. Variant Of was filled on 1,309 of 7,295 rows in the creation date artifact on the 15 tested images; in this artifact it was filled on 209 of 833 rows, on 10 of the 15 images. Bundle ID is the bundleIdentifier from the application's compatibilityInfo; where "
                 "that blob is absent or does not deserialize, the application identifier from "
                 "application_identifier_tab is shown instead. Snapshot Index (position) is not stored: it "
                 "is the snapshot's position in its group's list as read; a variant row of its own carries its parent's position. The dates are NSDate values (seconds since 2001-01-01 00:00:00 UTC) shown in UTC. Expiration Date was set on 0 of 833 rows in this artifact, and on 2 of 7,295 rows in the creation date artifact (both on abe_ios16). The snapshot properties compatibilityMode, "
                 "classicMode, userInterfaceStyle, statusBarSettings, contentFrame, customSafeAreaInsets, "
                 "scheme and extendedData are not reported. The property name is sourced from the "
                 "runtime-derived SplashBoard header; no source consulted here describes the event that "
                 "updates it. Corroborate with independent device-usage artifacts. Source: "
                 "https://github.com/nst/iOS-Runtime-Headers/blob/fbb634c78269b0169efdead80955ba64eaaa2f21/PrivateFrameworks/SplashBoard.framework/XBApplicationSnapshot.h",
        "paths": ('*/mobile/Library/FrontBoard/applicationState.db*'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 64 rows",
            "dexter_ios18": "iOS 18.3.2 | 76 rows",
            "felix_ios17": "iOS 17.6.1 | 19 rows",
            "fsfull002_ios17": "iOS 17.1 | 23 rows",
            "hc_ios18_7": "iOS 18.7.8 | 31 rows",
            "iphone11_ios17": "iOS 17.3 | 120 rows",
            "iphone12_ios18": "iOS 18.7 | 85 rows",
            "iphone14plus_ios18": "iOS 18.0 | 24 rows",
            "otto_ios17": "iOS 17.5.1 | 78 rows",
            "abe_ios16": "iOS 16.5 | 61 rows",
            "felix23_ios16": "iOS 16.5 | 20 rows",
            "hickman_ios13": "iOS 13.3.1 | 59 rows",
            "hickman_ios14": "iOS 14.3 | 87 rows",
            "jess_ios15": "iOS 15.0.2 | 28 rows",
            "magnet_ios16": "iOS 16.1.1 | 58 rows",
        }
    }
}

import io
import nska_deserialize as nd
import plistlib
from collections import namedtuple as _nt

from scripts.ilapfuncs import open_sqlite_db_readonly, artifact_processor, \
    logfunc, get_file_path


# simply get all (application, key, value) entries, post-process in code
_query = '''SELECT application_identifier_tab.application_identifier,
                    key_tab.key,
                    kvs.value
             FROM kvs LEFT JOIN application_identifier_tab
             ON application_identifier_tab.id = kvs.application_identifier
             LEFT JOIN key_tab ON kvs.key = key_tab.id
             ORDER BY application_identifier_tab.id, kvs.rowid, application_identifier_tab.rowid, key_tab.rowid
          '''


# namedtuple to represent the common fields from a snapshot
_snapshot = _nt('snapshot', 'creationDate lastUsedDate expirationDate '
                            'bundleID snapshot_group snapshot_index '
                            'variantOf variantID '
                            'launchInterfaceIdentifier relativePath '
                            'groupID imageScale fullScreen name '
                            'interfaceOrientation fileLocation '
                            'backgroundStyle identifier referenceSize '
                            'contentType imageOpaque requiredOSVersion')

# display headers for the snapshot analysis results
_snapshot_headers = (('Creation Date', 'datetime'), ('Snapshot lastUsedDate (as stored)', 'datetime'),
                     ('Expiration Date', 'datetime'), 'Bundle ID', 'Snapshot Group',
                     'Snapshot Index (position)', 'Variant Of', 'Variant ID',
                     'Launch Interface Identifier', 'Relative Path',
                     'Group ID', 'Image Scale', 'Fullscreen', 'Name',
                     'Interface Orientation', 'File Location',
                     'Background Style', 'Identifier', 'Reference Size',
                     'Content Type', 'Image Opaque', 'Required OS Version')


@artifact_processor
def get_installed_apps(context):
    ''' get bundle container path and sandbox data path for installed applications '''

    # this is a refactored version of the original applicationstate.py module
    files_found = context.get_files_found()
    file_found = get_file_path(files_found, 'applicationState.db')

    # get the records grouped by application identifier
    applications = _do_query(file_found)
    if applications is None:
        return (), [], file_found

    data_headers = ('Bundle ID','Bundle Path','Sandbox Path')
    data_list = []
    # iterate over the applications and collect results
    for appid, keyvals in applications.items():
        compat_info =  keyvals.get('compatibilityInfo')
        compat_info = _parse_blob(appid, 'compatibilityInfo', compat_info)
        if compat_info is None:
            logfunc(f"NOTE: application {appid} has no compatibilityInfo")
            continue
        else:
            bundleID = compat_info.get('bundleIdentifier', '')
            bundlePath = compat_info.get('bundlePath', '')
            sandboxPath = compat_info.get('sandboxPath', '')
            data_list.append((bundleID, bundlePath, sandboxPath))
    return data_headers, data_list, file_found


@artifact_processor
def get_snapshot_creationDate(context):
    ''' main artifact processor, parses XBApplicationSnapshotManifest snapshots '''

    files_found = context.get_files_found()
    file_found = get_file_path(files_found, 'applicationState.db')

    data_list = _get_snapshots(file_found)
    return _snapshot_headers, data_list, file_found


@artifact_processor
def get_snapshot_lastUsedDate(context):
    ''' add the lastUsedDate for each snapshot to the timeline '''

    files_found = context.get_files_found()
    file_found = get_file_path(files_found, 'applicationState.db')

    data_list = _get_snapshots(file_found)
    new_data_list = []
    for entry in data_list:
        if entry.lastUsedDate == '':
            continue
        # swap lastUsedDate and creationDate columns,
        # keeping other fields in the same place
        new_entry = [entry.lastUsedDate]
        for fld in _snapshot._fields:
            if fld == 'lastUsedDate':
                new_entry.append(entry.creationDate)
            elif fld == 'creationDate':
                continue
            else:
                new_entry.append(getattr(entry, fld))
        new_data_list.append(new_entry)

    # swap Snapshot lastUsedDate and Creation Date in headers as well
    names = [hdr[0] if isinstance(hdr, tuple) else hdr for hdr in _snapshot_headers]
    last_idx = names.index('Snapshot lastUsedDate (as stored)')
    new_headers = [hdr for hdr, name in zip(_snapshot_headers[1:], names[1:]) if name != 'Snapshot lastUsedDate (as stored)']
    new_headers.insert(0, ('Snapshot lastUsedDate (as stored)', 'datetime'))
    new_headers.insert(last_idx, ('Creation Date', 'datetime'))

    return new_headers, new_data_list, file_found


def _do_query(file_found):
    ''' perform the query and return all records grouped by application '''

    # perform the query
    db = open_sqlite_db_readonly(file_found)
    cursor = db.cursor()
    cursor.execute(_query)
    all_rows = cursor.fetchall()
    db.close()

    # abort if we have no records
    if len(all_rows) == 0:
        #logfunc('No Application State data available')
        return {}

    # group results by application identifier
    applications = _group_records(all_rows)
    return applications


def _get_snapshots(file_found):
    ''' process the snapshot entries in XBApplicationSnapshotManifest records
    '''

    # get the records grouped by application
    applications = _do_query(file_found)
    if applications is None:
        return []

    # collect results in list
    snapshot_list = []

    # iterate over the applications and collect results
    for appid, keyvals in applications.items():

        # check if we have XBApplicationSnapshotManifest that we can parse
        snap_info = keyvals.get('XBApplicationSnapshotManifest')
        snap_info = _parse_blob(appid, 'XBApplicationSnapshotManifest', snap_info)
        if snap_info is None:
            continue

        # get compatibilityInfo blob so we can extract the BundleID
        compat_info =  keyvals.get('compatibilityInfo')
        compat_info = _parse_blob(appid, 'compatibilityInfo', compat_info)
        if compat_info is None:
            # in this case, simply use application identifier as bundleID
            logfunc(f"NOTE: application {appid} has no compatibilityInfo")
            bundleID = appid
        else:
            bundleID = compat_info.get('bundleIdentifier', '')

        # check if we have the correct version (proceed anyway if not)
        version = snap_info.get('version')
        if version != 3:
            logfunc(f"NOTE: plugin was developed for BLOB version 3, encountered {version}")

        # we apparently can have multiple "XBApplicationSnapshotGroup" entries
        snapshot_groups = snap_info.get('snapshots')
        for snapshot_group, metadata in snapshot_groups.items():
            identifier = metadata.get('identifier')
            if snapshot_group != identifier:
                # we expect identifier and snapshot_group to be equal
                logfunc("WARNING: assumption broken on identifier field")

            # get the snapshots
            snapshots = metadata.get('snapshots')
            if snapshots is None:
                # no snapshots are stored for this app, skip
                continue

            # if we get here, we have snapshots, get the required metadata.
            # A snapshot can hold variant snapshots, keyed by variantID. On iOS 13 and later
            # each variant is also an entry of the group's list, so it is reported once, as
            # that entry, with Variant Of naming its parent; a variant not in the list (iOS 12)
            # gets a row of its own carrying the parent's position.
            listed = {s.get('identifier') for s in snapshots if isinstance(s, dict)}
            parent_of, extra = {}, []
            for idx, snapshot in enumerate(snapshots):
                if not isinstance(snapshot, dict):
                    continue
                variants = snapshot.get('variants')
                if not isinstance(variants, dict):
                    continue
                for variant in variants.values():
                    if not isinstance(variant, dict) or \
                            variant.get('identifier') == snapshot.get('identifier'):
                        continue
                    if variant.get('identifier') in listed:
                        parent_of.setdefault(variant.get('identifier'), snapshot.get('identifier'))
                    else:
                        extra.append(_snapshot_entry(variant, bundleID, snapshot_group, idx,
                                                     snapshot.get('identifier')))
            for idx, snapshot in enumerate(snapshots):
                if isinstance(snapshot, dict):
                    snapshot_list.append(_snapshot_entry(snapshot, bundleID, snapshot_group, idx,
                                                         parent_of.get(snapshot.get('identifier'), '')))
            snapshot_list.extend(extra)
    return snapshot_list


def _snapshot_entry(snapshot, bundleID, snapshot_group, idx, variant_of):
    ''' one row for a snapshot or a variant snapshot '''
    derived = {'bundleID': bundleID, 'snapshot_group': snapshot_group,
               'snapshot_index': idx, 'variantOf': variant_of}
    return _snapshot(*[derived[fld] if fld in derived else snapshot.get(fld)
                       for fld in _snapshot._fields])


def _group_records(all_rows):
    ''' group the records by application, checking for duplicate keys '''

    applications = {}
    for appid, key, value in all_rows:
        if appid in applications:
            if key in applications[appid]:
                # this should not actually happen!
                logfunc(f"Warning: ignored duplicate key {key} in applicationState.db for app {appid}")
                continue
            applications[appid][key] = value
        else:
            applications[appid] = {key:value}
    return applications


def _parse_blob(appid, key, blob):
    ''' parse the blob, based on code in original applicationstate.py '''

    if blob is None:
        return

    plist_file_object = io.BytesIO(blob)
    if blob.find(b'NSKeyedArchiver') == -1:
        plist = plistlib.load(plist_file_object)
    else:
        try:
            plist = nd.deserialize_plist(plist_file_object)
        except (nd.DeserializeError, nd.biplist.NotBinaryPlistException, nd.biplist.InvalidPlistException,
                nd.plistlib.InvalidFileException, nd.ccl_bplist.BplistError, ValueError, TypeError, OSError, OverflowError) as ex:
            logfunc(f'WARNING: Failed to read blob {key} for application {appid}, error was:' + str(ex))
            return

    if not isinstance(plist, dict):
        logfunc(f'WARNING: unexpected type for blob {key} for application {appid} :' +str(type(plist)))
    else:
        return plist
