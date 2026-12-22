"""SEGB version 2 files with two overlapping runs of trailer entries, read by the reader itself.

The end offsets of the two runs interleave, so the end offset before a record's own can belong to the
other run and does not say where the record starts.
"""
import io
import struct
import unittest
import zlib

from scripts.ccl_segb.ccl_segb2 import read_segb2_stream

WRITTEN, DELETED = 1, 3


def entry(payload):
    return struct.pack('<Ii', zlib.crc32(payload), 0) + payload


def segb(area, trailer):
    """A file with this data area and trailer entries (end offset, state), in trailer order."""
    slots = b''.join(struct.pack('<iid', end, state, 1000 + number) for number, (end, state) in enumerate(trailer))
    return io.BytesIO(struct.pack('<4sid16s', b'SEGB', len(trailer), 1000, bytes(16)) + area + slots)


def read(area, trailer):
    return [(record.data, record.crc_passed, record.data_start_offset, record.state)
            for record in read_segb2_stream(segb(area, trailer))]


class OverlappingTrailerEntries(unittest.TestCase):
    def test_records_in_a_row_are_read_as_before(self):
        area = entry(b'aaaa') + entry(b'bbbbbbbb')
        self.assertEqual(read(area, [(28, WRITTEN), (12, WRITTEN)]),
                         [(b'aaaa', True, 32, WRITTEN), (b'bbbbbbbb', True, 44, WRITTEN)])

    def test_record_that_starts_before_an_entry_of_the_other_run(self):
        # The other run has an entry that ends at 20, inside the record at 12 to 32.
        area = entry(b'aaaa') + entry(b'b' * 12)
        rows = read(area, [(32, WRITTEN), (12, WRITTEN), (20, WRITTEN)])
        self.assertIn((b'b' * 12, True, 44, WRITTEN), rows)
        self.assertIn((b'aaaa', True, 32, WRITTEN), rows)
        self.assertEqual([row[1] for row in rows].count(False), 1)

    def test_record_the_reader_skipped(self):
        # An entry that ends at 28 leaves less than an entry header before the record's own end at 32.
        area = entry(b'aaaa') + entry(b'b' * 12)
        self.assertIn((b'b' * 12, True, 44, WRITTEN),
                      read(area, [(32, WRITTEN), (12, WRITTEN), (28, WRITTEN)]))

    def test_overwritten_record_still_fails(self):
        area = entry(b'aaaa') + entry(b'b' * 12)[:-1] + b'x'
        rows = read(area, [(32, WRITTEN), (12, WRITTEN), (20, WRITTEN)])
        self.assertEqual([row[1] for row in rows], [True, False, False])

    def test_deleted_entry_is_not_read_from_another_start(self):
        area = entry(b'aaaa') + entry(b'b' * 12)
        rows = read(area, [(32, DELETED), (12, WRITTEN), (28, WRITTEN)])
        self.assertNotIn(b'b' * 12, [row[0] for row in rows])

    def test_entries_that_share_an_end_all_get_the_record_in_any_order(self):
        # 20 leaves a wrong start and 28 leaves none, before the record at 12 to 32.
        area = entry(b'aaaa') + entry(b'b' * 12)
        for other in (20, 28):
            for shared in ([(32, WRITTEN), (32, WRITTEN)], [(32, WRITTEN), (32, DELETED)], [(32, DELETED), (32, WRITTEN)]):
                for trailer in (shared + [(12, WRITTEN), (other, WRITTEN)],
                                [shared[0], (other, WRITTEN), shared[1], (12, WRITTEN)]):
                    if (32, WRITTEN) not in [e for e, after in zip(trailer, trailer[1:]) if after == (12, WRITTEN)]:
                        continue  # no Written entry says where the record starts
                    with self.subTest(trailer=trailer):
                        got = [row for row in read(area, trailer) if row[0] == b'b' * 12 and row[1]]
                        self.assertEqual(sorted(row[3] for row in got), sorted(state for _, state in shared))


if __name__ == '__main__':
    unittest.main()
