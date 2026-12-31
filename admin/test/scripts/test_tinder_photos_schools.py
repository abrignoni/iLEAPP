"""Tinder photo owners, school and job names, link targets, absent columns and unreadable plists.

Every store and file here is SYNTHETIC."""
import hashlib
import plistlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import tinder

CONTAINER = 'private/var/mobile/Containers/Data/Application/AAAA'
STORE = f'{CONTAINER}/Library/Application Support/Tinder/Tinder2.sqlite'
CACHE = f'{CONTAINER}/Library/Caches/com.pinterest.PINDiskCache.PINRemoteImageManagerCache'
MATCHED = 'Profile photo in Tinder2.sqlite'
SHORT_URL = 'https://images.example.com/short.png'
LONG_URL = 'https://images.example.com/long.webp?token='.ljust(201, 'a')
LIMIT_URL = 'https://images.example.com/limit.webp?token='.ljust(200, 'b')
UNHASHED_URL = 'https://images.example.com/other.webp?token='.ljust(210, 'c')
USER_COLUMNS = ('Z_PK', 'ZBIRTHDATE', 'ZFIRSTNAME', 'ZUSERID', 'ZBIO', 'ZCITYNAME', 'ZUSERLOCATIONNAME',
                'ZDISTANCEMILES', 'ZGENDER', 'ZCUSTOMGENDER', 'ZVERIFIED', 'ZLIKED', 'ZSUPERLIKED',
                'ZINSTAGRAMNAME', 'ZPUBLICUSERNAME', 'ZJOBS', 'ZSCHOOL', 'ZSCHOOLS')
RECOMMENDATION_COLUMNS = ('Z_PK', 'ZUSER', 'ZRECTYPE', 'ZRECSOURCE', 'ZSUBSOURCE', 'ZISNEW', 'ZDIDREWIND',
                          'ZSWIPENOTE', 'ZEXPIRATIONDATE', 'ZRECOMMENDATIONID')

MESSAGE_COLUMNS = ('ZCREATED', 'ZCLIENTCREATED', 'ZFROMUSERID', 'ZTEXT', 'ZTYPE', 'ZSUBTYPE', 'ZLIKED', 'ZVIEWED',
                   'ZISHIDDEN', 'ZMEDIAURL', 'ZPHOTOURL', 'ZLOCALIMAGEURL', 'ZLINKURL', 'ZFORMATTINGDATA', 'ZMESSAGEID', 'ZMATCH')
MATCH_COLUMNS = ('Z_PK', 'ZUSER', 'ZCREATED', 'ZLASTACTIVITY', 'ZEXPIRATIONDATE', 'ZTOUCHED', 'ZSERVERMESSAGECOUNT',
                 'ZISSUPERLIKEMATCH', 'ZISFASTMATCH', 'ZISBOOSTMATCH', 'ZISTOPPICKSMATCH', 'ZISEXPIRED',
                 'ZMATCHSEEN', 'ZVIEWED', 'ZFOLLOWING', 'ZSUBSCRIPTIONTIER', 'ZMESSAGEDRAFT', 'ZMATCHID')


def hashed(url):
    return hashlib.md5(url.encode('utf-8'), usedforsecurity=False).hexdigest()


def encoded(url):
    return url.replace('%', '%25').replace('.', '%2E').replace(':', '%3A').replace('/', '%2F')


def school_archive(*names):
    """An NSKeyedArchiver array of dictionaries, each holding a name."""
    uid = plistlib.UID
    objects = ['$null', {'$class': uid(2), 'NS.objects': []},
               {'$classname': 'NSArray', '$classes': ['NSArray', 'NSObject']},
               {'$classname': 'NSDictionary', '$classes': ['NSDictionary', 'NSObject']}, 'name']
    for name in names:
        objects.append(name)
        objects.append({'$class': uid(3), 'NS.keys': [uid(4)], 'NS.objects': [uid(len(objects) - 1)]})
        objects[1]['NS.objects'].append(uid(len(objects) - 1))
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': uid(1)},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def archive(value):
    """An NSKeyedArchiver plist of nested lists, dictionaries, texts and numbers."""
    uid = plistlib.UID
    objects = ['$null', {'$classname': 'NSArray', '$classes': ['NSArray', 'NSObject']},
               {'$classname': 'NSDictionary', '$classes': ['NSDictionary', 'NSObject']}]

    def add(item):
        if isinstance(item, list):
            item = {'$class': uid(1), 'NS.objects': [add(entry) for entry in item]}
        elif isinstance(item, dict):
            item = {'$class': uid(2), 'NS.keys': [add(key) for key in item],
                    'NS.objects': [add(entry) for entry in item.values()]}
        objects.append(item)
        return uid(len(objects) - 1)

    root = add(value)
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': root},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def write_store(folder, users, photos=(), processed=(), user_columns=USER_COLUMNS, absent=()):
    """Write a store; absent names tables or ZPHOTO columns to leave out."""
    path = Path(folder) / STORE
    path.parent.mkdir(parents=True)
    db = sqlite3.connect(path)
    for table, columns in (('ZUSER', user_columns), ('ZRECOMMENDATION', RECOMMENDATION_COLUMNS),
                           ('ZSCHOOL', ('Z_PK', 'ZNAME')), ('ZPHOTO', ('Z_PK', 'ZUSER', 'ZMEDIAUSER', 'ZIMAGEURL')),
                           ('ZPROCESSEDPHOTO', ('Z_PK', 'ZPHOTO', 'ZIMAGEURL'))):
        db.execute(f'CREATE TABLE {table} ({", ".join(columns)})')
    db.execute("INSERT INTO ZSCHOOL VALUES (1, 'Linked Example School')")
    for key, user in enumerate(users, 1):
        values = {'Z_PK': key, 'ZFIRSTNAME': f'Synthetic {key}', 'ZUSERID': f'user-{key}', **user}
        db.execute(f'INSERT INTO ZUSER ({", ".join(values)}) VALUES ({", ".join("?" * len(values))})',
                   tuple(values.values()))
        db.execute('INSERT INTO ZRECOMMENDATION (Z_PK, ZUSER) VALUES (?, ?)', (key, key))
    db.executemany('INSERT INTO ZPHOTO VALUES (?, NULL, ?, ?)', photos)
    db.executemany('INSERT INTO ZPROCESSEDPHOTO VALUES (?, ?, ?)', processed)
    for name in absent:
        db.execute(f'DROP TABLE {name}' if name.startswith('ZPRO') else f'ALTER TABLE ZPHOTO DROP COLUMN {name}')
    db.commit()
    db.close()
    return str(path)


def rows_of(function, files):
    headers, rows, _ = function.__wrapped__(SimpleNamespace(get_files_found=lambda: files))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


PHOTOS = ((1, 1, SHORT_URL), (2, 2, 'https://images.example.com/x.png'))
PROCESSED = ((1, 2, LONG_URL), (2, 2, LIMIT_URL), (3, 2, UNHASHED_URL))


class CachedPhotoMatching(unittest.TestCase):
    def photos(self, names, photos=PHOTOS, processed=PROCESSED, absent=()):
        with tempfile.TemporaryDirectory() as folder:
            files = [write_store(folder, [{}, {}], photos, processed, absent=absent)]
            for name in names:
                path = Path(folder) / CACHE / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'\x89PNG synthetic')
                files.append(str(path))
            with mock.patch.object(tinder, 'check_in_media', return_value='media'):
                return {row['Cache File Name']: (row['Source'], row['Source URL'], row['Owner Name'],
                                                 row['Owner User ID'])
                        for row in rows_of(tinder.tinderCachedPhotos, files)}

    def test_md5_name_is_matched_to_a_stored_url_over_200_characters(self):
        rows = self.photos([hashed(LONG_URL)])
        self.assertEqual(rows[hashed(LONG_URL)], (MATCHED, LONG_URL, 'Synthetic 2', 'user-2'))

    def test_url_names_match_as_before(self):
        rows = self.photos([encoded(SHORT_URL), encoded(UNHASHED_URL)])
        self.assertEqual(rows[encoded(SHORT_URL)], (MATCHED, SHORT_URL, 'Synthetic 1', 'user-1'))
        self.assertEqual(rows[encoded(UNHASHED_URL)], (MATCHED, UNHASHED_URL, 'Synthetic 2', 'user-2'))

    def test_other_names_stay_cache_only(self):
        # The library hashes a key only when it is longer than 200 characters.
        for name in (hashed(LIMIT_URL), hashed('https://images.example.com/not-stored')):
            self.assertEqual(self.photos([name])[name], ('Cache only', name, '', ''))

    def test_a_row_without_an_owner_does_not_hide_one_that_has_it(self):
        rows = self.photos([encoded(SHORT_URL)], photos=((1, None, SHORT_URL), (2, 2, SHORT_URL)))
        self.assertEqual(rows[encoded(SHORT_URL)], (MATCHED, SHORT_URL, 'Synthetic 2', 'user-2'))

    def test_a_url_stored_for_two_profiles_names_neither(self):
        with mock.patch.object(tinder, 'logfunc') as log:
            rows = self.photos([encoded(SHORT_URL)], photos=((1, 1, SHORT_URL), (2, 2, SHORT_URL)))
        self.assertEqual(rows[encoded(SHORT_URL)], (MATCHED, SHORT_URL, '', ''))
        self.assertIn('stored for 2 profiles', log.call_args.args[0])

    def test_a_url_stored_twice_for_one_profile_keeps_it(self):
        rows = self.photos([encoded(SHORT_URL)], photos=((1, 1, SHORT_URL),), processed=((1, 1, SHORT_URL),))
        self.assertEqual(rows[encoded(SHORT_URL)], (MATCHED, SHORT_URL, 'Synthetic 1', 'user-1'))

    def test_an_absent_table_or_column_does_not_lose_the_matches(self):
        name = encoded(SHORT_URL)
        self.assertEqual(self.photos([name], absent=('ZPROCESSEDPHOTO',))[name],
                         (MATCHED, SHORT_URL, 'Synthetic 1', 'user-1'))
        self.assertEqual(self.photos([name], absent=('ZMEDIAUSER',))[name], (MATCHED, SHORT_URL, '', ''))


class RecommendationSchools(unittest.TestCase):
    def schools(self, users, **options):
        with tempfile.TemporaryDirectory() as folder:
            return [row['School'] for row in rows_of(
                tinder.tinderRecommendations, [write_store(folder, users, **options)])]

    def test_names_come_from_the_archived_list(self):
        self.assertEqual(self.schools([
            {'ZSCHOOLS': school_archive('Example School, North')},
            {'ZSCHOOLS': school_archive('Example One', 'Example Two')},
            {'ZSCHOOLS': school_archive()}, {}]),
            ['Example School, North', 'Example One; Example Two', '', ''])

    def test_linked_school_row_is_kept(self):
        self.assertEqual(self.schools([{'ZSCHOOL': 1, 'ZSCHOOLS': school_archive('Example One')}]),
                         ['Linked Example School'])

    def test_an_unreadable_list_costs_only_its_own_cell(self):
        self.assertEqual(self.schools([{'ZSCHOOLS': b'not a plist'}, {'ZSCHOOLS': plistlib.dumps({'a': 1})},
                                       {'ZSCHOOLS': school_archive('Example One')}]), ['', '', 'Example One'])

    def test_a_store_without_the_column_keeps_its_rows(self):
        self.assertEqual(self.schools([{'ZSCHOOL': 1}, {}], user_columns=USER_COLUMNS[:-1]),
                         ['Linked Example School', ''])


class RecommendationJobs(unittest.TestCase):
    def jobs(self, users, **options):
        with tempfile.TemporaryDirectory() as folder:
            return [(row['Job Title'], row['Company']) for row in rows_of(
                tinder.tinderRecommendations, [write_store(folder, users, **options)])]

    def test_title_and_company_names_come_from_the_archived_list(self):
        self.assertEqual(self.jobs([
            {'ZJOBS': archive([{'title': {'name': 'Example Title'}, 'company': {'name': 'Example Company'}}])},
            {'ZJOBS': archive([{'title': {'name': 'Title Only'}}])},
            {'ZJOBS': archive([{'company': {'name': 'Company Only'}}])},
            {'ZJOBS': archive([{'title': {'name': 'One'}}, {'title': {'name': 'Two'}}])},
            {'ZJOBS': archive([])}, {}]),
            [('Example Title', 'Example Company'), ('Title Only', ''), ('', 'Company Only'), ('One; Two', ''),
             ('', ''), ('', '')])

    def test_an_unreadable_list_costs_only_its_own_cells(self):
        self.assertEqual(self.jobs([{'ZJOBS': b'not a plist'}, {'ZJOBS': plistlib.dumps({'a': 1})},
                                    {'ZJOBS': archive([{'title': 'text', 'company': {'name': 5}}])},
                                    {'ZJOBS': archive([{'title': {'name': 'Example Title'}}])}]),
                         [('', '')] * 3 + [('Example Title', '')])

    def test_a_store_without_the_column_keeps_its_rows(self):
        columns = tuple(column for column in USER_COLUMNS if column != 'ZJOBS')
        self.assertEqual(self.jobs([{}, {}], user_columns=columns), [('', '')] * 2)


class MessageLinkTargets(unittest.TestCase):
    def targets(self, *lists):
        with tempfile.TemporaryDirectory() as folder:
            store = write_store(folder, [{'ZISCURRENTUSER': 0}], user_columns=USER_COLUMNS + ('ZISCURRENTUSER',))
            db = sqlite3.connect(store)
            for table, columns in (('ZMESSAGE', MESSAGE_COLUMNS), ('ZMATCH', MATCH_COLUMNS)):
                db.execute(f'CREATE TABLE {table} ({", ".join(columns)})')
            db.executemany('INSERT INTO ZMESSAGE (ZCREATED, ZLINKURL, ZFORMATTINGDATA) VALUES (?, ?, ?)',
                           [(number, 'example://stored', data) for number, data in enumerate(lists, 1)])
            db.commit()
            db.close()
            rows = rows_of(tinder.tinderMessages, [store])
        self.assertEqual({row['Link URL'] for row in rows}, {'example://stored'})
        return [row['Link Target'] for row in rows]

    def test_each_different_target_is_listed_once(self):
        color = {'type': 'color', 'color': 'synthetic', 'start': 0, 'end': 1}
        one, two = ({'type': 'link', 'url': f'example://{name}', 'start': 0, 'end': 1} for name in ('one', 'two'))
        self.assertEqual(self.targets(archive([color, one]), archive([one, two, one]), archive([color]), archive([])),
                         ['example://one', 'example://one; example://two', '', ''])

    def test_an_unreadable_or_absent_list_costs_only_its_own_cell(self):
        self.assertEqual(self.targets(b'not a plist', None, archive([{'url': 5}]), archive([{'url': 'example://one'}])),
                         ['', '', '', 'example://one'])


class AbsentColumns(unittest.TestCase):
    """A store from another release can lack a column that the query names."""

    def rows(self, function, absent):
        def kept(columns):
            return tuple(column for column in columns if column != absent)
        with tempfile.TemporaryDirectory() as folder:
            store = write_store(folder, [{'ZISCURRENTUSER': 0}],
                                user_columns=kept(USER_COLUMNS) + ('ZISCURRENTUSER',))
            db = sqlite3.connect(store)
            for table, columns in (('ZMESSAGE', MESSAGE_COLUMNS), ('ZMATCH', MATCH_COLUMNS)):
                db.execute(f'CREATE TABLE {table} ({", ".join(kept(columns))})')
            db.execute("INSERT INTO ZMATCH (Z_PK, ZUSER, ZMATCHID) VALUES (1, 1, 'match-1')")
            db.execute("INSERT INTO ZMESSAGE (ZTEXT, ZMATCH) VALUES ('Synthetic text', 1)")
            db.commit()
            db.close()
            return rows_of(function, [store])

    def test_messages_keep_their_rows(self):
        rows = self.rows(tinder.tinderMessages, 'ZSUBTYPE')
        self.assertEqual([(row['Message'], row['Match ID'], row['Subtype (as stored)']) for row in rows],
                         [('Synthetic text', 'match-1', '')])

    def test_matches_keep_their_rows(self):
        rows = self.rows(tinder.tinderMatches, 'ZSUBSCRIPTIONTIER')
        self.assertEqual([(row['Match ID'], row['Subscription Tier (as stored)']) for row in rows], [('match-1', '')])

    def test_recommendations_keep_their_rows(self):
        rows = self.rows(tinder.tinderRecommendations, 'ZCUSTOMGENDER')
        self.assertEqual([(row['Name'], row['Custom Gender']) for row in rows], [('Synthetic 1', '')])


class Account(unittest.TestCase):
    def account(self, plist, user_columns=USER_COLUMNS):
        with tempfile.TemporaryDirectory() as folder:
            store = write_store(folder, [{'ZISCURRENTUSER': 1}], user_columns=user_columns + ('ZISCURRENTUSER',))
            path = Path(folder) / CONTAINER / 'Library/Preferences/com.cardify.tinder.plist'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(plist)
            with mock.patch.object(tinder, 'logfunc') as log:
                rows = rows_of(tinder.tinderAccount, [store, str(path)])
            return ([(row['Name'], row['User ID'], row['Email']) for row in rows],
                    ' '.join(call.args[0] for call in log.call_args_list))

    def test_an_unreadable_plist_keeps_the_database_values(self):
        for bad in (b'<?xml version="1.0"?><plist><dict>', b'bplist00 cut'):
            rows, log = self.account(bad)
            self.assertEqual(rows, [('Synthetic 1', 'user-1', '')])
            self.assertIn('com.cardify.tinder.plist', log)

    def test_an_unreadable_account_document_is_logged(self):
        rows, log = self.account(plistlib.dumps({'Profile.email': 'a@example.com', 'Profile.account': b'{cut'}))
        self.assertEqual(rows, [('Synthetic 1', 'user-1', 'a@example.com')])
        self.assertIn('Profile.account', log)

    def test_an_absent_column_keeps_the_database_values(self):
        columns = tuple(column for column in USER_COLUMNS if column != 'ZINSTAGRAMNAME')
        self.assertEqual(self.account(plistlib.dumps({'a': 1}), columns)[0], [('Synthetic 1', 'user-1', '')])


if __name__ == '__main__':
    unittest.main()
