""" cloudkitSharing """
__artifacts_v2__ = {
    "cloudkit_sharing": {
        "name": "CloudKit Shares",
        "description": "Lists one row per object in NoteStore.sqlite whose CloudKit server record "
                       "data or share data holds a record id, with share fields where the reader "
                       "decoded them from the object's share data. A row is not evidence that the "
                       "item was shared.",
        "author": "@DFIRScience",
        "creation_date": "2022-08-09",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "A row is created for each ZICCLOUDSYNCINGOBJECT record whose ZSERVERRECORDDATA "
                 "or ZSERVERSHAREDATA holds a RecordID item. Both decode as keyed archives whose "
                 "items carry CloudKit record field names. "
                 "Record Creation Time and Record Modification Time are the RecordCtime and "
                 "RecordMtime of the object's own record (ZSERVERRECORDDATA), shown in UTC. They "
                 "are the CloudKit record's times and not the times the note was created or "
                 "edited. Apple documents a CKRecord's creationDate as the time CloudKit first "
                 "saved the record to the server and its modificationDate as the most recent time "
                 "CloudKit saved it "
                 "(https://developer.apple.com/documentation/cloudkit/ckrecord/creationdate and "
                 "https://developer.apple.com/documentation/cloudkit/ckrecord/modificationdate); "
                 "that RecordCtime and RecordMtime are those two properties is "
                 "inferred from their names. Share Record Creation Time and Share Record "
                 "Modification Time are the same two values of the share record "
                 "(ZSERVERSHAREDATA). What changes a share record's modification time is not "
                 "established. Record ID, Record Type and the user and device columns describe "
                 "the object's own record; the share record's ID is in CloudKit Share "
                 "Participants. If an object stores share data and no record data, Record ID is the "
                 "share record's ID and the other record columns are empty; no tested image had such "
                 "an object. The two share times, Root Record ID, Container Identifier, "
                 "Displayed Hostname, Public Permission, Participant Visibility, Allows Anonymous "
                 "Access and Known To Server are filled only from the share record, and are empty "
                 "when the object stores no share data or the share data does not hold the value. "
                 "The object's own record also stores a DisplayedHostname and a KnownToServer "
                 "value; they are not reported here, so an empty cell does not mean none is "
                 "stored. Permission and visibility values are shown as stored and their meaning "
                 "is not established here.",
        "paths": ('*NoteStore.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "share-2",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | group.com.apple.notes | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | group.com.apple.notes | 9 rows",
            "felix_ios17": "iOS 17.6.1 | group.com.apple.notes | 12 rows",
            "fsfull002_ios17": "iOS 17.1 | group.com.apple.notes | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | group.com.apple.notes | 10 rows",
            "iphone11_ios17": "iOS 17.3 | group.com.apple.notes | 35 rows",
            "iphone12_ios18": "iOS 18.7 | group.com.apple.notes | 40 rows",
            "iphone14plus_ios18": "iOS 18.0 | group.com.apple.notes | 0 rows",
            "otto_ios17": "iOS 17.5.1 | group.com.apple.notes | 11 rows",
            "abe_ios16": "iOS 16.5 | group.com.apple.notes | 24 rows",
            "felix23_ios16": "iOS 16.5 | group.com.apple.notes | 7 rows",
            "hickman_ios13": "iOS 13.3.1 | group.com.apple.notes | 8 rows",
            "hickman_ios14": "iOS 14.3 | group.com.apple.notes | 12 rows",
            "jess_ios15": "iOS 15.0.2 | group.com.apple.notes | 4 rows",
            "magnet_ios16": "iOS 16.1.1 | group.com.apple.notes | 0 rows",
        }
    },
    "cloudkit_participants": {
        "name": "CloudKit Share Participants",
        "description": "Lists one row per participant recorded in the CloudKit share data of an "
                       "object in NoteStore.sqlite.",
        "author": "@DFIRScience",
        "creation_date": "2022-08-09",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per entry of the Participants list in an object's ZSERVERSHAREDATA. Share "
                 "Record ID and Root Record ID are read from the same share record as the "
                 "participants. Root Record ID is empty when the share data holds no RootRecordID "
                 "record. Participant Type, Acceptance Status, Permission, the Original columns "
                 "and Invitation Token Status are number codes shown as stored; their meaning is "
                 "not established here. Has iCloud Account is the HasICloudAccount value of the "
                 "participant's UserIdentity, or of the participant entry when UserIdentity holds "
                 "none. On the tested rows it was in UserIdentity.",
        "paths": ('*NoteStore.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | group.com.apple.notes | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | group.com.apple.notes | 0 rows",
            "felix_ios17": "iOS 17.6.1 | group.com.apple.notes | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | group.com.apple.notes | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | group.com.apple.notes | 0 rows",
            "iphone11_ios17": "iOS 17.3 | group.com.apple.notes | 6 rows",
            "iphone12_ios18": "iOS 18.7 | group.com.apple.notes | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | group.com.apple.notes | 0 rows",
            "otto_ios17": "iOS 17.5.1 | group.com.apple.notes | 0 rows",
            "abe_ios16": "iOS 16.5 | group.com.apple.notes | 0 rows",
            "felix23_ios16": "iOS 16.5 | group.com.apple.notes | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | group.com.apple.notes | 0 rows",
            "hickman_ios14": "iOS 14.3 | group.com.apple.notes | 0 rows",
            "jess_ios15": "iOS 15.0.2 | group.com.apple.notes | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | group.com.apple.notes | 0 rows",
        }
    }
}

import os
import io
import nska_deserialize as nd
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, logfunc,
                               open_sqlite_db_readonly, sanitize_file_name)


def deep_get(data, path, default=''):
    """Safe nested dictionary access."""
    for key in path:
        if not isinstance(data, dict):
            return default
        data = data.get(key)
        if data is None:
            return default
    return data


def first_value(data, *keys):
    """The value of the first key the record holds, '' when it holds none of them."""
    for key in keys:
        if key in data:
            return data[key]
    return ''


def as_dict(data):
    """Return a dictionary only when the plist value has that shape."""
    return data if isinstance(data, dict) else {}


def as_list(data):
    """Normalize plist values that may be a single dict, list, or scalar."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return [data]
    return []


def merged_records(data):
    """The records in a deserialized ZSERVERRECORDDATA or ZSERVERSHAREDATA value.

    These archives decode as a list of one-key dicts, one per field of a single record
    ([{'RecordID': ...}, {'RecordType': ...}, {'RecordCtime': ...}, ...]). Taking the dict
    that holds RecordID and reading the other fields from it found none of them, so every
    column but Record ID was empty. A list made only of one-key dicts is merged into one
    record; any other shape is returned as its dicts, as before.
    """
    items = as_list(data)
    if items and all(isinstance(x, dict) and len(x) == 1 for x in items):
        merged = {}
        for item in items:
            merged.update(item)
        return [merged]
    return [x for x in items if isinstance(x, dict)]


def has_cloudkit_table(file_found):
    """Report whether a NoteStore.sqlite carries the CloudKit schema.

    iOS leaves zero-byte NoteStore.sqlite placeholders under Backups/<date>/ and
    sqlite3 opens those as empty databases, so the table has to be checked before
    querying one. Skipping is right for a placeholder but would also hide a truncated
    or unreadable database, so every skip names the file and its size.
    """
    if does_table_exist_in_db(file_found, 'ZICCLOUDSYNCINGOBJECT'):
        return True
    size = os.path.getsize(file_found) if os.path.isfile(file_found) else 0
    logfunc(f'cloudkitSharing: skipped {file_found} ({size} bytes), '
            'no ZICCLOUDSYNCINGOBJECT table')
    return False


def write_debug_bplist(report_folder, prefix, z_pk, data):
    """Writes extracted blobs to the report folder for validation."""
    filename = os.path.join(report_folder, sanitize_file_name(f'{prefix}_{z_pk}.bplist'))
    with open(filename, "wb") as f:
        f.write(data)


@artifact_processor
def cloudkit_sharing(context):
    """ See artifact description """
    data_list = []
    source_files = set()

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('NoteStore.sqlite'):
            continue
        if not has_cloudkit_table(file_found):
            continue
        source_files.add(file_found)

        # Dictionary to merge share and record data by Z_PK
        shares = {}

        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()

        # 1. Process Server Record Data
        cursor.execute('SELECT Z_PK, ZIDENTIFIER, ZSERVERRECORDDATA '
                       'FROM ZICCLOUDSYNCINGOBJECT WHERE ZSERVERRECORDDATA IS NOT NULL')
        for row in cursor:
            z_pk, z_id, blob = row
            write_debug_bplist(context.get_report_folder(), 'zserverrecorddata', z_pk, blob)

            deserialized = nd.deserialize_plist(io.BytesIO(blob))

            record_items = [x for x in merged_records(deserialized) if isinstance(x, dict) and 'RecordID' in x]

            for item in record_items:
                shares[z_pk] = {
                    'z_id': z_id,
                    'record_id': deep_get(item, ['RecordID', 'RecordName']),
                    'record_type': item.get('RecordType', ''),
                    'ctime': item.get('RecordCtime', ''),
                    'creator': deep_get(item, ['CreatorUserRecordID', 'RecordName']),
                    'mtime': item.get('RecordMtime', ''),
                    'modifier': deep_get(item, ['LastModifiedUserRecordID', 'RecordName']),
                    'device': item.get('ModifiedByDevice', ''),
                    'share_ctime': '',  # From here on filled by share data if available
                    'share_mtime': '',
                    'root_id': '',
                    'container': '',
                    'hostname': '',
                    'permission': '',
                    'visibility': '',
                    'anon': '',
                    'known': ''
                }
                break # Only take the first matching record item per Z_PK

        # 2. Process Server Share Data
        cursor.execute('SELECT Z_PK, ZIDENTIFIER, ZSERVERSHAREDATA '
                       'FROM ZICCLOUDSYNCINGOBJECT WHERE ZSERVERSHAREDATA IS NOT NULL')
        for row in cursor:
            z_pk, z_id, blob = row
            write_debug_bplist(context.get_report_folder(), 'zserversharedata', z_pk, blob)

            deserialized = nd.deserialize_plist(io.BytesIO(blob))

            share_items = [x for x in merged_records(deserialized) if isinstance(x, dict) and 'RecordID' in x]

            for item in share_items:
                if z_pk not in shares:
                    shares[z_pk] = {
                        'z_id': z_id,
                        'record_id': deep_get(item, ['RecordID', 'RecordName']),
                        'record_type': '',
                        'ctime': '',
                        'creator': '',
                        'mtime': '',
                        'modifier': '',
                        'device': ''
                    }

                shares[z_pk].update({
                    'share_ctime': item.get('RecordCtime', ''),
                    'share_mtime': item.get('RecordMtime', ''),
                    'root_id': deep_get(item, ['RootRecordID', 'RecordName']),
                    'container': deep_get(item, ['ContainerID', 'ContainerIdentifier']),
                    'hostname': item.get('DisplayedHostname', ''),
                    'permission': item.get('PublicPermission', ''),
                    'visibility': item.get('ParticipantVisibility', ''),
                    'anon': item.get('AllowsAnonymousAccess', ''),
                    'known': item.get('KnownToServer', '')
                })
                break # Only take the first matching share item per Z_PK

        db.close()

        for z_pk, s in shares.items():
            data_list.append((s['ctime'], s['mtime'], s['share_ctime'], s['share_mtime'],
                context.get_relative_path(file_found), z_pk, s['z_id'], s['record_id'],
                s['root_id'], s['record_type'],
                s['creator'], s['modifier'], s['device'],
                s['container'], s['hostname'], s['permission'], s['visibility'],
                s['anon'], s['known']
            ))

    data_headers = (
        ('Record Creation Time', 'datetime'), ('Record Modification Time', 'datetime'),
        ('Share Record Creation Time', 'datetime'),
        ('Share Record Modification Time', 'datetime'),
        'Source File', 'Source Z_PK', 'ZIDENTIFIER', 'Record ID', 'Root Record ID', 'Record Type',
        'Creator User Record ID', 
        'Last Modified User Record ID', 'Modified By Device', 'Container Identifier',
        'Displayed Hostname', 'Public Permission', 'Participant Visibility',
        'Allows Anonymous Access', 'Known To Server'
    )
    return data_headers, data_list, '\n'.join(sorted(source_files))


@artifact_processor
def cloudkit_participants(context):
    """ See artifact description """
    data_list = []
    source_files = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('NoteStore.sqlite'):
            continue
        if not has_cloudkit_table(file_found):
            continue
        source_files.add(file_found)

        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute('SELECT Z_PK, ZIDENTIFIER, ZSERVERSHAREDATA '
                       'FROM ZICCLOUDSYNCINGOBJECT WHERE ZSERVERSHAREDATA IS NOT NULL')

        for row in cursor:
            z_pk, z_id, blob = row
            deserialized = nd.deserialize_plist(io.BytesIO(blob))

            share_items = [x for x in merged_records(deserialized) if isinstance(x, dict) and 'Participants' in x]

            for item in share_items:
                share_record_id = deep_get(item, ['RecordID', 'RecordName'])
                root_record_id = deep_get(item, ['RootRecordID', 'RecordName'])

                participants = as_list(item.get('Participants'))
                for p in participants:
                    p = as_dict(p)
                    if not p:
                        continue
                    ui = as_dict(p.get('UserIdentity'))
                    name_priv = deep_get(ui, ['NameComponents', 'NS.nameComponentsPrivate'], {})
                    name_priv = as_dict(name_priv)

                    data_list.append((
                        context.get_relative_path(file_found),
                        z_pk,
                        z_id,
                        share_record_id,
                        root_record_id,
                        p.get('ParticipantID', ''),
                        deep_get(ui, ['UserRecordID', 'RecordName']),
                        deep_get(ui, ['LookupInfo', 'EmailAddress']),
                        deep_get(ui, ['LookupInfo', 'PhoneNumber']),
                        p.get('Type', ''),
                        p.get('AcceptanceStatus', ''),
                        p.get('Permission', ''),
                        first_value(p, 'OriginalParticipantType', 'OriginalType'),
                        p.get('OriginalAcceptanceStatus', ''),
                        p.get('OriginalPermission', ''),
                        p.get('IsCurrentUser', ''),
                        p.get('InviterID', ''),
                        first_value({**p, **ui}, 'HasICloudAccount'),
                        first_value(p, 'mutableInvitationTokenStatus', 'InvitationTokenStatus'),
                        first_value(p, 'wantsNewInvitationToken', 'WantsNewInvitationToken'),
                        first_value(p, 'isAnonymousInvitedParticipant',
                                    'IsAnonymousInvitedParticipant'),
                        p.get('CreatedInProcess', ''),
                        p.get('AcceptedInProcess', ''),
                        name_priv.get('NS.namePrefix', ''),
                        name_priv.get('NS.givenName', ''),
                        name_priv.get('NS.middleName', ''),
                        name_priv.get('NS.familyName', ''),
                        name_priv.get('NS.nameSuffix', ''),
                        name_priv.get('NS.nickname', '')
                    ))
        db.close()

    data_headers = (
        'Source File', 'Source Z_PK', 'ZIDENTIFIER', 'Share Record ID', 'Root Record ID',
        'Participant ID', 'Participant User Record ID', 'Email Address',
        ('Phone Number', 'phonenumber'),
        'Participant Type', 'Acceptance Status', 'Permission', 'Original Participant Type',
        'Original Acceptance Status', 'Original Permission', 'Is Current User', 'Inviter ID',
        'Has iCloud Account', 'Invitation Token Status', 'Wants New Invitation Token',
        'Is Anonymous Invited Participant', 'Created In Process', 'Accepted In Process',
        'Name Prefix', 'First Name', 'Middle Name', 'Last Name', 'Name Suffix', 'Nickname'
    )
    return data_headers, data_list, '\n'.join(sorted(source_files))
