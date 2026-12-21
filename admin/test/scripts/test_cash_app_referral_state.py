"""Cash App reports the referral state from the parsed payload and keeps it out of Transaction State."""
import inspect
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from scripts.artifacts import cashApp as module


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def field(number, data):
    """A length-delimited protobuf field."""
    out = bytearray()
    for value in (number << 3 | 2, len(data)):
        while value > 127:
            out.append(value & 127 | 128)
            value >>= 7
        out.append(value)
    return bytes(out) + data


def payment_blob(payload):
    return field(1, field(16, json.dumps(payload).encode()))


class CashAppReferralState(unittest.TestCase):
    def run_module(self, blob):
        with tempfile.TemporaryDirectory() as root:
            store = Path(root) / 'CCEntitySync-api.squareup.com.sqlite'
            with closing(sqlite3.connect(store)) as db:
                db.execute('CREATE TABLE ZPAYMENT (ZDISPLAYDATE, ZREMOTECUSTOMERID, ZSYNCPAYMENT)')
                db.execute('CREATE TABLE ZCUSTOMER (ZCUSTOMERTOKEN, ZSYNCCUSTOMER)')
                db.execute("INSERT INTO ZCUSTOMER VALUES ('C', NULL)")
                db.execute("INSERT INTO ZPAYMENT VALUES (1700000000000, 'C', ?)", (blob,))
                db.commit()
            return named(inspect.unwrap(module.get_cashApp)(Context(root)))

    def test_nested_state_is_the_referral_state(self):
        row, = self.run_module(payment_blob(
            {'token': 'P', 'pending_referral_render_data': {'state': 'PENDING'}}))
        self.assertEqual(row['Referral State'], 'PENDING')
        self.assertIsNone(row['Transaction State'])
        self.assertEqual(row['Payment Token'], 'P')

    def test_payment_without_a_referral(self):
        for referral in ({}, {'pending_referral_render_data': None}):
            row, = self.run_module(payment_blob({'state': 'DONE', **referral}))
            self.assertIsNone(row['Referral State'])
            self.assertEqual(row['Transaction State'], 'DONE')

    def test_unparsed_blob_gives_no_referral_state(self):
        row, = self.run_module(b'xx"pending_referral_render_data":{"state":"PENDING"}')
        self.assertIsNone(row['Referral State'])


if __name__ == '__main__':
    unittest.main()
