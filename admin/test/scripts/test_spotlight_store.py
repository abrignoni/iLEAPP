"""Tests for the Spotlight index reader, on index files built here with made-up values."""
import os
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import spotlightIndex, spotlightStore  # pylint: disable=wrong-import-position

INDEX = 'private/var/mobile/Library/Spotlight/CoreSpotlight/NSFileProtectionComplete/index.spotlightV2'
ZLIB = 0x10009  # a data page this file compresses with zlib; stored as type 9
UPDATED = 1767268800000000  # 2026-01-01 12:00:00 UTC, in microseconds
CREATED = 789004800.5  # seconds since 2001-01-01: 2026-01-02 00:00:00.5 UTC

# number: (name, value type, property type)
ATTRIBUTES = {
    1: ('_kMDItemBundleID', 0x0f, 0),
    2: ('_kMDItemExternalID', 0x0b, 0),
    3: ('kMDItemTitle', 0x0b, 1),
    4: ('_kMDItemSnippet', 0x0b, 0),
    5: ('kMDItemContentCreationDate', 0x0c, 0),
    6: ('kMDItemLastUsedDate', 0x0c, 0),
    7: ('kMDItemUsedDates', 0x0c, 2),
    8: ('kMDItemUseCount', 0x07, 0),
    9: ('_kMDItemRecentSpotlightEngagementQueries', 0x0b, 2),
    10: ('_kMDItemRecentSpotlightEngagementDates', 0x0c, 2),
    11: ('kMDItemKeywords', 0x0f, 2),
    12: ('kMDItemSizes', 0x07, 2),
    13: ('kMDItemSubject', 0x0b, 0),
    14: ('com_apple_mail_dateReceived', 0x0c, 0),
    15: ('com_apple_mail_read', 0x07, 0),
    16: ('kMDItemBlobs', 0x0e, 2),
    17: ('kMDItemPlayCount', 0x07, 0),
    18: ('kMDItemKind', 0x0f, 3),
    19: ('kMDItemContentType', 0x0f, 0),
    20: ('_kMDItemRecentOutOfSpotlightEngagementDates', 0x0c, 2),
}
VALUES = {1: 'com.example.app', 2: 'com.apple.mobilemail', 3: 'red', 4: 'blue', 5: 'com.apple.tips',
          6: 'com.apple.podcasts', 7: 'Example kind\x16\x02en',
          8: 'com.apple.paymentsetupproduct'}
LISTS = {1: (3, 4)}
LOCALIZED = {1: (7,)}


def varint(value):
    """The store's integer: leading one bits of the first byte count the bytes after it."""
    for extra in range(8):
        if value < 1 << (7 * (extra + 1)):
            head = (0xff00 >> extra) & 0xff
            return (value | head << (8 * extra)).to_bytes(extra + 1, 'big')
    return b'\xff' + value.to_bytes(8, 'big')


def size_prefix(size):
    out = bytearray()
    while size > 0x7f:
        out.append(size & 0x7f | 0x80)
        size >>= 7
    out.append(size)
    return bytes(out)


def write_map(folder, number, entries, stale=0):
    """One dbStr map. The header's count leaves out the last `stale` entries."""
    data, offsets = bytearray(b'\x00\x00\x00\x00'), [0]
    for index in range(1, max(entries) + 1):
        offsets.append(len(data))
        data += size_prefix(len(entries[index])) + entries[index]
    header = bytearray(64)
    struct.pack_into('<I', header, 28, len(offsets) - stale)
    offsets += [0] * 8
    for part, content in (('header', header), ('offsets', struct.pack(f'<{len(offsets)}I', *offsets)), ('data', data)):
        with open(os.path.join(folder, f'dbStr-{number}.map.{part}'), 'wb') as handle:
            handle.write(content)


def references(numbers):
    size = varint(4 * len(numbers))
    return size + b'\x00' * (4 * len(numbers) % 4) + struct.pack(f'<{len(numbers)}I', *numbers)


def write_dictionaries(folder, stale=0):
    write_map(folder, 1, {n: bytes((kind, flags)) + name.encode() + b'\x00'
                          for n, (name, kind, flags) in ATTRIBUTES.items()}, stale)
    write_map(folder, 2, {n: value.encode() + b'\x00' for n, value in VALUES.items()}, stale)
    write_map(folder, 4, {n: references(items) for n, items in LISTS.items()})
    write_map(folder, 5, {n: references(items) for n, items in LOCALIZED.items()})


def encode(kind, flags, value):
    many = flags & 2
    if kind == 0x0f:
        return varint(value)
    if kind == 0x07:
        return varint(8 * len(value)) + b''.join(map(varint, value)) if many else varint(value)
    if kind == 0x0c:
        packed = struct.pack(f'<{len(value) if many else 1}d', *(value if many else [value]))
        return (varint(len(packed)) if many else b'') + packed
    if kind == 0x0e:
        return varint(len(value) + 1) + value
    text = b''.join(part.encode() + b'\x00' for part in (value if many else [value]))
    return varint(len(text)) + text


def record(identifier, attributes, updated=UPDATED):
    out = varint(identifier) + b'\x00' + varint(7) + varint(0) + varint(updated)
    last = 0
    for number in sorted(attributes):
        _, kind, flags = ATTRIBUTES[number]
        out += varint(number - last) + encode(kind, flags, attributes[number])
        last = number
    return struct.pack('<I', len(out)) + out


def raw_lz4(body):
    """The body in LZ4 frames: a literal-only block, then an uncompressed one."""
    half = body[:200]
    length = len(half)
    block = bytes((min(length, 15) << 4,))
    if length >= 15:
        block += b'\xff' * ((length - 15) // 255) + bytes(((length - 15) % 255,))
    block += half
    rest = body[200:]
    return (b'bv41' + struct.pack('<II', length, len(block)) + block
            + b'bv4-' + struct.pack('<I', len(rest)) + rest + b'bv4$')


def store(pages):
    """A store.db holding these (page type, records or raw bytes) pages."""
    out = bytearray(4096 * 2)
    out[:4] = b'8tsd'
    struct.pack_into('<III', out, 36, 4096, 4096, 16384)
    out[4096:4100] = b'1mbd'
    struct.pack_into('<I', out, 4096 + 8, len(pages))
    for number, (kind, body) in enumerate(pages):
        struct.pack_into('<QII', out, 4096 + 20 + 16 * number, 0, len(out) // 4096, 0)
        packed = raw_lz4(body) if kind & 0x1000 else zlib.compress(body) if kind == ZLIB else body
        full = 20 + len(body) if packed is not body else 0
        page = b'2pbd' + struct.pack('<4I', 16384, 20 + len(packed), kind & 0xffff, full) + packed
        out += page + bytes(-len(page) % 4096)
    return bytes(out)


class Context:
    """The parts of the artifact context these artifacts use."""

    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [os.path.join(folder, name) for folder, _, names in os.walk(self.root) for name in sorted(names)]

    def get_relative_path(self, path):
        return os.path.relpath(path, self.root)

    def get_seeker(self):
        return None


class SpotlightStoreTest(unittest.TestCase):
    """What each artifact reports from an index built here."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(temporary.cleanup)
        self.root = temporary.name
        self.folder = os.path.join(self.root, INDEX)
        os.makedirs(self.folder)
        write_dictionaries(self.folder)
        logged = mock.patch.object(spotlightStore, 'logfunc')
        self.log = logged.start()
        self.addCleanup(logged.stop)

    def write(self, *records, name='store.db', kind=0x09):
        with open(os.path.join(self.folder, name), 'wb') as handle:
            handle.write(store([(kind, b''.join(records))]))

    def run_artifact(self, function):
        headers, rows, source = function.__wrapped__(Context(self.root))
        names = [item[0] if isinstance(item, tuple) else item for item in headers]
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return [dict(zip(names, row)) for row in rows], source

    def test_item(self):
        item = record(300, {1: 1, 2: 'item-1', 3: 'A title', 4: 'Some text', 5: CREATED, 11: 1, 12: [1, 300, 70000],
                            16: b'ab', 18: 1})
        for kind in (0x09, 0x1009, ZLIB):
            with self.subTest(page=hex(kind)):
                self.write(item, kind=kind)
                rows, source = self.run_artifact(spotlightStore.spotlightItems)
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertEqual(row['Created or Start'], datetime(2026, 1, 2, 0, 0, 0, 500000, timezone.utc))
                self.assertEqual(row['Record Updated'], datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
                self.assertEqual((row['App'], row['Title'], row['Text'], row['Item ID'], row['Index']),
                                 ('com.example.app', 'A title', 'Some text', 'item-1', 'Complete'))
                self.assertEqual(row['Other Attributes'].split('\n'),
                                 ['kMDItemKeywords = red, blue', 'kMDItemSizes = 1, 300, 70000',
                                  'kMDItemBlobs = 2 bytes', 'kMDItemKind = Example kind'])
                self.assertTrue(source.endswith('store.db'))

    def test_lz4_match_reaches_the_block_before(self):
        output = bytearray(b'abcdef')
        spotlightStore._lz4_block(bytes((0x10, ord('x'), 7, 0, 0x10, ord('y'))), output, 6)  # pylint: disable=protected-access
        self.assertEqual(bytes(output), b'abcdefxabcdy')
        with self.assertRaises(ValueError):
            spotlightStore._lz4_block(bytes((0x10, ord('x'), 99, 0)), bytearray(), 5)  # pylint: disable=protected-access

    def test_entries_past_a_stale_count_are_read(self):
        write_dictionaries(self.folder, stale=2)
        self.write(record(1, {1: 1, 2: 'a', 3: 'T', 18: 1}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual(rows[0]['Other Attributes'], 'kMDItemKind = Example kind')

    def test_unknown_reference_is_shown_as_unresolved(self):
        self.write(record(1, {1: 1, 3: 'T', 11: 40}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual(rows[0]['Other Attributes'], 'kMDItemKeywords = (unresolved 40)')

    def test_mail_catalogue_and_unplayed_podcasts_are_not_items(self):
        self.write(record(1, {1: 2, 13: 'Hello', 14: CREATED, 15: 1}), record(2, {1: 5, 3: 'Tip'}),
                   record(3, {1: 6, 3: 'Episode'}), record(4, {1: 6, 3: 'Played', 17: 1}),
                   record(5, {1: 1, 3: 'Offer', 19: 8}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual([row['Title'] for row in rows], ['Played'])
        rows, _ = self.run_artifact(spotlightStore.spotlightMail)
        self.assertEqual([(row['Subject'], row['Read']) for row in rows], [('Hello', 'Yes')])

    def test_use(self):
        day = 788940000.0
        self.write(record(1, {1: 5, 2: 'used', 6: CREATED, 7: [day, day + 86400], 8: 3}),
                   record(2, {1: 1, 2: 'call', 5: CREATED, 6: CREATED, 7: [day], 8: 1}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItemUse)
        self.assertEqual([(row['Item ID'], row['Use Count']) for row in rows], [('used', 3)])
        self.assertEqual(rows[0]['Days Used (UTC)'],
                         '2026-01-01 06:00:00+00:00, 2026-01-02 06:00:00+00:00')

    def test_engagement_dates_outside_spotlight(self):
        self.write(record(1, {1: 1, 2: 'person', 3: 'Name', 20: [CREATED]}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItemUse)
        self.assertEqual([(row['Item ID'], row['Out Of Spotlight Engagement Dates (UTC)']) for row in rows],
                         [('person', '2026-01-02 00:00:00.500000+00:00')])

    def test_engagements_keep_each_search_with_its_own_date(self):
        self.write(record(1, {1: 1, 3: 'App', 9: ['first', '', 'third'], 10: [CREATED, CREATED + 1, CREATED + 2]}))
        rows, _ = self.run_artifact(spotlightStore.spotlightEngagements)
        self.assertEqual([(row['Search Text'], row['Engagement Time'].second) for row in rows],
                         [('first', 0), ('', 1), ('third', 2)])

    def test_second_copy_adds_only_what_differs(self):
        same = record(1, {1: 1, 3: 'Same'})
        self.write(same, record(2, {1: 1, 3: 'Touched'}))
        self.write(same, record(2, {1: 1, 3: 'Touched'}, UPDATED + 1), record(3, {1: 1, 3: 'Only here'}),
                   name='.store.db')
        rows, source = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual([row['Title'] for row in rows], ['Same', 'Touched', 'Only here'])
        self.assertEqual(len(source.split('\n')), 2)

    def test_damage_loses_only_what_it_touches(self):
        good = record(1, {1: 1, 3: 'Good'})
        bad = bytearray(record(2, {1: 1, 3: 'Bad'}))
        bad[-6] = 0x7f  # the title's size now runs past the record
        with open(os.path.join(self.folder, 'store.db'), 'wb') as handle:
            handle.write(store([(0x09, bytes(bad) + good), (0x05, b'other'),
                                (0x09, record(3, {1: 1, 3: 'Later'}))]))
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual([row['Title'] for row in rows], ['Good', 'Later'])
        logged = ' '.join(call.args[0] for call in self.log.call_args_list)
        self.assertIn('1 page(s) and 1 record(s) could not be read', logged)

    def test_uncompressed_page_that_starts_like_zlib(self):
        length = len(record(1, {1: 1, 3: ''})) - 4
        first = record(1, {1: 1, 3: 'x' * (120 - length)})
        self.assertEqual(first[:4], b'\x78\x00\x00\x00')
        self.write(first, record(2, {1: 1, 3: 'Next'}))
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual(len(rows), 2)

    def test_items_that_look_the_same_stay_apart(self):
        self.write(record(1, {1: 1, 3: 'Same', 9: ['q'], 10: [CREATED]}),
                   record(2, {1: 1, 3: 'Same', 9: ['q'], 10: [CREATED]}))
        self.assertEqual(len(self.run_artifact(spotlightStore.spotlightItems)[0]), 2)
        self.assertEqual(len(self.run_artifact(spotlightStore.spotlightEngagements)[0]), 2)

    def test_damaged_page_count_and_size(self):
        data = bytearray(store([(0x1009, record(1, {1: 1, 3: 'Lost'})), (0x09, record(2, {1: 1, 3: 'Kept'}))]))
        struct.pack_into('<I', data, 4096 + 8, 0xffffffff)
        struct.pack_into('<I', data, 8192 + 16, 21)
        with open(os.path.join(self.folder, 'store.db'), 'wb') as handle:
            handle.write(data)
        rows, _ = self.run_artifact(spotlightStore.spotlightItems)
        self.assertEqual([row['Title'] for row in rows], ['Kept'])
        self.assertIn('lists 4294967295 pages', self.log.call_args_list[0].args[0])

    def test_zlib_page_longer_than_stated_is_not_cut_short(self):
        first = record(1, {1: 1, 3: 'First'})
        data = bytearray(store([(ZLIB, first + record(2, {1: 1, 3: 'Second'}))]))
        struct.pack_into('<I', data, 8192 + 16, 20 + len(first))
        with open(os.path.join(self.folder, 'store.db'), 'wb') as handle:
            handle.write(data)
        self.assertEqual(self.run_artifact(spotlightStore.spotlightItems)[0], [])
        self.assertIn('stated size', self.log.call_args_list[0].args[0])

    def test_zlib_page_without_its_end_is_refused(self):
        data = bytearray(store([(ZLIB, record(1, {1: 1, 3: 'First'}))]))
        used, = struct.unpack_from('<I', data, 8192 + 8)
        struct.pack_into('<I', data, 8192 + 8, used - 4)
        with open(os.path.join(self.folder, 'store.db'), 'wb') as handle:
            handle.write(data)
        self.assertEqual(self.run_artifact(spotlightStore.spotlightItems)[0], [])
        self.assertIn('cut short', self.log.call_args_list[0].args[0])

    def test_missing_maps_and_a_foreign_file_are_logged(self):
        self.write(record(1, {1: 1, 3: 'T'}))
        os.remove(os.path.join(self.folder, 'dbStr-2.map.data'))
        self.assertEqual(self.run_artifact(spotlightStore.spotlightItems)[0], [])
        self.assertIn('could not be read', self.log.call_args.args[0])
        write_dictionaries(self.folder)
        with open(os.path.join(self.folder, 'store.db'), 'wb') as handle:
            handle.write(b'not a store')
        self.assertEqual(self.run_artifact(spotlightStore.spotlightItems)[0], [])
        self.assertIn('not read', self.log.call_args.args[0])

    def test_cached_text_gets_its_item(self):
        identifier = 0x1122334455667788
        self.write(record(identifier, {1: 1, 2: 'note-1', 3: 'Note title', 5: CREATED}),
                   record(identifier + 1, {1: 1, 2: 'photo-1', 3: 'Photo'}), record(5, {1: 1, 3: 'Offer', 19: 8}))
        cache = os.path.join(self.folder, 'Cache', '88776655')
        os.makedirs(cache)
        for name in ('8877665544332211.txt', '0000000000000001.txt', '8977665544332211.img',
                     '0500000000000000.img'):
            with open(os.path.join(cache, name), 'w', encoding='utf-8') as handle:
                handle.write('body of ' + name)
        with mock.patch.object(spotlightIndex, '_file_times', return_value=(None, '')), \
                mock.patch.object(spotlightIndex, 'check_in_media', return_value='media-1'):
            rows, _ = self.run_artifact(spotlightIndex.get_spotlightIndexCache)
        found = {row['Filename']: (row['App'], row['Title'], row['Item ID'], row['Index']) for row in rows}
        self.assertEqual(found, {
            '8877665544332211.txt': ('com.example.app', 'Note title', 'note-1', 'Complete'),
            '8977665544332211.img': ('com.example.app', 'Photo', 'photo-1', 'Complete'),
            '0000000000000001.txt': ('', '', '', 'Complete')})
        content = {row['Filename']: (row['Text Content'], row['Image']) for row in rows}
        self.assertEqual(content['8877665544332211.txt'], ('body of 8877665544332211.txt', ''))
        self.assertEqual(content['8977665544332211.img'], ('', 'media-1'))

    def test_short_cache_names_get_their_item(self):
        self.write(record(0x0022334455667788, {1: 1, 3: 'Fourteen'}), record(0x1122334455667708, {1: 1, 3: 'Fifteen'}),
                   record(0x1122334455667788, {1: 1, 3: 'Sixteen'}), record(0x0000000000000022, {1: 1, 3: 'Other'}))
        cache = os.path.join(self.folder, 'Cache', '223344')
        os.makedirs(cache)
        titles = {'22334455667788': 'Fourteen', '877665544332211': 'Fifteen', '8877665544332211': 'Sixteen',
                  '88776655443322': '',  # lowest byte first is not how a 14-character name is read
                  '12345678901234': '', '123456789012345': '', '2234': '', 'not-hex-name-x': ''}
        for name in titles:
            with open(os.path.join(cache, name + '.txt'), 'w', encoding='utf-8') as handle:
                handle.write('body')
        with mock.patch.object(spotlightIndex, '_file_times', return_value=(None, '')):
            rows, _ = self.run_artifact(spotlightIndex.get_spotlightIndexCache)
        self.assertEqual({row['Filename'][:-4]: row['Title'] for row in rows}, titles)


if __name__ == '__main__':
    unittest.main()
