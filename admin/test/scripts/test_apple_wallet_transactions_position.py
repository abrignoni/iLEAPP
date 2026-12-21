"""Apple Wallet Transactions blanks the placeholder position and keeps a stored one."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import appleWalletTransactions as module

COLUMNS = ('transaction_date', 'merchant_name', 'locality', 'administrative_area', 'amount', 'currency_code',
           'location_date', 'location_latitude', 'location_longitude', 'location_altitude',
           'location_horizontal_accuracy', 'peer_payment_counterpart_handle', 'peer_payment_memo',
           'transaction_status', 'transaction_type')
POSITION = ('Latitude', 'Longitude', 'Altitude', 'Horizontal Accuracy (as stored)')


def run(positions, columns=COLUMNS):
    """Rows for transactions holding the given (location_date, latitude, longitude, altitude, accuracy)."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'passes23.sqlite'
        db = sqlite3.connect(path)
        db.execute(f"CREATE TABLE payment_transaction ({', '.join(columns)})")
        for position in positions:
            record = dict(zip(COLUMNS, (700000000, 'Shop', 'Town', 'ST', 12500, 'USD', *position,
                                        'handle', 'memo', 1, 2)))
            db.execute(f"INSERT INTO payment_transaction VALUES ({', '.join('?' * len(columns))})",
                       [record[name] for name in columns])
        db.commit()
        db.close()
        context = SimpleNamespace(get_files_found=lambda: [str(path)])
        headers, rows, _ = module.appleWalletTransactions.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class PositionTest(unittest.TestCase):
    def test_only_a_zero_position_without_a_location_date_is_blank(self):
        rows = run([(None, 0.0, 0.0, 0.0, 0.0), (700000001, 0.0, 0.0, 0.0, 5.0),
                    (700000001, 1.5, -2.5, 3.0, 4.5), (None, 1.5, -2.5, 3.0, 4.5)])
        self.assertEqual([tuple(row[name] for name in POSITION) for row in rows],
                         [('', '', '', ''), (0.0, 0.0, 0.0, 5.0),
                          (1.5, -2.5, 3.0, 4.5), (1.5, -2.5, 3.0, 4.5)])
        for row in rows:
            self.assertEqual((row['Merchant'], row['Currency Amount'], row['Peer Payment Handle'],
                              row['Payment Memo'], row['Transaction Status'], row['Transaction Type']),
                             ('Shop', 1.25, 'handle', 'memo', 1, 2))

    def test_a_table_without_the_accuracy_column_keeps_its_rows(self):
        columns = tuple(name for name in COLUMNS if name != 'location_horizontal_accuracy')
        rows = run([(700000001, 1.5, -2.5, 3.0, None)], columns)
        self.assertEqual([tuple(row[name] for name in POSITION) for row in rows], [(1.5, -2.5, 3.0, None)])


if __name__ == '__main__':
    unittest.main()
