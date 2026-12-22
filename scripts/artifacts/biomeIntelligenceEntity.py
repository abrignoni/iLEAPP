__artifacts_v2__ = {
    "biomeIntelligenceEntities": {
        "name": "Biome DB - Intelligence Platform Entities",
        "description": "Subject, predicate and object rows from the EntityCentricSubgraph table "
                       "of the IntelligencePlatform.Entity Biome database, reported as stored, with "
                       "the predicate labels the device's ontology.db gives.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "The database is described in North Loop Consulting, 'Apple Did Your Homework: "
                 "Pre-Analyzed Data in Biome Databases', "
                 "https://northloopconsulting.com/blog/f/ready-sets-go, which reports testing "
                 "primarily on iOS 26.5. That article does not "
                 "cover the EntityCentricSubgraph table read here. It describes per-entity tables "
                 "(Person, Location, FlightReservations and others), which this artifact does not "
                 "read. No rows are reported when EntityCentricSubgraph is absent. Subject ID, "
                 "Relationship ID and Object are the table's subject, relationshipId and object "
                 "columns. What a subject or relationship number identifies is not established. Predicate and "
                 "Relationship Predicate are shown as stored. Some are codes (PS followed by "
                 "digits) and some are readable names (starting with nm_). Predicate Label and "
                 "Relationship Predicate Label are the label the predicate table of ontology.db "
                 "in Library/IntelligencePlatform gives for that code. They are blank for a value that "
                 "table does not hold or holds with an empty label, and on every row when "
                 "ontology.db is missing or gives no labels; the run log then says so. On "
                 "dexter_ios18, hc_ios18_7 and iphone12_ios18 every Predicate and every non-empty "
                 "Relationship Predicate had a label. Relationship Predicate was empty on 3167 of "
                 "5123, 1650 of 1685 and 1649 of 1765 rows. Relationship ID was 0 on those rows and "
                 "on no others; what the 0 stands for is not established. The table does not say "
                 "what kind of value an object is, so read each object with its predicate label. "
                 "How the system produces a row is not established here, so a row is not evidence that the user "
                 "entered or saw the value. Only the first matching Entity database "
                 "and the first matching ontology.db are read.",
        "paths": (
            '*/Biome/databases/IntelligencePlatform.Entity/IntelligencePlatform.Entity.sqlite3*',
            '*/mobile/Library/IntelligencePlatform/ontology.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "database",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 5123 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1685 rows",
            "iphone12_ios18": "iOS 18.7 | 1765 rows",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import (artifact_processor, get_file_path, get_sqlite_db_records,
                               does_table_exist_in_db, logfunc)

DB_BASENAME = 'IntelligencePlatform.Entity.sqlite3'


def _predicate_labels(files_found):
    """Predicate code to label from the device's ontology.db; empty, and logged, without one."""
    ontology_path = get_file_path(files_found, 'ontology.db')
    labels = {}
    if ontology_path and does_table_exist_in_db(ontology_path, 'predicate'):
        try:
            labels = {code: label for code, label in get_sqlite_db_records(
                ontology_path, 'SELECT id, label FROM predicate') if label}
        except sqlite3.Error as ex:
            # The labels are an addition: a damaged ontology.db must not cost the entity rows.
            logfunc(f'Biome Intelligence Platform Entities: ontology.db could not be read: {ex}')
    if not labels:
        logfunc('Biome Intelligence Platform Entities: no predicate labels were read from '
                'ontology.db, the label columns are blank')
    return labels


@artifact_processor
def biomeIntelligenceEntities(context):
    data_headers = ('Subject ID', 'Predicate', 'Predicate Label', 'Relationship ID',
                    'Relationship Predicate', 'Relationship Predicate Label', 'Object')
    data_list = []

    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(DB_BASENAME) and not file_found.endswith('-fullRebuild.sqlite3'):
            source_path = file_found
            break
    if not source_path:
        return data_headers, data_list, ''

    if does_table_exist_in_db(source_path, 'EntityCentricSubgraph'):
        labels = _predicate_labels(context.get_files_found())
        for row in get_sqlite_db_records(source_path, '''
                SELECT subject, predicate, relationshipId, relationshipPredicate, object
                FROM EntityCentricSubgraph'''):
            data_list.append((str(row[0]), row[1], labels.get(row[1], ''), row[2], row[3],
                              labels.get(row[3], ''), row[4]))
    else:
        logfunc(f'No EntityCentricSubgraph table in {source_path} '
                '(schema differs on this iOS version)')

    return data_headers, data_list, source_path
