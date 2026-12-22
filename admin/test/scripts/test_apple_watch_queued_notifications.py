"""appleWatchQueuedNotifications: queue framing, field mapping, pictures and copies of a queue."""
import pathlib
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import appleWatchQueuedNotifications as module  # pylint: disable=wrong-import-position

REGISTRY = '00000000-0000-4000-8000-000000000001'
OTHER = '00000000-0000-4000-8000-000000000002'


def _number(value):
    out = b''
    while value > 0x7F:
        out += bytes([value & 0x7F | 0x80])
        value >>= 7
    return out + bytes([value])


def _field(number, value):
    if isinstance(value, float):
        return _number(number << 3 | 1) + struct.pack('<d', value)
    if isinstance(value, int):
        return _number(number << 3) + _number(value)
    data = value.encode() if isinstance(value, str) else value
    return _number(number << 3 | 2) + _number(len(data)) + data


def _request(identifier, url=None):
    sender = _field(5, _field(1, 'handle-1') + _field(4, 'Sender'))
    bulletin = (_field(2, 'com.example.chat') + _field(3, 'Chat') + _field(4, 'Title')
                + _field(5, 'Sub') + _field(6, 'Text \u00e9') + _field(7, 1700000000.5)
                + _field(10, 382) + _field(13, identifier) + _field(39, 'thread-1')
                + _field(58, sender))
    if url:
        bulletin += _field(33, url)
    return _field(1, bulletin) + _field(2, 0) + _field(3, 1700000100.0)


def _entry(message, kind=1):
    return struct.pack('<IHI', 2, kind, len(message)) + message


class QueuedNotificationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.log = []
        self.recorded = {}

    def _write(self, name, data, registry=REGISTRY):
        path = (self.root / 'mobile/Library/DeviceRegistry' / registry / 'BulletinDistributor'
                / name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def _run(self):
        files = [str(path) for path in self.root.rglob('*')]
        context = mock.Mock()
        context.get_files_found.return_value = files
        context.get_relative_path = lambda path: self.recorded.get(pathlib.Path(path).name, path)
        with mock.patch.object(module, 'check_in_media', lambda path, name: f'media:{path}'), \
                mock.patch.object(module, 'logfunc', self.log.append):
            headers, rows, source = module.appleWatchQueuedNotifications.__wrapped__(context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows], source

    def test_a_row_holds_each_field(self):
        self._write('bulletintmpdata.A', _entry(_request('id-1')))
        rows, source = self._run()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Notification Date'].isoformat(), '2023-11-14T22:13:20+00:00')
        self.assertEqual(row['Request Date'].isoformat(), '2023-11-14T22:15:00+00:00')
        self.assertEqual([row[name] for name in ('App', 'Bundle ID', 'Title', 'Subtitle', 'Message',
                                                 'Picture', 'Sender Handle', 'Thread ID',
                                                 'Notification ID', 'Device Registry ID')],
                         ['Chat', 'com.example.chat', 'Title', 'Sub', 'Text \u00e9', '', 'handle-1',
                          'thread-1', 'id-1', REGISTRY])
        self.assertTrue(source.endswith('bulletintmpdata.A'))

    def test_the_picture_is_the_file_the_url_names_in_the_same_registry_folder(self):
        name = 'attachments/com.example.chat--id-1/one.png'
        url = f'file:///var/mobile/Library/DeviceRegistry/{REGISTRY}/BulletinDistributor/{name}'
        for registry in (REGISTRY, OTHER):
            self._write(name, b'picture', registry)
            self._write('bulletintmpdata', _entry(_request('id-1', url)), registry)
        rows, _ = self._run()
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertIn(row['Device Registry ID'], row['Picture'])
            self.assertTrue(row['Picture'].endswith('one.png'))

    def test_a_picture_staged_under_a_changed_name_is_found_by_its_recorded_name(self):
        name = 'attachments/com.example.chat--id-1/one:two.png'
        folder = f'mobile/Library/DeviceRegistry/{REGISTRY}/BulletinDistributor/'
        self._write(name.replace(':', '_'), b'picture')
        self.recorded['one_two.png'] = folder + name
        self._write('bulletintmpdata', _entry(_request('id-1', f'file:///var/{folder}{name}')))
        rows, _ = self._run()
        self.assertTrue(rows[0]['Picture'].endswith('one_two.png'))

    def test_a_missing_picture_is_logged(self):
        url = (f'file:///var/mobile/Library/DeviceRegistry/{REGISTRY}/BulletinDistributor/'
               'attachments/com.example.chat--id-1/gone.png')
        self._write('bulletintmpdata', _entry(_request('id-1', url)))
        rows, _ = self._run()
        self.assertEqual(rows[0]['Picture'], '')
        self.assertTrue(any('gone.png' in line for line in self.log))

    def test_the_same_queue_under_two_names_gives_each_notification_once(self):
        data = _entry(_request('id-1')) + _entry(_request('id-2'))
        self._write('bulletintmpdata', data)
        self._write('bulletintmpdata.A', data)
        rows, _ = self._run()
        self.assertEqual([row['Notification ID'] for row in rows], ['id-1', 'id-2'])

    def test_the_copy_handed_to_identity_services_adds_only_what_the_queue_lacks(self):
        self._write('bulletintmpdata.A', _entry(_request('id-1')))
        copy = self.root / 'mobile/Library/IdentityServices/files/B/bulletintmpdata.A'
        copy.parent.mkdir(parents=True)
        copy.write_bytes(_entry(_request('id-1')) + _entry(_request('id-2')))
        rows, _ = self._run()
        self.assertEqual([(row['Notification ID'], row['Device Registry ID']) for row in rows],
                         [('id-1', REGISTRY), ('id-2', '')])

    def test_a_cut_queue_gives_the_notifications_before_the_cut(self):
        whole = _entry(_request('id-1'))
        for cut in (1, 5, 8, 40):
            with self.subTest(cut=cut):
                self.log.clear()
                self._write('bulletintmpdata', whole + _entry(_request('id-2'))[:cut])
                rows, _ = self._run()
                self.assertEqual([row['Notification ID'] for row in rows], ['id-1'])
                self.assertTrue(any('stopped' in line for line in self.log))

    def test_other_request_types_are_counted_and_a_bad_message_costs_only_itself(self):
        self._write('bulletintmpdata', _entry(b'\x08\x01', 27) + _entry(b'\x0a\xff')
                    + _entry(b'') + _entry(b'\x08\x01')
                    + _entry(_request('id-1')))
        rows, _ = self._run()
        self.assertEqual([row['Notification ID'] for row in rows], ['id-1'])
        self.assertTrue(any('{27: 1}' in line for line in self.log))
        self.assertEqual(sum('was not read' in line for line in self.log), 3)


if __name__ == '__main__':
    unittest.main()
