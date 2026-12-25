"""United Core Data artifacts: several stores, stored dates and scheduled times (SYNTHETIC stores)."""
import json
import sqlite3
import tempfile
import unittest
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import united_airlines

FIRST = 'Containers/Shared/AppGroup/AAAA/UnitediPhoneCoreData.sqlite'
SECOND = 'Containers/Shared/AppGroup/BBBB/UnitediPhoneCoreData.sqlite'
NAMED = 'Shared/group.com.united.UnitedCustomerFacingIPhone/UnitediPhoneCoreData.sqlite'
FLIFO = ('ZCARRIERCODE', 'ZFLIGHTNUMBER', 'ZORIGIN', 'ZORIGINNAME', 'ZDESTINATION', 'ZDESTINATIONNAME',
         'ZSCHEDULEDDEPARTURE', 'ZSCHEDULEDARRIVAL', 'ZLASTUPDATED', 'ZEXPIRYDATE', 'ZTYPE')


def search(number, departure=794059200, arrival=794066400):
    return {'ZUACDFLIFORECENTSEARCH': (FLIFO, [('ZZ', number, 'AAA', 'Example A', 'BBB', 'Example B',
                                                departure, arrival, 794050000.5, 794100000, 'Synthetic')])}


def reservation(birth_date):
    payload = {'pnr': {'passengers': [{'passengerName': {'first': 'Synthetic'}, 'birthDate': birth_date}]}}
    return {'ZUACDWALLETRESERVATION': (('Z_PK', 'ZRECORDLOCATOR', 'ZJSON'), [(1, 'EXAMPLE', json.dumps(payload))])}


def write_store(path, uuid, tables):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE Z_METADATA (Z_VERSION INTEGER PRIMARY KEY, Z_UUID VARCHAR, Z_PLIST BLOB)')
    db.execute('INSERT INTO Z_METADATA VALUES (1, ?, NULL)', (uuid,))
    for name, (columns, rows) in tables.items():
        db.execute(f'CREATE TABLE {name} ({", ".join(columns)})')
        db.executemany(f'INSERT INTO {name} VALUES ({", ".join("?" * len(columns))})', rows)
    db.commit()
    db.close()


def add_then_fail(rows, error, _db, relative):
    rows.append(relative)
    if relative == SECOND:
        raise error('synthetic')


def run(function, stores):
    with tempfile.TemporaryDirectory() as folder:
        found = []
        for name, uuid, tables in stores:
            write_store(Path(folder) / name, uuid, tables)
            found.append(str(Path(folder) / name))
        context = SimpleNamespace(
            get_files_found=lambda: found,
            get_relative_path=lambda value: Path(value).relative_to(folder).as_posix())
        headers, rows, source = function.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        typed = {h[0] for h in headers if isinstance(h, tuple)}
        return ([dict(zip(names, row)) for row in rows], typed,
                [Path(p).relative_to(folder).as_posix() for p in source.split('\n') if p])


class StoresTest(unittest.TestCase):
    def test_two_different_stores_are_both_read(self):
        rows, _, sources = run(united_airlines.united_flight_status_searches,
                               [(FIRST, 'UUID-1', search('1')), (SECOND, 'UUID-2', search('2'))])
        self.assertEqual([(r['Flight Number'], r['Source File']) for r in rows], [('1', FIRST), ('2', SECOND)])
        self.assertEqual(sources, [FIRST, SECOND])

    def test_a_copy_of_one_store_is_read_once_from_the_app_group_folder(self):
        rows, _, sources = run(united_airlines.united_flight_status_searches,
                               [(FIRST, 'UUID-1', search('1')), (NAMED, 'UUID-1', search('1'))])
        self.assertEqual([r['Source File'] for r in rows], [NAMED])
        self.assertEqual(sources, [NAMED])

    def test_a_store_with_an_older_table_does_not_lose_the_other(self):
        older = {'ZUACDFLIFORECENTSEARCH': (('ZCARRIERCODE',), [('ZZ',)])}
        for stores in ([(FIRST, 'UUID-1', older), (SECOND, 'UUID-2', search('2'))],
                       [(FIRST, 'UUID-2', search('2')), (SECOND, 'UUID-1', older)]):
            with self.subTest(first=stores[0][1]):
                rows, _, _ = run(united_airlines.united_flight_status_searches, stores)
                self.assertEqual([r['Flight Number'] for r in rows], ['2'])

    def test_one_passenger_in_two_stores_gives_two_rows(self):
        rows, _, _ = run(united_airlines.united_trip_passengers,
                         [(FIRST, 'UUID-1', reservation('01/02/03')), (SECOND, 'UUID-2', reservation('01/02/03'))])
        self.assertEqual([r['Source File'] for r in rows], [FIRST, SECOND])

    def test_copies_that_fail_part_way_do_not_repeat_rows(self):
        cut = reservation('01/02/03') | {'ZUACDWALLETPASTRESERVATION': (('Z_PK',), [(1,)])}
        for second, source in ((cut, FIRST), (reservation('01/02/03'), SECOND)):
            with self.subTest(source=source):
                rows, _, sources = run(united_airlines.united_trip_passengers,
                                       [(FIRST, 'UUID-1', cut), (SECOND, 'UUID-1', second)])
                self.assertEqual([r['Source File'] for r in rows], [source])
                self.assertEqual(sources, [source])

    def test_a_copy_without_the_travelers_column_leaves_the_other_to_be_read(self):
        older = {'ZUACDUSER': (('ZMILEAGEPLUSNUMBER',), [('SYNTHETIC',)])}
        payload = json.dumps({'simplifiedTravelers': [{'firstName': 'Synthetic'}]})
        newer = {'ZUACDUSER': (('ZMILEAGEPLUSNUMBER', 'ZSAVEDTRAVELERSJSON'), [('SYNTHETIC', payload)])}
        rows, _, sources = run(united_airlines.united_saved_travelers,
                               [(FIRST, 'UUID-1', older), (SECOND, 'UUID-1', newer)])
        self.assertEqual([r['First Name'] for r in rows], ['Synthetic'])
        self.assertEqual(sources, [SECOND])

    def test_an_error_of_another_type_in_one_store_does_not_lose_the_other(self):
        for error in (AttributeError, IndexError, OverflowError, TypeError, ValueError):
            with self.subTest(error=error.__name__), tempfile.TemporaryDirectory() as folder:
                found = [str(Path(folder) / name) for name in (FIRST, SECOND)]
                write_store(Path(found[0]), 'UUID-1', {})
                write_store(Path(found[1]), 'UUID-2', {})
                context = SimpleNamespace(
                    get_files_found=lambda found=found: found,
                    get_relative_path=lambda value, folder=folder: Path(value).relative_to(folder).as_posix())
                rows = []

                with mock.patch.object(united_airlines, 'logfunc') as log:
                    united_airlines._read_stores(  # pylint: disable=protected-access
                        context, rows, partial(add_then_fail, rows, error))
                self.assertEqual(rows, [FIRST, SECOND])
                self.assertIn(SECOND, log.call_args.args[0])

    def test_a_value_of_an_unexpected_type_does_not_lose_the_other_records(self):
        reservations = [{'RecordLocator': 'ONE', 'CurrentTripDeparture': 'text', 'Trips': 5}, {'RecordLocator': 'TWO'}]
        tables = {'ZUACDRESERVATIONRESPONSEJSON': (('ZRESPONSEJSON',), [(json.dumps({'Reservations': reservations}),)])}
        rows, _, _ = run(united_airlines.united_pnr_documents, [(FIRST, 'UUID-1', tables)])
        self.assertEqual([r['Record Locator'] for r in rows], ['ONE', 'TWO'])

        passengers = [{'passengerName': {'first': 7}, 'knownTravelerNumber': ['x']}, {'passengerName': {'first': 'B'}}]
        tables = {'ZUACDWALLETRESERVATION': (('Z_PK', 'ZJSON'), [(1, json.dumps({'pnr': {'passengers': passengers}}))])}
        rows, _, _ = run(united_airlines.united_trip_passengers, [(FIRST, 'UUID-1', tables)])
        self.assertEqual([r['Passenger Name'] for r in rows], ['7', 'B'])

    def test_a_time_out_of_range_is_blank_and_keeps_its_row(self):
        tables = {'ZUACDPNRDOCUMENT': (('ZRECORDLOCATOR', 'ZCLIENTTTL'), [('ONE', 1e300), ('TWO', 794059200)])}
        rows, _, _ = run(united_airlines.united_pnr_documents, [(FIRST, 'UUID-1', tables)])
        self.assertEqual([r['Record Locator'] for r in rows], ['ONE', 'TWO'])
        self.assertIsNone(rows[0]['Client TTL'])


class StoredValuesTest(unittest.TestCase):
    def test_scheduled_times_are_the_stored_numbers(self):
        rows, typed, _ = run(united_airlines.united_flight_status_searches, [(FIRST, 'UUID-1', search('1'))])
        self.assertEqual((rows[0]['Scheduled Departure'], rows[0]['Scheduled Arrival']), (794059200, 794066400))
        self.assertEqual(typed, {'Last Updated', 'Expiry'})

    def test_dates_held_as_text_stay_text(self):
        rows, typed, _ = run(united_airlines.united_trip_passengers, [(FIRST, 'UUID-1', reservation('01/02/60'))])
        self.assertEqual(rows[0]['Birth Date'], '01/02/60')
        self.assertEqual(typed, set())

        user = {'ZUACDUSER': (('ZBIRTHDATE', 'ZCLUBEXPIRATIONDATESTR'), [('01/02/60', '03/04/2030')])}
        rows, typed, _ = run(united_airlines.united_account, [(FIRST, 'UUID-1', user)])
        self.assertEqual((rows[0]['Birth Date'], rows[0]['Club Expiration']), ('01/02/60', '03/04/2030'))
        self.assertEqual(typed, {'Last Login'})

        document = {'ZUACDPNRDOCUMENT': (('ZRECORDLOCATOR', 'ZJSONRESPONSE'),
                                         [('EXAMPLE', '{"reservationCreationDate": "03/04/2030 10:20 AM"}')])}
        rows, typed, _ = run(united_airlines.united_pnr_documents, [(FIRST, 'UUID-1', document)])
        self.assertEqual(rows[0]['Reservation Creation Date'], '03/04/2030 10:20 AM')
        self.assertEqual(typed, {'Client TTL'})


class ReportNamesTest(unittest.TestCase):
    def test_a_name_says_what_the_rows_are_and_not_what_they_may_mean(self):
        for function, name in (('united_ife_watch_history', 'United - Inflight Media Entries'),
                               ('united_imessage_recipients', 'United - iMessage Plugin Cache Handles')):
            self.assertEqual(united_airlines.__artifacts_v2__[function]['name'], name)


if __name__ == '__main__':
    unittest.main()
