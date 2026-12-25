""" Emoji keyboard preferences: com.apple.EmojiPreferences.plist """
__artifacts_v2__ = {
    "emojiRecents": {
        "name": "Emoji Recents and Usage",
        "description": ("One row per emoji named in the recents list or the usage history of "
                 "com.apple.EmojiPreferences.plist, with its position in the recents list and the sequence"
                 " numbers the usage history holds for it: how many, the lowest, the highest and the list "
                 "itself."),
        "author": "@ayobamiseun, Claude",
        "creation_date": "2026-10-10",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("None of the 26 sample_data files holds a timestamp value. EMFRecentsKey is a list of "
                 "emoji strings and Recents Rank is the 1-based position in it, as stored. The list is not"
                 " ordered by Highest Sequence Number: on 11 of the 20 sample_data images that hold a "
                 "recents list the list order differs from the order of Highest Sequence Number, highest "
                 "first, and on 8 of those 11 rank 1 is not the emoji with the highest sequence number, so"
                 " rank 1 is not established as the most recently used emoji. EMFUsageHistoryKey maps an "
                 "emoji to a list of integers and EMFRecentSequenceNumberKey holds one integer; on those "
                 "20 images (iOS 12.4 to 26.5.2) the integers across all lists were distinct, ran from 0 "
                 "to one below the sequence number, and each list was ascending. Sequence Numbers is that "
                 "list in its stored order. Sequence Numbers Recorded is its length, and Lowest and "
                 "Highest Sequence Number are its lowest and highest values, all three computed here. In "
                 "the EmojiFoundation code of iOS 18.2, as decompiled by a third party, an emoji reported "
                 "as used while the device is not locked adds the next number of one counter to its list, "
                 "if the text reads as exactly one emoji "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L1715-L1931)."
                 " Of two numbers added that way the higher one was added later, across emoji as well as "
                 "within one list. That code also has a migration step that copies in lists with the "
                 "numbers they already hold, and gives an emoji that comes with no list the next number "
                 "without a reported use "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L1170-L1317)."
                 " Whether any number reported here came from that step is not established. In the same "
                 "code the recents list has a limit of 30 emoji "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L91),"
                 " and a used emoji is placed in it by a score that adds up its numbers and favours the "
                 "higher ones "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L1743-L1903,"
                 " score computed at "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L1443-L1530)."
                 " That code also has a reset that clears the history "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L788-L800)"
                 " and a step that, once the counter passes 1000, keeps the newest 500 numbers and "
                 "renumbers them from 0 "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L980-L1057),"
                 " so the history may not go back to the first use. Whether one emoji typed by a person "
                 "can add two numbers is not established, so the length is not established as a number of "
                 "uses: 114 of the 122 lists that hold exactly two numbers hold two consecutive numbers. "
                 "The recents list held 30 entries on the two images whose usage history names more emoji "
                 "than the list does (abe_ios16, otto_ios17) and fewer than 30 on the other 18; an emoji "
                 "in the history and not in the list has an empty Recents Rank. On the 6 images recorded "
                 "with 0 rows the file is present and holds neither key. Suggested in issue #1876."),
        "paths": ('*/mobile/Library/Preferences/com.apple.EmojiPreferences.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "smile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 4 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 1 rows",
            "abe_ios16": "iOS 16.5 | 48 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 14 rows",
            "fsfull002_ios17": "iOS 17.1 | 9 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 3 rows",
            "hc_ios17_2": "iOS 17.2.1 | 12 rows",
            "iphone11_ios17": "iOS 17.3 | 7 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 rows",
            "otto_ios17": "iOS 17.5.1 | 59 rows",
            "felix_ios17": "iOS 17.6.1 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 4 rows",
            "dexter_ios18": "iOS 18.3.2 | 4 rows",
            "iphone12_ios18": "iOS 18.7 | 10 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 11 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 8 rows",
        },
    },
    "emojiPreferenceKeys": {
        "name": "Emoji Preferences",
        "description": "The keys of com.apple.EmojiPreferences.plist other than the recents list "
                       "and usage history, flattened to one row per stored value with its key "
                       "path, rendered as text.",
        "author": "@ayobamiseun, Claude",
        "creation_date": "2026-10-10",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("The recents list and usage history are reported by Emoji Recents and Usage and left out "
                 "here. Nested dictionaries are flattened as parent.key and lists as parent[index], so "
                 "each emoji under EMFSkinToneBaseKeyPreferences is one row. A top-level key whose own "
                 "name contains dots (com.apple.stickerkit.onboarding.shown) is shown whole and is not a "
                 "nested path. Values are rendered as text: booleans as True or False, binary data as hex."
                 " On the 26 sample_data images the key paths reported were DidMigrateToEMF (26 images) "
                 "and com.apple.stickerkit.onboarding.shown (1) at the top level, and under EMFDefaultsKey"
                 " (present on all 26, empty on 2): EMFRecentSequenceNumberKey (24), "
                 "EMFPreviouslyUsedCategoryKey (16), EMFViewedInCategoryKey (16), "
                 "EMFSkinToneBaseKeyPreferences (12), EMFDidDisplaySkinToneHelpKey (9) and "
                 "EMFTypingNamesKey (2). Any other key that holds a value is reported the same way; a key "
                 "that holds an empty dictionary or list gives no row. In the EmojiFoundation code of iOS "
                 "18.2, as decompiled by a third party, EMFRecentSequenceNumberKey is the counter behind "
                 "the usage history and EMFSkinToneBaseKeyPreferences maps a base emoji to the variant "
                 "last used "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/EmojiFoundation.framework/EMFEmojiPreferences.m#L1743-L1903)."
                 " What the other keys record is not established. Suggested in issue #1876."),
        "paths": ('*/mobile/Library/Preferences/com.apple.EmojiPreferences.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "smile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "jess_ios15": "iOS 15.0.2 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 5 rows",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
            "belkactf6_tar": "iOS 16.3 | 4 rows",
            "abe_ios16": "iOS 16.5 | 28 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 10 rows",
            "fsfull002_ios17": "iOS 17.1 | 6 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 9 rows",
            "iphone11_ios17": "iOS 17.3 | 8 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 15 rows",
            "felix_ios17": "iOS 17.6.1 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 11 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 9 rows",
            "dexter_ios18": "iOS 18.3.2 | 8 rows",
            "iphone12_ios18": "iOS 18.7 | 7 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 rows",
            "falken_ios26": "iOS 26.2.1 | 8 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 1 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 8 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_plist_file_content, logfunc

_DEFAULTS_KEY = 'EMFDefaultsKey'
_RECENTS_KEY = 'EMFRecentsKey'
_USAGE_HISTORY_KEY = 'EMFUsageHistoryKey'


def _defaults(plist):
    defaults = plist.get(_DEFAULTS_KEY) if isinstance(plist, dict) else None
    return defaults if isinstance(defaults, dict) else {}


def _recents(defaults):
    recents = defaults.get(_RECENTS_KEY)
    return [str(emoji) for emoji in recents] if isinstance(recents, list) else []


def _usage_history(defaults):
    history = defaults.get(_USAGE_HISTORY_KEY)
    if not isinstance(history, dict):
        return {}
    return {str(emoji): [n for n in uses if isinstance(n, int)] if isinstance(uses, list) else []
            for emoji, uses in history.items()}


def _flatten(value, key_path, rows):
    if isinstance(value, dict):
        for key in sorted(value, key=str):
            _flatten(value[key], f'{key_path}.{key}' if key_path else str(key), rows)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _flatten(item, f'{key_path}[{index}]', rows)
    elif isinstance(value, bytes):
        rows.append((key_path, value.hex()))
    else:
        rows.append((key_path, str(value)))


@artifact_processor
def emojiRecents(context):
    """ See artifact description """
    source_path = get_file_path(context.get_files_found(), 'com.apple.EmojiPreferences.plist')
    data_headers = ('Recents Rank', 'Emoji', 'Sequence Numbers Recorded', 'Lowest Sequence Number',
                    'Highest Sequence Number', 'Sequence Numbers')
    data_list = []
    if not source_path:
        return data_headers, data_list, ''

    defaults = _defaults(get_plist_file_content(source_path))
    recents = _recents(defaults)
    history = _usage_history(defaults)
    if not recents and not history:
        logfunc(f'{source_path} holds no {_RECENTS_KEY} list or {_USAGE_HISTORY_KEY} dictionary')

    ranks = {}
    for position, emoji in enumerate(recents, start=1):
        ranks.setdefault(emoji, position)
    ordered = list(dict.fromkeys(recents)) + sorted(set(history) - set(recents))
    for emoji in ordered:
        uses = history.get(emoji, [])
        data_list.append((
            ranks.get(emoji, ''),
            emoji,
            len(uses) if emoji in history else '',
            min(uses) if uses else '',
            max(uses) if uses else '',
            ', '.join(map(str, uses)),
        ))
    return data_headers, data_list, source_path


@artifact_processor
def emojiPreferenceKeys(context):
    """ See artifact description """
    source_path = get_file_path(context.get_files_found(), 'com.apple.EmojiPreferences.plist')
    data_headers = ('Key', 'Value')
    data_list = []
    if not source_path:
        return data_headers, data_list, ''

    plist = get_plist_file_content(source_path)
    if not isinstance(plist, dict):
        logfunc(f'{source_path} did not read as a plist dictionary')
        return data_headers, data_list, source_path
    remaining = {}
    for key, value in plist.items():
        if key == _DEFAULTS_KEY and isinstance(value, dict):
            value = {k: v for k, v in value.items() if k not in (_RECENTS_KEY, _USAGE_HISTORY_KEY)}
        remaining[key] = value

    _flatten(remaining, '', data_list)
    return data_headers, data_list, source_path
