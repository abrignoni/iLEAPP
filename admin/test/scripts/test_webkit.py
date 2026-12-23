"""WebKit Cache Records finds the salt of a record's own Version folder, blanks numbers SQLite cannot store,
leaves the trailing fields blank when the metadata size points past the end of the file, takes the type of a cached
image from its bytes and reports the record's cache partition.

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
            header_count=0, content_type='text/plain', inline=True, body=b'body',
            uri='https://example.invalid/a.txt', record_type='Resource'):
    response = b'\0' + _string(uri) + _string(content_type)
    response += struct.pack('<q', len(body)) + _string(None) + _string('') + _string('HTTP/1.1')
    response += struct.pack('<Q', header_count) + struct.pack('<H', 200) + b'\0' * 60
    record = struct.pack('<I', 16) + _string('example.invalid') + _string(record_type)
    record += _string(uri) + _string(None)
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


# Synthetic bodies: the first bytes of each format, no real picture
PNG = b'\x89PNG\r\n\x1a\n' + b'\0' * 40
JPEG = b'\xff\xd8\xff\xe0' + b'\0' * 40
CURSOR = b'\0\0\2\0\1\0\x20\x20' + b'\0' * 40
SVG = b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg"></svg>'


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
        self.assertEqual({row['Data Container GUID']: row['Salt'] for row in rows},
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
        Path(str(files[0]) + '-blob').write_bytes(PNG)
        with mock.patch.object(module, 'check_in_media', return_value='image reference') as media:
            row = self.research_row(files)
        self.assertEqual(row['Response Code'], '')
        self.assertEqual(row['Thumbnail'], 'image reference')
        self.assertEqual(media.call_args.args[0], str(files[0]) + '-blob')

    def image_row(self, body, content_type='image/png', uri='https://example.invalid/a.png', blob=None):
        files = self.cache('Data/Application/ONE', _record(b'12345678', body=body, content_type=content_type, uri=uri,
                                                           inline=blob is None))
        if blob:
            Path(str(files[0]) + '-blob').write_bytes(blob)
        with mock.patch.object(module, 'check_in_embedded_media', return_value='inline') as inline, \
                mock.patch.object(module, 'check_in_media', return_value='separate') as separate:
            (row,), log = self.run_artifact(files)
        return row, (inline.call_args or separate.call_args), log

    def test_the_type_of_an_image_comes_from_its_bytes(self):
        for body, declared, uri, mime, extension in (
                (PNG, 'image/png', 'https://example.invalid/image?src=a.b/c', 'image/png', 'png'),
                (PNG, 'image/x-icon', 'https://example.invalid/a.ico', 'image/png', 'png'),
                (JPEG, 'image/png', 'https://example.invalid/a.html', 'image/jpeg', 'jpg'),
                (CURSOR, 'image/bmp', 'https://example.invalid/a.cur', 'image/vnd.microsoft.icon', 'cur'),
                (SVG, 'image/svg+xml', 'https://example.invalid/icon', 'image/svg+xml', 'svg')):
            with self.subTest(declared=declared, uri=uri):
                row, call, log = self.image_row(body, declared, uri)
                self.assertEqual(row['Thumbnail'], 'inline')
                self.assertEqual((call.kwargs['force_type'], call.kwargs['force_extension']), (mime, extension))
                log.assert_not_called()
                row, call, log = self.image_row(body, declared, uri, blob=body)
                self.assertEqual(row['Thumbnail'], 'separate')
                self.assertEqual((call.kwargs['force_type'], call.kwargs['force_extension']), (mime, extension))

    def test_a_body_that_is_not_an_image_is_not_attached_and_is_counted(self):
        for body, declared, blob, reason in (
                (b'<!DOCTYPE html><svg></svg>', 'image/svg+xml', None, 'body not a recognized image'),
                (b'<html><svg></svg></html>', 'image/png', None, 'body not a recognized image'),
                (b'', 'image/gif', None, 'empty body'),
                (PNG, 'image/png', b'\7' + b'\0' * 7, 'body not a recognized image'),
                (PNG, 'image/png', b'', 'body file missing')):
            with self.subTest(reason=reason, declared=declared):
                for old in self.root.rglob('*-blob'):
                    old.unlink()
                row, call, log = self.image_row(body, declared, blob=blob)
                self.assertEqual((row['Thumbnail'], call), ('', None))
                self.assertEqual(row['Response Code'], 200)
                log.assert_called_once_with(f'WebKit Cache Records: image records without a thumbnail: 1 {reason}')

    def test_a_dot_named_file_gives_no_row(self):
        files = self.cache('Data/Application/ONE', _record(b'12345678'))
        files.append(files[0].with_name('._RECORD'))
        files[-1].write_bytes(b'not a cache record')
        rows, _ = self.run_artifact(files)
        self.assertEqual([row['File'] for row in rows], ['RECORD'])

    def test_partition_is_reported_unless_the_record_type_is_damaged(self):
        (row,), _ = self.run_artifact(self.cache('Data/Application/ONE', _record(b'12345678')))
        self.assertEqual(row['Partition (as stored)'], 'example.invalid')
        self.assertEqual(row['Records Folder'], 'PARTITION')
        (row,), _ = self.run_artifact(self.cache('Data/Application/ONE', _record(b'12345678', record_type='X')))
        self.assertEqual(row['Partition (as stored)'], '')

    def test_an_application_folder_in_the_output_path_is_not_a_container(self):
        self.root = self.root / 'Application' / 'examiner'
        (row,), _ = self.run_artifact(self.cache('Shared/AppGroup/GROUP', _record(b'12345678')))
        self.assertEqual(row['Data Container GUID'], '')

    def test_author_keeps_the_original_credit(self):
        self.assertEqual(module.__artifacts_v2__['webkit_cache_records']['author'], '@JamesHabben, @G33KF, Claude')


if __name__ == '__main__':
    unittest.main()
