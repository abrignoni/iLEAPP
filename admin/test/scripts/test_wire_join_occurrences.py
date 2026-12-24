"""Exercise stored Wire join multiplicity with actual SQLite schemas."""
import datetime
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
import uuid

from scripts.artifacts import wire


class _Context:
    def __init__(self, files):
        self.files = files

    def __call__(self):
        return self

    def get_files_found(self):
        return self.files


def _users(files):
    """wireAccount without its trailing Account column, which these join tests do not compare."""
    headers, rows, source = wire.wireAccount.__wrapped__(_Context(files))
    assert headers[-1] == 'Account'
    return headers[:-1], [row[:-1] for row in rows], source


def _create(path, locations=True, phone=True, affinity='', collation='BINARY'):
    connection = sqlite3.connect(path)
    user = ['Z_PK', f'ZHANDLE {affinity} COLLATE {collation}', 'ZNAME', 'ZEMAILADDRESS']
    client = ['ZUSER', 'ZACTIVATIONDATE']
    if phone:
        user.append('ZPHONENUMBER')
    if locations:
        client.extend(['ZACTIVATIONLOCATIONLATITUDE', 'ZACTIVATIONLOCATIONLONGITUDE'])
    connection.execute('CREATE TABLE ZUSER (' + ','.join(user) + ')')
    connection.execute('CREATE TABLE ZUSERCLIENT (' + ','.join(client) + ')')
    connection.execute('CREATE TABLE ZMESSAGE '
                       '(ZSERVERTIMESTAMP, ZNORMALIZEDTEXT, ZCACHEDCATEGORY, ZDURATION, ZSENDER)')
    connection.commit()
    return connection, len(user), len(client)


class WireJoinOccurrencesTests(unittest.TestCase):
    def test_optional_schemas_keep_equal_join_and_unmatched_rows(self):
        for locations in (False, True):
            for phone in (False, True):
                with self.subTest(locations=locations, phone=phone), tempfile.TemporaryDirectory() as tmp:
                    path = pathlib.Path(tmp) / 'store.wiredatabase'
                    connection, users, clients = _create(path, locations, phone)
                    for key, handle in [(1, 'same'), (2, 'same'), (3, 'unmatched'), (4, 'unmatched')]:
                        connection.execute('INSERT INTO ZUSER VALUES (' + ','.join('?' * users) + ')',
                                           (key, handle, 'name', 'mail') + (('123',) if phone else ()))
                    for key, stamp in [(1, 800000000), (1, 800000000),
                                       (2, 800000000), (2, 800000010), (999, 800000000)]:
                        connection.execute('INSERT INTO ZUSERCLIENT VALUES (' +
                                           ','.join('?' * clients) + ')',
                                           (key, stamp) + ((12.25, -45.5) if locations else ()))
                    connection.commit()
                    phone_sql = 'u.ZPHONENUMBER' if phone else 'NULL'
                    columns = (f'c.ZACTIVATIONDATE,NULL,NULL,u.ZHANDLE,NULL,u.ZNAME,{phone_sql},u.ZEMAILADDRESS,'
                               'NULL,NULL,NULL,NULL')
                    if locations:
                        columns += ',c.ZACTIVATIONLOCATIONLATITUDE,c.ZACTIVATIONLOCATIONLONGITUDE'
                    suffix = ' FROM ZUSER u LEFT JOIN ZUSERCLIENT c ON u.Z_PK=c.ZUSER'
                    raw = connection.execute('SELECT ' + columns + suffix).fetchall()
                    distinct = connection.execute('SELECT DISTINCT ' + columns + suffix).fetchall()
                    expected = [((datetime.datetime(2001, 1, 1, tzinfo=datetime.timezone.utc) +
                                  datetime.timedelta(seconds=row[0])) if row[0] else row[0],) + row[1:]
                                for row in raw]
                    connection.close()
                    headers, rows, source = _users([str(path)])
                    self.assertEqual(rows, expected)
                    self.assertEqual(len(rows), 6)
                    self.assertEqual(len(distinct), 3)
                    self.assertEqual(len(headers), 14 if locations else 12)
                    self.assertEqual(source, str(path))

    def test_sqlite_storage_classes_collations_and_nonunique_left_keys(self):
        for affinity, collation in [('', 'BINARY'), ('TEXT', 'NOCASE'), ('INTEGER', 'BINARY')]:
            with self.subTest(affinity=affinity), tempfile.TemporaryDirectory() as tmp:
                path = pathlib.Path(tmp) / 'store.wiredatabase'
                connection, _, _ = _create(path, False, False, affinity, collation)
                values = [None, 0, 1, 1.0, '1', 'Case', 'case', '', b'raw', b'', -1, 1]
                for index, value in enumerate(values):
                    connection.execute('INSERT INTO ZUSER VALUES (?,?,?,?)',
                                       (index, value, 'same', 'mail'))
                # Equal left keys and equal clients produce four physical pairs.
                connection.execute('INSERT INTO ZUSER VALUES (?,?,?,?)', (100, 'fanout', '', ''))
                connection.execute('INSERT INTO ZUSER VALUES (?,?,?,?)', (100, 'fanout', '', ''))
                connection.executemany('INSERT INTO ZUSERCLIENT VALUES (?,?)', [(100, 0), (100, 0)])
                connection.commit()
                query = ('SELECT c.ZACTIVATIONDATE,NULL,NULL,u.ZHANDLE,NULL,u.ZNAME,NULL,u.ZEMAILADDRESS,'
                         'NULL,NULL,NULL,NULL FROM ZUSER u LEFT JOIN ZUSERCLIENT c ON u.Z_PK=c.ZUSER')
                expected = connection.execute(query).fetchall()
                old = connection.execute(query.replace('SELECT ', 'SELECT DISTINCT ', 1)).fetchall()
                connection.close()
                _, rows, _ = _users([str(path)])
                self.assertEqual([(type(row[3]), row) for row in rows],
                                 [(type(row[3]), row) for row in expected])
                self.assertEqual(len(rows), 16)
                self.assertLess(len(old), len(rows))

    def test_join_key_affinity_and_collation_use_actual_sqlite_comparison(self):
        for affinity in ('', 'TEXT', 'INTEGER'):
            for collation in ('BINARY', 'NOCASE'):
                with self.subTest(affinity=affinity, collation=collation), tempfile.TemporaryDirectory() as tmp:
                    path = pathlib.Path(tmp) / 'store.wiredatabase'
                    connection = sqlite3.connect(path)
                    key = f'{affinity} COLLATE {collation}'
                    connection.execute(f'CREATE TABLE ZUSER (Z_PK {key}, ZHANDLE, ZNAME, ZEMAILADDRESS)')
                    connection.execute(f'CREATE TABLE ZUSERCLIENT (ZUSER {key}, ZACTIVATIONDATE)')
                    for value in (1, '1', 1.0, 'Case', 'case', None):
                        connection.execute('INSERT INTO ZUSER VALUES (?,?,?,?)',
                                           (value, 'same', 'name', 'mail'))
                    connection.executemany('INSERT INTO ZUSERCLIENT VALUES (?,0)',
                                           [(value,) for value in (1, '1', 1.0, 'CASE', None)])
                    connection.commit()
                    query = ('SELECT c.ZACTIVATIONDATE,NULL,NULL,u.ZHANDLE,NULL,u.ZNAME,NULL,u.ZEMAILADDRESS,'
                             'NULL,NULL,NULL,NULL FROM ZUSER u LEFT JOIN ZUSERCLIENT c ON u.Z_PK=c.ZUSER')
                    expected = connection.execute(query).fetchall()
                    distinct = connection.execute(query.replace('SELECT ', 'SELECT DISTINCT ', 1)).fetchall()
                    pairs = connection.execute('SELECT u.rowid,c.rowid FROM ZUSER u '
                                               'LEFT JOIN ZUSERCLIENT c ON u.Z_PK=c.ZUSER').fetchall()
                    connection.close()
                    _, rows, _ = _users([str(path)])
                    self.assertEqual(rows, expected)
                    self.assertEqual(len(rows), len(pairs))
                    self.assertGreater(len(rows), len(distinct))

    def test_client_columns_tell_apart_clients_with_no_activation_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'store.wiredatabase'
            connection = sqlite3.connect(path)
            connection.execute('CREATE TABLE ZUSER (Z_PK, ZHANDLE, ZNAME, ZEMAILADDRESS, ZPHONENUMBER)')
            connection.execute('CREATE TABLE ZUSERCLIENT (ZUSER, ZACTIVATIONDATE, ZDISCOVERYDATE, '
                               'ZLASTACTIVEDATE, ZREMOTEIDENTIFIER, ZDEVICECLASS, ZLABEL, ZMODEL, '
                               'ZACTIVATIONLOCATIONLATITUDE, ZACTIVATIONLOCATIONLONGITUDE)')
            connection.execute("INSERT INTO ZUSER VALUES (1, 'other', 'name', NULL, NULL)")
            connection.execute("INSERT INTO ZUSER VALUES (2, 'unmatched', 'name', NULL, NULL)")
            connection.executemany('INSERT INTO ZUSERCLIENT VALUES (1, NULL, ?, NULL, ?, ?, NULL, NULL, 0.0, 0.0)',
                                   [(600000000, 'aa', 'phone'), (600000010, 'bb', 'phone')])
            connection.commit()
            connection.close()
            headers, rows, _ = _users([str(path)])
            self.assertEqual([h[0] if isinstance(h, tuple) else h for h in headers][:2],
                             ['Activation Date', 'Discovery Date'])
            self.assertEqual(len(headers), 14)
            self.assertEqual(len(rows), 3)
            self.assertEqual(len(set(rows)), 3)
            epoch = datetime.datetime(2001, 1, 1, tzinfo=datetime.timezone.utc)
            self.assertEqual(sorted((row[8], row[1]) for row in rows if row[8]),
                             [('aa', epoch + datetime.timedelta(seconds=600000000)),
                              ('bb', epoch + datetime.timedelta(seconds=600000010))])
            self.assertEqual([row[3] for row in rows if row[8] is None], ['unmatched'])

    def test_zero_pair_is_no_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'store.wiredatabase'
            connection, _, _ = _create(path)
            connection.executemany('INSERT INTO ZUSER VALUES (?, ?, NULL, NULL, NULL)', [(i, str(i)) for i in range(1, 5)])
            connection.executemany('INSERT INTO ZUSERCLIENT VALUES (?, NULL, ?, ?)',
                                   [(1, 0.0, 0.0), (2, 0.0, 7.5), (3, 1.5, 0.0), (4, None, None)])
            connection.commit()
            connection.close()
            _, rows, _ = _users([str(path)])
        self.assertEqual([row[-2:] for row in rows], [('', ''), (0.0, 7.5), (1.5, 0.0), (None, None)])

    def test_own_wal_and_first_input_selection_and_message_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            writer = root / 'writer.db'
            connection, _, _ = _create(writer, False, False)
            connection.execute('PRAGMA journal_mode=WAL')
            connection.execute('PRAGMA wal_autocheckpoint=0')
            connection.execute('INSERT INTO ZUSER VALUES (1,?,?,?)', ('handle', 'name', 'mail'))
            connection.execute('INSERT INTO ZUSERCLIENT VALUES (1,0)')
            connection.execute('INSERT INTO ZUSERCLIENT VALUES (1,0)')
            connection.executemany('INSERT INTO ZMESSAGE VALUES (?,?,?,?,?)',
                                   [(0, 'included', None, 0, 1), (0, 'excluded', 1, 0, 1)])
            connection.commit()
            full = root / 'full' / 'store.wiredatabase'
            main = root / 'main' / 'store.wiredatabase'
            full.parent.mkdir()
            main.parent.mkdir()
            for suffix in ('', '-wal', '-shm'):
                shutil.copyfile(str(writer) + suffix, str(full) + suffix)
            shutil.copyfile(writer, main)
            connection.close()
            # Every database is read, each once however often it is found, whatever the order.
            # The copy without its -wal holds none of the rows, which live in the log.
            for order in ([full, main, full], [main, full]):
                with self.subTest(order=[p.parent.name for p in order]):
                    _, rows, source = _users([str(p) for p in order])
                    self.assertEqual(len(rows), 2)
                    self.assertEqual(source.split('\n'), sorted({str(full), str(main)}))
            headers, messages, _ = wire.wireMessages.__wrapped__(_Context([str(full)]))
            self.assertEqual(len(headers), 16)
            # No ZSESSION, no ZCONVERSATION, no cache and no system message type: direction,
            # conversation, media and call columns stay blank.
            self.assertEqual(messages, [(0, None, '', 'name', None, 'included', '', 'handle', None,
                                         None, None, None, None, None, root.name.upper(), None)])

    def test_user_id_renders_uuid_bytes_in_stored_order(self):
        user_id = bytes(range(16))
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'store.wiredatabase'
            connection = sqlite3.connect(path)
            connection.execute('CREATE TABLE ZUSER (Z_PK, ZHANDLE, ZREMOTEIDENTIFIER_DATA, ZNAME, ZEMAILADDRESS)')
            connection.execute('CREATE TABLE ZUSERCLIENT (ZUSER, ZACTIVATIONDATE)')
            connection.execute('CREATE TABLE ZMESSAGE '
                               '(ZSERVERTIMESTAMP, ZNORMALIZEDTEXT, ZCACHEDCATEGORY, ZDURATION, ZSENDER)')
            connection.executemany('INSERT INTO ZUSER VALUES (?,?,?,?,?)',
                                   [(1, 'one', user_id, 'name', None), (2, 'two', b'short', 'name', None),
                                    (3, 'three', None, 'name', None)])
            connection.execute("INSERT INTO ZMESSAGE VALUES (0, 'text', 2, NULL, 1)")
            connection.commit()
            connection.close()
            headers, rows, _ = _users([str(path)])
            self.assertEqual(headers[3:5], ('Handle', 'User ID'))
            self.assertEqual([row[4] for row in rows],
                             ['00010203-0405-0607-0809-0a0b0c0d0e0f', b'short'.hex(), None])
            headers, messages, _ = wire.wireMessages.__wrapped__(_Context([str(path)]))
            self.assertEqual(headers[7:9], ('Handle', 'User ID'))
            self.assertEqual(messages[0][8], '00010203-0405-0607-0809-0a0b0c0d0e0f')

    def test_direction_conversation_and_placement(self):
        conv_group, conv_one = bytes(range(16)), bytes(range(16, 32))
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'store.wiredatabase'
            connection = sqlite3.connect(path)
            connection.execute('CREATE TABLE ZUSER (Z_PK, ZHANDLE, ZREMOTEIDENTIFIER_DATA, ZNAME, ZEMAILADDRESS)')
            connection.execute('CREATE TABLE ZSESSION (Z_PK, ZSELFUSER)')
            connection.execute('CREATE TABLE ZCONVERSATION (Z_PK, ZCONVERSATIONTYPE, ZONEONONEUSER, '
                               'ZUSERDEFINEDNAME, ZREMOTEIDENTIFIER_DATA)')
            connection.execute('CREATE TABLE ZMESSAGE (ZSERVERTIMESTAMP, ZNORMALIZEDTEXT, ZCACHEDCATEGORY, '
                               'ZDURATION, ZSENDER, ZVISIBLEINCONVERSATION, ZHIDDENINCONVERSATION)')
            connection.executemany('INSERT INTO ZUSER VALUES (?,?,NULL,?,NULL)',
                                   [(1, 'me', 'Self Name'), (2, 'peer', 'Peer Name')])
            connection.execute('INSERT INTO ZSESSION VALUES (1, 1)')
            connection.executemany('INSERT INTO ZCONVERSATION VALUES (?,?,?,?,?)',
                                   [(10, 3, None, 'Group Title', conv_group),
                                    # One-on-one holding the self user's name, as seen on a corpus:
                                    # Wire's displayName ignores it and names the other user.
                                    (11, 2, 2, 'Self Name', conv_one),
                                    (12, 7, None, None, None)])
            connection.executemany('INSERT INTO ZMESSAGE VALUES (?,?,2,NULL,?,?,?)',
                                   [(1, 'sent', 1, 10, None),
                                    (2, 'received', 2, 11, None),
                                    (3, 'removed', 2, None, 11),
                                    (4, 'nosender', None, 12, None),
                                    (5, 'orphan', 2, None, None)])
            connection.commit()
            connection.close()
            headers, rows, _ = wire.wireMessages.__wrapped__(_Context([str(path)]))
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            by_text = {row[names.index('Message')]: dict(zip(names, row)) for row in rows}
            self.assertEqual(by_text['sent']['Direction'], 'Outgoing')
            self.assertEqual(by_text['sent']['Conversation'], 'Group Title')
            self.assertEqual(by_text['sent']['Conversation Type'], 'Group')
            self.assertEqual(by_text['sent']['Placement'], 'Visible')
            self.assertEqual(by_text['received']['Direction'], 'Incoming')
            self.assertEqual(by_text['received']['Conversation'], 'Peer Name')
            self.assertEqual(by_text['received']['Conversation ID'], str(uuid.UUID(bytes=conv_one)))
            self.assertEqual(by_text['removed']['Placement'], 'Hidden')
            self.assertEqual(by_text['removed']['Conversation ID'], str(uuid.UUID(bytes=conv_one)))
            self.assertEqual(by_text['nosender']['Direction'], '')
            self.assertEqual(by_text['nosender']['Conversation Type'], 7)
            self.assertIsNone(by_text['nosender']['Conversation'])
            self.assertIsNone(by_text['orphan']['Placement'])
            self.assertIsNone(by_text['orphan']['Conversation ID'])

    def test_direction_blank_without_exactly_one_session(self):
        for sessions in ([], [(1, 1), (2, 2)]):
            with self.subTest(sessions=len(sessions)), tempfile.TemporaryDirectory() as tmp:
                path = pathlib.Path(tmp) / 'store.wiredatabase'
                connection = sqlite3.connect(path)
                connection.execute('CREATE TABLE ZUSER (Z_PK, ZHANDLE, ZNAME, ZEMAILADDRESS)')
                connection.execute('CREATE TABLE ZSESSION (Z_PK, ZSELFUSER)')
                connection.execute('CREATE TABLE ZMESSAGE '
                                   '(ZSERVERTIMESTAMP, ZNORMALIZEDTEXT, ZCACHEDCATEGORY, ZDURATION, ZSENDER)')
                connection.executemany('INSERT INTO ZSESSION VALUES (?,?)', sessions)
                connection.execute("INSERT INTO ZUSER VALUES (1, 'me', 'name', NULL)")
                connection.execute("INSERT INTO ZMESSAGE VALUES (0, 'text', 2, NULL, 1)")
                connection.commit()
                connection.close()
                _, rows, _ = wire.wireMessages.__wrapped__(_Context([str(path)]))
                self.assertEqual(rows[0][2], '')


if __name__ == '__main__':
    unittest.main()
