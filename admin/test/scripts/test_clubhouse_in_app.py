"""Clubhouse Suggested Invites tells a stored false from no value in In App.

In App was blank for a stored false, which looked the same as an entry that holds no value.
"""
import json
import os
import plistlib
import tempfile
import unittest

from scripts.artifacts import clubhouse
from scripts.context import Context


class ClubhouseInAppTest(unittest.TestCase):

    def tearDown(self):
        Context.clear()

    def test_in_app_for_true_false_null_and_missing(self):
        invites = [{'name': 'true', 'inApp': True}, {'name': 'false', 'inApp': False},
                   {'name': 'null', 'inApp': None}, {'name': 'missing'}]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'co.alphaexploration.clubhouse.plist')
            with open(path, 'wb') as plist:
                plistlib.dump({'contact-upload-store-suggested-invites':
                               json.dumps({'suggestedInvites': invites})}, plist)
            Context.clear()
            Context.set_data_folder(folder)
            Context.set_files_found([path])
            headers, rows, _ = clubhouse.clubhouseContacts.__wrapped__(Context)

        name, in_app = headers.index('Name'), headers.index('In App')
        self.assertEqual({row[name]: row[in_app] for row in rows},
                         {'true': 'Yes', 'false': 'No', 'null': '', 'missing': ''})


if __name__ == '__main__':
    unittest.main()
