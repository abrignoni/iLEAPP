"""Apple Wallet Cards on a constructed Cache.db: response columns and the expiry match."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import appleWalletCards

CARD_NUMBER = '4000000000000000'  # made-up digits
REQUEST = f'number {CARD_NUMBER} expires 01/30'.encode()
BODY = {'cardType': 7, 'sanitizedPrimaryAccountNumber': '0000', 'eligibilityStatus': 3}
RESPONSE_HEADERS = ('Card Type Code (response)', 'Sanitized Account Number (response)',
                    'Eligibility Status (response)')


def run(request, receiver=None):
    """One cards entry; receiver is (isDataOnFS, body) or None for no receiver row."""
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'Cache.db'
        conn = sqlite3.connect(db)
        with conn:
            conn.execute('CREATE TABLE cfurl_cache_response (entry_ID INTEGER PRIMARY KEY, '
                         'request_key TEXT, time_stamp TEXT)')
            conn.execute('CREATE TABLE cfurl_cache_blob_data (entry_ID INTEGER PRIMARY KEY, proto_props BLOB)')
            conn.execute('CREATE TABLE cfurl_cache_receiver_data (entry_ID INTEGER PRIMARY KEY, '
                         'isDataOnFS INTEGER, receiver_data BLOB)')
            conn.execute('INSERT INTO cfurl_cache_response VALUES (1, ?, ?)',
                         ('https://example.com/cards', '2021-06-01 00:00:00'))
            conn.execute('INSERT INTO cfurl_cache_blob_data VALUES (1, ?)', (request,))
            if receiver is not None:
                conn.execute('INSERT INTO cfurl_cache_receiver_data VALUES (1, ?, ?)', receiver)
        conn.close()
        context = SimpleNamespace(get_files_found=lambda: [str(db)])
        headers, rows, _ = appleWalletCards.applewalletcards.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class TestAppleWalletCardsResponse(unittest.TestCase):
    def response(self, receiver):
        rows = run(REQUEST, receiver)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Possible Card Number (pattern match)'], CARD_NUMBER)
        return tuple(rows[0].get(name, 'no column') for name in RESPONSE_HEADERS)

    def test_fields_come_from_the_inline_json_body(self):
        self.assertEqual(self.response((0, json.dumps(BODY).encode())), (7, '0000', 3))

    def test_columns_are_blank_when_the_body_cannot_be_used(self):
        cases = {
            # A body that would parse, so only the flag can blank it.
            'on disk': (1, json.dumps(BODY).encode()),
            'no receiver row': None,
            'null body': (0, None),
            'not JSON': (0, b'<html></html>'),
            'not UTF-8': (0, b'\xff\xfe\x00\x81'),
            'not an object': (0, json.dumps([BODY]).encode()),
            'fields absent': (0, b'{"other": 1}'),
        }
        for name, receiver in cases.items():
            with self.subTest(name):
                self.assertEqual(self.response(receiver), ('', '', ''))

    def test_expiry_is_blank_without_a_matching_text(self):
        rows = run(f'number {CARD_NUMBER} only'.encode())
        self.assertEqual([r['Possible Expiration (pattern match)'] for r in rows], [''])

    def test_expiry_is_read_when_present(self):
        self.assertEqual([r['Possible Expiration (pattern match)'] for r in run(REQUEST)], ['01/30'])


if __name__ == '__main__':
    unittest.main()
