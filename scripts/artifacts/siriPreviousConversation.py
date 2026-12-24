"""Items of the conversation kept in Library/Assistant/PreviousConversation."""

__artifacts_v2__ = {
    'siriPreviousConversation': {
        'name': 'Siri - Previous Conversation',
        'description': ("Items of the conversation stored in Library/Assistant/PreviousConversation, one row per "
                 "item in stored order, with the item type, the ACE object class, the text for four item "
                 "classes, and the dialog identifier, snippet app and snippet location where stored."),
        'author': '@AlexisBrignoni, Claude', 'creation_date': '2026-12-01',
        'last_update_date': '2026-12-24', 'requirements': 'none', 'category': 'Device Activity',
        'notes': ("No public source documenting this file was found. Values are copied from the file "
                 "unchanged except for the derivations described below. In the text columns a stored value"
                 " that is not text is left blank, and Latitude and Longitude are filled only from "
                 "numbers. Each of the 11 sample_data images held one file with one conversation whose "
                 "items all sat at the first level; nested ChildNodes are read in stored order and "
                 "numbered like 1.1. Item Type and ACE Class are the item Type and the AceObject $class as"
                 " stored. Text depends on the class: for SpeechRecognized it is the first utterance "
                 "listed in recognition.utterances, built by taking, for each phrase, the interpretation "
                 "its interpretationIndices value names and joining the token text values with single "
                 "spaces. The token removeSpaceBefore, removeSpaceAfter and addSpaceAfter flags are not "
                 "applied, so spacing can differ from the text as displayed; removeSpaceAfter was true on "
                 "9 of 80 tokens in the sample_data images. The first utterance is not shown to be the one"
                 " Siri acted on, because the meaning of the utterance order is not established, so read "
                 "Other Utterances with Text. The utterance confidenceScore values are not reported; on "
                 "hickman_ios15 the highest was on the last of four utterances. Other Utterances lists the"
                 " rest in stored order, one per line. When utterances is missing the first interpretation"
                 " of each phrase is used, and an index outside the phrase's interpretations skips that "
                 "phrase and is written to the log; neither occurred in the sample_data images. For "
                 "SpeechPartialResult Text is the token text values joined with single spaces; a partial "
                 "result is not shown to be the final request, and 5 of the 11 sample_data images held "
                 "only a partial result. The originalText value matched text on all 18 tokens that held "
                 "it. For AssistantUtteranceView Text is text, or speakableText when text is absent or "
                 "empty; one item in the sample_data images held both keys, and both were empty, so the "
                 "two were not compared. For Snippet Text is the sash title. An item of any other class "
                 "gets a row with a blank Text even if it holds text, and this is not logged; the "
                 "sample_data images held only these four classes. Title is the SpeechRecognized title "
                 "value as stored; it is a short label, not the recognized text, on the 2 items that held "
                 "it. Snippet App is the sash applicationBundleIdentifier. The snippet location columns "
                 "come from the first referencedCommands entry of class RecordLocationActivity, and a "
                 "later one is not reported or logged. The sourceType of the entry that is read, and the "
                 "regionType and timezoneId of its location, are not reported, and whether that location "
                 "is the device or a place asked about is not established. Location Address joins street, "
                 "city, stateCode, postalCode and countryCode with commas, using subThoroughfare and "
                 "thoroughfare when street is empty, which did not occur in the sample_data images. Rows "
                 "with no location hold no latitude or longitude value. cardData is not decoded. Other "
                 "Utterances and Title are filled only for SpeechRecognized items, and Dialog Identifier, "
                 "Snippet App, Location Label, Latitude, Longitude and Location Address only for items "
                 "that hold those keys, so each can have no value on any row of an image. In the "
                 "sample_data images only AssistantUtteranceView items held dialogIdentifier and only the "
                 "one Snippet item held a sash or a location, and the location columns had no value on any"
                 " row in 10 of the 11 sample_data images. Language is the file LanguageCode and holds one"
                 " value on all rows from one file. No date or time of the conversation was found in the "
                 "11 sample_data files; cardData was not decoded. Token startTime, endTime and "
                 "silenceStartTime values are small numbers (0 to about 5,000 in the sample_data images), "
                 "not dates; their unit is not established and they are not reported. The Identifier, "
                 "RevisionIdentifier, AceCommandIdentifier, aceId, refId, sessionId, resultId and "
                 "responseViewId values, the confidence values, $group values, SynchronizedWithServer "
                 "(True in all 11 sample_data files) and the presentation flags are not reported either, "
                 "nor are other stored keys such as phoneSequence and audioAnalytics."),
        'paths': ('*/Library/Assistant/PreviousConversation',),
        'multiline_columns': ('Other Utterances',),
        'output_types': ['html', 'tsv', 'lava'], 'artifact_icon': 'message-circle',
        'sample_data': {
            'abe_ios16': 'iOS 16.5 | 2 rows',
            'cookbook_ios1751': 'iOS 17.5.1 | 1 row',
            'dexter_ios18': 'iOS 18.3.2 | 1 row',
            'falken_ios26': 'iOS 26.2.1 | 1 row',
            'felix23_ios16': 'iOS 16.5 | 2 rows',
            'hickman_ios14': 'iOS 14.3 | 1 row',
            'hickman_ios15': 'iOS 15.3.1 | 2 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 1 row',
            'iphone11_ios17': 'iOS 17.3 | 1 row',
            'otto_ios17': 'iOS 17.5.1 | 3 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 1 row',
        },
    },
}

import plistlib  # pylint: disable=wrong-import-position
from xml.parsers.expat import ExpatError  # pylint: disable=wrong-import-position

from scripts.ilapfuncs import artifact_processor, logfunc  # pylint: disable=wrong-import-position


def _text(value):
    return value if isinstance(value, str) else ''


def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    return value if isinstance(value, list) else []


def _join(tokens):
    return ' '.join(_text(_dict(token).get('text')) for token in _list(tokens)).strip()


def _utterances(recognition, warn):
    phrases = _list(recognition.get('phrases'))
    utterances = _list(recognition.get('utterances'))
    if not utterances:
        first = [_join(_dict(_list(_dict(p).get('interpretations'))[0]).get('tokens'))
                 for p in phrases if _list(_dict(p).get('interpretations'))]
        return [' '.join(t for t in first if t)]
    texts = []
    for utterance in utterances:
        words = []
        for position, index in enumerate(_list(_dict(utterance).get('interpretationIndices'))):
            interpretations = _list(_dict(phrases[position]).get('interpretations')) if position < len(phrases) else []
            if not isinstance(index, int) or not 0 <= index < len(interpretations):
                warn(f'interpretation index {index!r} out of range for phrase {position + 1}')
                continue
            words.append(_join(_dict(interpretations[index]).get('tokens')))
        texts.append(' '.join(w for w in words if w))
    return texts


def _location(ace):
    for command in _list(ace.get('referencedCommands')):
        command = _dict(command)
        if command.get('$class') == 'RecordLocationActivity':
            loc = _dict(command.get('location'))
            street = _text(loc.get('street')) or ' '.join(
                _text(loc.get(k)) for k in ('subThoroughfare', 'thoroughfare') if _text(loc.get(k)))
            parts = [street] + [_text(loc.get(k)) for k in ('city', 'stateCode', 'postalCode', 'countryCode')]
            address = ', '.join(part for part in parts if part)
            lat, lon = loc.get('latitude'), loc.get('longitude')
            number = (int, float)
            return (_text(loc.get('label')),
                    lat if isinstance(lat, number) and not isinstance(lat, bool) else None,
                    lon if isinstance(lon, number) and not isinstance(lon, bool) else None,
                    address)
    return '', None, None, ''


def _nodes(node, prefix=''):
    for number, child in enumerate(_list(_dict(node).get('ChildNodes')), 1):
        position = f'{prefix}{number}'
        yield position, _dict(child)
        yield from _nodes(child, position + '.')


@artifact_processor
def siriPreviousConversation(context):
    data_list = []
    sources = []
    for path in sorted(str(f) for f in context.get_files_found()):
        relative = context.get_relative_path(path)
        try:
            with open(path, 'rb') as handle:
                conversation = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException, ValueError, TypeError, OverflowError,
                ExpatError, AttributeError) as ex:
            logfunc(f'Siri previous conversation: could not read {relative}: {type(ex).__name__}')
            continue
        if not isinstance(conversation, dict):
            logfunc(f'Siri previous conversation: {relative} is not a dictionary')
            continue
        sources.append(path)
        language = _text(conversation.get('LanguageCode'))
        for position, node in _nodes(conversation.get('RootNode')):
            item = _dict(node.get('Item'))
            ace = _dict(item.get('AceObject'))
            ace_class = _text(ace.get('$class'))
            text, others, title = '', '', ''

            def warn(message, where=position, name=relative):
                logfunc(f'Siri previous conversation: {name} item {where}: {message}')

            if ace_class == 'SpeechRecognized':
                texts = _utterances(_dict(ace.get('recognition')), warn)
                text, others = (texts[0] if texts else ''), '\n'.join(texts[1:])
                title = _text(ace.get('title'))
            elif ace_class == 'SpeechPartialResult':
                text = _join(ace.get('tokens'))
            elif ace_class == 'AssistantUtteranceView':
                text = _text(ace.get('text')) or _text(ace.get('speakableText'))
            elif ace_class == 'Snippet':
                text = _text(_dict(ace.get('sash')).get('title'))
            app = _text(_dict(ace.get('sash')).get('applicationBundleIdentifier'))
            label, lat, lon, address = _location(ace)
            data_list.append((position, _text(item.get('Type')), ace_class, text, others, title,
                              _text(ace.get('dialogIdentifier')), app, label, lat, lon, address,
                              language))
    data_headers = ('Position', 'Item Type', 'ACE Class', 'Text', 'Other Utterances', 'Title',
                    'Dialog Identifier', 'Snippet App', 'Location Label', ('Latitude', 'latitude'),
                    ('Longitude', 'longitude'), 'Location Address', 'Language')
    return data_headers, data_list, '\n'.join(sources)
