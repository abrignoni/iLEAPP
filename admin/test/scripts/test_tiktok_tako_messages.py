"""TikTok Tako messages: rows, titles and the owner check, on made-up stores."""
import os
import plistlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

from scripts.artifacts import tikTokTako as parser

_CONTAINER = 'private/var/mobile/Containers/Data/Application/{}'
_COLUMNS = ('serverTime', 'clientTime', 'isFromMe', 'sender', 'msgContent', 'msgType', 'likeStatus', 'isHidden',
            'conversationID', 'subConvId', 'msgID', 'replyMsgID')
_MESSAGE = (1700000000000, 1699999999000, 1, 'me', 'hello', 1, 0, 0, 'c1', 's1', 'm1', None)


class TakoMessages(unittest.TestCase):

    def _run(self, stores):
        """stores: [(container, bundle id or None, message columns, message rows, title or None)]"""
        with tempfile.TemporaryDirectory() as folder:
            found = []
            for name, bundle, columns, rows, title in stores:
                container = os.path.join(folder, _CONTAINER.format(name))
                path = os.path.join(container, 'Documents/tako/123/db')
                os.makedirs(os.path.dirname(path))
                with closing(sqlite3.connect(path)) as db:
                    db.execute(f"CREATE TABLE message ({', '.join(columns)})")
                    db.executemany(f"INSERT INTO message VALUES ({', '.join('?' * len(columns))})", rows)
                    if title:
                        db.execute('CREATE TABLE conversation_new (conversationID, subConvID, title)')
                        db.execute('INSERT INTO conversation_new VALUES (?,?,?)', ('c1', 's1', title))
                    db.commit()
                found.append(path)
                if bundle:
                    plist = os.path.join(container, '.com.apple.mobile_container_manager.metadata.plist')
                    with open(plist, 'wb') as handle:
                        plistlib.dump({'MCMMetadataIdentifier': bundle}, handle)
                    found.append(plist)
            context = SimpleNamespace(get_files_found=lambda: found,
                                      get_relative_path=lambda p: os.path.relpath(p, folder))
            headers, rows, source = parser.get_tiktok_tako_messages.__wrapped__(context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows], source

    def test_a_message_with_its_conversation_title(self):
        rows, source = self._run([('A', 'com.zhiliaoapp.musically', _COLUMNS, [_MESSAGE], 'A title')])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Server Time (as stored)'], 1700000000000)
        self.assertEqual((rows[0]['Message'], rows[0]['Conversation Title'], rows[0]['Sender'], rows[0]['Message ID'],
                          rows[0]['Account Folder']), ('hello', 'A title', 'me', 'm1', '123'))
        self.assertTrue(source.endswith('db'))

    def test_an_older_store_without_titles_or_some_columns(self):
        columns = _COLUMNS[:5]
        rows, _source = self._run([('A', 'com.zhiliaoapp.musically', columns, [_MESSAGE[:5]], None)])
        self.assertEqual((rows[0]['Message'], rows[0]['Conversation Title'], rows[0]['Message ID']),
                         ('hello', '', None))

    def test_only_tiktok_containers_are_read(self):
        rows, _source = self._run([('A', 'com.example.other', _COLUMNS, [_MESSAGE], None),
                                   ('B', None, _COLUMNS, [_MESSAGE], None)])
        self.assertEqual(rows, [])

    def test_a_message_without_a_time(self):
        rows, _source = self._run([('A', 'com.zhiliaoapp.musically', _COLUMNS, [(None,) + _MESSAGE[1:]], None)])
        self.assertEqual((rows[0]['Server Time (as stored)'], rows[0]['Message']), (None, 'hello'))


if __name__ == '__main__':
    unittest.main()
