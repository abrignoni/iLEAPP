__artifacts_v2__ = {
    "spotlightItems": {
        "name": "Spotlight - Indexed Items",
        "description": "Items apps gave to the iOS Spotlight search index (store.db), such as messages, calls, "
                       "notifications, calendar events, contacts, files, notes and items from third-party apps.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from store.db and the .store.db file beside it in each CoreSpotlight index, "
                 "with the dbStr map files. An item both files hold is shown once, with the Record "
                 "Updated time of the first; a version only one of them holds gets its own row. The "
                 "page and map layout follows Joachim Metz's description (https://github.com/libyal/dt"
                 "formats/blob/308ce8c38df2eb95a71b6e832b3f9803f0c4b169/documentation/Apple%20Spotligh"
                 "t%20store%20database%20file%20format.asciidoc). The number encoding, the numbering "
                 "of attributes and the size of lists of numbers are not described in it and were "
                 "worked out from the files. Attribute names are the index's own. A value shown as "
                 "(unresolved N) is a number the map files do not define. Index is the CoreSpotlight "
                 "folder, without its NSFileProtection prefix. Record Updated is the update time in "
                 "the index record, not the time of the event. Created or Start is the item's content "
                 "creation date, or its start date when it has none; what it means is up to the app "
                 "that indexed the item. An index entry can exist with no matching record in the app's"
                 " own store, and a record in the app's store can have no index entry. On hc_ios18_7, "
                 "11 of 1,014 indexed calls were not in CallHistory.storedata; the reason was not "
                 "established. On six images all 1,030 indexed text messages were in sms.db: 1,003 "
                 "under the Item ID and 27 under the GUID that follows a p:<number>/ prefix in the "
                 "Item ID. The dates of the 2,034 calls and 1,030 messages in both agreed to the "
                 "second. From Me is filled only on com.apple.MobileSMS messages and their "
                 "attachments. Other Attributes lists the attributes not shown in another column, "
                 "except those the tool leaves out by name: ranking, score, confidence, size, version,"
                 " embedding, serial number, group ID, persona ID, content type tree, donation, app "
                 "entity and synonym attributes, bounding boxes, types and areas of scene "
                 "classifications, split-up date parts, and the use and search engagement attributes. "
                 "Times in it are UTC. A binary value is shown as its length in bytes. Use dates are "
                 "in Spotlight - Item Use and search text with its date in Spotlight - Search "
                 "Engagements. Left out as whole items: mail (see Spotlight - Mail), podcast episodes "
                 "with a play count of 0 or none, items of type com.apple.paymentsetupproduct, items "
                 "with no bundle ID, items with nothing to show in any column, and what these bundles "
                 "index: Preferences, tips, Bridge, searchd, photoanalysisd, shortcuts, application "
                 "and Spotlight (all com.apple). The app and activity use dates of those bundles are "
                 "in Spotlight - Item Use.",
        "paths": (
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/.store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/dbStr-*.map.*',
        ),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 3264 rows",
            "dexter_ios18": "iOS 18.3.2 | 3201 rows",
            "falken_ios26": "iOS 26.2.1 | 1432 rows",
            "felix_ios17": "iOS 17.6.1 | 397 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1460 rows",
            "hc_ios26": "iOS 26.5.2 | 1474 rows",
            "hc_ios27": "iOS 27.2 | 1754 rows",
            "hickman_ios13": "iOS 13.3.1 | 411 rows",
            "hickman_ios14": "iOS 14.3 | 2037 rows",
            "iphone11_ios17": "iOS 17.3 | 1104 rows",
            "iphone12_ios18": "iOS 18.7 | 4586 rows",
            "magnet_ios16": "iOS 16.1.1 | 362 rows",
        },
    },
    "spotlightMail": {
        "name": "Spotlight - Mail",
        "description": "Mail messages in the iOS Spotlight search index (store.db), with subject, preview text, "
                       "sender, primary recipient addresses and read state.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Email",
        "notes": "Read from store.db and the .store.db file beside it in each CoreSpotlight index, "
                 "with the dbStr map files. An item both files hold is shown once, with the Record "
                 "Updated time of the first; a version only one of them holds gets its own row. The "
                 "page and map layout follows Joachim Metz's description (https://github.com/libyal/dt"
                 "formats/blob/308ce8c38df2eb95a71b6e832b3f9803f0c4b169/documentation/Apple%20Spotligh"
                 "t%20store%20database%20file%20format.asciidoc). The number encoding, the numbering "
                 "of attributes and the size of lists of numbers are not described in it and were "
                 "worked out from the files. Attribute names are the index's own. A value shown as "
                 "(unresolved N) is a number the map files do not define. Index is the CoreSpotlight "
                 "folder, without its NSFileProtection prefix. Record Updated is the update time in "
                 "the index record, not the time of the event. Rows come from com.apple.mobilemail "
                 "and, on four of the iOS 18 and 26 images checked, also "
                 "com.apple.email.SearchIndexer, so one message can have a row from each. For "
                 "com.apple.mobilemail, Mail Message ID is the global_message_id and Item ID the ROWID"
                 " of the messages table in Mail's Envelope Index: all 7,086 rows compared on five "
                 "images matched on both, on the received date and on the read state. 14 further rows "
                 "had an Item ID that is not in the messages table and were not compared. For "
                 "com.apple.email.SearchIndexer what the two IDs refer to is not established. Preview "
                 "Text is the snippet or description in the index, not the full message. To Address "
                 "holds the primary recipients only. Read, Replied and Flagged show Yes for a stored 1"
                 " and No for a stored 0. Flagged was No on every message compared with the Envelope "
                 "Index, so Yes was not checked. Replied was not compared. Message-ID Header is blank "
                 "when the index record does not hold it. A mail record with no received date, subject"
                 " or sender address is left out; on hc_ios27 that was 462 of 488.",
        "paths": (
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/.store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/dbStr-*.map.*',
        ),
        "output_types": "standard",
        "artifact_icon": "mail",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 573 rows",
            "dexter_ios18": "iOS 18.3.2 | 1845 rows",
            "falken_ios26": "iOS 26.2.1 | 4131 rows",
            "felix_ios17": "iOS 17.6.1 | 29 rows",
            "hc_ios18_7": "iOS 18.7.8 | 417 rows",
            "hc_ios26": "iOS 26.5.2 | 641 rows",
            "hc_ios27": "iOS 27.2 | 26 rows",
            "hickman_ios13": "iOS 13.3.1 | 214 rows",
            "hickman_ios14": "iOS 14.3 | 869 rows",
            "iphone11_ios17": "iOS 17.3 | 4042 rows",
            "iphone12_ios18": "iOS 18.7 | 64 rows",
            "magnet_ios16": "iOS 16.1.1 | 94 rows",
        },
    },
    "spotlightItemUse": {
        "name": "Spotlight - Item Use",
        "description": "Last used date, use count and days of use the iOS Spotlight search index (store.db) keeps "
                       "for apps, settings, contacts, notes and other items.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from store.db and the .store.db file beside it in each CoreSpotlight index, "
                 "with the dbStr map files. An item both files hold is shown once, with the Record "
                 "Updated time of the first; a version only one of them holds gets its own row. The "
                 "page and map layout follows Joachim Metz's description (https://github.com/libyal/dt"
                 "formats/blob/308ce8c38df2eb95a71b6e832b3f9803f0c4b169/documentation/Apple%20Spotligh"
                 "t%20store%20database%20file%20format.asciidoc). The number encoding, the numbering "
                 "of attributes and the size of lists of numbers are not described in it and were "
                 "worked out from the files. Attribute names are the index's own. A value shown as "
                 "(unresolved N) is a number the map files do not define. Index is the CoreSpotlight "
                 "folder, without its NSFileProtection prefix. Record Updated is the update time in "
                 "the index record, not the time of the event. Last Used, Use Count and Days Used are "
                 "the kMDItemLastUsedDate, kMDItemUseCount and kMDItemUsedDates attributes, and App "
                 "Last Launched and Activity Last Launched are _kMDItemApplicationLastLaunchedDate and"
                 " _kMDItemRelatedActivityLastLaunchDate. The names are Apple's; what the system "
                 "counts as a use is not established. Each time in Days Used was on a whole hour on "
                 "the images checked, at one or two adjacent UTC hours per image. That fits local "
                 "midnight, but no device time zone was compared. Read it as a day and not a time. Out"
                 " Of Spotlight Engagement Dates is _kMDItemRecentOutOfSpotlightEngagementDates; what "
                 "it counts was not tested. An item whose only use is its own creation time, such as a"
                 " call or a Maps item, is left out; Spotlight - Indexed Items has that time. For "
                 "com.apple.application rows Item ID had the form of a bundle ID on every row checked.",
        "paths": (
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/.store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/dbStr-*.map.*',
        ),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 263 rows",
            "dexter_ios18": "iOS 18.3.2 | 392 rows",
            "falken_ios26": "iOS 26.2.1 | 143 rows",
            "felix_ios17": "iOS 17.6.1 | 101 rows",
            "hc_ios18_7": "iOS 18.7.8 | 92 rows",
            "hc_ios26": "iOS 26.5.2 | 99 rows",
            "hc_ios27": "iOS 27.2 | 105 rows",
            "hickman_ios13": "iOS 13.3.1 | 248 rows",
            "hickman_ios14": "iOS 14.3 | 1657 rows",
            "iphone11_ios17": "iOS 17.3 | 213 rows",
            "iphone12_ios18": "iOS 18.7 | 159 rows",
            "magnet_ios16": "iOS 16.1.1 | 66 rows",
        },
    },
    "spotlightEngagements": {
        "name": "Spotlight - Search Engagements",
        "description": "Search text and time the iOS Spotlight search index (store.db) records on an item under its "
                       "search engagement attributes.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from store.db and the .store.db file beside it in each CoreSpotlight index, "
                 "with the dbStr map files. A search text both files hold for an item is shown once. "
                 "The page and map layout follows Joachim Metz's description (https://github.com/libya"
                 "l/dtformats/blob/308ce8c38df2eb95a71b6e832b3f9803f0c4b169/documentation/Apple%20Spot"
                 "light%20store%20database%20file%20format.asciidoc). The number encoding, the "
                 "numbering of attributes and the size of lists of numbers are not described in it and"
                 " were worked out from the files. Attribute names are the index's own. A value shown "
                 "as (unresolved N) is a number the map files do not define. Index is the "
                 "CoreSpotlight folder, without its NSFileProtection prefix. One row for each search "
                 "text and date kept in the _kMDItemRecent...EngagementQueries attributes of an item. "
                 "The date is the one at the same position in the matching Dates attribute; the two "
                 "lists had the same length in every record checked. Recorded In names the attribute. "
                 "Its name holds Spotlight or AppSearch; what each one records was not tested. Search "
                 "Text is what the attribute holds and can be part of a word. The attribute names "
                 "suggest the item was chosen from the results of that search, which was not tested. "
                 "No image checked had more than 26 rows.",
        "paths": (
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/.store.db',
            '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/dbStr-*.map.*',
        ),
        "output_types": "standard",
        "artifact_icon": "list-search",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "falken_ios26": "iOS 26.2.1 | 7 rows",
            "felix_ios17": "iOS 17.6.1 | 12 rows",
            "hc_ios18_7": "iOS 18.7.8 | 26 rows",
            "hc_ios26": "iOS 26.5.2 | 1 rows",
            "hc_ios27": "iOS 27.2 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        },
    },
}

import os
import re
import struct
import zlib
from datetime import datetime, timedelta, timezone

import liblzfse

from scripts.ilapfuncs import artifact_processor, logfunc

# pylint: disable=c-extension-no-member
_DECODE_ERRORS = (ValueError, IndexError, KeyError, struct.error, zlib.error, liblzfse.error)

# Value types of an attribute, as the dbStr-1 map stores them.
_INTEGER_SIZES = {0x00: 1, 0x02: 2, 0x06: 4, 0x07: 8}
_FIXED_FORMATS = {0x08: 'b', 0x09: 'f', 0x0a: 'd', 0x0c: 'd'}
_DATE, _STRING, _BINARY, _REFERENCE = 0x0c, 0x0b, 0x0e, 0x0f
_MANY = 0x02

# References that stand for no value: they are in no dictionary.
_NO_VALUE = (0xfeffffff, 0xfffffffe, 0xffffffff)

_MAIL_APPS = ('com.apple.mobilemail', 'com.apple.email.SearchIndexer')
# What these bundles index is Apple's own catalogue or the indexer's own records, not user activity.
_CATALOGUE_APPS = ('com.apple.Preferences', 'com.apple.tips', 'com.apple.Bridge', 'com.apple.searchd',
                   'com.apple.photoanalysisd', 'com.apple.shortcuts', 'com.apple.application', 'com.apple.Spotlight')
_EPOCH_2001 = datetime(2001, 1, 1, tzinfo=timezone.utc)
_EPOCH_1970 = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _integer(data, position):
    """(value, next position). The leading one bits of the first byte count the bytes that follow it."""
    first = data[position]
    extra = 0
    while extra < 8 and first & (0x80 >> extra):
        extra += 1
    end = position + 1 + extra
    if end > len(data):
        raise ValueError('integer runs past the end')
    value = first & (0xff >> (extra + 1)) if extra < 8 else 0
    return (value << (8 * extra)) | int.from_bytes(data[position + 1:end], 'big'), end


def _map_size(data, position):
    """(size, next position) of a dbStr map entry: seven bits a byte, lowest first."""
    value = shift = 0
    while True:
        byte = data[position]
        position += 1
        value |= (byte & 0x7f) << shift
        shift += 7
        if byte < 0x80:
            return value, position


def _lz4_block(source, output, size):
    """Append one LZ4 block to output, which holds the blocks before it."""
    def length(value, position):
        if value == 15:
            while True:
                byte = source[position]
                position += 1
                value += byte
                if byte != 255:
                    break
        return value, position

    position, end, stop = 0, len(source), len(output) + size
    while position < end:
        token = source[position]
        count, position = length(token >> 4, position + 1)
        output += source[position:position + count]
        position += count
        if position >= end:
            break
        offset = source[position] | source[position + 1] << 8
        count, position = length(token & 15, position + 2)
        count += 4
        start = len(output) - offset
        if not offset or start < 0 or len(output) + count > stop:
            raise ValueError('bad LZ4 match')
        if offset >= count:
            output += output[start:start + count]
        else:
            output += (output[start:] * (count // offset + 1))[:count]
    if len(output) != stop:
        raise ValueError('LZ4 block has the wrong size')


def _lz4_frames(data):
    output = bytearray()
    position = 0
    while True:
        marker = data[position:position + 4]
        if marker == b'bv4$':
            return bytes(output)
        if marker == b'bv41':
            size, packed = struct.unpack_from('<II', data, position + 4)
            position += 12
            _lz4_block(data[position:position + packed], output, size)
            position += packed
        elif marker == b'bv4-':
            size, = struct.unpack_from('<I', data, position + 4)
            position += 8
            if position + size > len(data):
                raise ValueError('LZ4 block runs past the end')
            output += data[position:position + size]
            position += size
        else:
            raise ValueError('unknown LZ4 marker')


def _text(data):
    """The strings in a string value, blank ones kept. A language tag after 0x16 0x02 is dropped."""
    parts = data.decode('utf-8', 'replace').split('\x00')
    if not parts[-1]:
        parts.pop()
    return [part.split('\x16\x02')[0] for part in parts]


class _Dictionaries:
    """The dbStr maps beside a store: attribute names and types, shared values and lists of values."""

    def __init__(self, folder):
        self.attributes, self.values, self.lists, self.localized = {}, {}, {}, {}
        for index, entry in self._entries(folder, 1):
            self.attributes[index] = (entry[2:].split(b'\x00')[0].decode('utf-8', 'replace'), entry[0], entry[1])
        for index, entry in self._entries(folder, 2):
            self.values[index] = ' '.join(_text(entry))
        for number, target in ((4, self.lists), (5, self.localized)):
            for index, entry in self._entries(folder, number):
                size, position = _integer(entry, 0)
                position += size % 4
                target[index] = [self.value(item) for item
                                 in struct.unpack_from(f'<{size // 4}I', entry, position)]

    @staticmethod
    def _entries(folder, number):
        parts = []
        for part in ('header', 'offsets', 'data'):
            with open(os.path.join(folder, f'dbStr-{number}.map.{part}'), 'rb') as handle:
                parts.append(handle.read())
        header, offsets, data = parts[0], parts[1], parts[2]
        count, = struct.unpack_from('<I', header, 28)
        for index in range(len(offsets) // 4):
            offset, = struct.unpack_from('<I', offsets, 4 * index)
            # The count can be older than the file: newer entries follow it, up to the first empty slot.
            if index >= count and not offset:
                break
            if index and offset < len(data):
                size, position = _map_size(data, offset)
                if size:
                    yield index, data[position:position + size]

    def value(self, index):
        if index in _NO_VALUE:
            return ''
        return self.values.get(index, f'(unresolved {index})')

    def reference(self, index, kind):
        if index in _NO_VALUE:
            return ''
        if kind == 3:
            return (self.localized.get(index) or [f'(unresolved {index})'])[0]
        if kind == 2:
            return self.lists.get(index, [f'(unresolved {index})'])
        return self.value(index)


def _attribute(data, position, kind, flags, dictionaries):
    """(value, next position) of one attribute."""
    many = flags & _MANY
    if kind in _INTEGER_SIZES or (kind == 0x08 and many):
        if not many:
            return _integer(data, position)
        # The size is what the numbers take in memory, not in the file.
        size, position = _integer(data, position)
        values = []
        for _ in range(size // _INTEGER_SIZES.get(kind, 8)):
            value, position = _integer(data, position)
            values.append(value)
        return values, position
    if kind in _FIXED_FORMATS:
        letter = _FIXED_FORMATS[kind]
        width = struct.calcsize(letter)
        size = width
        if many:
            size, position = _integer(data, position)
        if position + size > len(data):
            raise ValueError('value runs past the end')
        values = list(struct.unpack_from(f'<{size // width}{letter}', data, position))
        return (values if many else values[0]), position + size
    if kind in (_STRING, _BINARY):
        size, position = _integer(data, position)
        if kind == _BINARY and many and size:
            size -= 1
        if position + size > len(data):
            raise ValueError('value runs past the end')
        value = data[position:position + size]
        if kind == _STRING:
            value = _text(value)
            if not many:
                value = value[0] if value else ''
        return value, position + size
    if kind == _REFERENCE:
        index, position = _integer(data, position)
        return dictionaries.reference(index, flags & 3), position
    raise ValueError(f'unknown value type {kind}')


def _time(value, epoch=_EPOCH_2001):
    """Seconds from epoch as a UTC datetime, '' for none or a time datetime cannot hold."""
    if not isinstance(value, (int, float)) or not value:
        return ''
    try:
        return epoch + timedelta(seconds=value)
    except (OverflowError, ValueError):
        return ''


class _Record:
    """One index record."""

    def __init__(self, data, dictionaries):
        self.identifier, position = _integer(data, 0)
        position += 1  # flags
        self.item, position = _integer(data, position)
        _, position = _integer(data, position)
        self.updated, position = _integer(data, position)
        self.attributes, self.dates = {}, set()
        index = 0
        while position < len(data):
            step, position = _integer(data, position)
            index += step
            name, kind, flags = dictionaries.attributes[index]
            self.attributes[name], position = _attribute(data, position, kind, flags, dictionaries)
            if kind == _DATE:
                self.dates.add(name)

    def get(self, *names):
        """The first of these attributes that has a value, else ''."""
        for name in names:
            value = self.attributes.get(name, '')
            if value not in ('', [], b''):
                return value
        return ''

    @property
    def cache_name(self):
        """The name, without .txt, of the file that holds this item's text in the index's Cache folder."""
        return struct.pack('<Q', self.identifier).hex()

    def text(self, *names):
        value = self.get(*names)
        return ', '.join(str(part) for part in value if part != '') if isinstance(value, list) else value

    def time(self, *names):
        return _time(self.get(*names))

    def flag(self, name):
        return {0: 'No', 1: 'Yes'}.get(self.attributes.get(name), '')

    @property
    def app(self):
        return self.text('_kMDItemBundleID')

    @property
    def updated_time(self):
        return _time(self.updated / 1000000, _EPOCH_1970)


def _pages(data):
    """Yield (page number, bytes of its records, or the error that stopped it)."""
    if data[:4] != b'8tsd':
        raise ValueError('not a Spotlight store')
    base, = struct.unpack_from('<I', data, 36)
    count, = struct.unpack_from('<I', data, base + 8)
    room = max(0, (len(data) - base - 20) // 16)
    if count > room:
        yield room, b'', ValueError(f'the page table lists {count} pages and the file has room for {room}')
    for number in range(min(count, room)):
        try:
            _, block, _ = struct.unpack_from('<QII', data, base + 20 + 16 * number)
            start = block * 4096
            signature, _, used, kind, full = struct.unpack_from('<4s4I', data, start)
            if signature != b'2pbd' or kind & 0xff != 0x09 or start + used > len(data):
                raise ValueError('not a record page')
            body = data[start + 20:start + used]
            # The full size counts the 20 byte header and is 0 for a page that is not compressed.
            if full:
                if kind & 0x1000:
                    body = _lz4_frames(body)
                elif kind & 0x2000:
                    body = liblzfse.decompress(body)
                else:
                    stream = zlib.decompressobj()
                    body = stream.decompress(body, max(1, full - 19))  # one more than stated
                    if not stream.eof:
                        raise ValueError('zlib page is longer than its stated size or cut short')
                if len(body) != full - 20:
                    raise ValueError('page does not expand to its stated size')
            yield number, body, None
        except _DECODE_ERRORS as ex:
            yield number, b'', ex


def _store_records(path, dictionaries, label):
    with open(path, 'rb') as handle:
        data = handle.read()
    pages = failed = 0
    for number, body, error in _pages(data):
        if error:
            pages += 1
            logfunc(f'Spotlight: page {number} of {label} not read: {error}')
            continue
        position = 0
        while position + 4 <= len(body):
            size, = struct.unpack_from('<I', body, position)
            position += 4
            if not size:
                break
            try:
                if position + size > len(body):
                    raise ValueError('record runs past the page')
                yield _Record(body[position:position + size], dictionaries)
            except _DECODE_ERRORS:
                failed += 1
            position += size
    if pages or failed:
        logfunc(f'Spotlight: {label}: {pages} page(s) and {failed} record(s) could not be read')


def spotlight_records(context, sources=None):
    """Yield (index name, record) from every store.db, then what only its .store.db copy holds."""
    folders = {}
    for path in context.get_files_found():
        path = str(path)
        if os.path.basename(path) in ('store.db', '.store.db') and os.path.isfile(path):
            folders.setdefault(os.path.dirname(path), []).append(path)
    for folder, paths in sorted(folders.items()):
        relative = context.get_relative_path(folder).replace('\\', '/')
        index_name = index_name_of(relative)
        try:
            dictionaries = _Dictionaries(folder)
        except (OSError, *_DECODE_ERRORS) as ex:
            logfunc(f'Spotlight: the dbStr maps in {relative} could not be read: {type(ex).__name__}')
            continue
        seen = set()
        for path in sorted(paths, key=lambda name: os.path.basename(name) == '.store.db'):
            if sources is not None:
                sources.add(path)
            try:
                for record in _store_records(path, dictionaries, f'{relative}/{os.path.basename(path)}'):
                    key = (record.identifier, record.updated)
                    if key not in seen:
                        seen.add(key)
                        yield index_name, record
            except (OSError, *_DECODE_ERRORS) as ex:
                logfunc(f'Spotlight: {relative}/{os.path.basename(path)} not read: {type(ex).__name__}')


def is_wallet_offer(record):
    """True for a product Apple Pay offers to set up, which is a catalogue entry."""
    return 'com.apple.paymentsetupproduct' in (record.text('kMDItemContentType'), record.text('kMDItemKind'))


def index_name_of(relative_path):
    """The CoreSpotlight folder a file is in, without the NSFileProtection prefix."""
    match = re.search(r'/CoreSpotlight/([^/]+)/', '/' + relative_path.replace('\\', '/') + '/')
    return match.group(1).replace('NSFileProtection', '') if match else ''


TITLE = ('kMDItemTitle', 'kMDItemDisplayName', 'kMDItemAppEntityTitle', 'kMDItemSubject', 'kMDItemFilename')
_CONTENT = ('_kMDItemSnippet', 'kMDItemDescription', 'kMDItemTextContent', 'kMDItemComment')
_FROM = ('kMDItemAuthors', 'kMDItemAuthorAddresses', 'kMDItemAuthorEmailAddresses')
_TO = ('kMDItemRecipients', 'kMDItemRecipientAddresses', 'kMDItemPrimaryRecipientEmailAddresses',
       'kMDItemParticipants')
_LINK = ('kMDItemContentURL', 'kMDItemURL', 'kMDItemPath')
CREATED = ('kMDItemContentCreationDate', 'kMDItemStartDate')
_SHOWN = {'_kMDItemBundleID', '_kMDItemExternalID', '_kMDItemDomainIdentifier', 'com_apple_mobilesms_fromMe',
          'kMDItemEndDate'}
# Attributes left out of Other Attributes: the index's own ranking, sizes, versions and split-up dates.
_INTERNAL = re.compile(r'Ranking|Version|Embedding|LocalParts|_kMDItemContentCreationDate|TextContentIndexExists|'
                       r'SerialNumber|GroupId|PersonaID|PhysicalSize|StorageSize|ContentTypeTree|ProviderDataTypes|'
                       r'AppEntity|Synonyms|Confidences|InterestingDate|TextContentLength|KeyphrasesSN|Score|'
                       r'(Start|End)Date(Week|Month|Day|Year|Hour)|PhotosContentCreationDate|BoundingBoxes|'
                       r'ClassificationAreas|TypedIdentifiers|ClassificationTypes|ClassificationMediaTypes|'
                       r'TokenLength|Donation|EngagementQueries|EngagementDates|RenderPositions|'
                       r'kMDItemUsedDates|kMDItemLastUsedDate')


def _add(data_list, seen, record, row, updated):
    """Append the row unless one of the same item differs from it only in the time at position updated."""
    key = (record.identifier, row[:updated] + row[updated + 1:])
    if key not in seen:
        seen.add(key)
        data_list.append(row)


def _other(record, used):
    """The remaining attributes, one per line, under the names the index gives them."""
    lines = []
    for name, value in record.attributes.items():
        if name in _SHOWN or name in used or value in ('', [], b'') or _INTERNAL.search(name):
            continue
        if isinstance(value, bytes):
            value = f'{len(value)} bytes'
        elif name in record.dates:
            values = value if isinstance(value, list) else [value]
            value = ', '.join(str(_time(item)) for item in values)
        elif isinstance(value, list):
            value = ', '.join(str(item) for item in value)
        lines.append(f'{name} = {value}')
    return '\n'.join(lines)


def _pick(record, names, used):
    """The first of these attributes with a value, remembering which one it was."""
    for name in names:
        if record.get(name) != '':
            used.add(name)
            return record.text(name)
    return ''


@artifact_processor
def spotlightItems(context):
    """One row per indexed item outside mail and Apple's own catalogues."""
    data_headers = (
        ('Created or Start', 'datetime'), ('End', 'datetime'), ('Record Updated', 'datetime'), 'App', 'Title',
        'Text', 'From', 'To', 'From Me', 'Link or Path', 'Other Attributes', 'Domain', 'Item ID', 'Index')
    data_list, seen, sources = [], set(), set()
    for index_name, record in spotlight_records(context, sources):
        if not record.app or record.app in _MAIL_APPS or record.app in _CATALOGUE_APPS:
            continue
        if is_wallet_offer(record):
            continue
        # Every episode of a show is indexed; only the ones with a play count say something was played.
        if record.app == 'com.apple.podcasts' and not record.get('kMDItemPlayCount'):
            continue
        used = {name for name in CREATED if record.get(name) != ''}
        title, content = _pick(record, TITLE, used), _pick(record, _CONTENT, used)
        sender, recipients = _pick(record, _FROM, used), _pick(record, _TO, used)
        link = _pick(record, _LINK, used)
        other = _other(record, used)
        if not any((title, content, sender, recipients, link, other)):
            continue
        _add(data_list, seen, record, (
            record.time(*CREATED), record.time('kMDItemEndDate'), record.updated_time, record.app, title, content,
            sender, recipients, record.flag('com_apple_mobilesms_fromMe'), link, other,
            record.text('_kMDItemDomainIdentifier'), record.text('_kMDItemExternalID'), index_name), 2)
    return data_headers, data_list, '\n'.join(sorted(sources))


@artifact_processor
def spotlightMail(context):
    """One row per indexed mail message."""
    data_headers = (
        ('Received', 'datetime'), ('Created', 'datetime'), ('Record Updated', 'datetime'), 'Subject', 'Preview Text',
        'From', 'From Address', 'To Address', 'Read', 'Replied', 'Flagged', 'Attachments',
        'Mailboxes', 'Account ID', 'Message-ID Header', 'Mail Message ID', 'Item ID', 'App', 'Index')
    data_list, seen, sources = [], set(), set()
    for index_name, record in spotlight_records(context, sources):
        if record.app not in _MAIL_APPS or not record.get(
                'com_apple_mail_dateReceived', 'kMDItemSubject', 'kMDItemAuthorEmailAddresses'):
            continue
        _add(data_list, seen, record, (
            record.time('com_apple_mail_dateReceived'), record.time('kMDItemContentCreationDate'),
            record.updated_time, record.text('kMDItemSubject'), record.text('_kMDItemSnippet', 'kMDItemDescription'),
            record.text('kMDItemAuthors'), record.text('kMDItemAuthorEmailAddresses'),
            record.text('kMDItemPrimaryRecipientEmailAddresses'),
            record.flag('com_apple_mail_read'), record.flag('com_apple_mail_repliedTo'),
            record.flag('com_apple_mail_flagged'), record.text('kMDItemAttachmentNames', 'com_apple_mail_attachmentTypes'),
            record.text('kMDItemMailboxes', 'com_apple_mail_search_indexer_mailbox'),
            record.text('kMDItemAccountIdentifier'), record.text('com_apple_mail_message_id_header'),
            record.text('com_apple_mail_messageID'), record.text('_kMDItemExternalID'), record.app, index_name), 2)
    return data_headers, data_list, '\n'.join(sorted(sources))


@artifact_processor
def spotlightItemUse(context):
    """One row per item with a recorded use."""
    data_headers = (
        ('Last Used', 'datetime'), ('App Last Launched', 'datetime'), ('Activity Last Launched', 'datetime'),
        ('Record Updated', 'datetime'), 'App', 'Title', ('Use Count', 'number'), 'Days Used (UTC)',
        'Out Of Spotlight Engagement Dates (UTC)', 'Item ID', 'Index')
    data_list, seen, sources = [], set(), set()
    for index_name, record in spotlight_records(context, sources):
        last = record.time('kMDItemLastUsedDate')
        launched = record.time('_kMDItemApplicationLastLaunchedDate')
        activity = record.time('_kMDItemRelatedActivityLastLaunchDate')
        days = record.get('kMDItemUsedDates') or []
        outside = record.get('_kMDItemRecentOutOfSpotlightEngagementDates') or []
        if not (last or launched or activity or days or outside):
            continue
        # A call or a Maps item is "used" once, when it is made: the indexed item already has that time.
        if last and last == record.time(*CREATED) and len(days) < 2 and not (launched or activity or outside):
            continue
        _add(data_list, seen, record, (
            last, launched, activity, record.updated_time, record.app, record.text(*TITLE),
            record.get('kMDItemUseCount'),
            ', '.join(str(_time(day)) for day in days), ', '.join(str(_time(day)) for day in outside),
            record.text('_kMDItemExternalID'), index_name), 3)
    return data_headers, data_list, '\n'.join(sorted(sources))


@artifact_processor
def spotlightEngagements(context):
    """One row per search text and time recorded on an item."""
    data_headers = (
        ('Engagement Time', 'datetime'), 'Search Text', 'App', 'Title', 'Item ID', 'Recorded In', 'Index')
    data_list, seen, sources = [], set(), set()
    for index_name, record in spotlight_records(context, sources):
        found = {}
        for name, queries in record.attributes.items():
            if 'EngagementQueries' not in name:
                continue
            dates = record.get(name.replace('Queries', 'Dates')) or []
            for number, query in enumerate(queries):
                date = dates[number] if number < len(dates) else 0
                found.setdefault((date, query), []).append(name)
        for (date, query), names in found.items():
            row = (_time(date), query, record.app, record.text(*TITLE), record.text('_kMDItemExternalID'),
                   ', '.join(names), index_name)
            if (record.identifier, row) not in seen:
                seen.add((record.identifier, row))
                data_list.append(row)
    return data_headers, data_list, '\n'.join(sorted(sources))
