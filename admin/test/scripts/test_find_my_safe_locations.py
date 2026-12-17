"""findMySafeLocations reads the SafeLocations records of searchpartyd.

Each record is built with the keys and value types of the decrypted SafeLocations records of the public
iphone11_ios17 image (also seen on a private sample): name, latitude, longitude, radius (real), type,
referenceFrame and approvalState (integers), associatedBeacons (a list of identifiers), identifier and
cloudKitMetadata (bytes). Every value is invented. The cases are the path patterns, one row per record
with the stored values, beacon names from a BeaconNamingRecord or else from BeaconAttributes, names
joined only within one searchpartyd folder, and a record that does not verify (logged, no row).
"""
# pylint: disable=no-member,protected-access
import fnmatch
import os
import plistlib
import tempfile
import unittest
from unittest import mock

from Crypto.Cipher import AES

from scripts.artifacts import findMySearchpartyd as spd

KEY = bytes(range(32))
NONCE = bytes(range(16))
PLACE = 'AAAAAAAA-0000-4000-8000-000000000001'
TAG_A = '11111111-2222-3333-4444-555555555555'
TAG_B = '66666666-7777-8888-9999-AAAAAAAAAAAA'
TAG_C = 'BBBBBBBB-CCCC-DDDD-EEEE-FFFFFFFFFFFF'


def record_bytes(document, key=KEY):
    cipher = AES.new(key, AES.MODE_GCM, nonce=NONCE)
    ciphertext, tag = cipher.encrypt_and_digest(plistlib.dumps(document, fmt=plistlib.FMT_BINARY))
    return plistlib.dumps([NONCE, tag, ciphertext], fmt=plistlib.FMT_BINARY)


def place(identifier=PLACE, name='Example place', beacons=(TAG_A, TAG_B, TAG_C), kind=2):
    return {'name': name, 'latitude': 45.5, 'longitude': 9.25, 'radius': 80.0, 'type': kind,
            'referenceFrame': 0, 'approvalState': 1, 'associatedBeacons': list(beacons),
            'identifier': identifier, 'cloudKitMetadata': b'\x00' * 16}


class Context:
    def __init__(self, files, root=''):
        self.files = files
        self.root = root

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return os.path.relpath(path, self.root) if self.root else os.path.basename(path)


class SafeLocations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        spd._key_cache.clear()
        for name, value in (('logfunc', mock.Mock()), ('active_keychain_path', mock.Mock(return_value='k')),
                            ('load_keychain_entries', mock.Mock(return_value=[
                                {'agrp': 'com.apple.icloud.searchpartyd', 'svce': b'BeaconStore',
                                 'acct': b'BeaconStoreKey', 'v_Data': KEY}]))):
            patcher = mock.patch.object(spd, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, store, relative, raw):
        path = os.path.join(self.tmp, store, 'mobile', 'Library', spd.STORE_DIR, relative)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as record_file:
            record_file.write(raw)
        return path

    def run_artifact(self, files, attributes=None):
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=(attributes or {}, []))):
            return spd.findMySafeLocations.__wrapped__(Context(files))

    def test_paths_match_the_records_and_not_their_neighbours(self):
        patterns = spd.__artifacts_v2__['findMySafeLocations']['paths']
        for path, expected in (
                ('/x/private/var/mobile/Library/com.apple.icloud.searchpartyd/SafeLocations/A.record', True),
                ('/x/private/var/mobile/Library/com.apple.icloud.searchpartyd/BeaconNamingRecord/B/C.record', True),
                ('/x/private/var/mobile/Library/com.apple.icloud.searchpartyd/ItemSharingKeys.db-wal', True),
                ('/x/private/var/mobile/Library/Caches/com.apple.findmy.fmipcore/SafeLocations.data', False),
                ('/x/private/var/mobile/Library/com.apple.icloud.searchpartyd/SafeLocations/A.record.bak', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_one_row_per_record_with_the_names_of_its_items(self):
        files = [self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place())),
                 self.write('a', 'BeaconNamingRecord/n1/n1.record',
                            record_bytes({'associatedBeacon': TAG_A.lower(), 'name': 'Example keys'}))]
        attributes = {spd._store_root(files[0]): {TAG_B.upper(): ('Example bag', '')}}
        headers, rows, source = self.run_artifact(files, attributes)
        self.assertEqual(headers[:3], ('Name', ('Latitude', 'latitude'), ('Longitude', 'longitude')))
        self.assertEqual(rows, [('Example place', 45.5, 9.25, 80.0, 2, 1, 'Example keys, Example bag',
                                 f'{TAG_A}, {TAG_B}, {TAG_C}', PLACE)])
        self.assertIn(files[0], source.split('\n'))

    def test_names_join_only_within_one_searchpartyd_folder(self):
        files = [self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A,)))),
                 self.write('b', 'BeaconNamingRecord/n1/n1.record',
                            record_bytes({'associatedBeacon': TAG_A, 'name': 'Other store'}))]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(rows[0][6:8], ('', TAG_A))

    def test_a_record_that_does_not_verify_gives_no_row(self):
        good = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(name='', kind=1)))
        bad = self.write('a', 'SafeLocations/other.record', record_bytes(place(identifier='other'), key=bytes(32)))
        _, rows, source = self.run_artifact([good, bad])
        self.assertEqual([(row[0], row[4], row[8]) for row in rows], [('', 1, PLACE)])
        self.assertNotIn(bad, source.split('\n'))
        self.assertIn('did not verify', ' '.join(str(c.args[0]) for c in spd.logfunc.call_args_list))

    def test_item_rows_preserve_unnamed_repeated_and_comma_names_with_source(self):
        naming_a = self.write('a', 'BeaconNamingRecord/n1/n1.record',
                              record_bytes({'associatedBeacon': TAG_A.lower(), 'name': 'Keys, car', 'identifier': 'NAME-1'}))
        naming_c = self.write('a', 'BeaconNamingRecord/n2/n2.record',
                              record_bytes({'associatedBeacon': TAG_C.lower(), 'name': 'Keys, car', 'identifier': 'NAME-2'}))
        safe = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A, TAG_B, TAG_C))))
        files = [safe, naming_a, naming_c]
        attributes = {spd._store_root(safe): {}}
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=(attributes, []))):
            headers, rows, source = spd.findMySafeLocationItems.__wrapped__(Context(files))
        self.assertEqual(headers, ('Place Name', 'Beacon Name', 'Beacon Identifier',
                                   'Name Record', 'Name Record Identifier', 'Place Identifier'))
        self.assertEqual(rows, [
            ('Example place', 'Keys, car', TAG_A, 'BeaconNamingRecord', 'NAME-1', PLACE),
            ('Example place', '', TAG_B, '', '', PLACE),
            ('Example place', 'Keys, car', TAG_C, 'BeaconNamingRecord', 'NAME-2', PLACE),
        ])
        sources = source.split('\n')
        self.assertIn(safe, sources)
        self.assertIn(naming_a, sources)
        self.assertIn(naming_c, sources)

    def test_item_rows_trace_item_sharing_keys_and_keep_kml_one_row_per_place(self):
        safe = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A, TAG_B))))
        attr_db = os.path.join(self.tmp, 'a', 'mobile', 'Library', spd.STORE_DIR, 'ItemSharingKeys.db')
        attributes = {spd._store_root(safe): {TAG_B.upper(): ('Shared Bag', '')}}
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=(attributes, [attr_db]))):
            _h, item_rows, item_source = spd.findMySafeLocationItems.__wrapped__(Context([safe]))
        self.assertEqual(item_rows, [
            ('Example place', '', TAG_A, '', '', PLACE),
            ('Example place', 'Shared Bag', TAG_B, 'BeaconAttributes', '', PLACE),
        ])
        self.assertIn(attr_db, item_source.split('\n'))
        self.assertIn('kml', spd.__artifacts_v2__['findMySafeLocations']['output_types'])
        self.assertNotIn('kml', spd.__artifacts_v2__['findMySafeLocationItems']['output_types'])
        _ph, place_rows, _ps = self.run_artifact([safe], attributes)
        self.assertEqual(len(place_rows), 1)

    def test_multiple_naming_records_for_same_beacon_keep_one_item_row(self):
        naming_1 = self.write('a', 'BeaconNamingRecord/n1/n1.record',
                              record_bytes({'associatedBeacon': TAG_A, 'name': 'Keys, car', 'identifier': 'NAME-1'}))
        naming_2 = self.write('a', 'BeaconNamingRecord/n2/n2.record',
                              record_bytes({'associatedBeacon': TAG_A, 'name': 'Keys, car', 'identifier': 'NAME-2'}))
        naming_3 = self.write('a', 'BeaconNamingRecord/n3/n3.record',
                              record_bytes({'associatedBeacon': TAG_A, 'name': 'House keys', 'identifier': 'NAME-3'}))
        safe = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A,))))
        files = [safe, naming_1, naming_2, naming_3]
        attributes = {spd._store_root(safe): {}}
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=(attributes, []))):
            _h, rows, source = spd.findMySafeLocationItems.__wrapped__(Context(files, self.tmp))
            _ph, place_rows, _ps = spd.findMySafeLocations.__wrapped__(Context(files, self.tmp))
        self.assertEqual(rows, [(
            'Example place',
            'Keys, car, House keys',
            TAG_A,
            'BeaconNamingRecord',
            'NAME-1, NAME-2, NAME-3',
            PLACE,
        )])
        self.assertEqual(place_rows[0][6], 'Keys, car, House keys')
        sources = source.split('\n')
        for path in (safe, naming_1, naming_2, naming_3):
            self.assertIn(path, sources)

    def test_multiple_stores_append_source_file_column(self):
        safe_a = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A,))))
        safe_b = self.write('b', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A,))))
        naming_a = self.write('a', 'BeaconNamingRecord/n1/n1.record',
                              record_bytes({'associatedBeacon': TAG_A, 'name': 'Store A Keys', 'identifier': 'NA-1'}))
        naming_b = self.write('b', 'BeaconNamingRecord/n2/n2.record',
                              record_bytes({'associatedBeacon': TAG_A, 'name': 'Store B Keys', 'identifier': 'NB-1'}))
        files = [safe_a, naming_a, safe_b, naming_b]
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=({}, []))):
            headers, rows, _ = spd.findMySafeLocationItems.__wrapped__(Context(files, self.tmp))
        self.assertEqual(headers, ('Place Name', 'Beacon Name', 'Beacon Identifier',
                                   'Name Record', 'Name Record Identifier', 'Place Identifier', 'Source File'))
        self.assertEqual(rows, [
            ('Example place', 'Store A Keys', TAG_A, 'BeaconNamingRecord', 'NA-1', PLACE,
             os.path.relpath(safe_a, self.tmp)),
            ('Example place', 'Store B Keys', TAG_A, 'BeaconNamingRecord', 'NB-1', PLACE,
             os.path.relpath(safe_b, self.tmp)),
        ])

    def test_item_rows_skip_empty_and_null_text_beacons_without_triggering_source_file(self):
        safe_a = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A, '', '$null'))))
        safe_b = self.write('b', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=('', '$null'))))
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=({}, []))):
            headers, rows, source = spd.findMySafeLocationItems.__wrapped__(Context([safe_a, safe_b], self.tmp))
            _ph, place_rows, _ps = spd.findMySafeLocations.__wrapped__(Context([safe_a, safe_b], self.tmp))
        self.assertEqual(headers, ('Place Name', 'Beacon Name', 'Beacon Identifier',
                                   'Name Record', 'Name Record Identifier', 'Place Identifier'))
        self.assertEqual(rows, [('Example place', '', TAG_A, '', '', PLACE)])
        self.assertEqual([row[7] for row in place_rows], [TAG_A, ''])
        sources = source.split('\n')
        self.assertIn(safe_a, sources)
        self.assertIn(safe_b, sources)

    def test_missing_naming_record_identifier_is_blank_without_filename_fallback(self):
        safe = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=(TAG_A, TAG_B))))
        naming_missing = self.write('a', 'BeaconNamingRecord/n1/n1.record',
                                    record_bytes({'associatedBeacon': TAG_A, 'name': 'Keys'}))
        naming_null = self.write('a', 'BeaconNamingRecord/n2/n2.record',
                                 record_bytes({'associatedBeacon': TAG_B, 'name': 'Wallet', 'identifier': '$null'}))
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=({}, []))):
            _headers, rows, _source = spd.findMySafeLocationItems.__wrapped__(
                Context([safe, naming_missing, naming_null], self.tmp))
        self.assertEqual(rows, [
            ('Example place', 'Keys', TAG_A, 'BeaconNamingRecord', '', PLACE),
            ('Example place', 'Wallet', TAG_B, 'BeaconNamingRecord', '', PLACE),
        ])

    def test_authenticated_empty_safe_location_preserves_source_provenance(self):
        safe = self.write('a', f'SafeLocations/{PLACE}.record', record_bytes(place(beacons=())))
        with mock.patch.object(spd, '_beacon_attributes', mock.Mock(return_value=({}, []))):
            _headers, rows, source = spd.findMySafeLocationItems.__wrapped__(Context([safe], self.tmp))
        self.assertEqual(rows, [])
        self.assertEqual(source.split('\n'), [safe])


if __name__ == '__main__':
    unittest.main()
