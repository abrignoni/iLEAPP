__artifacts_v2__ = {
    "mmkv_carved_records": {
        "name": "MMKV - Recovered Records",
        "description": "Records recovered from MMKV stores found in folders named mmkv, MMappedKV or PIAMMKV. They are carved from the space past the recorded data region, or read from a store whose recorded size is zero. Carved rows are inferences and some are wrong.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-07",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "App Data Stores",
        "notes": "Most of the rows here are carved, which is inference rather than parsing, and some of those rows are wrong. The Corroboration column separates them from the one case below that is not inferred. MMKV compacts a store by moving the surviving entries to the front of its data region with a memmove and lowering the recorded size (Tencent MMKV v2.2.2, Core/MMKV_IO.cpp, memmoveDictionary at https://github.com/Tencent/MMKV/blob/c74d8b886abd87132c507ec17865a7fb4feb9679/Core/MMKV_IO.cpp#L1104-L1158 and doFullWriteBack in the same file), and nothing zeroes what the move leaves behind. Space added to the file is zero filled straight after the ftruncate that adds it (Core/MemoryFile.cpp at the same tag, MemoryFile::truncate), so in MMKV v2.2.2 what sits past the recorded size is content this store wrote earlier and not unrelated data left behind in the filesystem. This artifact does not establish which release wrote a given store, and other releases were not checked. This artifact reads records out of that space, for stores whose live region holds at least one entry. A store whose live region reads as empty is not carved. There is no marker to synchronise on, so every byte offset is tested on its own and anything record-shaped is accepted: a key of 5 to 64 bytes that decodes as UTF-8 and is made only of letters and digits (not limited to ASCII), underscore, hyphen, dollar, dot, slash and colon (a newline as the last byte is accepted too), followed by a value container that is empty, accounts for its own length, is a bare varint, or is the 4 or 8 bytes a float and a double are written as. Offsets inside a record already accepted are tested too, so rows can overlap, and of two overlapping rows at most one is a record of the store. A row is reported only where something corroborates it, and the Corroboration column says which: the key is also in that store's live region, or the same key was recovered more than once from that store. Uncorroborated single hits are not reported. Corroboration lowers the number of false rows and does not remove them, because input that repeats a prefix repeats a false key too. The record test, before corroboration, was run at every offset of input holding no MMKV structure. It returned no records on 1 MiB of zero-filled input, 0 to 2 records on each of 100 runs of 1 MiB of random bytes, about 1.2 to 1.3 records per KiB on unbroken base64 text (about 2.5 in the URL-safe alphabet) and about 35 per KiB on hexadecimal text. JSON varies by file. Of the 31 JSON files of 100 KB or more in this tool's own source tree, 9 returned no records. The highest returned 5,290 records, and 1,353 of those records had a key found more than once in that file. Text with line breaks is not clean: a newline is byte 10, a valid key length, so a line break followed by ten key characters reads as a record when the bytes after them also read as a value container. Without the corroboration requirement, a store whose values are encoded blobs or line-broken text would put many more records that correspond to nothing in this table. Hexadecimal is the worst case because a decimal digit is itself a byte in the range a key length may take and the digits that follow it satisfy the character set. The space is deliberately absent from that character set: a space is byte 32, which is itself a valid key length, so allowing it makes running text read as records. A store whose recorded size is zero is a different case and is not carved. Clearing a store and discarding it after a failed load both write a recorded size of zero without overwriting the data region (Tencent MMKV v2.2.2, Core/MMKV_IO.cpp, MMKV::clearAll and the discard branch of loadFromFile). clearAll first truncates the file to its initial capacity unless the caller asked to keep the space, so records beyond that point do not survive a clear. The region that remains is read by an ordinary walk of the layout and is reported only when the walk consumes whole entries and then meets nothing but the file's zero padding. Those rows say so in the Corroboration column and carry no offset, because they come from the walk and not from a test of each offset. A recovered record is not shown to be a value the user deleted. A carved record can be a write that was superseded or removed, a copy of an entry that is still live and was left behind when a compaction moved it, bytes left from before a clear or a discard, or a false hit. A record from a store whose recorded size is zero was read from the region left in the file when the size was set to zero. In MMKV v2.2.2 a clear and the discard that follows a failed load are what write a zero size over a store that held data. The walk has no recorded size to stop at, so it can also return entries that sat past the recorded size at that moment. This artifact does not establish which of these happened, or when. Offset gives the record's position in the source file so it can be located there. Values are rendered as text by shape, because MMKV records a value's type in the calling code rather than in the file: a container that is a length followed by that many bytes is shown as UTF-8 text when the bytes decode as UTF-8, a bare varint as an unsigned number, an empty container as <removed>, and anything else as hexadecimal. MMKV v2.2.2 writes a negative integer as a ten-byte varint (Core/CodedOutputData.cpp, writeInt32 and writeInt64), so a stored negative integer shows as a number of 2^63 or more. No row on abe_ios16, dexter_ios18, iphone12_ios18 or otto_ios17 shows one. It removes a key by appending it with an empty value (Core/MMKV_IO.cpp, removeDataForKey), which is why an empty container shows as <removed>. On a carved row that rests only on a zero byte after the key, so it is an inference like the row itself. A container that is a single zero byte reads as a zero-length string and is shown empty, so a stored 0 or false does not show as a number. Length-prefixed bytes that are not UTF-8 are shown in hexadecimal without the length prefix. A 4 or 8 byte float or double container is read by the same rules and is not decoded as a floating point number. The rendering is a reading of the bytes and not the type the app wrote. A record whose header the compaction wrote over is not recovered by this artifact: its key and lengths are gone and only a fragment of its value remains. Those are not reported, so this table is not a complete account of what the space holds. A store whose recorded region does not read as plaintext records is treated as encrypted or damaged and is skipped without a row. So is a file the reader cannot read as an MMKV store. These files are not named in the run log.",
        "paths": ('*/mmkv/*', '*/MMappedKV/*', '*/PIAMMKV/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "database",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 2,545 rows",
            "dexter_ios18": "iOS 18.3.2 | 7,480 rows",
            "hc_ios18_7": "iOS 18.7.8 | 371 rows",
            "hickman_ios14": "iOS 14.3 | 386 rows",
            "iphone12_ios18": "iOS 18.7 | 2,064 rows",
            "otto_ios17": "iOS 17.5.1 | 12,637 rows",
        },
    },
}

import os
from collections import Counter

from scripts.ilapfuncs import artifact_processor
from scripts.mmkv_parser import MMKVError, carve_slack, decode_value, read_entries

RESET = 'the store\'s recorded size is zero and the region walked cleanly to its padding'


def _render(container):
    """The value as text for the report; a removal marker says so.

    Everything is rendered as text. MMKV records a value's type in the calling code
    rather than in the file, so a carved container carries no type to honour, and a
    varint here can hold a number wider than a database integer column takes.
    """
    value = decode_value(container)
    if value is None:
        return '<removed>'
    if isinstance(value, bytes):
        return value.hex()
    return str(value)


def _store_rows(file_found, relative_path):
    """Rows for one store, or an empty list when there is nothing to report."""
    if os.path.isdir(file_found) or file_found.endswith('.crc'):
        return []
    try:
        live_entries = read_entries(file_found)
    except (MMKVError, OSError):
        # not an MMKV store, encrypted, or unreadable; reported by its absence
        return []

    if not live_entries:
        # A cleared store, or one whose CRC failed, keeps its records and reports a
        # size of zero. Reading those is a walk of the ordinary layout rather than a
        # carve, so they are reported whole and are not put through the tests below.
        try:
            recovered = read_entries(file_found, recover=True)
        except (MMKVError, OSError):
            recovered = []
        return [(key, _render(container), RESET, '', relative_path)
                for key, container in recovered]

    try:
        carved = carve_slack(file_found)
    except (MMKVError, OSError):
        return []
    counts = Counter(record.key for record in carved)
    rows = []
    for record in carved:
        if record.live_key:
            why = 'the key is also in the live region'
        elif counts[record.key] > 1:
            why = f'the key was recovered {counts[record.key]} times from this store'
        else:
            continue
        rows.append((record.key, _render(record.container), why,
                     record.offset, relative_path))
    return rows


@artifact_processor
def mmkv_carved_records(context):
    data_headers = (
        'Key',
        'Value',
        'Corroboration',
        'Offset',
        'Source File',
    )
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        rows = _store_rows(file_found, context.get_relative_path(file_found))
        if rows:
            data_list.extend(rows)
            sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
