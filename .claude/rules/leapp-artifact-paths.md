---
paths:
  - "scripts/artifacts/**/*.py"
---

<!-- SHARED FILE. Canonical copy lives in leapps-org/leapps-parity. Do not edit in place;
     edit the canonical copy and re-run the sync script, or your change will be overwritten. -->

# Artifact `paths` matching

`admin/docs/artifact_info_block.md` is the authority on the `__artifacts_v2__` block,
including the `paths` glob semantics. Read it before writing or changing a pattern. The
short version, because it is the single most common source of silently-wrong artifacts:

- Matching is Python **`fnmatch`**, not `glob` and not `pathlib`. `*` and `**` are
  interchangeable and **both span `/`**. A single `*` can cross several directory levels.
- Case sensitivity follows the **evidence, not the examiner's computer**, the same on
  every host. A path on a Windows volume matches whatever its case: in a raw disk image a
  member of an NTFS, ReFS, exFAT or FAT volume (`scripts/raw_image.py`), and in a zip,
  tar, folder or logical evidence input a path under a folder holding the root of a
  Windows volume (an NTFS metafile, or `Windows/System32/config` or `winevt`, found by
  `windows_volume_roots` in `scripts/search_files.py`). Everything else, Android, iOS,
  Linux and macOS evidence and iOS backups, matches exactly. Until abrignoni/DLEAPP#1047
  was fixed, matching went through `os.path.normcase`, which folded case on Windows
  hosts only.
- The directory, zip and tar seekers prepend a synthetic `root/` before matching, which is
  why leading `*/` and `**/` patterns work.

## Never use a two-pattern tuple for a case variant

When a path differs only by case, use one bracket class, not two patterns:

```python
"paths": ('*/[Bb]iome/*/StreamName/local/*',)     # correct
"paths": ('*/Biome/...', '*/biome/...')           # WRONG - two patterns for one path
```

Where case is folded, both patterns are the same pattern. The entry point hands a file
that two of an artifact's patterns match to the artifact once (abrignoni/DLEAPP#743 and its
ports to the other four), so this no longer doubles rows, but a module that calls the seeker
itself per pattern still can. Where case is matched exactly, the capital-only pattern
silently misses the lowercase directory entirely.

## Validate a pattern before committing it

Do not eyeball a glob. Run it with `fnmatch.fnmatchcase` against the real path listings
and confirm the hit count per OS generation, then check the counts still match after the
change. A pattern that matches nothing fails silently: the artifact simply reports no data.

Prefer a wildcarded anchor over a hardcoded directory level when a vendor moves things
between OS versions, and keep the older pattern alongside the new one rather than
replacing it, so existing extractions keep parsing.
