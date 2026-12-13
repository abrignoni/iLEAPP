"""Synthetic checks for safariTabThumbnails: the tab join, the snapshot metadata and the name forms."""
import io
import os
import shutil
import sqlite3
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import safariTabs as module

TAB_A = '11111111-2222-3333-4444-555555555555'
TAB_B = '66666666-7777-8888-9999-AAAAAAAAAAAA'
TAB_GONE = 'BBBBBBBB-CCCC-DDDD-EEEE-FFFFFFFFFFFF'
WINDOW = '00000000-1111-2222-3333-444444444444'
# 2024-01-01 00:00:00 UTC as seconds since 2001-01-01 UTC.
JAN_2024 = 725760000.0


def void_block(red, green, blue):
    '''A valid ASTC 4x4 void-extent block: one solid colour.'''
    def channel(value):
        return (value * 257).to_bytes(2, 'little')
    return bytes.fromhex('fcfdffffffffffff') + channel(red) + channel(green) + channel(blue) + channel(255)


def ktx_bytes(width, height):
    '''A minimal uncompressed KTX 1.1 ASTC 4x4 file of solid red blocks.'''
    blocks = (-(-width // 4)) * (-(-height // 4))
    data = void_block(255, 0, 0) * blocks
    header = (b'\xabKTX 11\xbb\r\n\x1a\n' + bytes.fromhex('01020304')
              + struct.pack('<12I', 0, 1, 0, 0x93B0, 0x1908, width, height, 0, 0, 1, 1, 0))
    return header + struct.pack('<I', len(data)) + data


def make_db(path, script, rows=()):
    db = sqlite3.connect(path)
    db.executescript(script)
    for sql, values in rows:
        db.execute(sql, values)
    db.commit()
    db.close()


class TestSafariTabThumbnails(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.safari = os.path.join(self.tmp, 'Library', 'Safari')
        self.thumbs = os.path.join(self.tmp, 'Containers', 'Library', 'Safari', 'Thumbnails')
        os.makedirs(os.path.join(self.thumbs, 'metadata'))
        os.makedirs(self.safari)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def touch(self, name):
        path = os.path.join(self.thumbs, name)
        with open(path, 'wb') as handle:
            handle.write(b'x')
        return path

    def run_module(self, files, decode=(b'png', '10 x 20')):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=os.path.basename)
        with mock.patch.object(module, '_ktx_to_png', return_value=decode), \
                mock.patch.object(module, 'check_in_embedded_media', return_value='media-ref'), \
                mock.patch.object(module, 'logfunc'):
            return module.safariTabThumbnails.__wrapped__(context)

    def safari_tabs(self):
        path = os.path.join(self.safari, 'SafariTabs.db')
        make_db(path, 'CREATE TABLE bookmarks (id INTEGER, title TEXT, url TEXT, external_uuid TEXT);',
                [('INSERT INTO bookmarks VALUES (1, ?, ?, ?)', ('Page A', 'https://a.test/', TAB_A)),
                 ('INSERT INTO bookmarks VALUES (2, ?, ?, ?)', ('Page B', 'https://b.test/', TAB_B))])
        return path

    def metadata(self, file_name):
        path = os.path.join(self.thumbs, 'metadata', 'metadata.sqlite')
        make_db(path, 'CREATE TABLE snapshots (created_timestamp REAL, file_name TEXT NOT NULL, '
                      'tab_uuid TEXT NOT NULL, window_uuid TEXT);',
                [('INSERT INTO snapshots VALUES (?, ?, ?, ?)', (JAN_2024, file_name, TAB_A, WINDOW))])
        return path

    def test_current_and_older_snapshot_of_one_tab(self):
        current = f'{TAB_A}_725846400.5.ktx'
        older = f'{TAB_A}_725840000.1.ktx'
        files = [self.safari_tabs(), self.metadata(current), self.touch(current), self.touch(older)]
        headers, rows, source = self.run_module(files)
        self.assertEqual(headers[0], ('Snapshot Created', 'datetime'))
        by_suffix = {row[6]: row for row in rows}
        now = by_suffix['_725846400.5']
        self.assertEqual(now[0].isoformat(), '2024-01-01T00:00:00+00:00')
        self.assertEqual(now[1:6], ('media-ref', 'Page A', 'https://a.test/', 'SafariTabs.db', 'Yes'))
        self.assertEqual(now[7:], (TAB_A, WINDOW, '10 x 20'))
        old = by_suffix['_725840000.1']
        self.assertEqual((old[0], old[5], old[8]), ('', 'No', ''))
        self.assertEqual(len(source.split('\n')), 4)

    def test_version_suffix_without_metadata_and_unknown_tab(self):
        files = [self.safari_tabs(), self.touch(f'{TAB_B}-v3.ktx'), self.touch(f'{TAB_GONE}-v1.ktx')]
        _, rows, _ = self.run_module(files)
        by_uuid = {row[7]: row for row in rows}
        self.assertEqual(by_uuid[TAB_B][2:7], ('Page B', 'https://b.test/', 'SafariTabs.db', '', '-v3'))
        self.assertEqual(by_uuid[TAB_GONE][2:6], ('', '', 'Not found', ''))

    def test_browser_state_and_plain_uuid_name(self):
        path = os.path.join(self.safari, 'BrowserState.db')
        make_db(path, 'CREATE TABLE tabs (uuid TEXT, title TEXT, url TEXT);',
                [('INSERT INTO tabs VALUES (?, ?, ?)', (TAB_A.lower(), 'Old Page', 'https://old.test/'))])
        _, rows, _ = self.run_module([path, self.touch(f'{TAB_A}.ktx')])
        self.assertEqual(rows[0][2:7], ('Old Page', 'https://old.test/', 'BrowserState.db', '', ''))

    def test_no_tab_database_and_undecodable_image(self):
        _, rows, _ = self.run_module([self.touch(f'{TAB_A}-v1.ktx')], decode=(None, 'bad header'))
        self.assertEqual(rows[0][1], '')
        self.assertEqual(rows[0][4], '')
        self.assertEqual(rows[0][9], '')

    def test_real_converter_after_a_damaged_file(self):
        damaged = self.touch(f'{TAB_A}-v1.ktx')
        with open(damaged, 'wb') as handle:
            # A HEAD chunk shorter than the 44 bytes the reader unpacks raises struct.error.
            handle.write((b'AAPL\r\n\x1a\n' + struct.pack('<I', 8) + b'HEAD' + b'\x00' * 8).ljust(64, b'\x00'))
        valid = self.touch(f'{TAB_B}-v2.ktx')
        with open(valid, 'wb') as handle:
            handle.write(ktx_bytes(8, 4))
        png, size = module._ktx_to_png(valid)  # pylint: disable=protected-access
        self.assertEqual(size, '8 x 4')
        from PIL import Image  # pylint: disable=import-outside-toplevel
        image = Image.open(io.BytesIO(png))
        self.assertEqual((image.size, image.getpixel((0, 0))[:3]), ((8, 4), (255, 0, 0)))
        self.assertIsNone(module._ktx_to_png(damaged)[0])  # pylint: disable=protected-access
        context = SimpleNamespace(get_files_found=lambda: [damaged, valid], get_relative_path=os.path.basename)
        with mock.patch.object(module, 'check_in_embedded_media', return_value='media-ref'), \
                mock.patch.object(module, 'logfunc'):
            _, rows, _ = module.safariTabThumbnails.__wrapped__(context)
        by_uuid = {row[7]: row for row in rows}
        self.assertEqual((by_uuid[TAB_A][1], by_uuid[TAB_A][9]), ('', ''))
        self.assertEqual((by_uuid[TAB_B][1], by_uuid[TAB_B][9]), ('media-ref', '8 x 4'))

    def test_failed_reads_leave_cells_blank(self):
        current = f'{TAB_A}_725846400.5.ktx'
        files = [self.safari_tabs(), self.metadata(current), self.touch(current)]
        with mock.patch.object(module, '_read_all', return_value=None):
            _, rows, _ = self.run_module(files)
        self.assertEqual(rows[0][4:6], ('', ''))

    def test_one_unreadable_tab_database_keeps_a_miss_blank(self):
        broken = os.path.join(self.safari, 'BrowserState.db')
        with open(broken, 'wb') as handle:
            handle.write(b'not a database')
        files = [broken, self.safari_tabs(), self.touch(f'{TAB_GONE}-v1.ktx'), self.touch(f'{TAB_A}-v1.ktx')]
        _, rows, _ = self.run_module(files)
        by_uuid = {row[7]: row for row in rows}
        self.assertEqual(by_uuid[TAB_GONE][4], '')
        self.assertEqual(by_uuid[TAB_A][4], 'SafariTabs.db')

    def test_cocoa_time_out_of_range_is_blank(self):
        self.assertEqual(module._cocoa_to_utc(1e300), '')  # pylint: disable=protected-access
        self.assertEqual(module._cocoa_to_utc(None), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
