"""Check the conversation view against a synthetic ChatGPT message."""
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

    def test_matching_ids_in_different_files_stay_in_separate_threads(self):
        other = self.path.replace(os.path.join('Application', 'A'), os.path.join('Application', 'B'))
        os.makedirs(os.path.dirname(other))
        shutil.copyfile(self.path, other)
        context = SimpleNamespace(get_files_found=lambda: [self.path, other],
                                  get_relative_path=lambda p: os.path.relpath(p, self.root).replace(os.sep, '/'))
        headers, rows, _ = module.chatgptConversations.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        view = module.__artifacts_v2__['chatgptConversations']['data_views']['conversation']
        key = names.index(view['conversationDiscriminatorColumn'])
        self.assertEqual([r[names.index('Conversation ID')] for r in rows], ['c1', 'c1'])
        self.assertEqual(len({r[key] for r in rows}), 2)

    def test_conversation_view_maps_message_fields(self):
        context = SimpleNamespace(get_files_found=lambda: [self.path], get_relative_path=lambda p: os.path.relpath(p, self.root).replace(os.sep, '/'))
        headers, rows, source = module.chatgptConversations.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        view = module.__artifacts_v2__['chatgptConversations']['data_views']['conversation']

        for key in ('timeColumn', 'conversationDiscriminatorColumn') + ROLES:
            self.assertIn(view[key], names)
        self.assertEqual(view['directionSentValue'], 'user')

        row = dict(zip(names, rows[0]))
        self.assertEqual(row[view['directionColumn']], 'user')
        self.assertEqual(row[view['senderColumn']], 'user')
        self.assertEqual(row[view['conversationLabelColumn']], 'A title')
        self.assertEqual(row[view['textColumn']], 'hello')
        self.assertEqual(row[view['mediaColumn']], '')
        self.assertEqual(row['Message ID'], 'm1')
        self.assertEqual(row['Conversation ID'], 'c1')
        self.assertEqual(row['Content Type'], 'text')
        self.assertEqual(row['Finish Details'], 'stop')
        self.assertEqual(row['File Path'], 'Containers/Data/Application/A/Library/Application Support/conversations-v3-a/c1.json')
        self.assertEqual(source, row['File Path'])


if __name__ == '__main__':
    unittest.main()
