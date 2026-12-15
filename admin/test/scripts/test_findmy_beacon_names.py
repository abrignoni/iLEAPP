"""Find My Beacon Names uses only opened naming records from the same store."""
import unittest
from unittest import mock

from scripts.artifacts import findMySearchpartyd as module


STORE = '/mobile/Library/com.apple.icloud.searchpartyd/'
NAMES = STORE + 'BeaconNamingRecord/'
OWNED = STORE + 'OwnedBeacons/a.record'
SHARED = STORE + 'SharedBeacons/b.record'


class BeaconNamesTest(unittest.TestCase):
    def run_names(self, files):
        context = mock.Mock()
        context.get_files_found.return_value = files
        return module.findMyBeaconNames.__wrapped__(context)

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
        second_store = '/second' + STORE
        first = NAMES + 'a.record'
        second = second_store + 'BeaconNamingRecord/b.record'
        other_owned = second_store + 'OwnedBeacons/a.record'
        files = [first, second, OWNED, other_owned]
        reader.return_value = {
            STORE: {
                'BeaconNamingRecord': [(first, dict(name='Keys', associatedBeacon='aa', identifier='1'))],
                'OwnedBeacons': [(OWNED, dict(identifier='AA'))],
            },
            second_store: {
                'BeaconNamingRecord': [(second, dict(name='Wallet', associatedBeacon='bb', identifier='1'))],
                'OwnedBeacons': [(other_owned, dict(identifier='BB'))],
            },
        }
        headers, rows, sources = self.run_names(files)
        self.assertEqual(sources.splitlines(), [first, second])
        self.assertEqual(headers, ('Name', 'Emoji', 'Role ID (as stored)', 'Associated Beacon',
                                   'Beacon Record', 'Identifier', 'Source File'))
        self.assertEqual(rows, [
            ('Keys', '', '', 'aa', 'OwnedBeacons', '1', first),
            ('Wallet', '', '', 'bb', 'OwnedBeacons', '1', second),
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
