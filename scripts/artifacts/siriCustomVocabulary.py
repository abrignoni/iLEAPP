"""Siri custom vocabulary files per app (Assistant/CustomVocabulary)."""

__artifacts_v2__ = {
    'siriCustomVocabulary': {
        'name': 'Siri - App Vocabulary',
        'description': 'Terms recorded for each app in the Siri custom vocabulary files '
                       'LatestVocabulary.plist and SentVocabulary.plist under '
                       'Library/Assistant/CustomVocabulary, one row per app, vocabulary type, term '
                       'and identifier. App Shortcut phrase items are not reported (see notes).',
        'author': '@AlexisBrignoni, Claude', 'creation_date': '2026-11-30',
        'last_update_date': '2026-11-30', 'requirements': 'none', 'category': 'Device Activity',
        'notes': 'The SiriKit INVocabulary API lets an app give Siri terms under a set of public '
                 'vocabulary types, defined in INVocabulary.h of the iOS 27.2 SDK '
                 '(Intents.framework/Headers/INVocabulary.h lines 14-64; the SDK has no public commit '
                 'to pin): for example ContactName is "The name of a contact as a person will say '
                 'it" (line 15) and ContactGroupName "The name of a group of contacts" (line 18). The '
                 'type names in these files match those types by name. setVocabularyStrings:ofType: '
                 'replaces all strings already set for a type (lines 71-75), and '
                 'removeAllVocabularyStrings removes the strings of every type the app registered '
                 '(lines 79-80). The header describes '
                 'replacement, not accumulation; whether the files keep earlier sets is not '
                 'established. The SDK headers do not describe these files or what writes them. '
                 'The app chooses the strings for each type, so a term is not always what the type '
                 'name says: in the sample_data images one app had terms that read as commands '
                 'under ContactNameType. VoiceCommandNameType and AutoShortcutNameType are not in '
                 'the public SDK enumeration, and how terms of those types reach the files is not '
                 'established. VoiceCommandNameType is reported as stored. AutoShortcutNameType '
                 'appears in a row only when an item does not have the skipped identifier form '
                 'below, which did not occur in the sample_data images. Vocabulary Identifier is '
                 'the item\'s vocabularyIdentifier, a property name from INSpeakable.h line 15; the header '
                 'does not define its format. It is reported as stored, and a missing value is '
                 'shown empty. What separates SentVocabulary.plist from LatestVocabulary.plist is '
                 'not established, so the two Yes/No columns only say which file held the term. '
                 'Rows are merged on app, vocabulary type, term and identifier; rows from '
                 'different account folders of one app are merged too, and no sample_data image '
                 'had more than one. Items whose identifier starts with a name followed by ## are '
                 'not reported, and the number skipped is written to the log. In the 22 '
                 'sample_data images all 4,750 such entries (an item in both files counts twice) '
                 'were in AutoShortcutNameType files; they are taken to be App Shortcut phrases '
                 'from that type name, which is not sourced. 5 images held only those files. No '
                 'date value was in any of the 173 files in the sample_data images. The '
                 'requiresUserIdentification value (False on every item that held it in the '
                 'sample_data images), the version value (1 on every file in the sample_data '
                 'images), the _siriID and thisGeneration values, whose meaning is not established, '
                 'and the folder names are not reported. App is the appBundleID in the file, which '
                 'matched the folder name on all 173 files in the sample_data images; when the file '
                 'has no appBundleID the folder name is used, which did not occur in the sample_data '
                 'images. On an image where one app gave one vocabulary type, or a term was in only '
                 'one of the two files, App, Vocabulary Type, In LatestVocabulary.plist and In '
                 'SentVocabulary.plist can each hold one value on all rows. Vocabulary Identifier '
                 'can be empty on all rows: it was empty on all 141 PhotoAlbumNameType rows in the '
                 'sample_data images.',
        'paths': ('*/Library/Assistant/CustomVocabulary/*Vocabulary.plist',),
        'output_types': ['html', 'tsv', 'lava'], 'artifact_icon': 'message-circle',
        'sample_data': {
            'abe_ios16': 'iOS 16.5 | 2 rows',
            'belkactf6_tar': 'iOS 16.3 | 1 row',
            'cookbook_ios1751': 'iOS 17.5.1 | 0 rows',
            'ctf2020_ios12': 'iOS 12.4 | 2 rows',
            'dexter_ios18': 'iOS 18.3.2 | 5 rows',
            'felix23_ios16': 'iOS 16.5 | 24 rows',
            'felix_ios17': 'iOS 17.6.1 | 0 rows',
            'fsfull002_ios17': 'iOS 17.1 | 5 rows',
            'hc_ios17_2': 'iOS 17.2.1 | 26 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
            'hc_ios26': 'iOS 26.5.2 | 0 rows',
            'hexordia_ios1651': 'iOS 16.5.1 | 1 row',
            'hickman_ios13': 'iOS 13.3.1 | 4 rows',
            'hickman_ios14': 'iOS 14.3 | 6 rows',
            'hickman_ios15': 'iOS 15.3.1 | 13 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 2 rows',
            'iphone11_ios17': 'iOS 17.3 | 44 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
            'jess_ios15': 'iOS 15.0.2 | 22 rows',
            'magnet_ios16': 'iOS 16.1.1 | 25 rows',
            'otto_ios17': 'iOS 17.5.1 | 10 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 2 rows',
        },
    },
}

import plistlib  # pylint: disable=wrong-import-position
import re  # pylint: disable=wrong-import-position
from xml.parsers.expat import ExpatError  # pylint: disable=wrong-import-position

from scripts.ilapfuncs import artifact_processor, logfunc  # pylint: disable=wrong-import-position

_FILE = re.compile(r'/CustomVocabulary/([^/]+)/[^/]+/([^/]+)/(Latest|Sent)Vocabulary\.plist$')
_APP_SHORTCUT = re.compile(r'^[A-Za-z0-9_.]+##')


def _text(value):
    return value if isinstance(value, str) else ''


@artifact_processor
def siriCustomVocabulary(context):
    rows = {}
    sources = []
    skipped = 0
    for path in sorted(str(f) for f in context.get_files_found()):
        match = _FILE.search(path.replace('\\', '/'))
        if not match:
            continue
        folder_app, folder_type, kind = match.groups()
        try:
            with open(path, 'rb') as handle:
                data = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException, ValueError, TypeError, OverflowError,
                ExpatError, AttributeError) as ex:
            logfunc(f'Siri vocabulary: could not read {context.get_relative_path(path)}: '
                    f'{type(ex).__name__}')
            continue
        if not isinstance(data, dict):
            logfunc(f'Siri vocabulary: {context.get_relative_path(path)} is not a dictionary')
            continue
        sources.append(path)
        app = _text(data.get('appBundleID')) or folder_app
        vocab_type = _text(data.get('intentSlot')) or folder_type
        items = data.get('vocabularyItems')
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            term = _text(item.get('string'))
            identifier = _text(item.get('vocabularyIdentifier'))
            if _APP_SHORTCUT.match(identifier):
                skipped += 1
                continue
            row = rows.setdefault((app, vocab_type, term, identifier), {'Latest': 'No', 'Sent': 'No'})
            row[kind] = 'Yes'
    if skipped:
        logfunc(f'Siri vocabulary: {skipped} App Shortcut phrase items not reported')
    data_list = [(app, vocab_type, term, identifier, flags['Latest'], flags['Sent'])
                 for (app, vocab_type, term, identifier), flags in sorted(rows.items())]
    data_headers = ('App', 'Vocabulary Type', 'Term', 'Vocabulary Identifier',
                    'In LatestVocabulary.plist', 'In SentVocabulary.plist')
    return data_headers, data_list, '\n'.join(sources)
