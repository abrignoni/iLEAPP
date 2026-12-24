"""FaceTime Messages: the text of ZSUMMARYDATA, in stores with and without that column (SYNTHETIC stores)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import faceTimeMessages as module

COLUMNS = ['ZDATECREATED', 'ZDATEMODIFIED', 'ZFROM', 'ZRECIPIENT', 'ZFILETYPE', 'ZDURATION', 'ZTRANSCRIPT',
           'ZISREAD', 'ZMESSAGETYPE', 'ZMAILBOXTYPE', 'ZTRANSCRIPTIONSTATUS', 'ZPROVIDER', 'ZRECORDUUID']
TEXT = 'Synthetic summary, café'


def summary(text):
    """A protobuf message: field 1 is the number 1, field 2 is the text."""
    data = text.encode()
    return b'\x08\x01\x12' + bytes([len(data)]) + data


def rows_for(blobs, with_column=True):
    """The artifact's rows, as dicts, for a store holding one message per summary value."""
    columns = COLUMNS + (['ZSUMMARYDATA'] if with_column else [])
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / module.STORE_NAME
        db = sqlite3.connect(path)
        db.execute(f'CREATE TABLE ZSTOREDMESSAGE ({", ".join(columns)})')
        for number, blob in enumerate(blobs):
            row = [800000000 + number, 800000001 + number, 'from', 'to', 'amr', 5.0, None, 0, 1, 0, 3,
                   'provider', bytes([number] * 16)] + ([blob] if with_column else [])
            db.execute(f'INSERT INTO ZSTOREDMESSAGE VALUES ({", ".join("?" * len(row))})', row)
        db.commit()
        db.close()
        headers, rows, _ = module.faceTimeMessages.__wrapped__(
            SimpleNamespace(get_files_found=lambda: [str(path)]))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class FaceTimeSummary(unittest.TestCase):

    def test_the_summary_text_is_shown(self):
        row, = rows_for([summary(TEXT)])
        self.assertEqual((row['Summary'], row['Transcript'], row['Read (as stored)'], row['Provider']),
                         (TEXT, '', 0, 'provider'))

    def test_text_that_reads_as_a_nested_message_stays_text(self):
        # a lone two-letter word is also a valid protobuf message, which an untyped decode returns
        row, = rows_for([summary('Hi')])
        self.assertEqual(row['Summary'], 'Hi')

    def test_a_row_without_a_summary_is_blank(self):
        self.assertEqual([row['Summary'] for row in rows_for([None, b'', b'\x08\x01'])], ['', '', ''])

    def test_a_damaged_summary_is_logged_and_keeps_every_row(self):
        with mock.patch.object(module, 'logfunc') as log:
            rows = rows_for([summary(TEXT)[:9], summary(TEXT)])
        self.assertEqual([row['Summary'] for row in rows], ['', TEXT])
        self.assertEqual(log.call_count, 1)

    def test_a_store_without_the_column_keeps_its_rows(self):
        self.assertEqual([row['Summary'] for row in rows_for([None, None], with_column=False)], ['', ''])


if __name__ == '__main__':
    unittest.main()
