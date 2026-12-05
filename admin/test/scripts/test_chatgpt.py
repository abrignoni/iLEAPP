"""ChatGPT - Conversations declares a conversation view and orders its columns for it.

The conversation file is synthetic, written to a temporary folder. The test checks that every
role the view names is a column the artifact emits, that the columns follow the order the
conversation column-order check enforces, and that each value still lands under its header. The path patterns are checked with fnmatch, with a
decoy.
"""
import fnmatch
import json
import os
import shutil
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import chatgpt as module

ROLES = ('directionColumn', 'senderColumn', 'conversationLabelColumn', 'textColumn', 'mediaColumn')


class ChatGPTConversationViewTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        path = os.path.join(self.root, 'Containers', 'Data', 'Application', 'A', 'Library',
                            'Application Support', 'conversations-v3-a', 'c1.json')
        os.makedirs(os.path.dirname(path))
        storage = ['m1', {'created_at': 0, 'content': {
            'author': {'role': 'user'}, 'create_time': 1700000000,
            'content': {'content_type': 'text', 'parts': ['hello']},
            'metadata': {'finish_details': {'type': 'stop'}}}}]
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump({'id': 'c1', 'title': 'A title', 'tree': {'storage': storage}}, fh)
        self.path = path

    def test_roles_name_emitted_columns_in_the_enforced_order(self):
        context = SimpleNamespace(get_files_found=lambda: [self.path], get_relative_path=lambda p: os.path.relpath(p, self.root).replace(os.sep, '/'))
        headers, rows, source = module.chatgptConversations.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        view = module.__artifacts_v2__['chatgptConversations']['data_views']['conversation']

        self.assertEqual(names[0], view['timeColumn'])
        for key in ('timeColumn', 'conversationDiscriminatorColumn') + ROLES:
            self.assertIn(view[key], names)
        positions = [names.index(view[role]) for role in ROLES]
        self.assertEqual(positions, sorted(positions))
        last_date = max(i for i, h in enumerate(headers) if isinstance(h, tuple) and h[1] == 'datetime')
        self.assertLess(last_date, positions[0])

        row = dict(zip(names, rows[0]))
        self.assertEqual(row['Author'], 'user')
        self.assertEqual(row['Conversation Title'], 'A title')
        self.assertEqual(row['Content'], 'hello')
        self.assertEqual(row['Attachment'], '')
        self.assertEqual(row['Message ID'], 'm1')
        self.assertEqual(row['Conversation ID'], 'c1')
        self.assertEqual(row['Content Type'], 'text')
        self.assertEqual(row['Finish Details'], 'stop')
        self.assertEqual(row['File Path'], 'Containers/Data/Application/A/Library/Application Support/conversations-v3-a/c1.json')
        self.assertEqual(source, row['File Path'])

    def test_the_path_patterns(self):
        app = 'x/private/var/mobile/Containers/Data/Application/A/'
        support = app + 'Library/Application Support/'
        cases = {
            'chatgptConversationsMetadata': (support + 'conversations-v3-a/c1.json',
                                             support + 'conversationz-v3-a/c1.json'),
            'chatgptConversations': (support + 'conversations-v3-a/c1.json',
                                     support + 'conversationz-v3-a/c1.json'),
            'chatgptDraftConversations': (support + 'drafts-a/d.json', support + 'draftz-a/d.json'),
            'chatgptPreferences': (app + 'Library/Preferences/com.openai.chat.StatsigService.plist',
                                   app + 'Library/Preferences/com.openai.chat.Decoy.plist'),
            'chatgptMediaUploads': (app + 'tmp/photo-1.png', app + 'tmp/photo-1.gif'),
            'chatgptVoicePrompts': (app + 'tmp/recordings/a.m4a', app + 'tmp/recordings/a.m4b'),
        }
        self.assertEqual(set(cases), set(module.__artifacts_v2__))
        for name, (real, decoy) in cases.items():
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)

    def test_authors_keep_the_original_credit(self):
        # ours only on the artifacts this change touches; the others keep the public credit as it is
        ours = 0
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(artifact['author'].startswith('Evangelos Dragonas (@theAtropos4n6)'))
            if '@G33KF' in artifact['author']:
                ours += 1
                self.assertTrue(artifact['author'].endswith('@G33KF, Claude'))
        self.assertGreater(ours, 0)


if __name__ == '__main__':
    unittest.main()
