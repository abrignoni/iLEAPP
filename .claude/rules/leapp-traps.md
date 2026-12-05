---
paths:
  - "scripts/artifacts/**/*.py"
  - "scripts/*_parser.py"
---

<!-- SHARED FILE. Canonical copy lives in leapps-org/leapps-parity. Do not edit in place;
     edit the canonical copy and re-run the sync script, or your change will be overwritten. -->

# Traps seen in artifact work

One line per trap, each followed by the check that catches it. Each came up in LEAPP work.

## Stores and readers

- A read-only SQLite open with a `-wal` beside it still rewrites the `-shm`. Check: stage from the archive, never from a copy something has already opened.
- A SQLite URI built with an f-string truncates at a `#` or `?` in the path, so it opens the wrong path: a new empty file, another database, or a failed open under `mode=ro`. Check: build URIs with `Path.as_uri()`.
- A second `execute` on the same cursor silently ends the loop you are inside. Check: use a second cursor.
- A decoder call wrapped in a `try/except` that returns empty hides a strict reader rejecting a whole container for one value. Check: count how often the `except` fires on real data.
- A schema-less protobuf decoder guesses each field's type per file, so one field can be a message in one file and bytes in the next. Check: read the field the same way on every input.
- A field can hold text on one app version and a reference into another file on an older one. Check: grep every reported value for reference shapes.
- An odd value recurring across unrelated columns is usually the reader returning NULL as bytes, not a vendor sentinel. Check: ask the format's reference reader what the read returns.
- A NOT NULL column may record "no value" as a sentinel, and emitting it publishes a fabricated value. Check: read the `CREATE TABLE` and the field's writer or documented sentinel before treating a stored value as missing, since zero or an empty string can be real.
- A store deduplicated by content, read with the path as the key, collapses several records onto one row. Check: compare the record count to the row count.
- Two captures of one live store in an extraction are a union, not a duplicate and a spare. Check: compare their records in both directions.
- Two columns with the same name in one file can use different epochs. Check: read each column's writer.
- A header's record count is only as current as the file's last clean flush. Check: read the dirty flag and compare the count with what the file holds.
- A zip with no directory entries gives no folder hits, so an artifact that selects directories reads nothing and reports complete. Check: when files match but no rows come back, rerun with `-t fs` on a folder copy.
- (Android) An APK sits under `data/app/~~<hash>/<package>-<hash>/base.apk`. Check: search for `<package>-` and `.apk` before saying no APK is present.
- (Android) R8 moves an app's own classes into short obfuscated packages. Check: classify those packages before calling a code hit "library".
- Porting a parser between two generations of one store, the difference is usually in the caller, not the schema. Check: find the writer's call sites.
- When several programs read one store, its rules are the ones of the program that runs on the target. Check: list every program that reads it.
- A log message can be cut at a length limit, so a splitter that needs the closing brace returns empty columns with the right row count. Check: print the length distribution and last-line shapes.

## Time

- A calendar date stored as a local-midnight timestamp moves to the day before or after when rendered as UTC, but a real event can also happen at midnight. Check: confirm date-only meaning from the writer or format before reporting it as a date.
- `.timestamp()` on a naive datetime reads it as local time. Check: never call it on a naive datetime.
- A record's time is when the writer stamped it, not always when its event happened. Check: when the payload carries its own event time, compare the two.
- A stored wall-clock time carries the offset in force when it was written, not at the moment it describes. Check: never call it "local time" without saying local to when.
- `datetime.fromtimestamp()` raises on a negative time on Windows only. Check: add a pre-1970 row to the test cases.

## Columns and output

- Two output columns that always agree mean one derivation never ran. Check: find a row where they should differ.
- A report that splits chosen keys into columns and "the rest" into an Other column by the key's name drops what it could not show. Check: decide Other by what was shown.
- A later pass that writes a status column unconditionally erases the earlier pass's finding. Check: list every writer of the column in execution order.
- An artifact writes its sinks in sequence, so a failure at a later one leaves the earlier ones complete. Check: verify at the last sink.
- An unconditional append before an emptiness check means the check never fires. Check: read what is appended after the last conditional append.
- A fallback guarded on the wrong condition fires in the normal case. Check: read the guard against its own comment.
- A fallback that approximates the primary answer hides the primary from tests. Check: write down where the two disagree and test there.
- A shared accessor that normalises its return makes "as stored" false. Check: read the accessor before writing "as stored".
- A substring test on an absolute staged path reads the examiner's folder names as evidence. Check: test the path relative to the evidence root.
- Keyed by position, one skipped entry shifts every row after it and the table still looks right. Check: key on a value the record names.
- A file walk without sorting makes output depend on the volume it ran on. Check: sort, and ask what consumes the order.

## Claims and counts

- A count of matches is not a count of items when one item can match twice. Check: print the distribution, not the total.
- A residual bucket ("other", "unknown") is a claim about the instrument. Check: read its members.
- A top-N listing hides the rare shapes. Check: print the distinct-shape count and confirm the shown rows sum to the total before writing "all" or "none".
- A claim that a change fills given rows, taken from a table or artifact name, is a guess. Check: grep every call site and measure the columns it fills.
- A notes sentence about the whole module is a claim about every column. Check: trace each column to where the sentence holds.
- A defect can be real while its stated consequence is wrong. Check: read the consumer.
- A bounded read can show that something is present, never that it is absent. Check: sort conclusions into presence and absence claims.
- A decoder that loses sync still emits plausible bytes. Check: validate against the format's own size or checksum.
- A structured format measured with a regex counts what the parser cannot see. Check: measure with the consumer's own parser.
- When one entry point is broken and its sibling works, the sibling is the template. Check: grep the symbol across the repository before fixing.

## Tests and CI

- A unit test elsewhere can pin an artifact's row tuple. Check: run the CI test discovery before pushing a header change.
- A static caller check cannot follow a value through a generator `yield`. Check: pass the guarded expression inline and run the full discovery.
- Reusing an f-string's own quote character inside its expression parses only from Python 3.12; a different quote character works on older versions. Check: parse changed files with the oldest supported Python.
