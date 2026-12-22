"""SMS: contact names matched from the address book. Synthetic contacts in the 555-01xx range."""
import pathlib
import sqlite3
import tempfile
import unittest

from scripts.artifacts.sms import ContactMatcher

PHONE, EMAIL, URL = 3, 4, 22


class ContactMatcherTests(unittest.TestCase):
    def _matcher(self, *contacts):
        """contacts: (first, last, organization, property, value)"""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = str(pathlib.Path(folder.name) / 'AddressBook.sqlitedb')
        db = sqlite3.connect(path)
        db.executescript('''
            CREATE TABLE ABPerson (ROWID INTEGER PRIMARY KEY, First TEXT, Middle TEXT, Last TEXT,
                                   Organization TEXT, Nickname TEXT);
            CREATE TABLE ABMultiValue (UID INTEGER PRIMARY KEY, record_id INTEGER, property INTEGER, value TEXT);''')
        for rowid, (first, last, organization, kind, value) in enumerate(contacts, 1):
            db.execute('INSERT INTO ABPerson VALUES (?,?,NULL,?,?,NULL)', (rowid, first, last, organization))
            db.execute('INSERT INTO ABMultiValue VALUES (?,?,?,?)', (rowid, rowid, kind, value))
        db.commit()
        db.close()
        return ContactMatcher(path)

    def test_exact_number_and_email(self):
        matcher = self._matcher(('Ana', 'Uno', None, PHONE, '+1 (212) 555-0100'),
                                ('Bo', None, None, EMAIL, 'Bo@Example.com'))
        self.assertEqual(matcher.names('+12125550100'), 'Ana Uno')
        self.assertEqual(matcher.names('bo@example.com'), 'Bo')

    def test_a_match_by_ending_says_how_many_digits(self):
        matcher = self._matcher(('Ana', None, None, PHONE, '(212) 555-0100'), ('Eva', None, None, PHONE, '0171 5550100'))
        self.assertEqual(matcher.names('+12125550100'), 'Ana (last 10 digits)')
        self.assertEqual(matcher.names('+491715550100'), 'Eva (last 10 digits)')

    def test_every_matching_contact_is_listed(self):
        matcher = self._matcher(('Ana', None, None, PHONE, '2125550100'), ('Bo', None, None, PHONE, '5550100'),
                                ('Ana', None, None, PHONE, '212-555-0100'))
        self.assertEqual(matcher.names('+12125550100'), 'Ana (last 10 digits) | Bo (last 7 digits)')

    def test_a_name_is_listed_once_with_its_longest_match(self):
        matcher = self._matcher(('Ana', None, None, PHONE, '5550100'), ('Ana', None, None, PHONE, '2125550100'),
                                ('Ana', None, None, PHONE, '5550100'))
        self.assertEqual(matcher.names('+12125550100'), 'Ana (last 10 digits)')

    def test_an_exact_match_leaves_endings_out(self):
        matcher = self._matcher(('Bo', None, None, PHONE, '5550100'), ('Ana', None, None, PHONE, '+12125550100'))
        self.assertEqual(matcher.names('+12125550100'), 'Ana')

    def test_what_must_not_match(self):
        matcher = self._matcher(('Ana', None, None, PHONE, '+442125550100'), ('Bo', None, None, PHONE, '50100'),
                                ('Cy', None, None, URL, '+12125550100'), ('Di', None, None, PHONE, 'x'))
        for handle in ('+12125550100', '50101', '2550100', 'urn:biz:2125550100', ''):
            with self.subTest(handle=handle):
                self.assertEqual(matcher.names(handle), '')

    def test_group_lists_only_handles_with_a_contact(self):
        matcher = self._matcher((None, None, 'Shop', PHONE, '+12125550100'), (None, None, None, PHONE, '+12125550101'))
        self.assertEqual(matcher.describe(['+12125550100', '+12125550109', '+12125550101']),
                         '+12125550100: Shop, +12125550101: (contact with no name)')

    def test_no_address_book(self):
        self.assertEqual(ContactMatcher(None).describe(['+12125550100']), '')


if __name__ == '__main__':
    unittest.main()
