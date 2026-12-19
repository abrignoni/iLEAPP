---
name: leapp-new-artifact
description: Write, rework, review or audit a LEAPP artifact module. Use when adding support for an app or data source in iLEAPP, ALEAPP, RLEAPP, VLEAPP or DLEAPP, when asked to "add an artifact" or "parse <app>", when a module needs new output types, media or a conversation view, and equally when fixing, validating or checking the forensic value of a module that already exists, including one already merged.
---

<!-- SHARED SKILL. Canonical copy lives in leapps-org/leapps-parity under skills/.
     Do not edit in place; edit the canonical copy and re-run the sync script. -->

# Writing a LEAPP artifact module

`admin/docs/artifact_info_block.md` in the iLEAPP repo is the authority on every field of
the `__artifacts_v2__` block. Read it first. This skill is the order of operations around it.

## 1. Find the data before writing any code

Locate the app's files in a real extraction and confirm what is actually there. Do not start
from the app's documentation or from another tool's output.

**Inventory the stores by content, not by file name.** The commonest Android SQLite files
have no extension at all, so a scan keyed on `.db`/`.sqlite` misses them. Read the first
sixteen bytes of every candidate and test for `SQLite format 3\x00`. The same test works in
reverse: a file named `.db` need not be SQLite. Do this before writing any inventory down,
because an early inventory becomes the summary you hand over.

Open the database read-only and dump the **full `.schema`**, not just `PRAGMA table_info`.
SQLite keeps the original `CREATE TABLE` text including the developers' own inline comments,
and a `CHECK (x IN (...))` constraint is an enum definition for free. Note which tables carry
timestamps, which carry identifiers, and which are empty in your sample. An empty table in
one image is not evidence the feature is unused.

**Read the file twice, with and without its write-ahead log**, and compare. `file:db?mode=ro`
applies the log; `file:db?immutable=1` ignores it. Compare **primary keys, not row counts**:
a table can hold the same number of rows in both reads with different rows in them. If they
differ the sidecars are load-bearing and must be in your `paths` glob.

## 2. Decide what is worth reporting

**The `leapp-artifact-value` rule is the bar. Read it before deciding anything here.** This
section is only the order of operations for clearing that bar with the extraction open.

1. **Enumerate every store in the extraction, across all file types**, not just the ones
   that enumerate themselves. Inventory by extension with sizes alongside the magic-byte
   scan from step 1, so a format class you have not considered is visible.
2. **List every table with its row count and its full schema.** Both, because the ranking
   that matters is what the columns promise and the counts rank it backwards.
3. **Sort the candidates by what a row would let an examiner do**, then draw the line.
4. **Write down which side each table fell on, the excluded ones included**, in the notes
   and in the PR body. Nothing else in the diff records that a table was considered, so an
   omission and a reasoned exclusion are indistinguishable without it.
5. Turn every zero-row table you kept into a checked absence in `sample_data`.
6. **After the corpus run, before the PR, read the rows and name the question.** For each
   artifact, and for each table or column added to an existing one, write the examiner
   question it helps answer. If rows were produced and none answers one, drop it; accuracy
   checks will not catch it. With no rows on
   any image, name the question from the schema or source and keep the checked absence from
   step 5; a collector that returns no rows by design is judged by what its consumers show.
7. **When reviewing someone else's PR, the verdict names the question and the row.** Write
   one line per artifact: the question a row answers and the public image or `sample_data`
   entry with a row that answers it, or "seen on a private sample" when the only row is on
   one (no device, counts or values), or, when no image has rows, the checked absence step 6
   asks for. Without that line the PR is not ready.
8. **A review checks four things, every time**, and the verdict says where each stands:
   - **Usefulness**: the question-and-row line above.
   - **House style**: the module reads like the recent merged modules in the same core. That means
     `@artifact_processor`, the headers and rows it returns, `logfunc` instead of `print`,
     `context.get_relative_path`, the house error tuple in place of a broad `except`, and
     the column order and naming in step 4.
   - **Helper reuse**: for each function the diff adds, look for one that already does the job in
     `admin/docs/generated/helper_functions_index.md`, `scripts/` and the vendored readers. Ask
     for it to be replaced when one exists.
   - **Bloat**: what the module adds has to be in proportion to what an examiner gets from it.
     Ask for these to be cut:
     - columns that repeat a value the report already gives, or that hold one value and are not
       clear evidence (the column rule under "List the columns the artifact leaves unread" in
       step 5 decides; a constant that keeps rows apart stays);
     - Source File paths the report already gives;
     - an artifact that repeats another one;
     - dead code;
     - wrappers around one call;
     - guards for input only someone building it on purpose would produce (keep a guard that
       stops one damaged or truncated record, from a broken database or a partial
       extraction, from ending the artifact);
     - notes that retell the code.

     A long run of review rounds is a warning sign. When each round adds handling for a
     narrower case, judge the findings against the merge bar instead of letting the module
     grow.

## 3. Check the siblings first

Grep the other cores for the same app name and bundle or package identifier. If a copy
exists, read it. You may be fixing a known problem, or inheriting one. See the
`leapp-cross-core` rule.

## 4. Write the module

One file under `scripts/artifacts/`. The key in `__artifacts_v2__` must exactly match the
processing function's name, or the loader will not associate them.

Get these right, because they are the ones most often wrong:

- **`paths`** is `fnmatch`, not glob. `*` crosses `/`. Matching is case-sensitive off
  Windows, except on the NTFS, ReFS, exFAT and FAT volumes of a raw image. See the `leapp-artifact-paths` rule and validate before committing.
- **`author`** is unversioned: `@YourHandle`, or `@YourHandle, Claude` if an agent helped.
- **`category`** comes from the agreed list in `admin/data/artifact_categories.json`. The GUI
  category picker, the report sidebar and the LAVA manifest all group by it, so a new name
  becomes a new group of one. Use the category whose purpose fits (iLEAPP, ALEAPP), the
  provider (RLEAPP), the make (VLEAPP), or in DLEAPP the platform-prefixed one for system
  artifacts and the shared one for apps. When none fits, add the category to the list in the
  same PR and say why in the PR body. The New Category Alert workflow comments on any PR whose
  category is not on the list, and it does not fail the build.
- **`description` and `notes`** are examiner-facing and reach the report and the LAVA
  manifest. Say only what the data proves. See the `leapp-claims` rule.
- **`output_types`**: `"standard"` for the usual fan-out, `"all"` to add KML when the
  artifact has coordinates, `"lava_only"` for a producer another module reads.
- **`platforms`** (DLEAPP, required): a tuple of the operating systems the artifact's
  files come from, from `"Windows"`, `"macOS"` and `"Linux"`, or `("Device",)` alone for a
  store read from the firmware of a TV, camera, doorbell or similar. The category decides
  when it names a system. Otherwise the docstring and notes decide when they say where the
  application keeps the files. Otherwise the paths decide, and a glob with no system root
  (`*/.bash_history`, `*.pst`) gets all three. It says where the files are found, not where
  you tested: `sample_data` records that. Put it right after `category`. DLEAPP's
  `admin/test/scripts/test_artifact_platforms.py` fails any block without a valid value,
  and leapps.org/artifacts filters DLEAPP by it. The other cores do not use the key.
- **Column order**: most relevant event timestamp first, any other timestamps immediately
  after, then identifiers, then descriptive fields.
- **Name what separates the stores, not the path.** When rows can come from more than one
  store, give the thing that tells them apart its own column: the user, profile, account or
  app. The report's located-at line and the LAVA manifest already list every file read, so a
  full Source File path on every row repeats them and buries the useful part. Keep a source
  column only when nothing else on the row tells the stores apart, and then keep the part of
  the path that does (the user or profile folder, for example). Passing
  `check_source_file_column.py` does not mean the column is needed.
- **Never write to evidence.** Use `open_sqlite_db_readonly()`, and
  `attach_sqlite_db_readonly()` if you attach. See the `leapp-evidence-readonly` rule.
- **Use the helpers that already exist.** `admin/docs/generated/helper_functions_index.md`
  lists every helper artifact modules import in the repo you are in: the signature, the first
  line of the docstring and how many modules use it. The documentation workflow rebuilds it
  after a merge that changes `scripts/`, and the five cores' lists differ, so read the one in
  the repo you are working in.
  `admin/docs/helper_functions.md` explains where the cores differ. Look there before writing
  your own reader, timestamp conversion, path shortener or storage-view collapse.
- **Prefer a reader to a scan.** When a library that reads the store's format is already
  available, vendored in the core under `scripts/` (the `ccl` readers, `ccl_leveldb`,
  `blackboxprotobuf`) or used by another module, parse the store with it. Do not run a
  regex or byte scan over the raw file. A reader knows the framing a scan cannot see: a
  LevelDB log record split across 32 KiB blocks, a key whose latest record is a deletion,
  a value that only means something next to its key. Grep `scripts/` and the other cores'
  artifacts for the format before writing a parser. Write your own only when no reader
  exists, and then from the format's published source. ALEAPP #1758 read a WebView Local
  Storage value with a regex over the `.log` bytes while `scripts/ccl/ccl_leveldb.py` sat
  vendored in the same repo.
- **Match the house style and keep it small.** Copy the shape of a recent merged module in the
  same core rather than inventing one. Every column, artifact, helper and guard has to answer to
  an examiner's question or to input a real device writes. Step 2's review list is the same test.

If the app has attachments, surface the media itself rather than its filename. See the
`lava-media` rule. Link media by something the extraction **records** — a content hash, a
foreign key, a cache index mapping address to file — not by correlating size and timestamp.
An exact match can fail, and a failure is a real result; a ranked guess always returns
something. When no recorded link exists, say so and say what you checked, so the next person
does not re-derive the same dead ends.

### The framework shortens one path and no others

Every seeker copies matched evidence into `<report folder>/data/`, so each `files_found`
entry is an absolute path on the machine running the tool. `artifact_processor` splits the
**third element** of your return tuple on `\n` and passes each piece through
`Context.get_relative_path`. Nothing else is touched. A staged path placed in a data row goes
verbatim into the HTML, the TSV, the timeline, the KML and the LAVA database, publishing the
examiner's home directory, case folder and report layout to everyone who reads the report.

Shorten the path where it enters the row, not centrally afterwards:

```python
data_list.append((timestamp, name, context.get_relative_path(file_found)))
```

Two things stop this showing up on its own:

- `get_relative_path` returns its input unchanged when the data folder is unset, so wherever
  that state is missing a leaking artifact and a correct one produce byte-identical output.
  The committed test harness is one such place, which is why a fixture comparison cannot tell
  them apart. Read a report from a real run instead.
- A module that builds its own `ArtifactHtmlReport` rather than returning to the wrapper skips
  the normalization entirely, including its own "located at" line.

The third element itself has to be real paths, newline joined, because that is what the
wrapper splits. Placeholder prose (`'see the Source File column'`), several paths joined with
`'; '` or `', '`, and an empty string on a run that parsed data are all silent defects: the
report's "located at" line then points nowhere. Return `''` only from a branch where no file
was found. A file that exists but lacks the expected table still reports its path.

`admin/scripts/check_report_local_paths.py` and `admin/scripts/check_source_path.py` gate both
halves in CI. Run them before opening the PR.

### Three failure modes that are silent by construction

**An index keyed on a bare name merges two app data directories.** The moment you write
`index[name] = path` over `files_found`, where `name` is a cache entry, a basename, a media
id or a store label, two containers holding that name collide and the second silently
overwrites the first. It drops rows, and worse, it can join one container's record to another
container's bytes. Key on `(container, name)`, where the container is resolved by matching a
path **segment** equal to the package name, never a substring. The harness dedupe collapses
the duplicate storage views of one file; it says nothing about a dict you build yourself.

**A decoder that returns nothing on unrecognised input makes the table short, not loud.**
`if value is None: continue` is correct defensive code and it is silent: N sources become
N-1 rows with no error. Prefer a decoder that degrades to the raw value over one that
abstains, and log every skip. Count the inputs independently and assert the row count matches
before recording that number anywhere.

**A guard conditioned on the emptiness of the set it validates against is inverted.**
`if roots and not in_container(path, roots)` admits everything when `roots` is empty, which is
precisely the case the guard exists for. Fail closed, and prove the branch by running the
function with an empty set rather than by reading it.

Tolerate schema drift rather than relocating to it: resolve every spelling you have seen
instead of replacing the old one, and let a missing table log and yield nothing rather than
costing the artifact every row it would have returned.

## 5. Run it against real data

A module that imports cleanly has not been tested. Run the tool against an extraction that
contains the app and confirm the row count, the column alignment, and that timestamps land
in the right column with the right epoch.

Build a focused profile containing only the artifacts you changed so the run is fast.

Record what you verified in `sample_data` as `"<corpus key>": "<OS> <ver> | <n> rows"`.
Record zero-row corpora too: that a corpus was checked and had none is useful.

`python3 admin/scripts/validate_sample_data.py --emit <image> --key <corpus key>` prints
these values for you: it runs the tool on a zip, tar, gz or extraction directory, asserts
the completion marker and greps the error vocabulary itself, and emits paste-ready blocks
for the modules changed on the branch (or `--modules`), with every zero flagged as
unverified. Add the app name and version yourself, and confirm a zero against the source
store before recording it. The two checks below still apply to any run you scrape by hand.

**Assert the run finished.** Scrape counts only from a log containing the tool's own
end-of-work marker, and record a sentinel rather than zero when it is absent. A default of
zero in an error path asserts a measurement that was never taken, and a zero is
indistinguishable from a real empty result. Note that the log prints `record` singular at one
row and prints **nothing at all** at zero.

**Grep the raw output for the layer beneath the framework banner.** Artifacts catch their own
database errors and log them in their own format, so a clean banner is a statement about the
reporting, not about the run. Search for `no such column`, `no such table`, `malformed` and
`file is not a database`, and read how the artifact handled each: an error string inside a
deliberate explanatory skip is the code working.

### Run the multi-container tree. It is the check that finds real defects.

A single-container sample cannot detect the commonest scoping bug, because the count it
produces looks entirely reasonable. Build **one** tree containing all three of:

1. the same container under two spellings, `/data/data/<pkg>` and `/data/user/0/<pkg>`,
   which must **collapse to one**;
2. a genuinely different tenant, `/data/user/10/<pkg>` or a second account directory, with a
   known row delta, which must **add its own rows**;
3. a decoy with an identical internal layout under a different package name, which must add
   **nothing**.

Then read the arithmetic per artifact. It needs no knowledge of the module:

| result | meaning |
| --- | --- |
| exactly `2x` plus the known delta | correct |
| `1x` | a second tenant's rows are being dropped or merged |
| `3x` | the duplicate storage spellings are not collapsing |
| `>2x` | a decoy or foreign container is leaking in |

Assert **exact multiplication**. "More rows than before" passes a version that double counts,
and "no crash" passes the broken version. Then check row **contents** per container, not just
the count: a lost row is visible in arithmetic, but a surviving row wearing another
container's data is not.

This is also the cheapest audit that exists for code already merged, and it finds defects the
authoring session missed. Run it over a batch of new modules as routine.

### Let the output checker read the report you cannot fully read yourself

`admin/scripts/check_artifact_output.py REPORT_DIR` reads the generated report and reports the
column defects that source review and lint cannot see, because they are properties of a run
against real data:

- **empty-column**: no value on any row. The query never fills it, or the field is not what it
  was taken for.
- **constant-column**: one value across every row. Sometimes the data is uniform; sometimes a
  derivation never ran.
- **identical-columns**: two columns equal on every row where the values vary, which is what a
  derived column that equals its input looks like (a basename split on the wrong separator is
  the classic case).
- **sparse-lead**: the table leads with a timestamp that is mostly blank.

Pass `--compare MULTI_REPORT_DIR` to add the multi-container arithmetic above as a check rather
than a manual diff.

It is not a gate. A finding is a prompt, and the answer is usually one of two things: fix the
column, or, when the blank or the constant is a real result, **write that finding into the
notes**. What clears it is a sentence naming the column and saying what the checker says, so
"ChargeLimit held 100 on all 247 rows" clears it and "ChargeLimit is an integer code reported
as stored" does not. The key is the finding, not the column: naming a column for an unrelated
reason does not silence a defect, and the name has to appear as a word, so "timestamp" and
"timezone" do not stand in for a column named TIME. A one-word header has to be written as the
header spells it, because most one-word headers are ordinary words: "Name held an empty string"
clears an empty Name column, "a name not applied" does not. An empty column on a messages or location
artifact is frequently a forensic negative worth stating (no group chats, no disappearing
timers, coarse location denied), not a column to delete.

### Optional: the LEAPP quality kit

The LEAPP quality kit (`leapps-org/leapp-quality-kit`) adds checks to an artifact's corpus run. Not
everyone has it. Use this section only when the kit is installed and its config file exists
(`$LEAPP_QUALITY_CONFIG`, or else `~/.config/leapp-quality-kit/config.json`). Otherwise skip the
whole section and do not mention it. Nothing here blocks a PR: a step that is missing, fails or finds
nothing leaves the PR as it was, apart from what the step itself says to add.

#### List the columns the artifact leaves unread

Run the kit's unread-column list on the same corpus keys:

    python3 <kit>/unread-columns/unread_columns.py --core <core> --modules <module> --keys <key> [<key> ...] --tree <this checkout>

`--modules` takes the module file name in `scripts/artifacts/` without `.py`, not the artifact
function name. It takes the input type from the key's file name: zip, tar and gz files and
folders run, and a raw image or E01 key comes back as could not check. A key that needs another
input type, such as an iTunes backup, would run as a plain zip or folder, so do not use one.

It runs the tool with SQLite reporting every column each statement reads, and lists, for each
SQLite table the artifact reads, the columns no statement read. It gives counts only: rows, rows
where the column is set, distinct values, and any read column it equals on every row. Sort every
listed column yourself:

- Skip it, with the reason, when it is the same field as a column you already show: the code or
  the schema shows one is a copy or an alias of the other. Equal values on every corpus row do not
  show that on their own, because two times can agree on untouched records and differ once one is
  edited.
- Otherwise report it as stored when it is clear evidence: a name, a time, a path, user text, a
  file name. A constant value is not a reason to drop it: a column that is clear evidence is
  reported even when it holds one value on every corpus row.
- Skip any other column, with the reason, when it holds one value or NULL on every corpus row, or
  is plain bookkeeping (row ids, sync flags, version or retry counters).
- Ask the maintainer only about a column that varies and has no sourced meaning, one that needs a
  new artifact, or one that touches credentials or keys.

Put one line per decision in the PR body; columns that share a decision can share the line. The
list is a warning, not a gate.

An empty list does not mean nothing was left out. A column used only in a JOIN or WHERE counts as
read, and a `SELECT *` is flagged rather than resolved. Only SQLite opened through Python's
`sqlite3` is traced: a plist, protobuf, JSON, LevelDB or sqlcipher store is not covered, so an
artifact that also reads one gets no list for it, and an artifact that reads only such stores shows
as "no SQLite read traced". Read what "Could not measure" lists before saying nothing was left
unread.

#### Spot-check the notes auditor

If you ran the kit's `leapp-notes-auditor` agent on the artifact, ask whether this run gets a
spot-check:

    python3 <kit>/auditor-spot-check/spotcheck.py should <core> <module> <commit>

`<module>` is the module file name without `.py` and `<commit>` is this checkout's HEAD. About one
run in ten answers yes, and the same module at the same commit always gets the same answer. On yes,
follow the kit's `auditor-spot-check/README.md`: it makes a copy of the module with one false
sentence in its notes, you give the prompt it writes to a second auditor run, and the result goes to
the kit's local ledger. It costs about one more auditor run. It never changes your module or PR, and
nothing about it goes in the PR body.

## 6. Before opening the PR

- **Re-derive every number in `description`, `notes` and `sample_data` from the finished
  run.** Rereading your own prose does not find these; recomputing each claim does. A count
  written while building is a claim about the code as it was then, and any later change to
  what the module sees invalidates it. Check the arithmetic of joins especially: a count of
  matches is not a count of items when one item can match more than once, so print the
  distribution rather than the total.
- **State which tier each claim is**: proven against real data, verified against the vendor's
  published source but unexercised here, or code-present and never run. Never let the second
  or third read as the first.
- **Say what the module does not do**, in the same place you say what it does, and name the
  sample that would close the gap.
- Run the full tool once. Duplicate artifact `name` values are rejected at load and nothing
  else catches it.
- In DLEAPP, check each new or changed block's `platforms` against its paths and notes. A
  narrower value hides the artifact from an examiner filtering by the system it was left off.
- Reproduce lint locally. Warnings fail the build. See the `leapp-ci` rule.
- Reread the PR body for values copied out of someone's real data.

## When you change a merged module

Making a guard stricter creates false negatives in the same edit that removes false
positives, and the two need opposite inputs. Run **both** controls: an extraction where the
app is absent, proving the guard fires, and one where it is present, proving it does not
over-fire. Diff the **full row-count list**, because the tell is often an artifact vanishing
rather than reporting a smaller number.

Re-keying an index is not done when the write is patched: every read of that key has to move
with it. Grep the module for remaining bare-key uses, then re-run the single-container case
as well as the multi-container one. The single-container run is the control that must still
pass, and it is the one that catches a half-applied fix.
