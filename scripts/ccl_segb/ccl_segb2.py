"""
Copyright 2023, CCL Forensics

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

# This module is based upon information provided by Cellebrite,
# found at: https://cellebrite.com/en/understanding-and-decoding-the-newest-ios-segb-format/
# Thank you for posting the research!


import os
import pathlib
import struct
import dataclasses
import typing
import datetime
import zlib
from .ccl_segb_common import bytes_to_hexview, decode_cocoa_time, EntryState

__version__ = "0.4"
__description__ = "A python module to read SEGB v2 files found on iOS, macOS etc."
__contact__ = "Alex Caithness"

HEADER_LENGTH = 32
ENTRY_HEADER_LENGTH = 8
TRAILER_ENTRY_LENGTH = 16
MAGIC = b"SEGB"


@dataclasses.dataclass(frozen=True)
class EntryMetadata:
    """
    This class relates to the trailer structures
    """
    metadata_offset: int
    end_offset: int
    state: EntryState
    creation: datetime.datetime


@dataclasses.dataclass(frozen=True)
class Segb2Entry:
    metadata: EntryMetadata
    data_start_offset: int
    metadata_crc: int
    actual_crc: int
    data: bytes
    _unknown_value: int = dataclasses.field(kw_only=True, compare=False)

    @property
    def timestamp1(self) -> datetime:
        return self.metadata.creation

    @property
    def crc_passed(self):
        return self.metadata_crc == self.actual_crc

    @property
    def state(self):
        return self.metadata.state


def stream_matches_segbv2_signature(stream: typing.BinaryIO) -> bool:
    """
    Returns True if the stream contains data matching the SEGB v2 file signature. Resets the stream to the same position
    before returning.

    :param stream: The stream potentially containing SEGB v2 data
    :return: True if the stream contains data matching the SEGB v2 file signature.
    """
    reset_offset = stream.tell()
    file_header = stream.read(HEADER_LENGTH)
    stream.seek(reset_offset, os.SEEK_SET)

    if len(file_header) != HEADER_LENGTH or file_header[0:4] != MAGIC:
        return False

    return True


def file_matches_segbv2_signature(path: pathlib.Path | os.PathLike | str) -> bool:
    """
    Returns True if the file at the given path contains data matching the SEGB v2 file signature. Resets the stream to
    the same position before returning.

    :param path: The path of the file potentially containing SEGB v2 data
    :return: True if the stream contains data matching the SEGB v2 file signature.
    """
    path = pathlib.Path(path)
    with path.open("rb") as f:
        return stream_matches_segbv2_signature(f)


def read_segb2_stream(stream: typing.BinaryIO) -> typing.Iterable[Segb2Entry]:
    """
    Reads SEGB v2 data from a stream and yields an iterable of Segb2Entry objects
    :param stream: a binary stream containing the SEGB data. The data is assumed to begin at the start of the stream
    :return: an iterable of Segb1Entry objects
    """
    trailer_list: list[EntryMetadata] = []

    header_raw = stream.read(HEADER_LENGTH)
    magic_number, entries_count, creation_timestamp_raw, unknown_padding = struct.unpack("<4sid16s", header_raw)  # pylint: disable=unused-variable
    if magic_number != MAGIC:
        raise ValueError(f"Unexpected file magic. Expected: {MAGIC.hex()}; got: {magic_number.hex()}")

    # nothing done with this at the moment...
    creation_date = decode_cocoa_time(creation_timestamp_raw)  # pylint: disable=unused-variable

    # To read the trailer we can just calculate its size and seek from end:
    trailer_reverse_offset = TRAILER_ENTRY_LENGTH * entries_count
    stream.seek(-trailer_reverse_offset, os.SEEK_END)

    # end offset: the different end offsets that come next in the trailer after the entries with that end
    previous_ends: dict[int, list[int]] = {}
    written_ends = set()  # end offsets that a Written entry has
    last_end = None
    for _ in range(entries_count):
        meta_offset = stream.tell()
        trailer_entry_raw = stream.read(TRAILER_ENTRY_LENGTH)
        entry_end_offset, entry_state_raw, entry_timestamp_raw = struct.unpack("<2id", trailer_entry_raw)
        if last_end is not None and last_end != entry_end_offset:
            previous_ends.setdefault(last_end, []).append(entry_end_offset)
        last_end = entry_end_offset
        if entry_state_raw == EntryState.Written:
            written_ends.add(entry_end_offset)
        try:
            entry_state = EntryState(entry_state_raw)
        except ValueError:
            # Some SEGB v2 files contain zeroed/unused trailer slots (state 0,
            # end offset 0); they reference no record data, so skip them.
            continue
        trailer_list.append(
            EntryMetadata(
                meta_offset, entry_end_offset, entry_state, decode_cocoa_time(entry_timestamp_raw)))

    previous_ends = {end: starts for end, starts in previous_ends.items() if end in written_ends}

    # To read the records, in order, get to the end of the header:
    stream.seek(HEADER_LENGTH, os.SEEK_SET)

    # go through the trailer list in order of offset:
    trailer_list.sort(key=lambda x: x.end_offset)
    previous_entry: typing.Optional[Segb2Entry] = None
    for trailer_entry in trailer_list:
        entry_offset = stream.tell()

        # State 4 is an empty record
        if trailer_entry.state == 4:
            continue

        # Two trailer entries can share an end offset (e.g. a record that was
        # written and later marked deleted); both reference the same data
        # region, which has already been read from the stream.
        if previous_entry is not None and trailer_entry.end_offset == previous_entry.metadata.end_offset:
            yield dataclasses.replace(previous_entry, metadata=trailer_entry)
            continue

        # NB end offset is relative to the start of entry area
        entry_length = trailer_entry.end_offset - stream.tell() + HEADER_LENGTH

        # Some files hold two runs of trailer entries whose end offsets overlap (a
        # data area written a second time would look like this; not sourced). The
        # end offset before this one can then belong to the other run, so the record
        # starts somewhere else: at the first 4-byte boundary at or after the end of
        # the entry that follows its own in the trailer. That start is used only
        # when the checksum matches.
        if entry_length < ENTRY_HEADER_LENGTH:
            # Nothing is left between the two end offsets, so there is only the other start to try.
            if (entry := _read_from_previous_end(stream, trailer_entry, previous_ends)) is not None:
                previous_entry = entry  # for the entries that share this end offset
                yield entry
            stream.seek(entry_offset, os.SEEK_SET)
            continue

        entry_raw = stream.read(entry_length)
        data = entry_raw[ENTRY_HEADER_LENGTH:]
        crc32_stored, unknown_raw = struct.unpack("<Ii", entry_raw[:ENTRY_HEADER_LENGTH])
        calculated_crc = zlib.crc32(data)

        # align to 4 bytes
        if (remainder := trailer_entry.end_offset % 4) != 0:
            stream.seek(4 - remainder, os.SEEK_CUR)

        previous_entry = Segb2Entry(trailer_entry, entry_offset, crc32_stored, calculated_crc, data, _unknown_value=unknown_raw)
        if not previous_entry.crc_passed:
            next_offset = stream.tell()
            previous_entry = _read_from_previous_end(stream, trailer_entry, previous_ends) or previous_entry
            stream.seek(next_offset, os.SEEK_SET)
        yield previous_entry


def _read_from_previous_end(stream: typing.BinaryIO, trailer_entry: EntryMetadata,
                            previous_ends: dict[int, list[int]]) -> typing.Optional[Segb2Entry]:
    """
    Reads a record from where an entry that comes next in the trailer, after those with this end offset, ends.
    Only an end offset that a Written entry has is tried. Returns None when no start gives data that matches its checksum.
    """
    for previous_end in previous_ends.get(trailer_entry.end_offset, ()):
        start = previous_end + HEADER_LENGTH + -previous_end % 4
        length = trailer_entry.end_offset + HEADER_LENGTH - start
        if start < HEADER_LENGTH or length <= ENTRY_HEADER_LENGTH:
            continue
        stream.seek(start, os.SEEK_SET)
        entry_raw = stream.read(length)
        if len(entry_raw) != length:
            continue
        crc32_stored, unknown_raw = struct.unpack("<Ii", entry_raw[:ENTRY_HEADER_LENGTH])
        data = entry_raw[ENTRY_HEADER_LENGTH:]
        calculated_crc = zlib.crc32(data)
        if crc32_stored == calculated_crc:
            return Segb2Entry(trailer_entry, start, crc32_stored, calculated_crc, data, _unknown_value=unknown_raw)
    return None


def read_segb2_file(path: pathlib.Path | os.PathLike | str) -> typing.Iterable[Segb2Entry]:
    """
    Reads SEGB v2 data from a file and yields an iterable of Segb2Entry objects
    :param path: the path of the file to be opened
    :return: an iterable of Segb1Entry objects
    """
    path = pathlib.Path(path)
    with path.open("rb") as f:
        yield from read_segb2_stream(f)


def run_command(file_path: pathlib.Path | os.PathLike | str):
    for record in read_segb2_file(file_path):
        print("=" * 72)
        print(f"Offset: {record.data_start_offset}")
        print(f"Creation Timestamp: {record.metadata.creation}")
        print(f"State: {record.metadata.state.name}")
        if record.metadata.state == 1:
            print(f"CRC Passed: {'True' if record.crc_passed else 'False'}")
        print()
        print(bytes_to_hexview(record.data))
        print()
    print("End of records")


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 2:
        print(f"USAGE: {pathlib.Path(sys.argv[0]).name} <SEGB2 file>")
        print()
        exit(1)

    run_command(sys.argv[1])
    print()
