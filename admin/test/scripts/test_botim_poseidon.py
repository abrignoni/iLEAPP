"""BOTIM iOS poseidon artifacts: rows from a made-up botim_poseidon.<account>.db.

The tables use the CREATE TABLE text BOTIM writes. The meta values are built in the
protobuf shape the app stores (field 1: repeated key/value pairs, field 4: image bytes).
Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import botimPoseidon as botim  # pylint: disable=wrong-import-position

SCHEMA = [
    """CREATE TABLE `t_chat_list` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    msg_id BLOB UNIQUE NOT NULL, msg_content TEXT, msg_type INTEGER NOT NULL, meta BLOB,
    session_id TEXT NOT NULL, msg_status INTEGER NOT NULL, msg_from_repr TEXT NOT NULL,
    msg_to_repr TEXT NOT NULL, msg_create_at INTEGER NOT NULL, msg_server_receive_at INTEGER,
    msg_deliver_at INTEGER NOT NULL, from_me INTEGER NOT NULL, content_flag INTEGER,
    session_repr TEXT NOT NULL, wallet_trade_no TEXT )""",
    """CREATE TABLE `t_reaction_list` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    msg_id BLOB NOT NULL, reaction_emoji TEXT NOT NULL, reaction_send_time INTEGER NOT NULL,
    reaction_author_auid TEXT NOT NULL, reaction_author_repr TEXT NOT NULL,
    UNIQUE (msg_id, reaction_author_auid) )""",
    """CREATE TABLE `t_group_chat_profile` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id TEXT UNIQUE NOT NULL, group_repr TEXT NOT NULL, group_name TEXT NOT NULL,
    group_avatar TEXT, group_owner_repr TEXT NOT NULL, group_create_time INTEGER NOT NULL,
    group_desc TEXT NOT NULL, update_time INTEGER, meta BLOB )""",
    """CREATE TABLE `t_group_member` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    group_id TEXT NOT NULL, group_repr TEXT NOT NULL, group_members_auid TEXT NOT NULL,
    group_members_repr TEXT NOT NULL, group_members_role INTEGER NOT NULL,
    UNIQUE (group_id, group_members_auid) )""",
    """CREATE TABLE `t_oa_profile` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    oa_auid TEXT NOT NULL UNIQUE, oa_repr TEXT NOT NULL, oa_id TEXT NOT NULL UNIQUE,
    oa_name TEXT, oa_desc TEXT, oa_avatar TEXT, oa_type INTEGER NOT NULL,
    oa_sub_type INTEGER NOT NULL, flag INTEGER NOT NULL, meta BLOB, update_time INTEGER )""",
    """CREATE TABLE `t_user_profile` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    auid TEXT NOT NULL UNIQUE, auid_repr TEXT NOT NULL, user_name TEXT, nick_name TEXT,
    phone_number TEXT, device_id TEXT, avatar_url TEXT, bio TEXT, user_setting_notice TEXT,
    is_vip INTEGER, vip_expire_date INTEGER, ucid TEXT, is_certified INTEGER,
    ad_age_of_consent INTEGER, ad_child_directed_treatment INTEGER, certification_icon TEXT,
    theme INTEGER, oa_id TEXT, e2ee_enable INTEGER, is_wallet INTEGER,
    wallet_expire_time INTEGER, email TEXT, has_botrtc INTEGER, country_code TEXT,
    is_show_mobile INTEGER, is_search_by_mobile INTEGER, create_at INTEGER NOT NULL,
    expire_at INTEGER NOT NULL )""",
    """CREATE TABLE `t_friendship` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    auid TEXT NOT NULL UNIQUE, repr TEXT NOT NULL, phone_number TEXT, name TEXT,
    contact_id TEXT NULL, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL )""",
    """CREATE TABLE `t_call_log` ( row_id INTEGER PRIMARY KEY AUTOINCREMENT, auid TEXT,
    call_id TEXT NOT NULL UNIQUE, is_caller INTEGER NOT NULL DEFAULT 0,
    is_accepted INTEGER NOT NULL DEFAULT 0, duration INTEGER,
    is_video INTEGER NOT NULL DEFAULT 0, result_type INTEGER, generate_time INTEGER,
    end_time INTEGER, invite_send_time INTEGER, is_group INTEGER NOT NULL DEFAULT 0,
    is_read INTEGER NOT NULL DEFAULT 0, is_no_disturb INTEGER NOT NULL DEFAULT 0,
    group_id TEXT, group_repr TEXT, multi_call_avatar TEXT, data_flow_size INTEGER,
    quality TEXT, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL )""",
    """CREATE TABLE t_group_call_member ( row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    call_id TEXT NOT NULL, member_auid TEXT NOT NULL, answer_state INTEGER NOT NULL DEFAULT 0,
    state_time INTEGER NOT NULL, invite_time INTEGER NOT NULL, call_time INTEGER NOT NULL )""",
]

OWNER = '100'
PEER = '200'
OTHER = '300'
OFFICIAL = '900'
GROUP = '700'
T0 = 1767225600000  # 2026-01-01 00:00:00 UTC, in milliseconds
JPEG = b'\xff\xd8\xff\xe0' + b'\x00' * 60
GROUP_DIR = 'private/var/mobile/Containers/Shared/AppGroup/11111111-2222-3333-4444-555555555555'
APP_DIR = 'private/var/mobile/Containers/Data/Application/66666666-7777-8888-9999-AAAAAAAAAAAA'
IMAGE_TAIL = GROUP_DIR + '/ae.astratech.app.botim/Media/BotimImages/photo-one.jpg'
AUDIO_TAIL = APP_DIR + '/Documents/BOTResourcesCache/SessionStore/data/a.amr'


def utc(ms):
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=ms)


def varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def field(number, payload):
    return varint(number << 3 | 2) + varint(len(payload)) + payload


def meta(pairs, image=None):
    blob = b''.join(field(1, field(1, k.encode()) + field(2, v.encode())) for k, v in pairs)
    if image:
        blob += field(4, image)
    return blob


def make_db(path, account=OWNER, extra_messages=()):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    for statement in SCHEMA:
        con.execute(statement)
    messages = [
        # msg_id, content, type, meta, session, status, from, to, create, receive, deliver, from_me
        (b'm1', 'hello', 1, None, PEER, 4, PEER, account, T0, T0 + 500, T0 + 500, 0),
        (b'm2', None, 4, meta([('1', '1'), ('2', '/' + IMAGE_TAIL),
                               ('6', 'https://files.example/pic/photo-one.jpg'),
                               ('9', 'a caption')], JPEG),
         PEER, 2, account, PEER, T0 + 2000, T0 + 2000, T0 + 2000, 1),
        (b'm3', 'to the group', 1, None, GROUP, 4, OTHER, GROUP, T0 + 3000, T0 + 4000,
         T0 + 4000, 0),
        (b'm4', None, 3, meta([('2', '/' + AUDIO_TAIL)]),
         GROUP, 4, account, GROUP, T0 + 5000, T0 + 5000, T0 + 5000, 1),
        (b'm5', None, 4, meta([('2', '/' + GROUP_DIR + '/ae.astratech.app.botim/Media/'
                                     'BotimImages/missing.jpg')]),
         PEER, 4, PEER, account, T0 + 1500, T0 + 6000, T0 + 6500, 0),
        (b'm6', 'from a service', 1, None, OFFICIAL, 4, OFFICIAL, account, T0 + 1000,
         T0 + 1000, T0 + 1000, 0),
    ] + list(extra_messages)
    con.executemany('INSERT INTO t_chat_list (msg_id, msg_content, msg_type, meta, session_id, '
                    'msg_status, msg_from_repr, msg_to_repr, msg_create_at, '
                    'msg_server_receive_at, msg_deliver_at, from_me, session_repr) '
                    'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    [m[:5] + m[5:] + (m[4],) for m in messages])
    con.execute('INSERT INTO t_reaction_list (msg_id, reaction_emoji, reaction_send_time, '
                'reaction_author_auid, reaction_author_repr) VALUES (?,?,?,?,?)',
                (b'm1', '+', T0 + 9000, account, account))
    con.execute("INSERT INTO t_group_chat_profile (group_id, group_repr, group_name, "
                "group_owner_repr, group_create_time, group_desc, update_time) "
                "VALUES (?, ?, 'Team', ?, ?, '', ?)", (GROUP, GROUP, OTHER, T0 - 5000, T0 - 1000))
    con.execute("INSERT INTO t_group_chat_profile (group_id, group_repr, group_name, "
                "group_owner_repr, group_create_time, group_desc) "
                "VALUES ('701', '701', 'Empty', ?, ?, 'no members')", (OTHER, T0 - 4000))
    con.executemany('INSERT INTO t_group_member (group_id, group_repr, group_members_auid, '
                    'group_members_repr, group_members_role) VALUES (?,?,?,?,?)',
                    [(GROUP, GROUP, OTHER, OTHER, 1), (GROUP, GROUP, account, account, 0)])
    con.execute("INSERT INTO t_oa_profile (oa_auid, oa_repr, oa_id, oa_name, oa_desc, oa_type, "
                "oa_sub_type, flag, update_time) VALUES (?, ?, 'svc', 'Service', 'desc', 1, 0, 0,"
                " ?)", (OFFICIAL, OFFICIAL, T0))
    con.executemany('INSERT INTO t_user_profile (auid, auid_repr, user_name, nick_name, '
                    'phone_number, email, bio, country_code, create_at, expire_at) '
                    'VALUES (?,?,?,?,?,?,?,?,?,?)',
                    [(account, account, 'owner', 'Owner', '+15550100', '', 'bio', 'US',
                      1767225600, 1767312000),
                     (PEER, PEER, 'peer', 'Peer Nick', '+15550101', None, None, 'US',
                      1767225601, 1767312000),
                     (OTHER, OTHER, None, 'Other', '+15550102', None, None, None, 1767225602,
                      1767312000)])
    con.executemany('INSERT INTO t_friendship (auid, repr, phone_number, name, created_at, '
                    'updated_at) VALUES (?,?,?,?,?,?)',
                    [(PEER, PEER, '+15550101', 'Peer From List', 1767225700, 1767225800),
                     ('400', '400', '+15550104', 'Not Profiled', 1767225900, 1767226000)])
    con.executemany('INSERT INTO t_call_log (auid, call_id, is_caller, is_accepted, duration, '
                    'is_video, result_type, generate_time, end_time, is_group, group_id, '
                    'group_repr, data_flow_size, created_at, updated_at) '
                    'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    [(PEER, 'c1', 1, 1, 61500, 0, 0, T0, T0 + 61500, 0, '', None, 10,
                      1767225600, 1767225661),
                     ('g', 'c2', 0, 0, 0, 1, 4, T0 + 100000, T0 + 100000, 1, GROUP, GROUP, 0,
                      1767225700, 1767225700)])
    con.executemany('INSERT INTO t_group_call_member (call_id, member_auid, answer_state, '
                    'state_time, invite_time, call_time) VALUES (?,?,?,?,?,?)',
                    [('c2', OTHER, 2, 0, 0, T0), ('c2', account, 1, 0, 0, T0)])
    con.commit()
    con.close()


def poseidon(root, *parts, account=OWNER):
    return Path(root).joinpath(*parts, 'poseidon', f'botim_poseidon.{account}.db')


class BotimTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.db = poseidon(root, 'filesystem1', GROUP_DIR)
        make_db(self.db)
        self.image = root / 'filesystem1' / IMAGE_TAIL
        self.audio = root / 'filesystem1' / AUDIO_TAIL
        self.orphan = root / 'filesystem1' / GROUP_DIR / ('ae.astratech.app.botim/Media/'
                                                          'BotimVideo/unlinked.mp4')
        for path, data in ((self.image, JPEG), (self.audio, b'#!AMR\n'), (self.orphan, b'x')):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.files = [str(self.db), str(self.image), str(self.audio), str(self.orphan)]
        self.media = mock.patch.object(botim, 'check_in_media',
                                       side_effect=lambda path, name='': 'file:' + Path(path).name)
        self.embedded = mock.patch.object(botim, 'check_in_embedded_media',
                                          side_effect=lambda src, data, name='': f'thumb:{len(data)}')
        self.media.start()
        self.embedded_mock = self.embedded.start()

    def tearDown(self):
        mock.patch.stopall()
        self.temp.cleanup()

    def run_artifact(self, name):
        root = self.temp.name
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=lambda p: str(p)[len(root):])
        return getattr(botim, name).__wrapped__(context)

    def messages(self):
        headers, rows, source = self.run_artifact('botimPoseidonMessages')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return names, [dict(zip(names, row)) for row in rows], source

    def test_message_rows_in_deliver_order_with_direction(self):
        names, rows, source = self.messages()
        self.assertEqual(names[:8], ['Deliver At', 'Create At', 'Server Receive At', 'Direction',
                                     'Sender', 'Chat', 'Message', 'Media'])
        self.assertEqual(source, str(self.db))
        self.assertEqual([r['Deliver At'] for r in rows],
                         [utc(T0 + 500), utc(T0 + 1000), utc(T0 + 2000), utc(T0 + 4000),
                          utc(T0 + 5000), utc(T0 + 6500)])
        self.assertEqual([r['Direction'] for r in rows],
                         ['Received', 'Received', 'Sent', 'Received', 'Sent', 'Received'])
        self.assertEqual(rows[3]['Create At'], utc(T0 + 3000))

    def test_names_resolve_friend_list_first_then_profile_group_and_official(self):
        rows = self.messages()[1]
        by_text = {r['Message']: r for r in rows if r['Message']}
        self.assertEqual(by_text['hello']['Sender'], 'Peer From List')
        self.assertEqual(by_text['hello']['Chat'], 'Peer From List')
        self.assertEqual(by_text['hello']['Conversation'], f'{OWNER}/{PEER}')
        self.assertEqual(by_text['to the group']['Chat'], 'Team')
        self.assertEqual(by_text['to the group']['Sender'], 'Other')
        self.assertEqual(by_text['from a service']['Sender'], 'Service')
        self.assertTrue(all(r['Account'] == OWNER for r in rows))

    def test_media_is_linked_by_the_recorded_path_only(self):
        rows = self.messages()[1]
        photo, audio, missing = rows[2], rows[4], rows[5]
        self.assertEqual(photo['Media'], 'file:photo-one.jpg')
        self.assertEqual(photo['Media Status'], 'File found')
        self.assertEqual(photo['Remote URL (meta key 6)'], 'https://files.example/pic/photo-one.jpg')
        self.assertEqual(photo['Meta Text (meta key 9)'], 'a caption')
        self.assertEqual(photo['Thumbnail'], f'thumb:{len(JPEG)}')
        self.assertEqual(audio['Media'], 'file:a.amr')
        self.assertEqual(missing['Media'], '')
        self.assertEqual(missing['Media Status'], 'No file at the named path among the BOTIM media folders read')
        self.assertEqual(rows[0]['Media Status'], '')

    def test_a_file_of_the_same_name_in_another_container_is_not_linked(self):
        other = Path(self.temp.name) / 'filesystem1' / IMAGE_TAIL.replace('11111111', '22222222')
        other.parent.mkdir(parents=True, exist_ok=True)
        other.write_bytes(JPEG)
        self.files = [f for f in self.files if f != str(self.image)] + [str(other)]
        photo = self.messages()[1][2]
        self.assertEqual(photo['Media'], '')
        self.assertEqual(photo['Media Status'], 'No file at the named path among the BOTIM media folders read')

    def test_every_copy_of_shared_storage_is_linked(self):
        copy = Path(self.temp.name) / 'filesystem2' / IMAGE_TAIL
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(JPEG)
        self.files.append(str(copy))
        headers, rows, _source = self.run_artifact('botimPoseidonMedia')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        links = [dict(zip(names, r))['Link'] for r in rows
                 if Path(dict(zip(names, r))['File']).name == 'photo-one.jpg']
        self.assertEqual(links, ['Named by a message', 'Named by a message'])
        self.assertEqual(self.messages()[1][2]['Media Status'], 'File found')

    def test_reactions_name_the_author_and_time(self):
        rows = self.messages()[1]
        self.assertEqual(rows[0]['Reactions'], '+ by Owner at 2026-01-01 00:00:09 UTC')

    def test_codes_are_reported_as_stored(self):
        rows = self.messages()[1]
        self.assertEqual(rows[2]['Message Type (as stored)'], 4)
        self.assertEqual(rows[2]['Message Status (as stored)'], 2)

    def test_meta_that_does_not_decode_is_logged_not_fatal(self):
        for blob in (b'\x0a\xff', b'\x0a\x05abc', b'\x22\x05ab'):  # bad or truncated length
            con = sqlite3.connect(self.db)
            con.execute("UPDATE t_chat_list SET meta = ? WHERE msg_id = x'6d31'", (blob,))
            con.commit()
            con.close()
            with mock.patch.object(botim, 'logfunc') as log:
                rows = self.messages()[1]
                media = self.run_artifact('botimPoseidonMedia')[1]
            self.assertEqual(len(rows), 6)
            self.assertEqual(len(media), 3)
            self.assertTrue(any('did not decode' in str(c) for c in log.call_args_list))

    def test_a_short_text_value_is_kept_as_text(self):
        con = sqlite3.connect(self.db)
        con.execute("UPDATE t_chat_list SET meta = ? WHERE msg_id = x'6d31'",
                    (meta([('9', 'Hi')]),))
        con.commit()
        con.close()
        self.assertEqual(self.messages()[1][0]['Meta Text (meta key 9)'], 'Hi')

    def test_media_run_registers_no_thumbnails(self):
        self.run_artifact('botimPoseidonMedia')
        self.embedded_mock.assert_not_called()

    def test_two_messages_alike_naming_one_file_are_both_linked(self):
        twin = (b'm9', None, 4, meta([('2', '/' + IMAGE_TAIL)]),
                PEER, 2, OWNER, PEER, T0 + 2000, T0 + 2000, T0 + 2000, 1)
        con = sqlite3.connect(self.db)
        con.execute('INSERT INTO t_chat_list (msg_id, msg_content, msg_type, meta, session_id, '
                    'msg_status, msg_from_repr, msg_to_repr, msg_create_at, '
                    'msg_server_receive_at, msg_deliver_at, from_me, session_repr) '
                    'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', twin + (PEER,))
        con.commit()
        con.close()
        headers, rows, _source = self.run_artifact('botimPoseidonMedia')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(sum(1 for r in rows if Path(r[names.index('File')]).name ==
                             'photo-one.jpg'), 2)

    def test_other_poseidon_files_and_a_non_database_are_not_read_as_stores(self):
        base = self.db.parent
        for name in ('botim_poseidon.global.db', f'botim_poseidon.{OWNER}.db.kv'):
            make_db(base / name)
        broken = poseidon(self.temp.name, 'filesystem1', APP_DIR, account='555')
        broken.parent.mkdir(parents=True, exist_ok=True)
        broken.write_bytes(b'not a database' * 10)
        self.files += [str(base / 'botim_poseidon.global.db'),
                       str(base / f'botim_poseidon.{OWNER}.db.kv'), str(broken)]
        with mock.patch.object(botim, 'logfunc'):
            names, rows, source = self.messages()
        self.assertEqual(len(rows), 6)
        self.assertEqual(sorted(source.split('\n')), sorted([str(self.db), str(broken)]))
        self.assertEqual(len(names), len(rows[0]))

    def test_a_second_account_adds_its_rows_and_other_names_add_nothing(self):
        second = poseidon(self.temp.name, 'filesystem1', GROUP_DIR, account='555')
        make_db(second, account='555', extra_messages=[
            (b'm7', 'only here', 1, None, PEER, 4, PEER, '555', T0 + 7000, T0 + 7000,
             T0 + 7000, 0)])
        decoy = Path(self.temp.name, 'filesystem1', GROUP_DIR, 'other', 'botim_poseidon.666.db')
        make_db(decoy, account='666')
        self.files += [str(second), str(decoy)]
        rows = self.messages()[1]
        accounts = [r['Account'] for r in rows]
        self.assertEqual(accounts.count(OWNER), 6)
        self.assertEqual(accounts.count('555'), 7)
        self.assertFalse(any(a.startswith('666') for a in accounts))

    def test_calls(self):
        headers, rows, _source = self.run_artifact('botimPoseidonCalls')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        one, group = (dict(zip(names, r)) for r in rows)
        self.assertEqual(one['Generate Time'], utc(T0))
        self.assertEqual(one['End Time'], utc(T0 + 61500))
        self.assertEqual(one['Created'], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(one['Duration (s)'], 61.5)
        self.assertEqual((one['Peer'], one['Is Caller'], one['Is Accepted'], one['Is Video']),
                         ('Peer From List', 'Yes', 'Yes', 'No'))
        self.assertEqual(group['Group'], 'Team')
        self.assertEqual(group['Group Call Members'],
                         'Other (answer_state 2); Owner (answer_state 1)')
        self.assertEqual(group['Result Type (as stored)'], 4)

    def test_contacts(self):
        headers, rows, _source = self.run_artifact('botimPoseidonContacts')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        rows = {r[names.index('User ID')]: dict(zip(names, r)) for r in rows}
        self.assertEqual(set(rows), {OWNER, PEER, OTHER, '400', OFFICIAL})
        self.assertEqual(rows[OWNER]['Is Account Owner'], 'Yes')
        self.assertEqual(rows[PEER]['In Friend List'], 'Yes')
        self.assertEqual(rows[PEER]['Name'], 'Peer From List')
        self.assertEqual(rows[PEER]['Nickname'], 'Peer Nick')
        self.assertEqual(rows[PEER]['Friend Created'], datetime(2026, 1, 1, 0, 1, 40,
                                                                tzinfo=timezone.utc))
        self.assertEqual(rows['400']['Nickname'], '')
        self.assertEqual(rows[OFFICIAL]['Kind'], 'Official account')
        self.assertEqual(rows[OFFICIAL]['Friend Updated'], '')

    def test_member_rows_of_a_group_with_no_profile_are_reported(self):
        con = sqlite3.connect(self.db)
        con.execute("INSERT INTO t_group_member (group_id, group_repr, group_members_auid, "
                    "group_members_repr, group_members_role) VALUES ('799', '799', ?, ?, 2)",
                    (PEER, PEER))
        con.commit()
        con.close()
        headers, rows, _source = self.run_artifact('botimPoseidonGroups')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        orphan = [dict(zip(names, r)) for r in rows if r[names.index('Group ID')] == '799']
        self.assertEqual([(r['Member'], r['Group Name']) for r in orphan],
                         [('Peer From List', '')])

    def test_groups_one_row_per_member_and_one_for_an_empty_group(self):
        headers, rows, _source = self.run_artifact('botimPoseidonGroups')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        rows = [dict(zip(names, r)) for r in rows]
        self.assertEqual([(r['Group Name'], r['Member']) for r in rows],
                         [('Team', 'Other'), ('Team', 'Owner'), ('Empty', '')])
        self.assertEqual(rows[0]['Owner'], 'Other')
        self.assertEqual(rows[0]['Member Role (as stored)'], 1)

    def test_media_lists_every_file_with_its_message(self):
        headers, rows, source = self.run_artifact('botimPoseidonMedia')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        rows = {Path(r[names.index('File')]).name: dict(zip(names, r)) for r in rows}
        self.assertEqual(set(rows), {'photo-one.jpg', 'a.amr', 'unlinked.mp4'})
        self.assertEqual(rows['photo-one.jpg']['Message Deliver At'], utc(T0 + 2000))
        self.assertEqual(rows['photo-one.jpg']['Direction'], 'Sent')
        self.assertEqual(rows['unlinked.mp4']['Link'], 'Not named by any message read')
        self.assertEqual(rows['unlinked.mp4']['Media'], 'file:unlinked.mp4')
        self.assertIn(str(self.db), source.split('\n'))


if __name__ == '__main__':
    unittest.main()
