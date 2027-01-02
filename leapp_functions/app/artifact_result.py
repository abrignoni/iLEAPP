"""
Artifact result wrapper for large LEAPP artifact outputs.

Most artifact modules can keep returning the traditional
``(headers, data_list, source_path)`` tuple. Modules that may produce very large
outputs can return ``ArtifactResult`` instead and write rows one at a time:
create the result, set headers and source metadata, call ``add_row()`` in the
same loop that currently builds ``data_list``, then return the result.

``ArtifactResult`` writer mode streams rows into the LAVA SQLite output in
bounded batches while the module is still running. The core artifact processor
then replays rows from that table for HTML, TSV, timeline, and KML outputs when
those formats are requested. This keeps a beginner-friendly module-author
contract while avoiding a second serialization layer.

The traditional reusable list-return path remains unchanged. Advanced callers
can still pass an iterable with ``rows=`` and let the core consume it, but the
recommended shape for new large artifacts is ``add_row()``.

Queue settings are preserved for async iterable insertion, and writer mode
keeps its own per-result batch state so multiple results can coexist.

When no LAVA run is active (a module executed on its own, as the test harness does),
``add_row()`` keeps the rows in memory instead and they are read back by iterating the
result, so a writer-style module behaves like one that returned a list.
"""

import itertools
import sqlite3

_UNSET = object()
_NO_ROWS = object()


class ArtifactResult:
    """Container for artifact metadata and rows to be streamed by the core."""

    def __init__(
        self,
        headers=None,
        source_path=None,
        estimated_row_count=None,
        async_write=False,
        queue_size=5000,
        batch_size=10000,
        rows=None,
        writer_metadata=None,
        source_path_formatter=None,
    ):
        self._source_path_formatter = source_path_formatter
        self.headers = headers
        self.source_path = self._format_source_path(source_path)
        self.estimated_row_count = estimated_row_count
        self.async_write = async_write
        self.queue_size = queue_size
        self.batch_size = batch_size
        self.row_count = 0

        self._rows = rows
        self._closed = False
        self._writer_metadata = writer_metadata or {}
        self._write_batch = []
        self._table_name = None
        self._object_columns = None
        self._column_map = None
        self._is_lava_backed = False
        self._buffer = None
        self._peeked = _UNSET

    def _format_source_path(self, source_path):
        if source_path and self._source_path_formatter:
            return self._source_path_formatter(source_path)
        return source_path

    def set_headers(self, headers):
        """Set or replace the result headers."""
        self.headers = headers
        return self

    def set_source_path(self, source_path):
        """Set or replace the source path metadata."""
        self.source_path = self._format_source_path(source_path)
        return self

    def set_estimated_row_count(self, estimated_row_count):
        """Set an advisory row count for progress reporting."""
        self.estimated_row_count = estimated_row_count
        return self

    def add_estimated_row_count(self, rows):
        """Increase the advisory row count when a module discovers more input."""
        if rows is None:
            return self
        if self.estimated_row_count is None:
            self.estimated_row_count = 0
        self.estimated_row_count += rows
        return self

    @property
    def progress_ratio(self):
        """Return best-effort row progress, or None when the estimate is unknown."""
        if not self.estimated_row_count:
            return None
        return self.row_count / self.estimated_row_count

    @property
    def is_lava_backed(self):
        """Return True when rows have already been written to the LAVA table."""
        return self._is_lava_backed

    @property
    def table_name(self):
        """Return the LAVA table name used by this result, if initialized."""
        return self._table_name

    @property
    def object_columns(self):
        """Return LAVA object column metadata for this result."""
        return self._object_columns

    @property
    def column_map(self):
        """Return LAVA column mapping metadata for this result."""
        return self._column_map

    def _ensure_writer(self):
        """Create the LAVA artifact table the first time writer mode needs it."""
        if self._is_lava_backed or self._buffer is not None:
            return
        if self._rows is not None:
            raise ValueError("Cannot use add_row() on an ArtifactResult created with rows=")
        if not self.headers:
            raise ValueError("ArtifactResult headers must be set before adding rows")

        from scripts import lavafuncs
        from scripts.lavafuncs import lava_process_artifact

        if lavafuncs.lava_data is None:
            # No LAVA run is active, so there is no table to write to; keep the rows and
            # let the caller iterate them.
            self._buffer = []
            return

        self._table_name, self._object_columns, self._column_map = lava_process_artifact(
            self._writer_metadata.get("category", ""),
            self._writer_metadata.get("module_name", ""),
            self._writer_metadata.get("artifact_name", ""),
            self.headers,
            None,
            func_name=self._writer_metadata.get("func_name"),
            data_views=self._writer_metadata.get("data_views"),
            artifact_icon=self._writer_metadata.get("artifact_icon"),
            source_path=self.source_path,
        )
        self._is_lava_backed = True

    def _flush_batch(self):
        """Write any queued rows to the LAVA table."""
        if not self._write_batch:
            return

        from scripts.lavafuncs import lava_insert_sqlite_data

        rows = self._write_batch
        self._write_batch = []
        try:
            inserted_count = lava_insert_sqlite_data(
                self._table_name,
                rows,
                self._object_columns,
                self.headers,
                self._column_map,
                batch_size=self.batch_size,
                async_write=self.async_write,
                queue_size=self.queue_size,
            )
        except Exception:
            self._recount_rows()
            raise
        self.row_count += inserted_count

    def _recount_rows(self):
        """Take the row count from the table, which keeps the rows written before the refused one."""
        from scripts.ilapfuncs import logfunc
        from scripts.lavafuncs import lava_table_row_count

        try:
            self.row_count = lava_table_row_count(self._table_name)
        except (RuntimeError, ValueError, sqlite3.Error) as count_err:
            logfunc(f"Failed to count the LAVA rows of {self._table_name}: {count_err}")

    def add_row(self, row):
        """Add one row to the result and flush periodically to LAVA."""
        if self._closed:
            raise ValueError("Cannot add a row to a closed artifact result")
        self._ensure_writer()
        if self._buffer is not None:
            self._buffer.append(row)
            return self
        self._write_batch.append(row)
        if len(self._write_batch) >= self.batch_size:
            self._flush_batch()
        return self

    def extend(self, rows):
        """Add rows from an iterable."""
        for row in rows:
            self.add_row(row)
        return self

    def set_row_count(self, row_count):
        """Set the exact row count after a streaming writer consumes rows."""
        self.row_count = row_count
        return self

    def flush(self):
        """Flush pending writer rows to LAVA."""
        if self._is_lava_backed:
            self._flush_batch()
        return self

    def close(self):
        """Flush pending rows and finalize streamed LAVA metadata."""
        if self._closed:
            return
        self.flush()
        if self._is_lava_backed:
            from scripts.lavafuncs import lava_update_record_count, lava_update_source_path

            category = self._writer_metadata.get("category", "")
            lava_update_record_count(category, self._table_name, self.row_count)
            # The table was registered at the first row. A source path set after that, by a
            # module that only knows its files once its loop is over, reaches the manifest here.
            lava_update_source_path(category, self._table_name, self.source_path)
        self._closed = True

    def cleanup(self):
        """Release any pending writer state."""
        self.close()

    def discard(self):
        """
        Throw away everything this result wrote, table and manifest entry included.

        Called by the core when the module that owns this result raises after adding
        rows, so a failed artifact leaves nothing behind, the same as a module that
        returned a list would.
        """
        self._write_batch = []
        if self._is_lava_backed:
            from scripts.lavafuncs import lava_discard_artifact

            lava_discard_artifact(self._writer_metadata.get("category", ""), self._table_name)
            self._is_lava_backed = False
        self.row_count = 0
        self._closed = True

    def __len__(self):
        if self._buffer is not None:
            return len(self._buffer)
        if self.row_count or self._write_batch:
            return self.row_count + len(self._write_batch)
        if isinstance(self._rows, list):
            return len(self._rows)
        return self.estimated_row_count or 0

    def __bool__(self):
        if self._buffer is not None:
            return bool(self._buffer)
        if self._is_lava_backed:
            return True
        if self._write_batch:
            return True
        if self._rows is None:
            return False
        if isinstance(self._rows, list):
            return bool(self._rows)
        # An iterable passed with rows= may yield nothing, and the core decides whether to
        # register a LAVA table from this result's truth value. Without a lookahead every
        # iterable is truthy, so an artifact that found nothing would leave an empty table
        # and a zero-count manifest entry, which reads as "parsed, found nothing" rather
        # than "did not run". add_row() already defers registration to the first row; this
        # gives the rows= form the same guarantee. The lookahead runs once and __iter__
        # puts the item back, so consuming the result still yields every row.
        return self._peek() is not _NO_ROWS

    def _peek(self):
        """Pull and hold the first row of a rows= iterable, once."""
        if self._peeked is _UNSET:
            rows = iter(self._rows)
            self._peeked = next(rows, _NO_ROWS)
            self._rows = rows
        return self._peeked

    def __iter__(self):
        if self._buffer is not None:
            return iter(self._buffer)
        if self._peeked is _UNSET or self._peeked is _NO_ROWS:
            return iter(self._rows)
        first, self._peeked = self._peeked, _UNSET
        return itertools.chain([first], self._rows)
