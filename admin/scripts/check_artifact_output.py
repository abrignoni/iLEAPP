#!/usr/bin/env python3
"""Checks a generated report for column-level defects that only the output reveals.

The other checkers in this directory read artifact source. These findings cannot be seen
there: whether a column is populated, whether it varies, and whether one column is a copy
of another are properties of a run against real data.

Every finding here has shipped in a merged artifact at least once:

  empty-column       a column with no value on any row. Either the query never fills it or
                     the field is not what it was taken for.
  constant-column    one distinct value across every row. Sometimes the data is uniform,
                     and sometimes a derivation never ran.
  identical-columns  two columns holding the same value on every row, where the values
                     vary. A derived column that equals its input is a no-op: the classic
                     case is a basename split on the wrong path separator.
  sparse-lead        the first column is a timestamp that is empty on most rows, so the
                     table leads with a blank and sorts on nothing.
  source-column      a Source File, Source Path, Source Folder or Source Database column
                     that another column already separates: every value of the other column
                     sits beside one source, every source beside one value, and every source
                     holds at least two rows. The report's located-at line and the LAVA
                     source_path already name every file read, so the column repeats what the
                     other one says. A match on one image can be a coincidence, so read the
                     artifact before removing anything.

A finding is NOT reported when the artifact's own notes address that finding: a sentence
naming the column (or, for identical-columns, both columns) and saying what this check
would otherwise say about it. That is the documented way to keep a uniform column: write
in the notes that it was uniform and why it still earns its place.

The key is the finding, not the column. A column named for an unrelated reason no longer
silences a real defect: a note explaining that ps_thread.txt puts %CPU in its 4th column
does not certify that the %CPU column of ps.txt is uniform. The column name also has to
appear as a word, so "timezone" and "timestamp" no longer silence a column named TIME.
A one-word header must appear as the header spells it, because most one-word headers are
ordinary words: "a name not applied" no longer silences a column named Name, while
"Name held an empty string" does. A header written in lower case also matches with a
capital first letter, for the start of a sentence. Headers of several words match in any
case.

Scaling is checked separately with --compare, which takes the report of the same profile
run against a tree holding the same container twice plus a second tenant. Per artifact:

  exactly 2x   correct
  1x           a second tenant's rows are being dropped or merged
  3x           the duplicate storage views are not collapsing
  more than 2x a decoy or foreign container is leaking in

Usage:
  check_artifact_output.py REPORT_DIR [--compare MULTI_REPORT_DIR] [--strict]

REPORT_DIR is a report folder, the one holding "_TSV Exports". Exits 0 unless --strict.
"""

import argparse
import ast
import collections
import csv
import glob
import os
import re
import sys

MIN_ROWS_FOR_CONSTANT = 3
SPARSE_LEAD_FRACTION = 0.5
# Columns that are bookkeeping rather than findings.
IGNORED = {'source file', 'source files', 'source path', 'source paths'}
# A column that names the file a row came from. A bare "Source" is left out: it is often a
# data field (the app or sensor a record came from), not bookkeeping.
SOURCE_COLUMN = re.compile(r'^source\s*(?:file|path|folder|db|database)s?$', re.I)
# A header often carries a qualifier the prose does not repeat, so a note saying
# "Disappearing TTL was empty" should silence a column headed "Disappearing TTL (as stored)".
QUALIFIER = re.compile(r'\s*\((?:as stored|seconds|utc|local)[^)]*\)\s*$', re.I)


# A finding is silenced only by prose that addresses that finding. Each vocabulary is the
# way the notes in this repo already describe its defect; an unlisted phrasing reports the
# finding rather than hiding it, which is the safe direction for a check like this.
SHAPES = {
    'empty-column': re.compile(
        r'empt|blank|no value|without a value|not populated|unpopulated|unset|'
        r'never (?:filled|set|populated|written)|absent|not recorded|not present|'
        r'no data|nothing|null|(?:carries|carried|holds|held|has|had) no', re.I),
    'constant-column': re.compile(
        r'constant|uniform|one value|single value|same value|one distinct|only value|'
        r'did not vary|does not vary|never varies|unchanged|invariant|'
        r'(?:on|across|for) (?:all|every)\s+[\d,]*\s*rows?|every row|all rows', re.I),
    'identical-columns': re.compile(
        r'identical|the same|same as|duplicat|copy of|copies|mirror|equal|matches', re.I),
    'source-column': re.compile(
        r'identif|which (?:file|database|store|copy|profile|account)|more than one|'
        r'second (?:copy|user|profile|account|database|file|store)|'
        r'per (?:user|profile|account|copy|file|database|store)|separat|distinguish|apart|'
        r'not unique|coinciden', re.I),
}

# Split on sentence enders and on a newline, so one bullet cannot borrow its neighbour's
# vocabulary. A finding needs its column and its vocabulary in the SAME sentence. A colon
# is not an ender: "these are blank: A, B and C" is one statement about A, B and C.
SENTENCE = re.compile(r'(?<=[.;!?])\s+|\n+')


def column_pattern(column):
    """A whole-word matcher for a column name, tolerating a plural or possessive.

    "Timestamp" matches "Timestamps" because that is the same column being described.
    It does not match "zitunessubtitle" or "timezone", which name something else.

    A one-word header is matched as the header spells it, so the column Name is not
    named by "a name not applied" and the column Value is not named by "no value". A
    lower-case header also matches with its first letter capitalised. A header of
    several words is matched in any case, since prose rarely repeats one by accident.
    """
    bare = QUALIFIER.sub('', column).strip()
    if not bare:
        return None
    suffix = r"(?:'s|\u2019s|es|s)?(?![0-9A-Za-z])"
    if re.search(r'\s', bare):
        return re.compile(r"(?<![0-9A-Za-z])" + re.escape(bare) + suffix, re.I)
    spellings = [bare]
    if bare[0].islower():
        spellings.append(bare[0].upper() + bare[1:])
    alternatives = '|'.join(re.escape(spelling) for spelling in spellings)
    return re.compile(r"(?<![0-9A-Za-z])(?:" + alternatives + r")" + suffix)


def named_in(notes, *columns):
    """Whether the notes name every one of these columns as a word, qualifier or not."""
    for column in columns:
        pattern = column_pattern(column)
        if pattern is None or not pattern.search(notes):
            return False
    return True


def documented(notes, kind, *columns):
    """Whether some sentence names every column AND says what this finding would say."""
    shape = SHAPES.get(kind)
    if shape is None:
        return False
    patterns = [column_pattern(c) for c in columns]
    if any(p is None for p in patterns):
        return False
    for sentence in SENTENCE.split(notes):
        if all(p.search(sentence) for p in patterns) and shape.search(sentence):
            return True
    return False


# A sparse lead is answered only by a sentence whose subject is the lead column and which says
# it is filled on part of the rows: "Time is filled only on rows that carry a time", "When was
# set on 4 of 13 rows", "When is empty on most rows". Prose that names the lead for another
# reason (what the time means, its zone, how it compares with another column) does not count,
# and neither does a count that covers every row.
_SPARSE_VERB = r'(?:filled|set|present|recorded|written|populated)'
_SPARSE_TAIL = r'(?:on\s+(?:the\s+|those\s+)?(?:rows|entries|records)|when|where|if|for\s+(?:rows|entries|records))\b'
_SPARSE_SAYS = re.compile(
    r'\s+(?:is|was|are|were)\s+(?:'
    r'(?:only\s+' + _SPARSE_VERB + r'|' + _SPARSE_VERB + r'\s+only)\s+' + _SPARSE_TAIL + r'|'
    r'(?:empty|blank|missing|unset)\s+on\s+(?:most|many|some|the\s+other|other)\s+rows\b|'
    r'' + _SPARSE_VERB + r'\s+on\s+(?:only\s+)?(?P<part>[\d,]+)\s+of\s+(?P<whole>[\d,]+)\s+rows\b)', re.I)


def sparse_lead_documented(notes, lead):
    """Whether a sentence says the lead column itself is filled on only part of the rows."""
    pattern = column_pattern(lead)
    if pattern is None:
        return False
    for sentence in SENTENCE.split(notes):
        for named in pattern.finditer(sentence):
            says = _SPARSE_SAYS.match(sentence, named.end())
            if not says:
                continue
            if says.group('part') is not None:
                part, whole = (int(says.group(g).replace(',', '')) for g in ('part', 'whole'))
                if not part < whole:
                    continue
            return True
    return False


def artifact_notes(repo_root):
    """{artifact name: notes} for every statically readable artifact in the repo."""
    notes = {}
    pattern = os.path.join(repo_root, 'scripts', 'artifacts', '*.py')
    for path in sorted(glob.glob(pattern)):
        try:
            tree = ast.parse(open(path, encoding='utf-8', errors='replace').read())
        except SyntaxError:
            continue
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            if getattr(node.targets[0], 'id', '') != '__artifacts_v2__':
                continue
            try:
                block = ast.literal_eval(node.value)
            except ValueError:
                continue
            for entry in block.values():
                if isinstance(entry, dict) and entry.get('name'):
                    notes[entry['name']] = entry.get('notes', '') or ''
    return notes


def allow_oversized_fields():
    """Accept cells over csv's 128KB default; a rendered message body exceeds it.

    sys.maxsize overflows the C long on some platforms, so halve until accepted.
    """
    limit = sys.maxsize
    while True:
        try:
            csv.field_size_limit(limit)
            return
        except OverflowError:
            limit //= 2


allow_oversized_fields()


def read_table(path):
    """(column names, rows) for one tab separated export."""
    with open(path, encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        rows = list(reader)
    columns = [c for c in (reader.fieldnames or []) if c]
    return columns, rows


def looks_like_a_time(values):
    """Whether a column's values look like rendered timestamps."""
    for value in values:
        if value and value[:4].isdigit() and '-' in value[:10]:
            return True
    return False


def separates(values, files):
    """Whether a column pairs one to one with the files: one value per file, one file per value.

    A blank value does not identify anything, and a rendered time that happens to differ
    per file is a property of that image rather than a name for the file, so neither counts.
    """
    if any(v == '' for v in values) or looks_like_a_time(values):
        return False
    file_of, value_of = {}, {}
    for value, name in zip(values, files):
        if file_of.setdefault(value, name) != name or value_of.setdefault(name, value) != value:
            return False
    return True


def source_column_findings(columns, series, notes):
    """The source-column findings for one artifact's export."""
    findings = []
    total = len(next(iter(series.values()), []))
    for source in columns:
        if not SOURCE_COLUMN.match(QUALIFIER.sub('', source).strip()):
            continue
        files = series[source]
        per_file = collections.Counter(files)
        # Two files at least, each on two rows at least: a value that holds across the
        # rows of every file is evidence, one that pairs with a single row is not.
        if len(set(files) - {''}) < 2 or min(per_file.values()) < 2:
            continue
        separating = [other for other in columns
                      if other != source and separates(series[other], files)]
        if not separating:
            continue
        if any(documented(notes, 'source-column', source, other) for other in separating):
            continue
        names = ', '.join(repr(other) for other in separating[:3])
        message = (f'{source!r} names {len(set(files))} files on {total} rows, and {names} '
                   f'already separate{"s" if len(separating) == 1 else ""} them one to one')
        if any(named_in(notes, source, other) for other in separating):
            message += ' (the notes name it, but not as this finding)'
        findings.append(('source-column', message))
    return findings


def check_table(columns, rows, notes):
    """The findings for one artifact's export."""
    findings = []
    if not rows:
        return findings
    total = len(rows)

    series = {c: [(r.get(c) or '') for r in rows] for c in columns}

    def record(kind, message, *involved):
        """Keep a finding unless the notes address it; say so when only the name is there."""
        if documented(notes, kind, *involved):
            return
        if kind == 'sparse-lead' and sparse_lead_documented(notes, *involved):
            return
        if named_in(notes, *involved):
            message += ' (the notes name it, but not as this finding)'
        findings.append((kind, message))

    for column in columns:
        if column.lower() in IGNORED:
            continue
        values = series[column]
        filled = sum(1 for v in values if v != '')
        distinct = len(set(values))
        if filled == 0:
            record('empty-column',
                   f'{column!r} has no value on any of {total} rows', column)
        elif distinct == 1 and total >= MIN_ROWS_FOR_CONSTANT:
            record('constant-column',
                   f'{column!r} holds one value on all {total} rows: {values[0][:40]!r}',
                   column)

    for index, first in enumerate(columns):
        if first.lower() in IGNORED:
            continue
        for second in columns[index + 1:]:
            if second.lower() in IGNORED:
                continue
            left, right = series[first], series[second]
            if left == right and len(set(left)) > 1 and any(v != '' for v in left):
                record('identical-columns',
                       f'{first!r} and {second!r} are identical on all {total} rows',
                       first, second)

    findings.extend(source_column_findings(columns, series, notes))

    lead = columns[0] if columns else ''
    if lead and lead.lower() not in IGNORED:
        values = series[lead]
        filled = sum(1 for v in values if v != '')
        if looks_like_a_time(values) and 0 < filled < total * SPARSE_LEAD_FRACTION:
            record('sparse-lead', f'{lead!r} leads the table and is filled on {filled} of {total} rows', lead)
    return findings


def counts(report_dir):
    """{artifact name: row count} for a report folder."""
    result = {}
    for path in sorted(glob.glob(os.path.join(report_dir, '_TSV Exports', '*.tsv'))):
        _, rows = read_table(path)
        result[os.path.basename(path)[:-4]] = len(rows)
    return result


def check_scaling(single, multi):
    """The scaling findings between a one container and a multi container run."""
    findings = []
    for name, one in sorted(single.items()):
        many = multi.get(name, 0)
        if not one:
            continue
        if many == one * 2:
            continue
        if many == one:
            findings.append((name, 'scaling-1x',
                             f'{one} then {many}: a second tenant is dropped or merged'))
        elif many == one * 3:
            findings.append((name, 'scaling-3x',
                             f'{one} then {many}: duplicate storage views are not collapsing'))
        elif many > one * 2:
            findings.append((name, 'scaling-high',
                             f'{one} then {many}: a foreign container may be leaking in'))
        else:
            findings.append((name, 'scaling-other', f'{one} then {many}: not exactly double'))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('report', help='report folder holding "_TSV Exports"')
    parser.add_argument('--compare', help='report folder for the multi container run')
    parser.add_argument('--strict', action='store_true', help='exit 1 when anything is found')
    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    notes = artifact_notes(repo_root)

    exports = sorted(glob.glob(os.path.join(args.report, '_TSV Exports', '*.tsv')))
    if not exports:
        print(f'No "_TSV Exports" found under {args.report}', file=sys.stderr)
        return 2

    total_findings = 0
    checked = 0
    for path in exports:
        name = os.path.basename(path)[:-4]
        columns, rows = read_table(path)
        if not rows:
            continue
        checked += 1
        findings = check_table(columns, rows, notes.get(name, ''))
        if findings:
            print(f'\n{name}  ({len(rows)} rows)')
            for kind, message in findings:
                print(f'   {kind:<18} {message}')
            total_findings += len(findings)

    if args.compare:
        scaling = check_scaling(counts(args.report), counts(args.compare))
        if scaling:
            print('\nScaling against the multi container run')
            for name, kind, message in scaling:
                print(f'   {kind:<18} {name}: {message}')
            total_findings += len(scaling)
        else:
            print('\nScaling against the multi container run: every artifact exactly doubled.')

    print(f'\nChecked {checked} artifact export(s): '
          f'{total_findings or "nothing"} to look at.')
    if total_findings:
        print('A finding whose artifact notes already say what it says is not reported, so '
              'the documented way to keep a uniform column is a sentence in the notes that '
              'names the column and states it was uniform.')
    return 1 if (args.strict and total_findings) else 0


if __name__ == '__main__':
    sys.exit(main())
