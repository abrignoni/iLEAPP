"""The WiFi plist artifacts read each value at the level where it is stored. All data here is synthetic."""
import datetime
import fnmatch
import inspect
import io
import plistlib
import tarfile
import tempfile
import unittest
from pathlib import Path

from scripts.artifacts import appleWifiPlist as module

KNOWN = 'Library/Preferences/com.apple.wifi.known-networks.plist'
LIST = 'Library/Preferences/com.apple.wifi.plist'
PRIVATE = 'Library/Preferences/com.apple.wifi-private-mac-networks.plist'
ARCHIVE = 'DiagnosticLogs/sysdiagnose_test.tar.gz'


def day(number):
    return datetime.datetime(2024, 1, number, 10, 0, 0)


def utc(number):
    return day(number).replace(tzinfo=datetime.timezone.utc)


class Context:
    def __init__(self, root, artifact):
        self.root = Path(root)
        self.patterns = module.__artifacts_v2__[artifact]['paths']

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()
                and any(fnmatch.fnmatch(path.as_posix(), pattern) for pattern in self.patterns)]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def run(artifact, archived_as=KNOWN, **plists):
    """Rows as dictionaries, from the files the artifact's own paths select.

    plists: known, listed and private go on disk, archived goes in a sysdiagnose archive under the archived_as name.
    """
    with tempfile.TemporaryDirectory() as root:
        for name, target in (('known', KNOWN), ('listed', LIST), ('private', PRIVATE)):
            if name in plists:
                path = Path(root) / target
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(plistlib.dumps(plists[name]))
        if 'archived' in plists:
            path = Path(root) / ARCHIVE
            path.parent.mkdir(parents=True)
            data = plistlib.dumps(plists['archived'])
            member = tarfile.TarInfo('sysdiagnose_test/WiFi/' + Path(archived_as).name)
            member.size = len(data)
            with tarfile.open(path, 'w:gz') as archive:
                archive.addfile(member, io.BytesIO(data))
        headers, rows, _ = inspect.unwrap(getattr(module, artifact))(Context(root, artifact))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    assert all(len(row) == len(names) for row in rows)
    return names, [dict(zip(names, row)) for row in rows]


def known(**entry):
    return {'wifi.network.ssid.Test': {'SSID': b'Test', **entry}}


def scanned(**entry):
    return {'List of scanned networks with private mac': [{'SSID_STR': 'Test', **entry}]}


def listed(**entry):
    return {'List of known networks': [{'SSID_STR': 'Test', **entry}]}


class KnownNetworks(unittest.TestCase):
    def cell(self, column, **plists):
        _, rows = run('appleWifiKnownNetworks', **plists)
        self.assertEqual(len(rows), 1)
        return rows[0][column]

    def test_carplay_is_read_from_both_levels(self):
        self.assertIs(self.cell('Carplay Network', known=known(CarPlayNetwork=False)), False)
        self.assertIs(self.cell('Carplay Network', known=known(CarPlayNetwork=True)), True)
        self.assertIs(self.cell('Carplay Network', known=known(__OSSpecific__={'CARPLAY_NETWORK': True})), True)
        self.assertEqual(self.cell('Carplay Network', known=known()), '')

    def test_list_entry_captive_hidden_and_disabled_reason(self):
        entry = listed(CaptiveNetwork=True, HIDDEN_NETWORK=False, networkDisabledReason='TestReason')
        self.assertIs(self.cell('Captive Network', listed=entry), True)
        self.assertIs(self.cell('Hidden', listed=entry), False)
        self.assertEqual(self.cell('Disabled Reason', listed=entry), 'TestReason')

    def test_home_state_is_as_stored_at_either_level(self):
        for value in (0, 1, 2):
            self.assertEqual(self.cell('Home State (as stored)', known=known(NetworkOfInterestHomeState=value)), value)
            nested = known(__OSSpecific__={'NetworkOfInterestHomeState': value})
            self.assertEqual(self.cell('Home State (as stored)', known=nested), value)
        self.assertEqual(self.cell('Home State (as stored)', known=known()), '')

    def test_disabled_reason_without_auto_join_disabled(self):
        entry = known(__OSSpecific__={'networkDisabledReason': 'TestReason'})
        self.assertEqual(self.cell('Disabled Reason', known=entry), 'TestReason')
        self.assertEqual(self.cell('Auto Join Disabled', known=entry), '')
        self.assertIs(self.cell('Auto Join Disabled', known=known(AutoJoinDisabled=True)), True)


class KnownNetworksTimes(unittest.TestCase):
    def test_list_entry_dates(self):
        names, rows = run('appleWifiKnownNetworksTimes', listed=listed(
            addedAt=day(1), WhitelistedCaptiveNetworkProbeDate=day(2), CaptiveWebSheetLoginDate=day(3),
            networkDisabledTimestamp=day(4), BSSID='0:1:2:3:4:5'))
        self.assertEqual(names[-3:], ['SSID', 'BSSID', 'Source File'])
        self.assertEqual(rows[0]['Added At'], utc(1))
        self.assertEqual(rows[0]['Whitelisted Captive Network Probe Date'], utc(2))
        self.assertEqual(rows[0]['Captive Web Sheet Login Date'], utc(3))
        self.assertEqual(rows[0]['Disabled Timestamp'], utc(4))
        self.assertEqual((rows[0]['SSID'], rows[0]['BSSID']), ('Test', '00:01:02:03:04:05'))

    def test_known_networks_dates(self):
        _, rows = run('appleWifiKnownNetworksTimes', known=known(
            UpdatedAt=day(1), JoinedByUserAt=day(2),
            __OSSpecific__={'networkDisabledTimestamp': day(3), 'prevJoined': day(4)}))
        self.assertEqual([rows[0][name] for name in ('Last Updated', 'User Joined', 'Disabled Timestamp',
                                                     'Previous Joined')], [utc(1), utc(2), utc(3), utc(4)])

    def test_disabled_until_and_home_state_dates(self):
        _, rows = run('appleWifiKnownNetworksTimes', known=known(
            NetworkOfInterestHomeStateUpdatedAt=day(1),
            __OSSpecific__={'WiFiNetworkDisabledUntilDate': day(2)}), listed=listed(addedAt=day(3)))
        cells = {row['Added At']: (row['Network Of Interest Home State Updated At'],
                                   row['WiFi Network Disabled Until Date']) for row in rows}
        self.assertEqual(cells, {'': (utc(1), utc(2)), utc(3): ('', '')})


class BssList(unittest.TestCase):
    ROAMED = {'BSSID': 'a:1:2:3:4:5', 'CHANNEL': 6, 'CHANNEL_FLAGS': 10, 'lastRoamed': day(5)}
    LOCATION = {'LocationLatitude': 1.5, 'LocationLongitude': 2.5, 'LocationAccuracy': 30.0,
                'LocationTimestamp': day(6)}

    def test_known_bss_list_under_os_specific_on_disk_and_in_an_archive(self):
        plist = known(__OSSpecific__={'networkKnownBSSListKey': [self.ROAMED]})
        _, rows = run('appleWifiBSSList', known=plist, archived=plist)
        self.assertEqual([(row['Last Associated/Roamed At'], row['SSID'], row['BSSID'], row['Channel'],
                           row['Channel Flags']) for row in rows],
                         [(utc(5), 'Test', '0a:01:02:03:04:05', 6, 10)] * 2)
        self.assertEqual(sorted('sysdiagnose_test.tar.gz' in row['Source File'] for row in rows), [False, True])

    def test_location_on_the_record_or_under_its_location_key(self):
        record = {'BSSID': 'a:1:2:3:4:5', 'IPv4NetworkSignature': 'IPv4.Router=192.0.2.1'}
        _, rows = run('appleWifiBSSList', known=known(BSSList=[
            {**record, **self.LOCATION}, {**record, 'Location': self.LOCATION}, record]))
        found = [(row['Latitude'], row['Longitude'], row['Location Accuracy'], row['Location Timestamp'])
                 for row in rows]
        self.assertEqual(found, [(1.5, 2.5, 30.0, utc(6))] * 2 + [('', '', '', '')])
        self.assertEqual({row['IPv4 Network Signature'] for row in rows}, {'IPv4.Router=192.0.2.1'})

    def test_scanned_network_records_with_a_location_on_disk_and_in_an_archive(self):
        plist = scanned(networkKnownBSSListKey=[{
            **self.ROAMED, 'IPv4NetworkSignature': 'IPv4.Router=192.0.2.1', 'networkLocnLat': 1.5,
            'networkLocnLong': 2.5, 'networkLocnAccuracy': 30.0, 'networkLocnTimestamp': day(6)}])
        _, rows = run('appleWifiBSSList', archived_as=PRIVATE, private=plist, archived=plist)
        self.assertEqual([tuple(row.values())[:-1] for row in rows],
                         [(utc(5), utc(6), 'Test', '0a:01:02:03:04:05', 10, 6, 'IPv4.Router=192.0.2.1',
                           30.0, 1.5, 2.5)] * 2)


class ScannedPrivate(unittest.TestCase):
    def test_list_in_either_plist_on_disk_and_in_an_archive(self):
        _, rows = run('appleWifiScannedPrivate', archived_as=LIST, private=scanned(addedAt=day(1)),
                      listed=scanned(addedAt=day(2)), archived=scanned(addedAt=day(3)))
        self.assertEqual(sorted(row['Added At'] for row in rows), [utc(1), utc(2), utc(3)])

    def test_headers_use_the_stored_names(self):
        names, _ = run('appleWifiScannedPrivate')
        self.assertIn('Private MAC Address In Use', names)
        self.assertIn('Private MAC Address Value', names)


if __name__ == '__main__':
    unittest.main()
