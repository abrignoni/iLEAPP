"""simInfo: the ICCID column and files that do not load. Every value here is synthetic."""
import datetime
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import simInfo as artifact  # pylint: disable=wrong-import-position

NAME = 'com.apple.commcenter.data.plist'
WHEN = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
CONTENT = {'PersonalWallet': {'synthetic-key-1': {'info': {'ts': 1700000000, 'mdn': 'number-1',
                                                           'eap_aka': False, 'type': 'sim'}},
                              'synthetic-key-2': {'info': {'esim': True}}},
           'unique-sim-label-store': {'synthetic-label': {'ts': 1700000000, 'text': ''}}}


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


class TestSimInfo(unittest.TestCase):
    def run_both(self, contents):
        """(wallet result, label result, log lines) for plist bytes written to one folder each."""
        with tempfile.TemporaryDirectory() as root:
            files = []
            for number, content in enumerate(contents):
                path = Path(root) / str(number) / NAME
                path.parent.mkdir()
                path.write_bytes(content)
                files.append(str(path))
            context, lines = Context(root, files), []
            with patch('scripts.ilapfuncs.logfunc', lines.append), \
                    patch.object(artifact, 'logfunc', lines.append):
                return (artifact.simInfoUUID.__wrapped__(context),
                        artifact.simInfoLabelStore.__wrapped__(context), lines)

    def test_iccid_is_the_wallet_key(self):
        (headers, rows, source), _, lines = self.run_both([plistlib.dumps(CONTENT)])
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(names[:3], ['Timestamp', 'ICCID', 'MDN'])
        first, second = [dict(zip(names, row)) for row in rows]
        self.assertEqual((first['Timestamp'], first['ICCID'], first['MDN']),
                         (WHEN, 'synthetic-key-1', 'number-1'))
        self.assertIs(first['EAP_AKA'], False)
        # A key the entry does not hold stays blank, it is not turned into False.
        self.assertEqual((second['Timestamp'], second['ICCID'], second['EAP_AKA'], second['ESIM']),
                         ('', 'synthetic-key-2', '', True))
        self.assertEqual((source, lines), (str(Path('0') / NAME), []))

    def test_a_file_that_does_not_load_keeps_the_other_file(self):
        good = plistlib.dumps(CONTENT)
        bad_date = (b'<?xml version="1.0"?><plist version="1.0"><dict><key>a</key>'
                    b'<date>not a date</date></dict></plist>')
        for bad in (good[:-40], good.replace(b'</string>', b'</strin>', 1), bad_date, b'',
                    plistlib.dumps(CONTENT, fmt=plistlib.PlistFormat.FMT_BINARY)[:-20], plistlib.dumps(['x'])):
            with self.subTest(bad=bad[-30:]):
                wallet, label, lines = self.run_both([bad, good])
                self.assertEqual(len(wallet[1]), 2)
                self.assertEqual(len(label[1]), 1)
                self.assertEqual(label[1][0][0], WHEN)
                # Only the file that was read is named as a source, and both artifacts log the other.
                self.assertEqual({wallet[2], label[2]}, {str(Path('1') / NAME)})
                self.assertEqual(len([line for line in lines if str(Path('0') / NAME) in line]), 2)


if __name__ == '__main__':
    unittest.main()
