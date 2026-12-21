#!/usr/bin/env python3
"""Opt-in structural checks against a local, non-public extraction.

Some artifacts are only present in images that cannot be committed to this
repository, so the usual route (`make_test_data.py` into
`admin/test/cases/data/`, expected output into `admin/test/results/`) is not
available: both of those record the parsed values themselves.

These tests take the other route. Point ILEAPP_LOCAL_IMAGE at an extraction and
they run the real artifact code over the real database, asserting only
structural invariants: column counts, value shapes, timestamp sanity. No value
from the image is written to disk or recorded in an assertion, so nothing about
the device enters the repository or the test output. Without the variable set
they skip, which is what happens in CI.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \
        python -m pytest admin/test/scripts/test_local_corpus_artifacts.py -v

Accepts a .zip extraction or a directory of extracted files.
"""

import fnmatch
import os
import re
import shutil
import sqlite3
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from scripts.artifacts.appleAccountDeviceList import appleAccountDeletedDeviceList, \
    appleAccountDeviceList
from scripts.artifacts.locationdCacheEncryptedB import locationdCellLocations, \
    locationdWifiHarvest, locationdWifiLocations, locationdWifiTiles
from scripts.artifacts.powerlog import powerlogApplicationRuntime, powerlogAppState, \
    powerlogAudioRouting, powerlogBatteryLevel, powerlogDeviceLock, \
    powerlogDevicePowerState, powerlogDisplayState, powerTelemetryBatteryDataDaily, \
    powerTelemetrySmartCharging
from scripts.artifacts.safariCache import safariCache
from scripts.artifacts import findMySearchpartyd
from scripts.artifacts.storeSystem import storeSystemAppInstalls, storeSystemAppPackages, \
    storeSystemAppUpdates
from scripts.artifacts.threeBars import threeBarsAccessPoints, threeBarsNetworks, \
    threeBarsTiles
from scripts.artifacts import wire
from scripts.filetype import guess_mime

LOCAL_IMAGE = os.environ.get('ILEAPP_LOCAL_IMAGE', '')

# Timestamps outside this window mean the epoch was read wrong, whatever the
# image is. Apple shipped no iOS device before 2007 and these are not future
# dated fields.
EARLIEST_PLAUSIBLE = datetime(2007, 1, 1, tzinfo=timezone.utc)
LATEST_PLAUSIBLE = datetime(2100, 1, 1, tzinfo=timezone.utc)


def _redact(value):
    """Reduce a value to its shape so failures can be reported safely."""
    return re.sub(r'\w', '#', str(value))


class _Context:
    def __init__(self, path):
        self.path = str(path)

    def get_files_found(self):
        return [self.path]

    def get_relative_path(self, path):
        return Path(path).name


class LocalCorpusTestCase(unittest.TestCase):
    """Base class handling the lookup of a file inside the local image."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

    def fetch(self, suffix):
        """Copy the first file whose path ends with suffix out of the image.

        Returns None when the image does not carry the file, which is a skip
        rather than a failure: these images are whatever the examiner had.
        """
        destination = Path(self.temp_dir.name) / Path(suffix).name
        source = Path(LOCAL_IMAGE)

        if source.is_dir():
            for candidate in source.rglob(Path(suffix).name):
                if str(candidate).replace(os.sep, '/').endswith(suffix):
                    shutil.copy2(candidate, destination)
                    return destination
            return None

        with zipfile.ZipFile(source) as archive:
            for name in archive.namelist():
                if name.endswith(suffix):
                    with archive.open(name) as member, open(destination, 'wb') as out:
                        shutil.copyfileobj(member, out)
                    return destination
        return None

    def assert_row_shape(self, headers, rows):
        """Every row matches the declared headers."""
        for row in rows:
            self.assertEqual(len(row), len(headers))

    def assert_matches(self, value, pattern, label):
        """Assert a value's shape, reporting only the shape when it fails.

        unittest prints the compared values on failure, which would put image
        content in the test log. Everything reported here is redacted first.
        """
        self.assertTrue(
            re.match(pattern, str(value)),
            f'{label} does not match {pattern}; value shape was {_redact(value)}')

    def assert_plausible_timestamp(self, value):
        """A parsed timestamp column holds a sane datetime, or nothing at all."""
        if value in (None, ''):
            return
        self.assertIsInstance(value, datetime)
        self.assertIsNotNone(value.tzinfo)
        self.assertTrue(
            EARLIEST_PLAUSIBLE < value < LATEST_PLAUSIBLE,
            f'timestamp outside {EARLIEST_PLAUSIBLE.year}-{LATEST_PLAUSIBLE.year}; '
            f'value shape was {_redact(value)}')


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class AppleAccountDeviceListLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/Application Support/com.apple.akd/devicelist.db'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')

    def test_device_list_structure(self):
        headers, rows, source = appleAccountDeviceList.__wrapped__(_Context(self.path))
        self.assertEqual(source, str(self.path))
        self.assertTrue(rows, 'device_list parsed no rows')
        self.assert_row_shape(headers, rows)

        for row in rows:
            self.assert_plausible_timestamp(row[0])   # Last Updated
            self.assert_plausible_timestamp(row[1])   # Last Cache Updated
            self.assert_matches(row[9], r'^(Yes|No)$', 'Trusted')
            if row[8]:                                # IMEI, when the blob held one
                for imei in row[8].split(', '):
                    self.assert_matches(imei, r'^\d{14,16}$', 'IMEI')
            if row[5]:                                # OS Version
                self.assert_matches(row[5], r'^\d+(\.\d+)*$', 'OS Version')

    def test_deleted_device_list_structure(self):
        headers, rows, _ = appleAccountDeletedDeviceList.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])

    def test_no_column_is_wholly_unparsed(self):
        """Catch a column that silently yields nothing on every row.

        A header that is empty in every row usually means the query names a
        column the schema does not have, or a decode step failed. Columns that
        are legitimately sparse are listed as exempt.
        """
        headers, rows, _ = appleAccountDeviceList.__wrapped__(_Context(self.path))
        exempt = {'IMEI', 'Additional Info', 'Circle Status'}
        for index, header in enumerate(headers):
            label = header[0] if isinstance(header, tuple) else header
            if label in exempt:
                continue
            populated = any(row[index] not in (None, '') for row in rows)
            self.assertTrue(populated, f'every row is empty for column {label}')


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class StoreSystemLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Documents/Persistence/storeSystem.db'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')

    def test_installs_structure(self):
        headers, rows, _ = storeSystemAppInstalls.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('app_install is empty in this image')
        for row in rows:
            self.assert_plausible_timestamp(row[0])   # Record Timestamp
            self.assert_plausible_timestamp(row[2])   # Last Start Date
            self.assert_plausible_timestamp(row[3])   # Purchase Date
            self.assert_matches(row[6], r'^[\w.-]+$', 'Bundle ID')
            if row[12]:                               # Apple ID, when metadata carried one
                self.assert_matches(row[12], r'^[^@\s]+@[^@\s]+$', 'Apple ID')
            if row[21]:                               # Install Path
                self.assert_matches(row[21], r'^file:///.*\.app/?$', 'Install Path')

    def test_updates_structure(self):
        headers, rows, _ = storeSystemAppUpdates.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('mapi_app_update is empty in this image')
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])
            self.assert_matches(row[5], r'^[\w.-]+$', 'Bundle ID')

    def test_packages_join_resolves(self):
        """Every package should resolve to the install record that owns it."""
        headers, rows, _ = storeSystemAppPackages.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('app_package is empty in this image')
        unresolved = sum(1 for row in rows if not row[1])
        self.assertEqual(unresolved, 0,
                         f'{unresolved} of {len(rows)} packages did not join to an install')
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            if row[4] not in (None, ''):              # Bytes Total
                self.assertGreater(row[4], 0)


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class SafariCacheLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/Caches/com.apple.mobilesafari/Cache.db'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')
        # The WAL carries records that the database file alone does not, so a run
        # without it silently under-reports. Pull it across when the image has one.
        self.fetch(self.SUFFIX + '-wal')
        self.fetch(self.SUFFIX + '-shm')

    def test_cache_structure(self):
        headers, rows, _ = safariCache.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('cfurl_cache_response is empty in this image')
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_matches(row[1], r'^\w+:', 'Request URL')
            if row[2] != '':                              # HTTP Status
                self.assertGreaterEqual(row[2], 100)
                self.assertLessEqual(row[2], 599)
            if row[4]:                                    # MIME Type
                self.assert_matches(row[4], r'^[\w.+-]+/[\w.+-]+$', 'MIME Type')
            self.assertIn(row[6], ('Database', 'File system', ''))

    def test_payload_sizes_are_consistent(self):
        """An inline payload reports the byte count actually held in the row."""
        _, rows, _ = safariCache.__wrapped__(_Context(self.path))
        if not rows:
            self.skipTest('cfurl_cache_response is empty in this image')
        inline = [row for row in rows if row[6] == 'Database']
        if not inline:
            self.skipTest('no inline payloads in this image')
        for row in inline:
            self.assertIsInstance(row[8], int)
            self.assertGreater(row[8], 0)


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class ThreeBarsLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/Caches/com.apple.wifid/ThreeBars.sqlite'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')
        self.fetch(self.SUFFIX + '-wal')
        self.fetch(self.SUFFIX + '-shm')

    def _assert_coordinates(self, rows, latitude_index, longitude_index):
        for row in rows:
            latitude, longitude = row[latitude_index], row[longitude_index]
            if latitude == '' and longitude == '':
                continue        # the blanked 0/0 placeholder
            self.assertTrue(-90 <= latitude <= 90,
                            f'latitude out of range; shape was {_redact(latitude)}')
            self.assertTrue(-180 <= longitude <= 180,
                            f'longitude out of range; shape was {_redact(longitude)}')
            self.assertFalse(latitude == 0 and longitude == 0,
                             'a 0/0 pair reached the report unblanked')

    def test_networks_structure(self):
        headers, rows, _ = threeBarsNetworks.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('ZNETWORK is empty in this image')
        self._assert_coordinates(rows, 1, 2)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            for flag_index in (6, 7, 8, 9, 10):
                self.assert_matches(row[flag_index], r'^(Yes|No)$', 'flag column')

    def test_access_points_structure(self):
        headers, rows, _ = threeBarsAccessPoints.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('ZACCESSPOINT is empty in this image')
        self._assert_coordinates(rows, 1, 2)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            if row[3]:
                self.assert_matches(row[3], r'^([0-9a-f]{2}:){5}[0-9a-f]{2}$', 'BSSID')

    def test_tiles_structure(self):
        headers, rows, _ = threeBarsTiles.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('ZTILE is empty in this image')
        for row in rows:
            self.assert_plausible_timestamp(row[0])


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class LocationdCacheLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/Caches/locationd/cache_encryptedB.db'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')
        self.fetch(self.SUFFIX + '-wal')
        self.fetch(self.SUFFIX + '-shm')

    def _assert_coordinates(self, rows, latitude_index=1, longitude_index=2):
        for row in rows:
            latitude, longitude = row[latitude_index], row[longitude_index]
            if latitude in (None, '') and longitude in (None, ''):
                continue
            self.assertTrue(-90 <= latitude <= 90,
                            f'latitude out of range; shape was {_redact(latitude)}')
            self.assertTrue(-180 <= longitude <= 180,
                            f'longitude out of range; shape was {_redact(longitude)}')

    def test_wifi_locations_structure(self):
        headers, rows, _ = locationdWifiLocations.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('WifiLocation is empty in this image')
        self._assert_coordinates(rows, 2, 3)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])   # ALS query, iOS 26 and later
            self.assert_matches(row[4], r'^([0-9a-f]{2}:){5}[0-9a-f]{2}$', 'BSSID')

    def test_wifi_harvest_structure(self):
        headers, rows, _ = locationdWifiHarvest.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('WifiAssociatedApWifiHarvestTable is empty in this image')
        self._assert_coordinates(rows, 2, 3)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])
            self.assert_matches(row[4], r'^([0-9a-f]{2}:){5}[0-9a-f]{2}$', 'BSSID')

    def test_cell_locations_structure(self):
        headers, rows, _ = locationdCellLocations.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('no cell table holds rows in this image')
        self._assert_coordinates(rows)
        known_radios = {'GSM/UMTS', 'GSM/UMTS (Local)', 'LTE', 'LTE (Local)', '5G NR',
                        '5G NR (Local)', 'TD-SCDMA', 'TD-SCDMA (Local)', 'CDMA',
                        'CDMA (Local)'}
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assertIn(row[3], known_radios)

    def test_wifi_tiles_structure(self):
        headers, rows, _ = locationdWifiTiles.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        if not rows:
            self.skipTest('WifiTileHeader is empty in this image')
        self._assert_coordinates(rows, 2, 3)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class PowerlogLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/BatteryLife/CurrentPowerlog.PLSQL'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')

    def run_artifact(self, func):
        headers, rows, _ = func.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        for row in rows:
            # Corrected timestamp first, applied offset second-to-last.
            self.assert_plausible_timestamp(row[0])
            if row[-2] is not None:
                self.assertIsInstance(row[-2], int)
        return rows

    def test_application_runtime_structure(self):
        for row in self.run_artifact(powerlogApplicationRuntime):
            if row[2] is not None:
                self.assertGreaterEqual(row[2], 0)   # Background Time
            if row[3] is not None:
                self.assertGreaterEqual(row[3], 0)   # Screen-on Time

    def test_battery_level_structure(self):
        for row in self.run_artifact(powerlogBatteryLevel):
            if row[1] is not None:
                self.assertTrue(0 <= row[1] <= 100,
                                f'battery level shape {_redact(row[1])}')
            self.assert_matches(row[2], r'^(Yes|No|\d+)$', 'Is Charging')

    def test_device_power_state_structure(self):
        self.run_artifact(powerlogDevicePowerState)

    def test_app_state_structure(self):
        for row in self.run_artifact(powerlogAppState):
            if row[3] is not None:
                self.assertIsInstance(row[3], int)   # State code as stored

    def test_device_lock_structure(self):
        for row in self.run_artifact(powerlogDeviceLock):
            self.assert_matches(row[1], r'^(Yes|No|\d+)$', 'Locked')

    def test_display_state_structure(self):
        for row in self.run_artifact(powerlogDisplayState):
            if row[1] is not None:
                self.assertTrue(0 <= row[1] <= 100,
                                f'brightness shape {_redact(row[1])}')

    def test_audio_routing_structure(self):
        for row in self.run_artifact(powerlogAudioRouting):
            self.assert_matches(row[1], r'^(Yes|No|\d+)$', 'Active')


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class PowerTelemetryLocalTest(LocalCorpusTestCase):
    SUFFIX = 'Library/PerfPowerTelemetry/ExtendedPersistence/CurrentLog.EPSQL'

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in {LOCAL_IMAGE}')

    def run_artifact(self, func):
        headers, rows, _ = func.__wrapped__(_Context(self.path))
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            if row[-2] is not None:
                self.assertIsInstance(row[-2], int)   # applied offset
        return rows

    def test_battery_data_daily_structure(self):
        for row in self.run_artifact(powerTelemetryBatteryDataDaily):
            if row[1] is not None:
                self.assertGreaterEqual(row[1], 0)    # Cycle Count
            if row[2] is not None:
                self.assertTrue(0 <= row[2] <= 120,
                                f'max capacity shape {_redact(row[2])}')

    def test_smart_charging_structure(self):
        self.run_artifact(powerTelemetrySmartCharging)


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class TelegramLocalTest(LocalCorpusTestCase):
    """Structural checks for the Telegram accounts/contacts/settings artifacts.

    These artifacts route files by their path tails (account-<id>/postbox vs
    accounts-metadata), so fetched files keep their trailing directories
    instead of being flattened into the temp directory.
    """

    # Tail patterns to mirror out of the image, with -wal/-shm companions so
    # recent rows are not lost for databases mid-checkpoint.
    TAILS = (
        re.compile(r'telegram-data/account-\d+/postbox/db/db_sqlite(-wal|-shm)?$'),
        re.compile(r'telegram-data/accounts-metadata/db/db_sqlite(-wal|-shm)?$'),
        re.compile(r'telegram-data/accounts-metadata/atomic-state$'),
    )
    TAIL_ANCHOR = 'telegram-data/'

    def setUp(self):
        super().setUp()
        self.paths = self.fetch_tree()
        if not any(p.replace(os.sep, '/').endswith('/postbox/db/db_sqlite')
                   for p in self.paths):
            self.skipTest(f'no Telegram postbox database in {LOCAL_IMAGE}')

    def fetch_tree(self):
        """Copy matching files out of the image, keeping the telegram-data tail."""
        found = []
        source = Path(LOCAL_IMAGE)

        def keep(name):
            normalized = name.replace(os.sep, '/')
            return any(tail.search(normalized) for tail in self.TAILS)

        def destination_for(name):
            normalized = name.replace(os.sep, '/')
            tail = normalized[normalized.rindex(self.TAIL_ANCHOR):]
            destination = Path(self.temp_dir.name) / tail
            destination.parent.mkdir(parents=True, exist_ok=True)
            return destination

        if source.is_dir():
            for candidate in source.rglob('*'):
                name = str(candidate)
                if candidate.is_file() and self.TAIL_ANCHOR in name.replace(os.sep, '/') \
                        and keep(name):
                    destination = destination_for(name)
                    shutil.copy2(candidate, destination)
                    found.append(str(destination))
        else:
            with zipfile.ZipFile(source) as archive:
                for name in archive.namelist():
                    if self.TAIL_ANCHOR in name and keep(name):
                        destination = destination_for(name)
                        with archive.open(name) as member, \
                                open(destination, 'wb') as out:
                            shutil.copyfileobj(member, out)
                        found.append(str(destination))
        return found

    def test_accounts_structure(self):
        from scripts.artifacts.telegramAccounts import telegramAccounts
        headers, rows, _ = telegramAccounts.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramAccounts parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_matches(row[1], r'^\d+$', 'Account ID')
            self.assert_matches(row[2], r'^(Yes|)$', 'Active Account')
            if row[3]:
                self.assert_matches(row[3], r'^\d+$', 'User ID')
            if row[4]:
                self.assert_matches(row[4], r'^(Production|Test)$', 'Environment')

    def test_contacts_structure(self):
        from scripts.artifacts.telegramAccounts import telegramContacts
        headers, rows, _ = telegramContacts.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramContacts parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_matches(row[0], r'^\d+$', 'Account ID')
            self.assert_matches(row[1], r'^-?\d+$', 'Peer ID')
            self.assert_matches(
                row[2], r'^(User|Group|Channel|Secret Chat|Unknown)$', 'Type')
            self.assertIsInstance(row[8], int)      # Messages In Chat
            self.assertGreaterEqual(row[8], 0)
            self.assert_matches(row[9], r'^(Yes|)$', 'In Contact List')
            self.assert_matches(row[10], r'^(Yes|)$', 'In Spotlight Cache')

    def test_chats_structure(self):
        from scripts.artifacts.telegramAccounts import telegramChats
        headers, rows, _ = telegramChats.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramChats parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_matches(row[1], r'^\d+$', 'Account ID')
            self.assert_matches(row[2], r'^-?\d+$', 'Chat ID')
            self.assert_matches(row[5], r'^(Main|Archived|Group -?\d+ \(as stored\))$', 'Chat List Group')
            self.assert_matches(row[6], r'^(Yes|)$', 'Pinned')
            self.assertIsInstance(row[7], int)      # Messages Stored
            if row[8] != '':                        # Unread Count, blank with no read state
                self.assertIsInstance(row[8], int)
                self.assertGreaterEqual(row[8], 0)
            self.assert_matches(row[9], r'^(Yes|)$', 'Marked Unread')

    def test_peer_presence_structure(self):
        from scripts.artifacts.telegramAccounts import telegramPeerPresence
        headers, rows, _ = telegramPeerPresence.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramPeerPresence parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[5])
            self.assert_matches(row[2], r'^-?\d+$', 'Peer ID')
            self.assert_matches(
                row[4], r'^(None|Online until|Recently|Within last week|'
                        r'Within last month|Unrecognised .*)$', 'Status')
            self.assert_matches(row[6], r'^(Yes|)$', 'Hides Last Seen')

    def test_message_tags_structure(self):
        from scripts.artifacts.telegramAccounts import telegramMessageTags
        headers, rows, _ = telegramMessageTags.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramMessageTags parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_matches(row[2], r'^-?\d+$', 'Chat ID')
            self.assertIsInstance(row[5], int)          # Message ID

    def test_device_contacts_structure(self):
        from scripts.artifacts.telegramAccounts import telegramDeviceContacts
        headers, rows, _ = telegramDeviceContacts.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramDeviceContacts parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assertTrue(row[1], 'device contact row has no phone number')
            self.assert_matches(row[4], r'^(Imported|Retry later|)$', 'Import State')

    def test_cached_peer_data_structure(self):
        from scripts.artifacts.telegramAccounts import telegramCachedPeerData
        headers, rows, _ = telegramCachedPeerData.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramCachedPeerData parsed no rows')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_matches(row[0], r'^\d+$', 'Account ID')
            self.assert_matches(row[1], r'^-?\d+$', 'Peer ID')
            self.assert_matches(
                row[3], r'^(User|Group|Channel|Secret Chat|Unknown)$', 'Record Type')
            if row[5]:                                  # Birthday, year optional
                self.assert_matches(row[5], r'^(\d{4}|--)-\d{2}-\d{2}$', 'Birthday')
            self.assert_matches(row[6], r'^(Yes|No|)$', 'Blocked')
            if row[7] != '':                            # Common Group Count
                self.assertIsInstance(row[7], int)
                self.assertGreaterEqual(row[7], 0)
            self.assert_matches(row[8], r'^(Yes|No|)$', 'Has Scheduled Messages')
            self.assert_matches(
                row[9], r'^(None set|\d+ seconds|)$', 'Auto-Delete Timer')
        # Blocked and common-group counts are user-only fields; channel records
        # encode 'b' as botInfos and must not be reported as a blocked state.
        for row in rows:
            if row[3] == 'Channel':
                self.assertEqual(row[6], '', 'channel record reported a Blocked value')

    def test_settings_structure(self):
        from scripts.artifacts.telegramAccounts import telegramSettings
        headers, rows, _ = telegramSettings.__wrapped__(_ListContext(self.paths))
        self.assertTrue(rows, 'telegramSettings parsed no rows')
        self.assert_row_shape(headers, rows)
        settings_seen = set()
        for row in rows:
            self.assert_matches(row[0], r'^(Shared|Account \d+)$', 'Scope')
            self.assertIsInstance(row[3], int)      # Key ID
            self.assertTrue(row[2], 'empty settings value')
            settings_seen.add(row[3])
        # The headline settings are reported even when the user never changed
        # them, so their key IDs are always present for each store that exists.
        self.assertIn(1020, settings_seen)          # save to Photos (per account)
        if any(p.replace(os.sep, '/').endswith('/accounts-metadata/db/db_sqlite')
               for p in self.paths):
            self.assertIn(1002, settings_seen)      # media auto-download (shared)


class _ListContext(_Context):
    """A context over several found files, as multi-path artifacts receive."""

    def __init__(self, paths):     # pylint: disable=super-init-not-called
        self.paths = [str(p) for p in paths]

    def get_files_found(self):
        return self.paths


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class WireLocalTest(LocalCorpusTestCase):
    """Structural checks for the five Wire artifacts.

    The files are those the artifacts' own `paths` globs select, copied once per class
    with their path from the AppGroup folder on, because the artifacts pair the account
    file with the app group plist and the database with the cache of the same account.
    Media check-in is stubbed: it needs a report folder, and what it is handed is checked
    here instead.
    """

    ANCHOR = 'AppGroup/'
    _temp = None
    paths = []

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # pylint: disable-next=consider-using-with
        cls._temp = tempfile.TemporaryDirectory()
        cls.paths = cls.fetch_wire_tree(Path(cls._temp.name))

    @classmethod
    def tearDownClass(cls):
        if cls._temp:
            cls._temp.cleanup()
        super().tearDownClass()

    @classmethod
    def fetch_wire_tree(cls, root):
        """Copy every file a Wire artifact's paths glob matches, keeping the AppGroup tail."""
        patterns = {pattern for info in wire.__artifacts_v2__.values() for pattern in
                    (info['paths'] if isinstance(info['paths'], tuple) else (info['paths'],))}
        found = []
        source = Path(LOCAL_IMAGE)

        def wanted(name):
            normalized = 'root/' + name.replace(os.sep, '/').lstrip('/')
            return cls.ANCHOR in normalized and any(
                fnmatch.fnmatchcase(normalized, pattern) for pattern in patterns)

        def destination_for(name):
            normalized = name.replace(os.sep, '/')
            destination = root / normalized[normalized.index(cls.ANCHOR):]
            destination.parent.mkdir(parents=True, exist_ok=True)
            return destination

        if source.is_dir():
            for candidate in source.rglob('*'):
                relative = str(candidate.relative_to(source))
                if candidate.is_file() and wanted(relative):
                    destination = destination_for(relative)
                    shutil.copy2(candidate, destination)
                    found.append(str(destination))
        else:
            with zipfile.ZipFile(source) as archive:
                for name in archive.namelist():
                    if not name.endswith('/') and wanted(name):
                        destination = destination_for(name)
                        with archive.open(name) as member, open(destination, 'wb') as out:
                            shutil.copyfileobj(member, out)
                        found.append(str(destination))
        # The main database first, as get_file_path takes the first match.
        return sorted(found, key=lambda p: (not p.endswith('/store.wiredatabase'), p))

    def setUp(self):
        super().setUp()
        if not any(p.endswith('/store.wiredatabase') for p in self.paths):
            self.skipTest(f'no Wire store.wiredatabase in {LOCAL_IMAGE}')

    def assert_image(self, data, label):
        """Bytes the report would sniff as an image, as check_in_embedded_media does.

        A failure reports the sniffed type and the leading signature bytes, which name a
        file format and carry no image content.
        """
        mime = guess_mime(data) or ''
        self.assertTrue(mime.startswith('image/'),
                        f'{label} sniffed as {mime or "unknown"}; '
                        f'{len(data)} bytes, signature {data[:12].hex()}')

    def run_artifact(self, func):
        """Headers as plain names and rows as dicts, with media check-in recorded."""
        handed = []

        def media(path, *args, **kwargs):     # pylint: disable=unused-argument
            handed.append(Path(path))
            return 'media'

        def embedded(source, data, name):     # pylint: disable=unused-argument
            handed.append(data)
            return 'media'

        with mock.patch.object(wire, 'check_in_media', side_effect=media), \
                mock.patch.object(wire, 'check_in_embedded_media', side_effect=embedded):
            # The Wire artifacts call context() to reach the context object.
            headers, rows, _ = func.__wrapped__(lambda: _ListContext(self.paths))
        self.assert_row_shape(headers, rows)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows], handed

    def test_accounts_structure(self):
        rows, handed = self.run_artifact(wire.wireAccountFiles)
        self.assertTrue(rows, 'no account file parsed')
        for row in rows:
            self.assert_matches(row['Account ID'], r'^[0-9A-Fa-f-]{36}( \(file name [0-9A-F-]{36}\))?$',
                                'Account ID')
            self.assert_matches(row['Selected'], r'^(Yes|No|)$', 'Selected')
            for flag in ('Uses Company Login', 'Has Password'):
                self.assertIn(row[flag], (True, False, None), f'{flag} is not a stored boolean')
        for data in handed:
            self.assert_image(data, 'account picture')
        selected = sum(row['Selected'] == 'Yes' for row in rows)
        self.assertLessEqual(selected, 1, 'more than one account is selected')

    def test_messages_structure(self):
        rows, handed = self.run_artifact(wire.wireMessages)
        self.assertTrue(rows, 'no message parsed')
        for row in rows:
            self.assert_plausible_timestamp(row['Date / Time'])
            self.assert_plausible_timestamp(row['Call Connected'])
            self.assert_matches(row['Direction'], r'^(Incoming|Outgoing|)$', 'Direction')
            self.assert_matches(row['Placement'] or '', r'^(Visible|Hidden|)$', 'Placement')
            if row['Call Connected']:
                self.assertEqual(row['Message Type'], 'Call')
                self.assertLessEqual(row['Call Connected'], row['Date / Time'])
            if row['Call Duration (seconds)'] is not None:
                self.assertEqual(row['Message Type'], 'Call')
                self.assertGreaterEqual(row['Call Duration (seconds)'], 0)
            if row['Conversation ID']:
                self.assert_matches(row['Conversation ID'], r'^[0-9a-f-]{36}$', 'Conversation ID')
                self.assertTrue(row['Conversation'], 'a conversation with an ID has no label')
        self.assertEqual(len(handed), sum(bool(row['Media']) for row in rows))

    def test_one_on_one_label_is_not_the_self_user(self):
        """A one-on-one conversation is named after the other user, never the account itself."""
        rows, _ = self.run_artifact(wire.wireMessages)
        self_names = {row['Display Name'] for row in rows
                      if row['Direction'] == 'Outgoing' and row['Display Name']}
        one_on_one = [row for row in rows if row['Conversation Type'] == 'One-on-one']
        if not one_on_one:
            self.skipTest('no one-on-one conversation with messages in this image')
        labelled_self = sum(row['Conversation'] in self_names for row in one_on_one)
        self.assertEqual(labelled_self, 0,
                         f'{labelled_self} of {len(one_on_one)} one-on-one rows carry the self user\'s name')

    def test_media_listing_agrees_with_messages(self):
        media_rows, handed = self.run_artifact(wire.wireMedia)
        message_rows, _ = self.run_artifact(wire.wireMessages)
        self.assertEqual(len(handed), len(media_rows), 'not every cache file was checked in')
        for row in media_rows:
            self.assert_plausible_timestamp(row['Message Date / Time'])
            self.assert_matches(row['Cache File Name'], r'^[0-9a-f]{64}$', 'Cache File Name')
            self.assert_matches(row['Format'] or '',
                                r'^((none|original|medium|preview)( \(encrypted\))?|)$', 'Format')
            self.assertEqual(bool(row['Format']), bool(row['Message Date / Time']),
                             'a matched file lacks its message time, or the reverse')
            self.assertGreater(row['Size (bytes)'], 0)
        matched = sum(bool(row['Format']) for row in media_rows)
        with_media = sum(bool(row['Media']) for row in message_rows)
        self.assertLessEqual(with_media, matched,
                             'more messages show media than cache files were matched')

    def test_contacts_structure(self):
        rows, handed = self.run_artifact(wire.wireContacts)
        self.assertTrue(rows, 'no user parsed')
        self.assertLessEqual(sum(row['Self'] == 'Yes' for row in rows), 1, 'more than one self user')
        known = {'Invalid', 'Accepted', 'Pending', 'Ignored', 'Blocked', 'Sent', 'Cancelled',
                 'Blocked (missing legal hold consent)', None}
        for row in rows:
            self.assert_matches(row['Self'], r'^(Yes|)$', 'Self')
            self.assertTrue(row['Connection Status'] in known or isinstance(row['Connection Status'], int),
                            f'connection status shape {_redact(row["Connection Status"])}')
            if row['User ID']:
                self.assert_matches(row['User ID'], r'^[0-9a-f-]{36}$', 'User ID')
        for data in handed:
            self.assert_image(data, 'cached profile picture')

    def test_users_and_clients_structure(self):
        rows, _ = self.run_artifact(wire.wireAccount)
        self.assertTrue(rows, 'no user parsed')
        for row in rows:
            for column in ('Activation Date', 'Discovery Date', 'Last Active Date'):
                self.assert_plausible_timestamp(row[column])


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class FindMySearchpartydLocalTest(LocalCorpusTestCase):
    """The searchpartyd records open with the extraction's own keychain, and every one becomes a row.

    The records are encrypted with a key from the keychain, so the check that matters is that no
    record of a reported type is dropped: a regression in the key lookup shows up as fewer rows
    than files, without any value from the image being compared.
    """

    ANCHOR = 'mobile/Library/com.apple.icloud.searchpartyd/'
    TYPES = ('BeaconEstimatedLocation', 'OwnedBeacons', 'SharedBeacons', 'BeaconNamingRecord',
             'LeashRecords', 'WildModeAssociationRecord', 'SafeLocations')
    STORES = ('Observations.db', 'Observations.db-wal', 'ItemSharingKeys.db', 'ItemSharingKeys.db-wal')
    KEYCHAIN = 'extra/KeychainDump/backup_keychain_v2.plist'
    UUID = r'^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$'

    def setUp(self):
        super().setUp()
        self.keychain = self.fetch(self.KEYCHAIN)
        if not self.keychain:
            self.skipTest(f'{self.KEYCHAIN} not present in {LOCAL_IMAGE}')
        self.paths = self.fetch_records()
        if not self.paths:
            self.skipTest(f'no searchpartyd records in {LOCAL_IMAGE}')
        findMySearchpartyd._key_cache.clear()  # pylint: disable=protected-access
        for patcher in (mock.patch.object(findMySearchpartyd, 'active_keychain_path',
                                          return_value=str(self.keychain)),
                        mock.patch.object(findMySearchpartyd, 'logfunc')):
            patcher.start()
            self.addCleanup(patcher.stop)

    def fetch_records(self):
        """Copy the record files out of the image, keeping the folder below the store."""
        found = []
        source = Path(LOCAL_IMAGE)

        def wanted(name):
            name = name.replace(os.sep, '/')
            if self.ANCHOR not in name:
                return None
            tail = name[name.rindex(self.ANCHOR):]
            if '..' in tail.split('/'):
                return None
            if tail[len(self.ANCHOR):] in self.STORES:
                return tail
            if not name.endswith('.record'):
                return None
            return tail if tail[len(self.ANCHOR):].split('/')[0] in self.TYPES else None

        def copy(tail, reader):
            root = Path(self.temp_dir.name).resolve()
            destination = (root / tail).resolve()
            if root not in destination.parents:
                return
            destination.parent.mkdir(parents=True, exist_ok=True)
            with reader() as member, open(destination, 'wb') as out:
                shutil.copyfileobj(member, out)
            found.append(str(destination))

        if source.is_dir():
            for candidate in source.rglob('*'):
                tail = wanted(str(candidate))
                if tail and candidate.is_file():
                    copy(tail, lambda c=candidate: open(c, 'rb'))
        else:
            with zipfile.ZipFile(source) as archive:
                for name in archive.namelist():
                    tail = wanted(name)
                    if tail:
                        copy(tail, lambda n=name: archive.open(n))
        return found

    def count(self, record_type):
        return sum(f'/{record_type}/' in path.replace(os.sep, '/') for path in self.paths)

    def run_artifact(self, func):
        context = mock.Mock()
        context.get_files_found.return_value = list(self.paths)
        context.get_report_folder.return_value = os.path.join(self.temp_dir.name, 'report')
        headers, rows, _ = func.__wrapped__(context)
        self.assert_row_shape(headers, rows)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_every_record_becomes_a_row(self):
        for func, record_type in ((findMySearchpartyd.findMyBeaconEstimatedLocations,
                                   'BeaconEstimatedLocation'),
                                  (findMySearchpartyd.findMyOwnedBeacons, 'OwnedBeacons'),
                                  (findMySearchpartyd.findMyBeaconNames, 'BeaconNamingRecord'),
                                  (findMySearchpartyd.findMySharedBeacons, 'SharedBeacons'),
                                  (findMySearchpartyd.findMyUnwantedTrackerAlerts,
                                   'WildModeAssociationRecord'),
                                  (findMySearchpartyd.findMySafeLocations, 'SafeLocations')):
            rows = self.run_artifact(func)
            self.assertEqual(len(rows), self.count(record_type),
                             f'{record_type}: fewer rows than record files')

    def test_estimated_location_structure(self):
        for row in self.run_artifact(findMySearchpartyd.findMyBeaconEstimatedLocations):
            self.assert_plausible_timestamp(row['Timestamp'])
            self.assert_plausible_timestamp(row['Scan Date'])
            self.assertTrue(isinstance(row['Latitude'], float), 'Latitude is not a float')
            self.assertTrue(isinstance(row['Longitude'], float), 'Longitude is not a float')
            self.assertTrue(-90 <= row['Latitude'] <= 90 and -180 <= row['Longitude'] <= 180,
                            'coordinate out of range')
            self.assertIn(row['Beacon Record'], ('OwnedBeacons', 'SharedBeacons', ''))
            self.assert_matches(row['Beacon Identifier'], self.UUID, 'Beacon Identifier')

    def test_owned_and_shared_structure(self):
        for row in self.run_artifact(findMySearchpartyd.findMyOwnedBeacons):
            self.assert_plausible_timestamp(row['Pairing Date'])
            self.assert_plausible_timestamp(row['Latest Estimated Location Timestamp'])
            self.assert_matches(row['Identifier'], self.UUID, 'Identifier')
            self.assertTrue(isinstance(row['Estimated Location Records'], int),
                            'Estimated Location Records is not an integer')
        for row in self.run_artifact(findMySearchpartyd.findMySharedBeacons):
            self.assert_plausible_timestamp(row['Share Date'])
            self.assert_matches(row['Identifier'], self.UUID, 'Identifier')

    def test_unwanted_tracker_structure(self):
        alerts = self.run_artifact(findMySearchpartyd.findMyUnwantedTrackerAlerts)
        for row in alerts:
            self.assert_plausible_timestamp(row['Trigger Date'])
            self.assert_matches(row['Identifier'], self.UUID, 'Identifier')
        locations = self.run_artifact(findMySearchpartyd.findMyUnwantedTrackerLocations)
        self.assertEqual(len(locations), sum(row['Locations'] for row in alerts),
                         'location rows differ from the alerts\' location counts')
        for row in locations:
            self.assert_plausible_timestamp(row['Timestamp'])
            self.assertTrue(-90 <= row['Latitude'] <= 90 and -180 <= row['Longitude'] <= 180,
                            'coordinate out of range')


    def test_shared_beacon_names(self):
        """The number of named shared beacon rows equals the number whose identifier has a BeaconAttributes name."""
        if not any(path.replace(os.sep, '/').endswith('/ItemSharingKeys.db') for path in self.paths):
            self.skipTest(f'no searchpartyd ItemSharingKeys.db in {LOCAL_IMAGE}')
        rows = self.run_artifact(findMySearchpartyd.findMySharedBeacons)
        stores = sum(path.replace(os.sep, '/').endswith('/ItemSharingKeys.db') for path in self.paths)
        copies = list(Path(self.temp_dir.name, 'report').rglob('ItemSharingKeys.db'))
        self.assertEqual(len(copies), stores, 'an ItemSharingKeys.db was not decrypted')
        attributed = set()
        for copy in copies:
            connection = sqlite3.connect(f'{copy.as_uri()}?mode=ro', uri=True)
            try:
                attributed |= {row[0].upper() for row in connection.execute(
                    "SELECT beaconIdentifier FROM BeaconAttributes WHERE name != ''")}
            finally:
                connection.close()
        expected = sum(row['Identifier'].upper() in attributed for row in rows)
        named = sum(bool(row['Name']) for row in rows)
        self.assertTrue(named == expected, f'{named} named shared beacon rows, {expected} expected')

    def test_daily_addresses(self):
        """Daily addresses have the advertised address shape, and each MAC Address is the start of its
        advertisement key."""
        rows = self.run_artifact(findMySearchpartyd.findMyBeaconDailyAddresses)
        stores = findMySearchpartyd._read_store(self.paths)  # pylint: disable=protected-access
        usable = {findMySearchpartyd._text(record.get('identifier')).upper()  # pylint: disable=protected-access
                  for records in stores.values() for _path, record in records.get('OwnedBeacons', [])
                  if findMySearchpartyd._key_data(record, 'secondarySharedSecret')}  # pylint: disable=protected-access
        derived = {row['Beacon Identifier'].upper() for row in rows}
        self.assertTrue(derived == usable,
                        f'{len(derived)} beacons with daily addresses, {len(usable)} with a secondarySharedSecret')
        for row in rows:
            self.assert_matches(row['MAC Address'], r'^[c-f][0-9a-f](:[0-9a-f]{2}){5}$', 'MAC Address')
            self.assert_matches(row['Advertisement Key (hex)'], r'^[0-9a-f]{56}$', 'Advertisement Key (hex)')
            self.assertTrue(row['Advertisement Key (hex)'][2:12] == row['MAC Address'].replace(':', '')[2:],
                            'MAC Address is not the start of the advertisement key')

    def test_observed_advertisements(self):
        """Observations.db opens with the extraction's keychain, every advertisement of the current
        state becomes a Live row, and no Recovered row repeats one."""
        store = [path for path in self.paths if path.replace(os.sep, '/').endswith('/Observations.db')]
        if not store:
            self.skipTest(f'no searchpartyd Observations.db in {LOCAL_IMAGE}')
        rows = self.run_artifact(findMySearchpartyd.findMyObservedAdvertisements)
        copies = list(Path(self.temp_dir.name, 'report').rglob('Observations.db'))
        self.assertEqual(len(copies), len(store), 'a store was not decrypted')
        current = set()
        unlocated = 0
        for copy in copies:
            connection = sqlite3.connect(f'{copy.as_uri()}?mode=ro', uri=True)
            try:
                current |= {row[0] for row in connection.execute('SELECT advId FROM ObservedAdvertisementLocation')}
                unlocated += connection.execute(
                    'SELECT count(*) FROM ObservedAdvertisement WHERE advId NOT IN '
                    '(SELECT advId FROM ObservedAdvertisementLocation)').fetchone()[0]
            finally:
                connection.close()
        live = [row['Advertisement ID'] for row in rows if row['Record Origin'] == 'Live']
        recovered = [row['Advertisement ID'] for row in rows if row['Record Origin'] == 'Recovered']
        # Compared without assertEqual, so a failure prints counts and no advId from the image.
        self.assertTrue(sorted(live) == sorted(current),
                        f'Live rows differ from the current located advertisements ({len(live)} rows, '
                        f'{len(current)} advertisements)')
        days = self.run_artifact(findMySearchpartyd.findMyObservedAdvertisementDays)
        counted = sum(row['Advertisements'] - row['Recovered Advertisements'] for row in days)
        self.assertTrue(counted == unlocated,
                        f'{counted} current advertisements counted per day, {unlocated} without a location')
        self.assertFalse(bool(set(recovered) & set(live)), 'a Recovered row repeats a Live one')
        self.assertEqual(len(recovered), len(set(recovered)), 'a Recovered row is repeated')
        for row in rows:
            self.assert_plausible_timestamp(row['Scan Date'])
            self.assert_plausible_timestamp(row['Location Timestamp'])
            self.assert_matches(row['macAddress (hex)'], r'^([0-9a-f]{2}:){5}[0-9a-f]{2}$', 'macAddress (hex)')
            if row['Beacon Identifier']:
                self.assert_matches(row['Beacon Identifier'], self.UUID, 'Beacon Identifier')
            if row['Latitude'] != '':
                self.assertTrue(-90 <= row['Latitude'] <= 90 and -180 <= row['Longitude'] <= 180,
                                'coordinate out of range')


if __name__ == '__main__':
    unittest.main()
