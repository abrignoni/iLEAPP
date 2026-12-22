"""Unit tests for CloudKit Share participant field lookups (#3337)."""
import os
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import cloudkitSharing as module


class CloudKitSharingParticipantLookupTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.db_path = os.path.join(self.root, 'NoteStore.sqlite')
        db = sqlite3.connect(self.db_path)
        db.execute(
            'CREATE TABLE ZICCLOUDSYNCINGOBJECT '
            '(Z_PK INTEGER PRIMARY KEY, ZIDENTIFIER TEXT, ZSERVERSHAREDATA BLOB)'
        )
        db.executemany(
            'INSERT INTO ZICCLOUDSYNCINGOBJECT (Z_PK, ZIDENTIFIER, ZSERVERSHAREDATA) VALUES (?, ?, ?)',
            [
                (1, 'id-ui-false', b'case-ui-false'),
                (2, 'id-p-value', b'case-p-value'),
                (3, 'id-legacy-keys', b'case-legacy-keys'),
                (4, 'id-new-over-old', b'case-new-over-old'),
                (5, 'id-missing', b'case-missing'),
            ],
        )
        db.commit()
        db.close()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _run_participants(self, payloads):
        context = SimpleNamespace(
            get_files_found=lambda: [self.db_path],
            get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'),
        )

        def fake_deserialize(buf):
            return payloads[buf.read()]

        with patch.object(module.nd, 'deserialize_plist', side_effect=fake_deserialize):
            headers, rows, _ = module.cloudkit_participants.__wrapped__(context)
        return headers, {row[2]: dict(zip(
            [h[0] if isinstance(h, tuple) else h for h in headers], row
        )) for row in rows}

    def _share(self, participant):
        return [
            {'RecordID': {'RecordName': 'share-1'}},
            {'RootRecordID': {'RecordName': 'root-1'}},
            {'Participants': [participant]},
        ]

    def test_participant_lookup_variants(self):
        payloads = {
            b'case-ui-false': self._share({
                'ParticipantID': 'p-1',
                'HasICloudAccount': True,
                'UserIdentity': {'HasICloudAccount': False},
            }),
            b'case-p-value': self._share({
                'ParticipantID': 'p-2',
                'HasICloudAccount': False,
                'UserIdentity': {},
            }),
            b'case-legacy-keys': self._share({
                'ParticipantID': 'p-3',
                'OriginalType': 2,
                'InvitationTokenStatus': 0,
                'WantsNewInvitationToken': False,
                'IsAnonymousInvitedParticipant': True,
            }),
            b'case-new-over-old': self._share({
                'ParticipantID': 'p-4',
                'OriginalParticipantType': 3,
                'OriginalType': 2,
                'mutableInvitationTokenStatus': 1,
                'InvitationTokenStatus': 9,
                'wantsNewInvitationToken': False,
                'WantsNewInvitationToken': True,
                'isAnonymousInvitedParticipant': False,
                'IsAnonymousInvitedParticipant': True,
            }),
            b'case-missing': self._share({'Type': 1}),
        }

        _, by_id = self._run_participants(payloads)
        self.assertEqual(len(by_id), 5)

        ui_false = by_id['id-ui-false']
        self.assertIs(ui_false['Has iCloud Account'], False)

        p_val = by_id['id-p-value']
        self.assertIs(p_val['Has iCloud Account'], False)

        legacy = by_id['id-legacy-keys']
        self.assertEqual(legacy['Original Participant Type'], 2)
        self.assertEqual(legacy['Invitation Token Status'], 0)
        self.assertIs(legacy['Wants New Invitation Token'], False)
        self.assertIs(legacy['Is Anonymous Invited Participant'], True)

        newer = by_id['id-new-over-old']
        self.assertEqual(newer['Original Participant Type'], 3)
        self.assertEqual(newer['Invitation Token Status'], 1)
        self.assertIs(newer['Wants New Invitation Token'], False)
        self.assertIs(newer['Is Anonymous Invited Participant'], False)

        missing = by_id['id-missing']
        self.assertEqual(missing['Participant ID'], '')
        self.assertEqual(missing['Has iCloud Account'], '')
        self.assertEqual(missing['Original Participant Type'], '')
        self.assertEqual(missing['Invitation Token Status'], '')
        self.assertEqual(missing['Wants New Invitation Token'], '')
        self.assertEqual(missing['Is Anonymous Invited Participant'], '')

    def test_first_value_preserves_false_and_zero(self):
        self.assertIs(module.first_value({'a': False, 'b': True}, 'a', 'b'), False)
        self.assertEqual(module.first_value({'a': 0, 'b': 1}, 'a', 'b'), 0)
        self.assertEqual(module.first_value({}, 'a', 'b'), '')


if __name__ == '__main__':
    unittest.main()
