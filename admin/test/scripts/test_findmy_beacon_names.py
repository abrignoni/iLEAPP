"""Find My Beacon Names uses only opened naming records from the same store."""
import unittest
from unittest import mock

from scripts.artifacts import findMySearchpartyd as module
from scripts.context import Context


STORE = '/mobile/Library/com.apple.icloud.searchpartyd/'
NAMES = STORE + 'BeaconNamingRecord/'
OWNED = STORE + 'OwnedBeacons/a.record'
SHARED = STORE + 'SharedBeacons/b.record'


class BeaconNamesTest(unittest.TestCase):
    def run_names(self, files, data_folder=None):
        context = mock.Mock()
        context.get_files_found.return_value = files
        context.get_relative_path.side_effect = Context.get_relative_path
        prev_data_folder = Context.get_data_folder()
        Context.set_data_folder(data_folder)
        try:
            return module.findMyBeaconNames.__wrapped__(context)
        finally:
            Context.set_data_folder(prev_data_folder)

    @mock.patch.object(module, '_read_store', return_value={})
    def test_no_naming_files(self, reader):
        self.assertEqual(self.run_names([OWNED, SHARED])[1:], ([], ''))
        reader.assert_not_called()

    @mock.patch.object(module, '_read_store', return_value={})
    def test_none_opened(self, reader):
        path = NAMES + 'bad.record'
        self.assertEqual(self.run_names([path])[1:], ([], ''))
        reader.assert_called_once_with([path])

    @mock.patch.object(module, '_read_store')
    def test_opened_names(self, reader):
        first, second, third = NAMES + 'folder/a.record', NAMES + 'b.record', NAMES + 'c.record'
        files = [first, second, third, NAMES + 'bad.record', OWNED, SHARED]
        reader.return_value = {STORE: {
            'BeaconNamingRecord': [
                (first, dict(name='Bag', emoji='🎒', roleId=0, associatedBeacon='aa', identifier='1')),
                (second, dict(associatedBeacon='BB', identifier='2')),
                (third, dict(associatedBeacon='cc', identifier='3'))],
            'OwnedBeacons': [(OWNED, dict(identifier='AA'))],
            'SharedBeacons': [(SHARED, dict(identifier='bb'))]}}
        headers, rows, sources = self.run_names(files + ['/other' + OWNED])
        reader.assert_called_once_with(files)
        self.assertEqual(sources.splitlines(), [first, second, third])
        self.assertEqual(headers, ('Name', 'Emoji', 'Role ID (as stored)', 'Associated Beacon',
                                   'Beacon Record', 'Identifier'))
        self.assertEqual(rows, [('Bag', '🎒', 0, 'aa', 'OwnedBeacons', '1'),
                                ('', '', '', 'BB', 'SharedBeacons', '2'),
                                ('', '', '', 'cc', '', '3')])

    @mock.patch.object(module, '_read_store')
    def test_multiple_opened_stores_add_source_file_column(self, reader):
        staging = '/case/staging/extract'
        store1_root = staging + '/store1' + STORE
        store2_root = staging + '/store2' + STORE
        first = store1_root + 'BeaconNamingRecord/a.record'
        second = store2_root + 'BeaconNamingRecord/b.record'
        owned1 = store1_root + 'OwnedBeacons/a.record'
        owned2 = store2_root + 'OwnedBeacons/a.record'
        files = [first, second, owned1, owned2]
        reader.return_value = {
            store1_root: {
                'BeaconNamingRecord': [(first, dict(name='Keys', associatedBeacon='aa', identifier='1'))],
                'OwnedBeacons': [(owned1, dict(identifier='AA'))],
            },
            store2_root: {
                'BeaconNamingRecord': [(second, dict(name='Wallet', associatedBeacon='bb', identifier='1'))],
                'OwnedBeacons': [(owned2, dict(identifier='BB'))],
            },
        }
        headers, rows, sources = self.run_names(files, data_folder=staging)
        self.assertEqual(sources.splitlines(), [first, second])
        self.assertEqual(headers, ('Name', 'Emoji', 'Role ID (as stored)', 'Associated Beacon',
                                   'Beacon Record', 'Identifier', 'Source File'))
        self.assertEqual(rows, [
            ('Keys', '', '', 'aa', 'OwnedBeacons', '1',
             'store1/mobile/Library/com.apple.icloud.searchpartyd/BeaconNamingRecord/a.record'),
            ('Wallet', '', '', 'bb', 'OwnedBeacons', '1',
             'store2/mobile/Library/com.apple.icloud.searchpartyd/BeaconNamingRecord/b.record'),
        ])

    @mock.patch.object(module, '_read_store')
    def test_single_opened_store_keeps_six_columns_when_other_has_none(self, reader):
        second_store = '/second' + STORE
        first = NAMES + 'a.record'
        second = second_store + 'BeaconNamingRecord/bad.record'
        files = [first, second, OWNED]
        reader.return_value = {
            STORE: {
                'BeaconNamingRecord': [(first, dict(name='Keys', associatedBeacon='aa', identifier='1'))],
                'OwnedBeacons': [(OWNED, dict(identifier='AA'))],
            },
        }
        headers, rows, _ = self.run_names(files)
        self.assertEqual(headers, ('Name', 'Emoji', 'Role ID (as stored)', 'Associated Beacon',
                                   'Beacon Record', 'Identifier'))
        self.assertEqual(rows, [('Keys', '', '', 'aa', 'OwnedBeacons', '1')])
