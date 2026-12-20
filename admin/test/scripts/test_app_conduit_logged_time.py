"""appConduit on a constructed log: the logged time is kept as text, with no zone shift."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import appConduit

DEVICE = '11111111-2222-3333-4444-555555555555'


def line(stamp, event, pairing, rest):
    return (f'Tue {stamp} [123] <notice> (0x1) -[ACXDeviceConnection {event}:] '
            f'device:{DEVICE} pairing id: {pairing}, {rest}\n')


def run(log_text):
    with tempfile.TemporaryDirectory() as temp:
        log = Path(temp) / 'AppConduit.log.0'
        log.write_text(log_text, encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(log)],
                                  lookup_metadata=lambda *_args: 'Model',
                                  get_apple_os_version=lambda *_args: 'watchOS 6.0')
        return appConduit.app_conduit.__wrapped__(context)


class TestAppConduitLoggedTime(unittest.TestCase):
    def test_logged_time_is_text_with_no_zone_shift(self):
        headers, rows, _ = run(
            line('Mar 10 14:05:09 2020', 'devicesAreNowConnected', 'P1', 'Watch5,1 x y (17R575)')
            + line('Mar 10 23:59:59 2020', 'devicesAreNoLongerConnected', 'P1', 'z'))
        self.assertEqual(headers[0], 'Logged Time (no zone)')
        self.assertEqual([(r[0], r[1], r[3], r[4], r[6]) for r in rows],
                         [('2020-03-10 14:05:09', 'Connected', 'P1', 'Watch5,1', '17R575'),
                          ('2020-03-10 23:59:59', 'Disconnected', 'P1', 'Watch5,1', '17R575')])
        # Text, not a datetime, so no later step can move it to another zone.
        self.assertTrue(all(isinstance(r[0], str) for r in rows))

    def test_time_that_does_not_parse_keeps_the_raw_text(self):
        # Matches the line pattern, but Abc is not a month name.
        _, rows, _ = run(line('Abc 10 14:05:09 2020', 'devicesAreNowConnected', 'P2',
                              'Watch5,1 x y (17R575)'))
        self.assertEqual([r[0] for r in rows], ['Abc 10 2020 14:05:09'])


if __name__ == '__main__':
    unittest.main()
