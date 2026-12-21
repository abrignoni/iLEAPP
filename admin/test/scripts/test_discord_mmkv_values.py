"""Discord on a constructed MMKV store: profile fetch time, RTC regions, channel selection."""
import json
import struct
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import discordAcct

# 2021-06-01 00:00:00 UTC as Unix milliseconds, and one day later.
FETCHED_MS = 1622505600000
LATER_MS = FETCHED_MS + 86400000
FETCHED = datetime(2021, 6, 1, tzinfo=timezone.utc)
LATER = datetime(2021, 6, 2, tzinfo=timezone.utc)


def varint(value):
    out = bytearray()
    while value > 0x7F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def sized(data):
    return varint(len(data)) + data


def run(function, values):
    """Write an mmkv.default holding (key, object) pairs as JSON; return rows as header dicts."""
    # user_id_cache is one of the keys that marks a store as Discord's.
    entries = b''.join(sized(key.encode()) + sized(sized(json.dumps(value).encode()))
                       for key, value in [('user_id_cache', '1'), *values])
    region = varint(len(entries)) + entries
    with tempfile.TemporaryDirectory() as temp:
        store = Path(temp) / 'mmkv.default'
        store.write_bytes(struct.pack('<I', len(region)) + region + bytes(64))
        context = SimpleNamespace(get_files_found=lambda: [str(store)],
                                  get_relative_path=lambda p: Path(p).name)
        headers, rows, _ = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class TestDiscordMmkvValues(unittest.TestCase):
    def fetched_at(self, profile):
        rows = run(discordAcct.get_discordAcct,
                   [('UserProfileStore-snapshot', {'data': [{'userId': '1', 'profile': profile}]})])
        self.assertEqual(len(rows), 1)
        return rows[0]['Profile Fetched At']

    def test_profile_fetched_at_uses_fetch_ended_at_without_last_fetched(self):
        self.assertEqual(self.fetched_at({'fetchStartedAt': FETCHED_MS, 'fetchEndedAt': LATER_MS}), LATER)

    def test_profile_fetched_at_prefers_last_fetched(self):
        self.assertEqual(self.fetched_at({'lastFetched': FETCHED_MS, 'fetchEndedAt': LATER_MS}), FETCHED)

    def test_profile_fetched_at_is_blank_with_neither(self):
        self.assertEqual(self.fetched_at({'legacyUsername': 'user'}), '')

    def regions(self, state):
        rows = run(discordAcct.discordDevice, [('RTCRegionStore', {'_state': state})])
        self.assertEqual(len(rows), 1)
        return rows[0]['Preferred RTC Regions']

    def test_region_list_is_joined_in_stored_order(self):
        self.assertEqual(self.regions({'preferredRegions': ['region-c', 'region-a', 'region-b']}),
                         'region-c, region-a, region-b')

    def test_single_region_is_still_read(self):
        self.assertEqual(self.regions({'preferredRegion': 'region-a'}), 'region-a')

    def test_top_level_selection_and_voice_channel_get_their_own_rows(self):
        rows = run(discordAcct.discordSelected, [('SelectedChannelStore', {
            'selectedChannelId': '100', 'selectedVoiceChannelId': '200', 'lastConnectedTime': FETCHED_MS})])
        self.assertEqual([(r['Timestamp'], r['Record'], r['Channel ID']) for r in rows],
                         [(FETCHED, 'top-level selection', '100'),
                          ('', 'selected voice channel', '200')])


if __name__ == '__main__':
    unittest.main()
