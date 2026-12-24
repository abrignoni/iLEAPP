"""IMEI - IMSI rows and Device Info labels, and native plist wallet retention. Every value is synthetic."""
import base64
import copy
from datetime import datetime
import json
from pathlib import Path
import plistlib
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import imeiImsi as artifact  # pylint: disable=wrong-import-position
from scripts import ilapfuncs  # pylint: disable=wrong-import-position
from scripts.context import Context as GlobalContext  # pylint: disable=wrong-import-position


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


def safe_content(binary=False):
    entitlement = {'lastGoodImsi': 'first-imsi',
                   'kEntitlementsSelfRegistrationUpdateImsi': 'update-imsi',
                   'kEntitlementsSelfRegistrationUpdateImei': 'update-imei'}
    extras = [False, 0, '0', 2**64 - 1, -(2**63), -0.0, float('inf'),
              float('-inf'), struct.unpack('>d', bytes.fromhex('fff8000000000001'))[0],
              b'\x00\xff', datetime(2020, 1, 2, 3, 4, 5),
              {'type': 'null', 'value': 'marker', 'present': False}, ['repeat', 'repeat']]
    if binary:
        extras += [None, plistlib.UID(2**64 - 1)]
    return {'PhoneNumber': 'test-number', 'LastKnownICCID': 'test-iccid', 'Other': 'unchanged',
            'PersonalWallet': {
                'wallet "\t\n雪': {'CarrierEntitlements': entitlement, 'unknown': extras},
                'equal-values-distinct-key': {'CarrierEntitlements': entitlement,
                                              'phonebook': {'CopiedSIMPhoneNumber': 'number-1',
                                                            'PNRPhoneNumber': 'number-2'}},
                'conflicting': {'CarrierEntitlements': {'lastGoodImsi': 'different',
                                                       'unknown': extras}},
                'phone-only': {'phonebook': {'CopiedSIMPhoneNumber': 'number-3'}},
                'nonmapping': extras}}


def write_plist(root, content, binary=False, folder=''):
    path = Path(root) / folder / 'private/var/wireless/Library/Preferences/com.apple.commcenter.plist'
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()  # Only temporary fixture files are rewritten.
    path.write_bytes(plistlib.dumps(content, fmt=(plistlib.PlistFormat.FMT_BINARY if binary
                                                 else plistlib.PlistFormat.FMT_XML), sort_keys=False))
    path.chmod(0o444)
    return path


def decode_node(node):
    kind, value = node['type'], node['value']
    if kind == 'null':
        return None
    if kind in ('bool', 'string'):
        return value
    if kind == 'integer':
        return int(value)
    if kind == 'real':
        return struct.unpack('>d', bytes.fromhex(value))[0]
    if kind == 'data':
        return base64.b64decode(value, validate=True)
    if kind == 'date':
        return datetime.fromisoformat(value)
    if kind == 'uid':
        return plistlib.UID(int(value))
    if kind == 'array':
        return [decode_node(item) for item in value]
    if kind == 'dictionary':
        return {decode_node(key): decode_node(item) for key, item in value}
    raise AssertionError(kind)


class TestWalletField(unittest.TestCase):
    def assert_native_equal(self, left, right):
        self.assertIs(type(left), type(right))
        if isinstance(left, float):
            self.assertEqual(struct.pack('>d', left), struct.pack('>d', right))
        elif isinstance(left, list):
            self.assertEqual(len(left), len(right))
            for first, second in zip(left, right):
                self.assert_native_equal(first, second)
        elif isinstance(left, dict):
            self.assertEqual(list(left), list(right))
            for key in left:
                self.assert_native_equal(left[key], right[key])
        else:
            self.assertEqual(left, right)

    def test_native_files_all_wallets_and_device_info(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(ilapfuncs.identifiers, {}, clear=True), \
                patch.object(GlobalContext, '_data_folder', root):
            paths = [write_plist(root, safe_content(binary), binary, tag)
                     for binary, tag in [(False, 'XML'), (True, 'BINARY')]]
            for path in paths:
                context = Context(root, [path])
                legacy = artifact.imeiImsi.__wrapped__(context)
                state = copy.deepcopy(ilapfuncs.identifiers)
                _, rows, source = artifact.imeiImsiPersonalWallet.__wrapped__(context)
                self.assertEqual(ilapfuncs.identifiers, state)
                self.assertEqual(len(rows), 1)
                self.assertEqual(source, str(path.relative_to(root)))
                self.assertEqual(legacy[2], str(path.relative_to(root)))
                # Every entry holding a CarrierEntitlements dictionary is reported, its
                # key in the label because the file holds more than one entry.
                wallet_rows = [row for row in legacy[1] if '(' in str(row[0])]
                self.assertEqual(wallet_rows[:3], [
                    ('Last Good IMSI (wallet "\t\n雪)', 'first-imsi'),
                    ('Self Registration Update IMSI (wallet "\t\n雪)', 'update-imsi'),
                    ('Self Registration Update IMEI (wallet "\t\n雪)', 'update-imei')])
                # A phone number has a row only in an entry that holds it, and does not
                # need a CarrierEntitlements dictionary beside it.
                self.assertEqual(wallet_rows[6:], [
                    ('CopiedSIMPhoneNumber (equal-values-distinct-key)', 'number-1'),
                    ('PNRPhoneNumber (equal-values-distinct-key)', 'number-2'),
                    ('Last Good IMSI (conflicting)', 'different'),
                    ('Self Registration Update IMSI (conflicting)', ''),
                    ('Self Registration Update IMEI (conflicting)', ''),
                    ('CopiedSIMPhoneNumber (phone-only)', 'number-3')])
                self.assertIn(('Last Known ICCID', 'test-iccid'), legacy[1])
                self.assertFalse(any('nonmapping' in str(row[0]) for row in legacy[1]))
                actual = plistlib.loads(path.read_bytes())['PersonalWallet']
                envelope = json.loads(rows[0][0])
                self.assertIs(envelope['present'], True)
                self.assert_native_equal(actual, decode_node(envelope['value']))
            # Each device-info label names its entry, so its list holds one value per file.
            # A field the entry does not hold has no line.
            cellular = ilapfuncs.identifiers['Cellular']
            self.assertEqual(set(cellular), {'Phone Number'} | {
                f'{label} ({key})' for key in ('wallet "\t\n雪', 'equal-values-distinct-key')
                for label in ('Last Good IMSI', 'Self Registration Update IMSI',
                              'Self Registration Update IMEI')} | {'Last Good IMSI (conflicting)'})
            stored = cellular['Last Good IMSI (conflicting)']
            self.assertEqual([v['value'] for v in stored], ['different'] * 2)
            self.assertEqual([v['source_file'] for v in stored],
                             [str(p.relative_to(root)) for p in paths])
            self.assertTrue(all(v['artifact'] == 'imeiImsi' for v in stored))
            self.assertTrue(all(set(v) == {'value', 'source_file', 'artifact'} for v in stored))

    def test_one_wallet_entry_keeps_bare_labels(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(ilapfuncs.identifiers, {}, clear=True), \
                patch.object(GlobalContext, '_data_folder', root):
            path = write_plist(root, {'PersonalWallet': {'only': {
                'CarrierEntitlements': {'lastGoodImsi': 'imsi'},
                'phonebook': {'PNRPhoneNumber': 'number'}}}})
            _, rows, _ = artifact.imeiImsi.__wrapped__(Context(root, [path]))
            self.assertEqual(rows, [('Last Good IMSI', 'imsi'), ('Self Registration Update IMSI', ''),
                                    ('Self Registration Update IMEI', ''), ('PNRPhoneNumber', 'number')])
            self.assertEqual(list(ilapfuncs.identifiers['Cellular']), ['Last Good IMSI'])

    def test_a_file_that_does_not_load_keeps_the_other_file(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(ilapfuncs.identifiers, {}, clear=True), \
                patch.object(GlobalContext, '_data_folder', root):
            good = write_plist(root, {'Other': 'kept'}, folder='good')
            bad = write_plist(root, {'Other': 'lost'}, folder='bad')
            bad.chmod(0o644)
            bad.write_bytes(bad.read_bytes()[:-20])
            with patch.object(ilapfuncs, 'logfunc') as log:
                _, rows, source = artifact.imeiImsi.__wrapped__(Context(root, [bad, good]))
            self.assertEqual(rows, [('Other', 'kept')])
            self.assertEqual(source, str(good.relative_to(root)))
            self.assertEqual(log.call_count, 1)
            self.assertIn(str(bad.relative_to(root)), log.call_args[0][0])

    def test_first_selected_file_only_in_both_orders(self):
        with tempfile.TemporaryDirectory() as root:
            first_content, second_content = safe_content(), safe_content()
            first_key = next(iter(second_content['PersonalWallet']))
            second_content['PersonalWallet'][first_key]['CarrierEntitlements']['lastGoodImsi'] = 'second'
            first = write_plist(root, first_content, folder='one')
            second = write_plist(root, second_content, folder='two')
            for paths in [[first, second], [second, first]]:
                _, rows, source = artifact.imeiImsiPersonalWallet.__wrapped__(Context(root, paths))
                self.assertEqual(source, str(paths[0].relative_to(root)))
                self.assertEqual(len(rows), 1)
                with patch.dict(ilapfuncs.identifiers, {}, clear=True), \
                        patch.object(GlobalContext, '_data_folder', root):
                    legacy = artifact.imeiImsi.__wrapped__(Context(root, paths))
                # IMEI - IMSI reads each matched plist, in the order given.
                self.assertEqual(legacy[2], '\n'.join(str(p.relative_to(root)) for p in paths))
                first_values = [row[1] for row in legacy[1]
                                if str(row[0]).startswith('Last Good IMSI (wallet')]
                self.assertEqual(first_values, ['first-imsi', 'second'] if paths[0] == first
                                 else ['second', 'first-imsi'])
                self.assert_native_equal(plistlib.loads(paths[0].read_bytes())['PersonalWallet'],
                                         decode_node(json.loads(rows[0][0])['value']))

    def test_actual_binary_missing_empty_null_and_nonmapping_field(self):
        values = [{}, {'PersonalWallet': None}, {'PersonalWallet': {}}, {'PersonalWallet': []},
                  {'PersonalWallet': ''}, {'PersonalWallet': False}, {'PersonalWallet': 0},
                  {'PersonalWallet': '0'}, {'PersonalWallet': {'present': False}},
                  {'PersonalWallet': {'wallet': {'CarrierEntitlements': None}}}]
        outputs = []
        with tempfile.TemporaryDirectory() as root:
            for content in values:
                path = write_plist(root, content, binary=True)
                parsed = plistlib.loads(path.read_bytes())
                _, rows, _ = artifact.imeiImsiPersonalWallet.__wrapped__(Context(root, [path]))
                self.assertEqual(len(rows), 1)
                outputs.append(rows[0][0])
                envelope = json.loads(rows[0][0])
                self.assertIs(envelope['present'], 'PersonalWallet' in parsed)
                if envelope['present']:
                    self.assert_native_equal(parsed['PersonalWallet'], decode_node(envelope['value']))
                else:
                    self.assertEqual(envelope, {'present': False})
        self.assertEqual(len(set(outputs)), len(values))

    def test_nondictionary_root_is_not_reported_as_missing(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(ilapfuncs.identifiers, {}, clear=True):
            for content, binary in [(['PersonalWallet'], False), (None, True)]:
                path = write_plist(root, content, binary)
                with patch.object(artifact, 'logfunc') as log:
                    _, rows, source = artifact.imeiImsiPersonalWallet.__wrapped__(Context(root, [path]))
                self.assertEqual(rows, [])
                self.assertEqual(source, str(path.relative_to(root)))
                self.assertEqual(ilapfuncs.identifiers, {})
                message = log.call_args[0][0]
                self.assertIn('field presence was not evaluated', message)
                self.assertNotIn(root, message)
                self.assertEqual(log.call_count, 1)
        with self.assertRaises(TypeError):
            artifact._wallet_field_json({'PersonalWallet': object()})  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
