"""WebKit Cache Records finds the salt of a record's own Version folder, blanks numbers SQLite cannot store and
leaves the trailing fields blank when the metadata size points past the end of the file.

The cache records are synthetic, written to a temporary folder in the layout the module reads.
"""
import hashlib
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import webkit as module
from scripts.context import Context


def _string(value):
    if value is None:
        return struct.pack('<I', 0xffffffff)
    data = value.encode('latin-1')
    return struct.pack('<I', len(data)) + b'\x01' + data


def _record(salt, meta_size=None, body_size=None, meta_short=None, meta_over=None,
            header_count=0, content_type='text/plain', inline=True):
    body = b'body'
    response = b'\0' + _string('https://example.invalid/a.txt') + _string(content_type)
    response += struct.pack('<q', len(body)) + _string(None) + _string('') + _string('HTTP/1.1')
    response += struct.pack('<Q', header_count) + struct.pack('<H', 200) + b'\0' * 60
    record = struct.pack('<I', 16) + _string('example.invalid') + _string('Resource')
    record += _string('https://example.invalid/a.txt') + _string(None)
    record += b'K' * 20 + b'P' * 20 + struct.pack('<d', 1700000000.0)
    record += hashlib.sha1(salt + response).digest()
    if meta_short is not None:
        meta_size = len(response) - meta_short
    if meta_over is not None:  # the declared metadata end this many bytes past the end of the file
        meta_size = len(response) + len(body) + meta_over
    record += struct.pack('<Q', len(response) if meta_size is None else meta_size)
    record += hashlib.sha1(salt + body).digest()
    record += struct.pack('<Q', len(body) if body_size is None else body_size)
    return record + bytes([inline]) + b'C' * 20 + response + body


class WebKitCacheRecordsTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def cache(self, container, record_bytes, salt=b'12345678'):
        version = (self.root / 'private/var/mobile/Containers' / container
                   / 'Library/Caches/WebKit/NetworkCache/Version 16')
        record = version / 'Records/PARTITION/Resource/RECORD'
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_bytes(record_bytes)
        files = [record]
        if salt is not None:
            (version / 'salt').write_bytes(salt)
            files.append(version / 'salt')
        return files

    def run_artifact(self, files):
        Context.clear()
        Context.set_data_folder(str(self.root))
        Context.set_files_found([str(path) for path in files])
        Context.set_artifact_info(module.__artifacts_v2__['webkit_cache_records'])
        with mock.patch.object(module, 'logfunc') as log:
            result = module.webkit_cache_records.__wrapped__(Context)
        headers = [column[0] if isinstance(column, tuple) else column for column in result.headers]
        rows = list(result) if result else []
        return [dict(zip(headers, row)) for row in rows], log

    def test_an_app_group_record_gets_the_salt_listed_after_it(self):
        files = self.cache('Shared/AppGroup/GROUP', _record(b'12345678'))
        (row,), log = self.run_artifact(files)
        self.assertEqual(row['Salt'], '3132333435363738')
        self.assertEqual(row['URI'], 'https://example.invalid/a.txt')
        self.assertEqual(row['Response Code'], 200)
        log.assert_not_called()

    def test_each_version_folder_has_its_own_salt_and_a_missing_one_is_blank(self):
        files = (self.cache('Data/Application/ONE', _record(b'11111111'), b'11111111')
                 + self.cache('Data/Application/TWO', _record(b'22222222'), None))
        rows, _ = self.run_artifact(files)
        self.assertEqual({row['Application GUID']: row['Salt'] for row in rows},
                         {'ONE': '3131313131313131', 'TWO': ''})

    def test_a_later_run_at_the_same_path_requires_its_own_readable_salt(self):
        files = self.cache('Data/Application/ONE', _record(b'12345678'))
        (first,), _ = self.run_artifact(files)
        self.assertEqual(first['Salt'], '3132333435363738')
        files[1].unlink()
        (missing,), _ = self.run_artifact(files[:1])
        (unreadable,), log = self.run_artifact(files)
        self.assertEqual((missing['Salt'], unreadable['Salt']), ('', ''))
        log.assert_called_once()
        self.assertEqual((missing['Response Code'], unreadable['Response Code']), (200, 200))

    def test_sizes_outside_the_sqlite_integer_range_are_blank_and_counted(self):
        files = self.cache('Data/Application/ONE', _record(b'12345678', meta_size=2**64 - 1, body_size=2**64 - 1))
        (row,), log = self.run_artifact(files)
        self.assertEqual(row['Body Size'], '')
        self.assertEqual(row['URI'], 'https://example.invalid/a.txt')
        log.assert_called_once_with("WebKit Cache Records: 1 record gave a number outside SQLite's signed 64-bit "
                                    'integer range; those cells are left blank.')

    def research_row(self, files):
        Context.clear()
        Context.set_data_folder(str(self.root))
        Context.set_files_found([str(path) for path in files])
        Context.set_artifact_info(dict(module.__artifacts_v2__['webkit_cache_records'], research_mode=True))
        with mock.patch.object(module, 'logfunc'):
            result = module.webkit_cache_records.__wrapped__(Context)
        headers = [column[0] if isinstance(column, tuple) else column for column in result.headers]
        (row,) = [dict(zip(headers, values)) for values in result]
        return row

    def test_metadata_ending_before_the_read_position_is_read_as_main_reads_it(self):
        # The declared metadata ends 19 bytes after the trailing read starts: 19 - 20 = -1, a read to the end
        row = self.research_row(self.cache('Data/Application/ONE', _record(b'12345678', meta_short=62 - 19)))
        self.assertEqual(row['Response Code'], 200)

    def test_a_metadata_size_past_the_end_of_the_file_leaves_the_trailing_fields_blank(self):
        row = self.research_row(self.cache('Data/Application/ONE', _record(b'12345678', meta_size=1000)))
        self.assertEqual(row['URI'], 'https://example.invalid/a.txt')
        self.assertEqual(row['Content Type'], 'text/plain')
        self.assertEqual((row['Response Code'], row['Other Trailing Data'], row['Trailing Size']), ('', '', ''))

    def test_a_metadata_end_a_few_bytes_past_the_end_of_the_file_leaves_the_trailing_fields_blank(self):
        row = self.research_row(self.cache('Data/Application/ONE', _record(b'12345678', meta_over=10)))
        self.assertEqual((row['Response Code'], row['Other Trailing Data'], row['Trailing Size']), ('', '', ''))

    def test_archive_directory_is_skipped_and_an_empty_record_keeps_its_row(self):
        files = self.cache('Data/Application/ONE', b'')
        rows, _ = self.run_artifact([files[0].parent, *files])
        self.assertEqual([row['File'] for row in rows], ['RECORD'])
        self.assertEqual(rows[0]['Salt'], '3132333435363738')
        self.assertEqual(rows[0]['URI'], '')

    def test_truncated_metadata_leaves_fallback_fields_blank(self):
        files = self.cache('Data/Application/ONE', _record(b'12345678', meta_over=1, header_count=101))
        row = self.research_row(files)
        self.assertEqual(row['HTTP Headers'], 'Skipped due to high header count')
        self.assertEqual((row['Response Code'], row['Trailing Size']), ('', ''))

    def test_truncated_metadata_keeps_an_independent_image_attachment(self):
        files = self.cache('Data/Application/ONE', _record(b'12345678', meta_over=1,
                                                           content_type='image/png', inline=False))
        with mock.patch.object(module, 'check_in_media', return_value='image reference') as media:
            row = self.research_row(files)
        self.assertEqual(row['Response Code'], '')
        self.assertEqual(row['Thumbnail'], 'image reference')
        self.assertEqual(media.call_args.args[0], str(files[0]) + '-blob')

    def test_author_keeps_the_original_credit(self):
        self.assertEqual(module.__artifacts_v2__['webkit_cache_records']['author'], '@JamesHabben, @G33KF, Claude')


if __name__ == '__main__':
    unittest.main()
