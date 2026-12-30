#!/usr/bin/env python3
"""Focused parser tests for the iOS databases requested in July 2026."""

import json
import plistlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from leapp_functions.app.artifact_result import ArtifactResult

from scripts.artifacts.appleAccountDeviceList import appleAccountDeletedDeviceList, \
    appleAccountDeviceList
from scripts.artifacts.keyboard import keyboardVulgarWordUsage
from scripts.artifacts.locationdCacheEncryptedB import locationdCellLocations, \
    locationdWifiHarvest, locationdWifiLocations, locationdWifiTiles
from scripts.artifacts.personalizationPortrait import personalizationPortraitLocations
from scripts.artifacts.powerlog import powerlogApplicationRuntime
from scripts.artifacts.recents import appleRecents
from scripts.artifacts.safariCache import safariCache
from scripts.artifacts.safariTabs import safariTabsDatabase
from scripts.artifacts.storeSystem import storeSystemAppInstalls, storeSystemAppPackages, \
    storeSystemAppUpdates
from scripts.artifacts.threeBars import threeBarsAccessPoints, threeBarsNetworks, \
    threeBarsTiles
from scripts.artifacts.wifiAnalytics import wifiAnalyticsGeotags


class _Context:
    def __init__(self, path):
        self.path = str(path)

    def get_files_found(self):
        return [self.path]

    def get_relative_path(self, path):
        return Path(path).name

    def create_artifact_result(self, headers=None, source_path=None, **_kwargs):
        # No LAVA run is active here, so the result keeps its rows in memory and reads
        # back like a list.
        return ArtifactResult(headers=headers, source_path=source_path,
                              source_path_formatter=self.get_relative_path)


class RequestedIOSDatabasesTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _database(self, relative_path, statements):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(path) as db:
            for statement, values in statements:
                db.execute(statement, values)
        return path

    def test_recents(self):
        path = self._database("mobile/Library/Recents/Recents", [
            ("CREATE TABLE recents (sending_address, original_source, dates, last_date, "
             "weight, record_hash, count, group_kind)", ()),
            ("CREATE TABLE contacts (recent_id, kind, address, display_name)", ()),
            ("CREATE TABLE metadata (recent_id, key, value)", ()),
            ("INSERT INTO recents VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             ("me@example.com", "com.apple.mobilemail", "1000,2000", 2000, 1, "hash", 2, 3)),
            ("INSERT INTO contacts VALUES (?, ?, ?, ?)", (1, 1, "you@example.com", "You")),
            ("INSERT INTO metadata VALUES (?, ?, ?)", (1, "key", b"\x01\x02")),
        ])
        headers, rows, _ = appleRecents.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][9], "0102")
        self.assertIn("1970-01-01T00:00:01", rows[0][1])

    def test_safari_tabs(self):
        path = self._database("mobile/Library/Safari/SafariTabs.db", [
            ("CREATE TABLE bookmarks (id, title, url, parent, last_modified, date_closed, "
             "deleted, order_index)", ()),
            ("INSERT INTO bookmarks VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             (1, "Private", None, None, None, None, 0, 0)),
            ("INSERT INTO bookmarks VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             (2, "Example", "https://example.com", 1, 100, None, 0, 1)),
        ])
        headers, rows, _ = safariTabsDatabase.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][6], "Private")
        self.assertEqual(rows[0][7], "Private")

    def test_vulgar_words(self):
        path = self._database("mobile/Library/Keyboard/VulgarWordUsage.db", [
            ("CREATE TABLE vword_usage (ROWID INTEGER PRIMARY KEY, app TEXT, recipient TEXT, "
             "vword TEXT, word_reading TEXT, usage_count INTEGER, "
             "last_use_timestamp REAL, journaled)", ()),
            ("INSERT INTO vword_usage VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             (1, "com.example", "recipient", "example", "", 4, 100, 1)),
        ])
        headers, rows, _ = keyboardVulgarWordUsage.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][6], 4)

    def test_wifi_analytics(self):
        path = self._database(
            "root/Library/Application Support/com.apple.wifianalyticsd/"
            "DeviceAnalyticsModel.sqlite",
            [
                ("CREATE TABLE ZGEOTAG (Z_PK, Z_ENT, ZDATE, ZLATITUDE, ZLONGITUDE, ZBSS)", ()),
                ("CREATE TABLE ZBSS (Z_PK, ZLASTSEEN, ZBSSID, ZNETWORK)", ()),
                ("CREATE TABLE ZNETWORK (Z_PK, ZSSID)", ()),
                ("INSERT INTO ZGEOTAG VALUES (?, ?, ?, ?, ?, ?)", (1, 2, 100, 41.0, -87.0, 3)),
                ("INSERT INTO ZBSS VALUES (?, ?, ?, ?)", (3, 200, "aa:bb", 4)),
                ("INSERT INTO ZNETWORK VALUES (?, ?)", (4, "Network")),
            ],
        )
        headers, rows, _ = wifiAnalyticsGeotags.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][-1], "Network")

    def test_personalization_portrait(self):
        path = self._database("mobile/Library/PersonalizationPortrait/PPSQLDatabase.db", [
            ("CREATE TABLE sources (id, bundle_id, group_id, seconds_from_1970)", ()),
            ("CREATE TABLE loc_records (id, source_id, cll_latitude_degrees, "
             "cll_longitude_degrees, clp_name, clp_thoroughfare, clp_subThoroughfare, "
             "clp_locality, clp_subLocality, clp_administrativeArea, "
             "clp_subAdministrativeArea, clp_postalCode, clp_ISOcountryCode, clp_country, "
             "extraction_os_build, category, algorithm, initial_score, is_sync_eligible)", ()),
            ("INSERT INTO sources VALUES (?, ?, ?, ?)", (1, "com.apple.mobilemail", "group", 100)),
            ("INSERT INTO loc_records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, "
             "?, ?, ?, ?)", (1, 1, 41.0, -87.0, "Place", "Road", "1", "City", "", "IL", "",
                             "12345", "US", "United States", "23A", "cat", "alg", 0.5, 1)),
        ])
        headers, rows, _ = personalizationPortraitLocations.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][-1], "Yes")

    def test_powerlog_runtime(self):
        path = self._database("PowerLog/CurrentPowerlog.PLSQL", [
            ("CREATE TABLE PLAppTimeService_Aggregate_AppRunTime "
             "(timestamp, BundleID, BackgroundTime, ScreenOnTime)", ()),
            ("INSERT INTO PLAppTimeService_Aggregate_AppRunTime VALUES (?, ?, ?, ?)",
             (1635847545, "com.apple.mobilesafari", 2.0, 30.0)),
        ])
        headers, result, _ = powerlogApplicationRuntime.__wrapped__(_Context(path))
        rows = list(result)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], "com.apple.mobilesafari")

    def _devicelist_database(self, statements):
        return self._database(
            "mobile/Library/Application Support/com.apple.akd/devicelist.db", statements)

    DEVICE_LIST_SCHEMA = (
        "CREATE TABLE device_list (mid TEXT PRIMARY KEY, name TEXT, serial_number TEXT, "
        "model TEXT, os TEXT, os_version TEXT, dc TEXT, clcg TEXT, clbg TEXT, clhs TEXT, "
        "dec TEXT, circle_status INTEGER, build_number TEXT, trusted INTEGER, "
        "last_updated_date DOUBLE, additional_info BLOB, altDSID TEXT, services TEXT, "
        "last_cache_updated_date DOUBLE)")
    DELETED_DEVICE_LIST_SCHEMA = (
        "CREATE TABLE deleted_device_list (mid TEXT PRIMARY KEY, reason INTEGER, "
        "last_updated_date DOUBLE, altDSID TEXT, deleted_date DOUBLE)")

    def test_apple_account_device_list(self):
        path = self._devicelist_database([
            (self.DEVICE_LIST_SCHEMA, ()),
            ("INSERT INTO device_list VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, "
             "?, ?, ?)",
             ("MID000", "Test iPhone", "SERIAL00", "iPhone11,2", "iOS", "18.7.8", "1", "2",
              "3", "4", "5", 0, "22H352", 1, 1781275553.938,
              b'{"phones":[{"imei":"000000000000000","slotID":1}]}', "ALTDSID00",
              "itunesstore,icloud", 1781315778.68896)),
        ])
        headers, rows, _ = appleAccountDeviceList.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertIn("2026-06-12T14:45:53", rows[0][0].isoformat())
        self.assertEqual(rows[0][2], "Test iPhone")
        self.assertEqual(rows[0][8], "000000000000000")
        self.assertEqual(rows[0][9], "Yes")
        row = dict(zip(headers, rows[0]))
        self.assertEqual(
            {name: row.get(name) for name in (
                "machineId (mid)", "colorCode (dc)", "coverGlassColorCode (clcg)",
                "backingColorCode (clbg)", "housingColorCode (clhs)",
                "enclosureColorCode (dec)")},
            {"machineId (mid)": "MID000", "colorCode (dc)": "1",
             "coverGlassColorCode (clcg)": "2", "backingColorCode (clbg)": "3",
             "housingColorCode (clhs)": "4", "enclosureColorCode (dec)": "5"})

    def test_apple_account_device_list_unparsable_additional_info(self):
        path = self._devicelist_database([
            (self.DEVICE_LIST_SCHEMA, ()),
            ("INSERT INTO device_list (mid, name, additional_info, trusted) VALUES (?, ?, ?, ?)",
             ("MID001", "Test iPad", b"\x00\x01not json", 2)),
        ])
        headers, rows, _ = appleAccountDeviceList.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][8], "")
        self.assertEqual(rows[0][9], 2)
        self.assertIn("not json", rows[0][-1])

    def test_apple_account_deleted_device_list(self):
        path = self._devicelist_database([
            (self.DEVICE_LIST_SCHEMA, ()),
            (self.DELETED_DEVICE_LIST_SCHEMA, ()),
            ("INSERT INTO deleted_device_list VALUES (?, ?, ?, ?, ?)",
             ("MID002", 3, 1781275553.938, "ALTDSID00", 1781315778.68896)),
        ])
        headers, rows, _ = appleAccountDeletedDeviceList.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][2], 3)
        self.assertEqual(rows[0][3], "MID002")

    # storeSystem.db changes shape between iOS versions: iOS 14 has no
    # install_finished_timestamp on app_install and no package_type on
    # mapi_app_update, and neither iOS 14 nor iOS 17 has delta_algorithm or
    # extracted_content_size on app_package. The current-schema fixtures below
    # carry those columns and the legacy ones leave them out.
    APP_INSTALL_CURRENT = (
        "CREATE TABLE app_install (pid INTEGER PRIMARY KEY, account_id INTEGER, "
        "bundle_id TEXT, bundle_name TEXT, bundle_version TEXT, bundle_url TEXT, "
        "vendor_name TEXT, item_id INTEGER, storefront TEXT, client_id TEXT, "
        "transaction_id TEXT, phase INTEGER, update_type INTEGER, source_type INTEGER, "
        "redownload INTEGER, install_finished_timestamp DATETIME, last_start_date DATETIME, "
        "timestamp DATETIME, store_metadata BLOB)")
    APP_INSTALL_LEGACY = (
        "CREATE TABLE app_install (pid INTEGER PRIMARY KEY, account_id INTEGER, "
        "bundle_id TEXT, bundle_name TEXT, bundle_version TEXT, bundle_url TEXT, "
        "vendor_name TEXT, item_id INTEGER, storefront TEXT, client_id TEXT, "
        "transaction_id TEXT, phase INTEGER, update_type INTEGER, source_type INTEGER, "
        "redownload INTEGER, last_start_date DATETIME, timestamp DATETIME, "
        "store_metadata BLOB)")
    APP_PACKAGE_LEGACY = (
        "CREATE TABLE app_package (pid INTEGER PRIMARY KEY, parent_id, archive_type INTEGER, "
        "bytes_total INTEGER, disk_usage INTEGER, compression INTEGER, package_type INTEGER, "
        "package_url TEXT, request_count INTEGER, variant_id TEXT, timestamp DATETIME)")
    MAPI_LEGACY = (
        "CREATE TABLE mapi_app_update (pid INTEGER PRIMARY KEY, bundle_id TEXT, "
        "install_date DATETIME, item_id INTEGER, metadata BLOB, "
        "store_software_version_id INTEGER, timestamp DATETIME, update_state INTEGER)")

    # 2026-04-29T17:35:08Z as a Cocoa timestamp.
    COCOA_TS = 799176908

    def _store_metadata_plist(self):
        """A minimal NSKeyedArchiver payload shaped like store_metadata."""
        return plistlib.dumps({
            '$archiver': 'NSKeyedArchiver',
            '$version': 100000,
            '$top': {'root': plistlib.UID(1)},
            '$objects': [
                '$null',
                {'itemName': plistlib.UID(2), 'artistName': plistlib.UID(3),
                 'genre': plistlib.UID(4), 'purchaseDate': plistlib.UID(5),
                 'appleID': plistlib.UID(6)},
                'Test App', 'Test Developer', 'Utilities', '2025-10-22T12:55:30Z',
                'user@example.com',
            ],
        }, fmt=plistlib.PlistFormat.FMT_BINARY)

    def test_store_system_installs_current_schema(self):
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.APP_INSTALL_CURRENT, ()),
            ("INSERT INTO app_install (pid, bundle_id, bundle_name, bundle_version, "
             "vendor_name, item_id, timestamp, phase, store_metadata) "
             "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (1, "com.example.app", "Example", "1.2.3", "Example Ltd", 12345,
              self.COCOA_TS, 10, self._store_metadata_plist())),
        ])
        headers, rows, _ = storeSystemAppInstalls.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertIn("2026-04-29T17:35:08", rows[0][0].isoformat())
        self.assertEqual(rows[0][7], "Test App")          # itemName wins over bundle_name
        self.assertEqual(rows[0][8], "com.example.app")
        self.assertEqual(rows[0][11], "Test Developer")    # artistName wins over vendor_name
        self.assertEqual(rows[0][14], "user@example.com")

    def test_store_system_installs_legacy_schema(self):
        """iOS 14 lacks install_finished_timestamp; the query must still run."""
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.APP_INSTALL_LEGACY, ()),
            ("INSERT INTO app_install (pid, bundle_id, bundle_name, timestamp) "
             "VALUES (?, ?, ?, ?)", (1, "com.example.app", "Example", self.COCOA_TS)),
        ])
        headers, rows, _ = storeSystemAppInstalls.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][1], '')                  # absent column reads as empty
        self.assertEqual(rows[0][7], "Example")           # falls back to bundle_name

    APP_INSTALL_IOS26 = (
        "CREATE TABLE app_install (pid INTEGER PRIMARY KEY, account_id INTEGER, "
        "bundle_id TEXT, bundle_name TEXT, bundle_version TEXT, bundle_url TEXT, "
        "bundle_directory_name TEXT, vendor_name TEXT, item_id INTEGER, storefront TEXT, "
        "client_id TEXT, transaction_id TEXT, phase INTEGER, update_type INTEGER, "
        "source_type INTEGER, redownload INTEGER, one_shot_bootstrap INTEGER, "
        "switch_distributor INTEGER, optimal_download_duration INTEGER, "
        "install_finished_timestamp DATETIME, last_start_date DATETIME, timestamp DATETIME, "
        "store_metadata BLOB)")
    MAPI_IOS26 = (
        "CREATE TABLE mapi_app_update (pid INTEGER PRIMARY KEY, bundle_id TEXT, "
        "install_date DATETIME, item_id INTEGER, metadata BLOB, package_type INTEGER, "
        "installer_packaging_type INTEGER, store_software_version_id INTEGER, "
        "timestamp DATETIME, update_state INTEGER)")

    def test_store_system_installs_ios26_columns(self):
        """iOS 26 adds four app_install columns and drops download_volume."""
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.APP_INSTALL_IOS26, ()),
            ("INSERT INTO app_install (pid, bundle_id, bundle_name, bundle_directory_name, "
             "timestamp, one_shot_bootstrap, switch_distributor, optimal_download_duration) "
             "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             (1, "com.example.app", "Example", "Example.app", self.COCOA_TS, 0, 1, 338)),
        ])
        headers, rows, _ = storeSystemAppInstalls.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][24], "Example.app")   # Bundle Directory Name
        self.assertEqual(rows[0][30], 0)               # One Shot Bootstrap
        self.assertEqual(rows[0][31], 1)               # Switch Distributor
        self.assertEqual(rows[0][32], 338)             # Optimal Download Duration

    def test_store_system_installs_pre_ios26_leaves_new_columns_empty(self):
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.APP_INSTALL_LEGACY, ()),
            ("INSERT INTO app_install (pid, bundle_id, timestamp) VALUES (?, ?, ?)",
             (1, "com.example.app", self.COCOA_TS)),
        ])
        headers, rows, _ = storeSystemAppInstalls.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        for index in (24, 30, 31, 32):
            self.assertEqual(rows[0][index], '')

    def test_store_system_updates_ios26_packaging_type(self):
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.MAPI_IOS26, ()),
            ("INSERT INTO mapi_app_update (pid, bundle_id, timestamp, package_type, "
             "installer_packaging_type) VALUES (?, ?, ?, ?, ?)",
             (1, "com.example.app", self.COCOA_TS, 1, 1)),
        ])
        headers, rows, _ = storeSystemAppUpdates.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][17], 1)               # Installer Packaging Type

    def test_locationd_wifi_locations_ios26_als_timestamp(self):
        path = self._locationd_database([
            (self.WIFI_LOCATION_SCHEMA.replace(
                "MAC INTEGER,", "MAC INTEGER, AlsQueryTimestamp FLOAT,"), ()),
            ("INSERT INTO WifiLocation (MAC, AlsQueryTimestamp, Timestamp, Latitude, "
             "Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971906, self.COCOA_TS + 3600, self.COCOA_TS, 42.684352, -73.817619)),
        ])
        headers, rows, _ = locationdWifiLocations.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertIn("2026-04-29T18:35:08", rows[0][1].isoformat())
        self.assertGreater(rows[0][1], rows[0][0])

    def test_store_system_packages_legacy_schema(self):
        """iOS 14 and 17 lack delta_algorithm and extracted_content_size."""
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.APP_INSTALL_LEGACY, ()),
            (self.APP_PACKAGE_LEGACY, ()),
            ("INSERT INTO app_install (pid, bundle_id, bundle_name) VALUES (?, ?, ?)",
             (7, "com.example.app", "Example")),
            ("INSERT INTO app_package (pid, parent_id, bytes_total, disk_usage, timestamp) "
             "VALUES (?, ?, ?, ?, ?)", (1, 7, 1000, 2000, self.COCOA_TS)),
        ])
        headers, rows, _ = storeSystemAppPackages.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][1], "com.example.app")   # joined through parent_id
        self.assertEqual(rows[0][4], 1000)
        self.assertEqual(rows[0][6], '')                  # extracted_content_size absent
        self.assertEqual(rows[0][9], '')                  # delta_algorithm absent

    def test_store_system_updates_legacy_schema(self):
        """iOS 14 lacks package_type, and the catalog blob is JSON rather than a plist."""
        catalog = json.dumps({
            'attributes': {
                'name': 'Catalog App',
                'artistName': 'Catalog Developer',
                'genreDisplayName': 'Productivity',
                'url': 'https://apps.apple.com/us/app/id1',
                'platformAttributes': {'ios': {
                    'releaseDate': '2013-11-26',
                    'latestVersionInfo': {'versionDisplay': '7.4.3',
                                          'releaseTimestamp': '2025-12-17T21:04:59Z'},
                }},
            },
        }).encode('utf-8')
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [
            (self.MAPI_LEGACY, ()),
            ("INSERT INTO mapi_app_update (pid, bundle_id, item_id, metadata, timestamp, "
             "update_state) VALUES (?, ?, ?, ?, ?, ?)",
             (1, "com.example.app", 42, catalog, self.COCOA_TS, 1)),
        ])
        headers, rows, _ = storeSystemAppUpdates.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][6], "Catalog App")
        self.assertEqual(rows[0][10], "7.4.3")
        self.assertIn("2025-12-17T21:04:59", rows[0][2].isoformat())
        self.assertEqual(rows[0][16], '')                 # package_type absent

    CFURL_SCHEMA = (
        ("CREATE TABLE cfurl_cache_response (entry_ID INTEGER PRIMARY KEY, version INTEGER, "
         "hash_value INTEGER, storage_policy INTEGER, request_key TEXT, time_stamp, "
         "partition TEXT)", ()),
        ("CREATE TABLE cfurl_cache_blob_data (entry_ID INTEGER PRIMARY KEY, "
         "response_object BLOB, request_object BLOB, proto_props BLOB, user_info BLOB)", ()),
        ("CREATE TABLE cfurl_cache_receiver_data (entry_ID INTEGER PRIMARY KEY, "
         "isDataOnFS INTEGER, receiver_data BLOB)", ()),
    )

    def _archived(self, values):
        """Build a CFURL archive blob the way CFNetwork serializes one."""
        return plistlib.dumps({'Version': 1, 'Array': values},
                              fmt=plistlib.PlistFormat.FMT_BINARY)

    def _safari_cache_database(self, entries):
        statements = list(self.CFURL_SCHEMA)
        for entry in entries:
            statements.append((
                "INSERT INTO cfurl_cache_response (entry_ID, request_key, time_stamp, "
                "partition, storage_policy) VALUES (?, ?, ?, ?, ?)",
                (entry['id'], entry['url'], entry['timestamp'], '', 0)))
            statements.append((
                "INSERT INTO cfurl_cache_blob_data (entry_ID, response_object, "
                "request_object) VALUES (?, ?, ?)",
                (entry['id'], entry['response'], entry['request'])))
            statements.append((
                "INSERT INTO cfurl_cache_receiver_data (entry_ID, isDataOnFS, receiver_data) "
                "VALUES (?, ?, ?)",
                (entry['id'], entry['on_fs'], entry['payload'])))
        return self._database(
            "mobile/Containers/Data/Application/GUID/Library/Caches/"
            "com.apple.mobilesafari/Cache.db", statements)

    def test_safari_cache_inline_payload(self):
        response = self._archived([
            {'_CFURLStringType': 15, '_CFURLString': 'https://example.com/a.json'},
            800286812.796131, 0, 200,
            {'Content-Type': 'application/json', 'Content-Length': '2',
             'Server': 'nginx', '__hhaa__': 'base64 noise that should be dropped'},
            '__CFURLResponseNullTokenString__', 'application/json',
        ])
        request = self._archived([
            False, {'_CFURLStringType': 15, '_CFURLString': 'https://example.com/a.json'},
            60.0, 'GET', {'Accept': '*/*'},
        ])
        path = self._safari_cache_database([{
            'id': 1, 'url': 'https://example.com/a.json', 'timestamp': '2026-05-12 13:53:32',
            'response': response, 'request': request, 'on_fs': 0, 'payload': b'{}',
        }])
        headers, rows, _ = safariCache.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][2], 200)                 # HTTP Status
        self.assertEqual(rows[0][3], "GET")               # Request Method
        self.assertEqual(rows[0][4], "application/json")  # MIME Type
        self.assertEqual(rows[0][6], "Database")          # Payload Location
        self.assertEqual(rows[0][8], 2)                   # Payload Size
        self.assertEqual(rows[0][10], "application/json")  # Content Type header
        self.assertEqual(rows[0][16], "nginx")            # Server header

    def test_safari_cache_filesystem_payload_missing(self):
        """A record whose payload file did not come across still reports."""
        path = self._safari_cache_database([{
            'id': 1, 'url': 'https://example.com/big.bin', 'timestamp': '2026-05-12 13:53:32',
            'response': self._archived([200]), 'request': self._archived(['GET']),
            'on_fs': 1, 'payload': b'0A1B2C3D-0000-0000-0000-000000000000',
        }])
        headers, rows, _ = safariCache.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][6], "File system")
        self.assertEqual(rows[0][7], "0A1B2C3D-0000-0000-0000-000000000000")
        self.assertEqual(rows[0][8], '')                  # size unknown without the file

    def test_safari_cache_unarchivable_blobs(self):
        """A response blob that is not a plist must not lose the row."""
        path = self._safari_cache_database([{
            'id': 1, 'url': 'https://example.com/', 'timestamp': '2026-05-12 13:53:32',
            'response': b'not a plist', 'request': None, 'on_fs': 0, 'payload': None,
        }])
        headers, rows, _ = safariCache.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][1], "https://example.com/")
        self.assertEqual(rows[0][2], '')                  # no status recoverable
        self.assertEqual(rows[0][6], '')                  # no payload at all

    ZNETWORK_SCHEMA = (
        "CREATE TABLE ZNETWORK (Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, Z_OPT INTEGER, "
        "ZACCESSPOINTCOUNT INTEGER, ZAUTHMASK INTEGER, ZCAPTIVE INTEGER, ZLOWQUALITY INTEGER, "
        "ZMOVING INTEGER, ZPOPULARITYSCOREVALUE INTEGER, ZPUBLIC INTEGER, "
        "ZQUALITYSCOREVALUE INTEGER, ZSUSPICIOUS INTEGER, ZTILEKEY INTEGER, "
        "ZTIMESTAMP INTEGER, ZTYPE INTEGER, ZVENUEGROUP INTEGER, ZVENUETYPE INTEGER, "
        "ZTILE INTEGER, ZCENTROIDLAT FLOAT, ZCENTROIDLNG FLOAT, ZCREATED TIMESTAMP, "
        "ZIDENTIFIER VARCHAR, ZNAME VARCHAR, ZOWNERIDENTIFIERS BLOB)")
    ZACCESSPOINT_SCHEMA = (
        "CREATE TABLE ZACCESSPOINT (Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, Z_OPT INTEGER, "
        "ZEDGE INTEGER, ZPOPULARITYSCOREVALUE INTEGER, ZQUALITYSCOREVALUE INTEGER, "
        "ZTCPGOOD INTEGER, ZNETWORK INTEGER, ZCREATED TIMESTAMP, ZLAT FLOAT, ZLNG FLOAT, "
        "ZBSSID VARCHAR)")
    ZTILE_SCHEMA = (
        "CREATE TABLE ZTILE (Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, Z_OPT INTEGER, "
        "ZKEY INTEGER, ZNETWORKCOUNT INTEGER, ZCREATED TIMESTAMP, ZETAG VARCHAR)")

    def _threebars_database(self, statements):
        return self._database(
            "root/Library/Caches/com.apple.wifid/ThreeBars.sqlite", statements)

    def test_three_bars_networks(self):
        path = self._threebars_database([
            (self.ZNETWORK_SCHEMA, ()),
            ("INSERT INTO ZNETWORK (Z_PK, ZCREATED, ZCENTROIDLAT, ZCENTROIDLNG, ZIDENTIFIER, "
             "ZACCESSPOINTCOUNT, ZCAPTIVE, ZPUBLIC, ZMOVING, ZSUSPICIOUS, ZLOWQUALITY) "
             "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (1, self.COCOA_TS, 42.709167, -73.822319, "185004130109620", 7, 0, 1, 0, 0, 1)),
        ])
        headers, rows, _ = threeBarsNetworks.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertIn("2026-04-29T17:35:08", rows[0][0].isoformat())
        self.assertAlmostEqual(rows[0][1], 42.709167)
        self.assertEqual(rows[0][6], "No")        # Captive
        self.assertEqual(rows[0][7], "Yes")       # Public
        self.assertEqual(rows[0][10], "Yes")      # Low Quality

    def test_three_bars_zero_coordinates_are_blanked(self):
        """A 0/0 pair is the absence of a position, not a point at sea."""
        path = self._threebars_database([
            (self.ZNETWORK_SCHEMA, ()),
            (self.ZACCESSPOINT_SCHEMA, ()),
            ("INSERT INTO ZNETWORK (Z_PK, ZCREATED, ZCENTROIDLAT, ZCENTROIDLNG) "
             "VALUES (?, ?, ?, ?)", (1, self.COCOA_TS, 0.0, 0.0)),
            ("INSERT INTO ZACCESSPOINT (Z_PK, ZNETWORK, ZCREATED, ZLAT, ZLNG, ZBSSID) "
             "VALUES (?, ?, ?, ?, ?, ?)",
             (1, 1, self.COCOA_TS, 0.0, 0.0, "00:11:22:33:44:55")),
        ])
        _, networks, _ = threeBarsNetworks.__wrapped__(_Context(path))
        _, access_points, _ = threeBarsAccessPoints.__wrapped__(_Context(path))
        self.assertEqual((networks[0][1], networks[0][2]), ('', ''))
        self.assertEqual((access_points[0][1], access_points[0][2]), ('', ''))
        # The rest of the row still reports.
        self.assertEqual(access_points[0][3], "00:11:22:33:44:55")

    def test_three_bars_access_points_join_network(self):
        path = self._threebars_database([
            (self.ZNETWORK_SCHEMA, ()),
            (self.ZACCESSPOINT_SCHEMA, ()),
            ("INSERT INTO ZNETWORK (Z_PK, ZIDENTIFIER, ZNAME) VALUES (?, ?, ?)",
             (5, "185004130109620", "Test SSID")),
            ("INSERT INTO ZACCESSPOINT (Z_PK, ZNETWORK, ZCREATED, ZLAT, ZLNG, ZBSSID, "
             "ZTCPGOOD) VALUES (?, ?, ?, ?, ?, ?, ?)",
             (1, 5, self.COCOA_TS, 42.689187, -73.824839, "6c:8d:77:e8:32:c2", 1)),
        ])
        headers, rows, _ = threeBarsAccessPoints.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], "Test SSID")
        self.assertEqual(rows[0][5], "185004130109620")
        self.assertEqual(rows[0][7], "Yes")       # TCP Good

    def test_three_bars_access_points_without_network_table(self):
        """The join is dropped rather than failing the query."""
        path = self._threebars_database([
            (self.ZACCESSPOINT_SCHEMA, ()),
            ("INSERT INTO ZACCESSPOINT (Z_PK, ZNETWORK, ZCREATED, ZLAT, ZLNG, ZBSSID) "
             "VALUES (?, ?, ?, ?, ?, ?)",
             (1, 5, self.COCOA_TS, 42.689187, -73.824839, "6c:8d:77:e8:32:c2")),
        ])
        headers, rows, _ = threeBarsAccessPoints.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], '')          # no network name available
        self.assertEqual(rows[0][3], "6c:8d:77:e8:32:c2")

    def test_three_bars_tiles(self):
        path = self._threebars_database([
            (self.ZTILE_SCHEMA, ()),
            ("INSERT INTO ZTILE (Z_PK, ZKEY, ZNETWORKCOUNT, ZCREATED, ZETAG) "
             "VALUES (?, ?, ?, ?, ?)", (1, 80472075, 21, self.COCOA_TS, "etag-value")),
        ])
        headers, rows, _ = threeBarsTiles.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][1], 80472075)
        self.assertEqual(rows[0][2], 21)

    WIFI_LOCATION_SCHEMA = (
        "CREATE TABLE WifiLocation (MAC INTEGER, Channel INTEGER, InfoMask INTEGER, "
        "Timestamp FLOAT, Latitude FLOAT, Longitude FLOAT, HorizontalAccuracy FLOAT, "
        "Altitude FLOAT, VerticalAccuracy FLOAT, Speed FLOAT, Course FLOAT, "
        "Confidence INTEGER, Score INTEGER, Reach INTEGER, FenceForeignKey INTEGER, "
        "ZaxisHarvestTraces INTEGER)")
    LTE_CELL_SCHEMA = (
        "CREATE TABLE LteCellLocation (MCC INTEGER, MNC INTEGER, TAC INTEGER, CI INTEGER, "
        "UARFCN INTEGER, PID INTEGER, Timestamp FLOAT, Latitude FLOAT, Longitude FLOAT, "
        "HorizontalAccuracy FLOAT, Altitude FLOAT, VerticalAccuracy FLOAT, Speed FLOAT, "
        "Course FLOAT, Confidence INTEGER)")
    CDMA_CELL_SCHEMA = (
        "CREATE TABLE CdmaCellLocation (MCC INTEGER, SID INTEGER, NID INTEGER, BSID INTEGER, "
        "ZONEID INTEGER, BANDCLASS INTEGER, CHANNEL INTEGER, PNOFFSET INTEGER, "
        "Timestamp FLOAT, Latitude FLOAT, Longitude FLOAT, HorizontalAccuracy FLOAT, "
        "Altitude FLOAT, VerticalAccuracy FLOAT, Speed FLOAT, Course FLOAT, "
        "Confidence INTEGER)")
    WIFI_HARVEST_SCHEMA = (
        "CREATE TABLE WifiAssociatedApWifiHarvestTable (MAC INTEGER, Channel INTEGER, "
        "Rssi INTEGER, ScanTimestamp FLOAT, Timestamp FLOAT, Latitude FLOAT, Longitude FLOAT, "
        "HorizontalAccuracy FLOAT, Altitude FLOAT, VerticalAccuracy FLOAT, LoiType INTEGER)")
    WIFI_TILE_SCHEMA = (
        "CREATE TABLE WifiTileHeader (TileX INTEGER, TileY INTEGER, "
        "SouthwestLatitude FLOAT, SouthwestLongitude FLOAT, DeltaLatitude FLOAT, "
        "DeltaLongitude FLOAT, Altitude FLOAT, MinimumAltitude FLOAT, MaximumAltitude FLOAT, "
        "GenerationTimestamp INTEGER, ExpirationAge INTEGER, Version INTEGER, Flags INTEGER, "
        "NumberOfIndexEntries INTEGER, AccessTimestamp INTEGER, GizmoSyncTimestamp INTEGER, "
        "NumberOfInputPoints INTEGER)")

    def _locationd_database(self, statements):
        return self._database(
            "root/Library/Caches/locationd/cache_encryptedB.db", statements)

    def test_locationd_wifi_locations_mac_formatting(self):
        path = self._locationd_database([
            (self.WIFI_LOCATION_SCHEMA, ()),
            ("INSERT INTO WifiLocation (MAC, Channel, Timestamp, Latitude, Longitude, "
             "HorizontalAccuracy, Speed, Course) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
             (44616141971906, 40, self.COCOA_TS, 42.684352, -73.817619, 99.0, -1.0, -1.0)),
        ])
        headers, rows, _ = locationdWifiLocations.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], "28:94:01:4b:21:c2")
        self.assertIn("2026-04-29T17:35:08", rows[0][0].isoformat())
        self.assertEqual(rows[0][1], '')          # no AlsQueryTimestamp before iOS 26

    def test_locationd_wifi_harvest(self):
        path = self._locationd_database([
            (self.WIFI_HARVEST_SCHEMA, ()),
            ("INSERT INTO WifiAssociatedApWifiHarvestTable (MAC, Channel, Rssi, "
             "ScanTimestamp, Timestamp, Latitude, Longitude, HorizontalAccuracy, LoiType) "
             "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (44616141971906, 40, -49, self.COCOA_TS, self.COCOA_TS + 60, 42.684352,
              -73.817619, 99.0, -1)),
        ])
        headers, rows, _ = locationdWifiHarvest.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], "28:94:01:4b:21:c2")
        self.assertEqual(rows[0][5], -49)
        self.assertLess(rows[0][1], rows[0][0])   # scan precedes the harvest record

    def test_locationd_wifi_harvest_older_table_name(self):
        """iOS 17 keeps the rows in WifiAssociatedApHarvestTable only."""
        path = self._locationd_database([
            (self.WIFI_HARVEST_SCHEMA.replace(
                "WifiAssociatedApWifiHarvestTable", "WifiAssociatedApHarvestTable"), ()),
            ("INSERT INTO WifiAssociatedApHarvestTable (MAC, Rssi, Timestamp, Latitude, "
             "Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971906, -49, self.COCOA_TS, 42.684352, -73.817619)),
        ])
        headers, rows, _ = locationdWifiHarvest.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], "28:94:01:4b:21:c2")
        self.assertEqual(rows[0][-1], "WifiAssociatedApHarvestTable")

    def test_locationd_wifi_harvest_both_tables(self):
        """Rows from both tables are reported, each naming its table, in time order."""
        path = self._locationd_database([
            (self.WIFI_HARVEST_SCHEMA, ()),
            (self.WIFI_HARVEST_SCHEMA.replace(
                "WifiAssociatedApWifiHarvestTable", "WifiAssociatedApHarvestTable"), ()),
            ("INSERT INTO WifiAssociatedApWifiHarvestTable (MAC, Rssi, Timestamp, Latitude, "
             "Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971906, -49, self.COCOA_TS + 60, 42.684352, -73.817619)),
            ("INSERT INTO WifiAssociatedApWifiHarvestTable (MAC, Rssi, Timestamp, Latitude, "
             "Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971906, -50, self.COCOA_TS + 180, 42.684352, -73.817619)),
            ("INSERT INTO WifiAssociatedApHarvestTable (MAC, Rssi, Timestamp, Latitude, "
             "Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971907, -60, self.COCOA_TS + 120, 42.684352, -73.817619)),
        ])
        _, rows, _ = locationdWifiHarvest.__wrapped__(_Context(path))
        self.assertEqual([row[5] for row in rows], [-49, -60, -50])
        self.assertEqual([row[-1] for row in rows],
                         ["WifiAssociatedApWifiHarvestTable", "WifiAssociatedApHarvestTable",
                          "WifiAssociatedApWifiHarvestTable"])

    def test_locationd_wifi_harvest_sentinel_scan_timestamp(self):
        """A -1 scan timestamp is no value, not a date in 2000."""
        path = self._locationd_database([
            (self.WIFI_HARVEST_SCHEMA, ()),
            ("INSERT INTO WifiAssociatedApWifiHarvestTable (MAC, ScanTimestamp, Timestamp, "
             "Latitude, Longitude) VALUES (?, ?, ?, ?, ?)",
             (44616141971906, -1.0, self.COCOA_TS, 42.684352, -73.817619)),
        ])
        _, rows, _ = locationdWifiHarvest.__wrapped__(_Context(path))
        self.assertEqual(rows[0][1], '')
        self.assertIn("2026-04-29T17:35:08", rows[0][0].isoformat())

    def test_locationd_cell_locations_fold_radios(self):
        """LTE and CDMA rows land in shared columns with their radio named."""
        path = self._locationd_database([
            (self.LTE_CELL_SCHEMA, ()),
            (self.CDMA_CELL_SCHEMA, ()),
            ("INSERT INTO LteCellLocation (MCC, MNC, TAC, CI, UARFCN, PID, Timestamp, "
             "Latitude, Longitude, Confidence) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (311, 480, 18176, 18254852, -1, -1, self.COCOA_TS, 42.687908, -73.809982, 70)),
            ("INSERT INTO CdmaCellLocation (MCC, SID, NID, BSID, ZONEID, BANDCLASS, CHANNEL, "
             "PNOFFSET, Timestamp, Latitude, Longitude) "
             "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (310, 1, 2, 3, 4, 5, 6, 7, self.COCOA_TS + 1, 41.0, -87.0)),
        ])
        headers, rows, _ = locationdCellLocations.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(len(headers), len(row))
        by_radio = {row[3]: row for row in rows}
        self.assertEqual(by_radio['LTE'][6], 18176)        # TAC lands in Area Code
        self.assertEqual(by_radio['LTE'][7], 18254852)     # CI lands in Cell ID
        self.assertEqual(by_radio['LTE'][10], '')          # no CDMA extras
        self.assertEqual(by_radio['CDMA'][5], '')          # CDMA has no MNC column
        self.assertEqual(by_radio['CDMA'][6], '')          # nor an area code
        self.assertEqual(by_radio['CDMA'][7], 3)           # BSID lands in Cell ID
        self.assertIn("SID=1", by_radio['CDMA'][10])
        self.assertIn("BANDCLASS=5", by_radio['CDMA'][10])

    def test_locationd_cell_locations_skips_absent_tables(self):
        """Only LteCellLocation exists; the other eight must not fail the run."""
        path = self._locationd_database([
            (self.LTE_CELL_SCHEMA, ()),
            ("INSERT INTO LteCellLocation (MCC, MNC, TAC, CI, Timestamp, Latitude, Longitude) "
             "VALUES (?, ?, ?, ?, ?, ?, ?)",
             (311, 480, 18176, 18254852, self.COCOA_TS, 42.687908, -73.809982)),
        ])
        _, rows, _ = locationdCellLocations.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], "LTE")

    def test_locationd_cell_locations_nr_local(self):
        """NrCellLocationLocal rows are read and labelled as Local 5G NR."""
        path = self._locationd_database([
            (self.LTE_CELL_SCHEMA.replace("LteCellLocation", "NrCellLocationLocal")
             .replace("UARFCN", "NRARFCN"), ()),
            ("INSERT INTO NrCellLocationLocal (MCC, MNC, TAC, CI, NRARFCN, PID, Timestamp, "
             "Latitude, Longitude) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (311, 480, 18176, 18254852, 520110, 7, self.COCOA_TS, 42.687908, -73.809982)),
        ])
        _, rows, _ = locationdCellLocations.__wrapped__(_Context(path))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], "5G NR (Local)")
        self.assertEqual(rows[0][8], 520110)
        self.assertEqual(rows[0][9], 7)

    def test_locationd_wifi_tiles(self):
        path = self._locationd_database([
            (self.WIFI_TILE_SCHEMA, ()),
            ("INSERT INTO WifiTileHeader (TileX, TileY, SouthwestLatitude, "
             "SouthwestLongitude, DeltaLatitude, DeltaLongitude, GenerationTimestamp, "
             "AccessTimestamp, NumberOfIndexEntries) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
             (1061500, 1324500, 42.45, -73.85, 0.05, 0.05, int(self.COCOA_TS),
              int(self.COCOA_TS), 244)),
        ])
        headers, rows, _ = locationdWifiTiles.__wrapped__(_Context(path))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertAlmostEqual(rows[0][2], 42.45)
        self.assertAlmostEqual(rows[0][4], 0.05)
        self.assertEqual(rows[0][11], 244)

    def test_locationd_missing_tables(self):
        path = self._locationd_database([("CREATE TABLE unrelated (a)", ())])
        for processor in (locationdWifiLocations, locationdWifiHarvest, locationdWifiTiles):
            headers, rows, source = processor.__wrapped__(_Context(path))
            self.assertEqual(rows, [])
            self.assertEqual(source, str(path))
            self.assertTrue(headers)
        # The cell artifact has no single required table, so it reports nothing
        # rather than bailing out.
        _, rows, _ = locationdCellLocations.__wrapped__(_Context(path))
        self.assertEqual(rows, [])

    def test_three_bars_missing_tables(self):
        path = self._threebars_database([("CREATE TABLE unrelated (a)", ())])
        for processor in (threeBarsNetworks, threeBarsAccessPoints, threeBarsTiles):
            headers, rows, source = processor.__wrapped__(_Context(path))
            self.assertEqual(rows, [])
            self.assertEqual(source, str(path))
            self.assertTrue(headers)

    def test_store_system_missing_tables(self):
        path = self._database("containers/Data/System/GUID/Documents/Persistence/"
                              "storeSystem.db", [("CREATE TABLE unrelated (a)", ())])
        for processor in (storeSystemAppInstalls, storeSystemAppUpdates,
                          storeSystemAppPackages):
            headers, rows, source = processor.__wrapped__(_Context(path))
            self.assertEqual(rows, [])
            self.assertEqual(source, str(path))
            self.assertTrue(headers)

    def test_apple_account_deleted_device_list_missing_table(self):
        path = self._devicelist_database([(self.DEVICE_LIST_SCHEMA, ())])
        headers, rows, source = appleAccountDeletedDeviceList.__wrapped__(_Context(path))
        self.assertEqual(rows, [])
        self.assertEqual(source, str(path))
        self.assertTrue(headers)


if __name__ == "__main__":
    unittest.main()
