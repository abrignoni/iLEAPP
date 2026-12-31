<!-- SHARED FILE. Canonical copy lives in leapps-org/leapps-parity. Do not edit in place;
     edit the canonical copy and re-run the sync script, or your change will be overwritten. -->

# Standing rules for artifact work and PRs

These apply to every change in this repository, by a person or by an agent. The other `leapp-`
rules give the detail behind several of them; this file states the ones they do not.

## Source every meaning

- **Never assume. Always source.** Read the code, schema or spec that owns a value before stating
  what it means, and cite it. A pattern in the data is not a source for a label. With no source,
  report the value as stored and say its meaning is not established. `leapp-claims.md` covers the
  wording and the evidence tiers.
- **Never invent a type, field, flag or value.** Before emitting a column type, manifest key or
  enum value, grep the consumer for the literal (`scripts/lavafuncs.py` here, and LAVA's renderer
  for column types). If nothing branches on it, do not emit it.
- **Use the store's own library.** Read SQLite with `sqlite3`, a plist with `plistlib`, LevelDB
  with the vendored reader, and so on. Never report a store's contents from a byte or string scan.
- **Cover every store format the app uses**, not only SQLite. Inventory the app's files by
  extension and by magic bytes, then name each store in the notes and say whether it is parsed and
  why. `leapp-artifact-value.md` says what earns a place.
- **When documentation and code disagree, do not silently pick one.** For how the code behaves now
  (paths, names, signatures, commands), trust the code. For how new work should be done, follow the
  documentation unless it is clearly outdated, for example because it names something that no longer
  exists. List each inconsistency in your final reply.

## Keep evidence out of the repository

- **Evidence content never goes into repo-bound text**: notes, comments, tests, fixtures, commit
  messages and PR bodies. Describe the shape of a value, never the value itself. A public test
  image's name is fine.
- **Publish only the identifier you were given.** Never resolve a username or handle to a real
  name or email address.
- Say **known data** for an image whose contents are known in advance, and use only that term
  for it.

## Change the smallest thing

- **Fix at the leaf.** Change the artifact module. Changes to shared core files (`ilapfuncs.py`,
  `lavafuncs.py`, the seekers, the report writers) reach every artifact in every report, so propose
  them in an issue first and keep them out of an artifact PR.
- **After three failed fixes, stop patching.** Name the assumption the three attempts share and
  test that assumption directly.

## Before opening the PR

- **Validate on a real extraction** with a profile that runs only your artifacts. The
  `leapp-corpus-run` skill has the steps. A unit test proves the module loads, not that it parses.
- **Confirm the produced rows answer the question** the artifact exists for. If rows were produced
  and none does, it does not ship. When no image has rows, name the question from the schema or
  source and record the checked absence in `sample_data`. Judge a collector that returns no rows by
  design by what the artifacts that use it show (`leapp-artifact-value.md`).
- **Audit the description, the notes and the column headers.** Re-derive each sentence from the
  run output and read it against the code. A testing word ("verified", "tested") needs its
  evidence in the same field. When in doubt, soften the sentence or remove it.
- If you have the LEAPP quality kit, run its `leapp-notes-auditor` agent and resolve every soften
  or remove verdict. Give it the repo path, the diff or module files, the image you ran and the
  run output, never your own summary.
- **Run the repository's own checks**: the CI test discovery and lint on the files you changed
  (`leapp-ci.md`). Parse changed files with the oldest supported Python, because some syntax only
  parses on newer ones.
- **Keep the PR body short**: one plain opening sentence, short bullets, and only the caveats a
  reviewer needs. Say what changed and what you ran it on.
