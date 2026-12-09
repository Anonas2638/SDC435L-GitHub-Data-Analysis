"""
Unit tests for the SQLite JSON Lines importer.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

import io
import sqlite3
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sqlite_db import sqlite_import
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_import import (
    MAX_WATCH_COUNT,
    import_repositories,
    insert_repositories,
    load_repositories,
)
from sqlite_db.sqlite_schema import initialize_schema


class DatasetTestCase(unittest.TestCase):
    """Provide temporary dataset files and an in-memory database."""

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.connection = get_sqlite_connection(":memory:")
        self.addCleanup(self.connection.close)

    def write_dataset(self, lines, name="repos.json", encoding="utf-8"):
        """Write raw JSON Lines text to a temporary dataset file."""
        path = Path(self.temp_dir.name) / name
        path.write_text("\n".join(lines) + "\n", encoding=encoding)
        return path

    def run_import(self, path, connection=None):
        """Run the importer quietly and return its summary and output."""
        output = io.StringIO()

        with redirect_stdout(output):
            summary = import_repositories(
                connection=connection or self.connection,
                data_file=path,
            )

        return summary, output.getvalue()

    def stored_rows(self):
        """Return stored repositories ordered by name."""
        return [
            (row["repo_name"], row["watch_count"])
            for row in self.connection.execute(
                "SELECT repo_name, watch_count FROM repositories "
                "ORDER BY repo_name"
            )
        ]


class TestLoadRepositories(DatasetTestCase):
    """Verify JSON Lines parsing and record validation."""

    def test_valid_records(self):
        """Valid records are trimmed and converted to integers."""
        path = self.write_dataset([
            '{"repo_name": "google/guava", "watch_count": "100"}',
            '{"repo_name": " facebook/react ", "watch_count": 250}',
            '{"repo_name": "github/hub", "watch_count": " 0 "}',
        ])

        repositories, invalid = load_repositories(path)

        self.assertEqual(
            repositories,
            [
                ("google/guava", 100),
                ("facebook/react", 250),
                ("github/hub", 0),
            ],
        )
        self.assertEqual(invalid, 0)

    def test_malformed_and_non_object_json(self):
        """Malformed JSON and non-object values are counted as invalid."""
        path = self.write_dataset([
            '{"repo_name": "google/guava", "watch_count": 1',
            "not json",
            '["google/guava", 1]',
            '"google/guava"',
            "42",
            "null",
            '{"repo_name": "valid/repo", "watch_count": 5}',
        ])

        repositories, invalid = load_repositories(path)

        self.assertEqual(repositories, [("valid/repo", 5)])
        self.assertEqual(invalid, 6)

    def test_missing_required_fields(self):
        """Records without a name or watch count are rejected."""
        path = self.write_dataset([
            '{"watch_count": 10}',
            '{"repo_name": "google/guava"}',
            '{"repo_name": null, "watch_count": 10}',
            '{"repo_name": "google/guava", "watch_count": null}',
            "{}",
        ])

        repositories, invalid = load_repositories(path)

        self.assertEqual(repositories, [])
        self.assertEqual(invalid, 5)

    def test_invalid_repository_names(self):
        """Names outside the owner/repository format are rejected."""
        names = [
            "no-slash",
            "",
            "/repo",
            "owner/",
            "owner/repo/extra",
            "owner/repo name",
            "owner/repo;DROP TABLE repositories",
        ]
        path = self.write_dataset(
            [
                f'{{"repo_name": "{name}", "watch_count": 1}}'
                for name in names
            ] + ['{"repo_name": 123, "watch_count": 1}']
        )

        repositories, invalid = load_repositories(path)

        self.assertEqual(repositories, [])
        self.assertEqual(invalid, len(names) + 1)

    def test_invalid_watch_counts(self):
        """Negative, boolean, decimal, and non-numeric counts are rejected."""
        values = [
            "-1",
            '"-1"',
            "true",
            "false",
            "1.5",
            '"1.5"',
            '"1e3"',
            '"abc"',
            '""',
            "[]",
        ]
        path = self.write_dataset([
            f'{{"repo_name": "owner/repo{index}", "watch_count": {value}}}'
            for index, value in enumerate(values)
        ])

        repositories, invalid = load_repositories(path)

        self.assertEqual(repositories, [])
        self.assertEqual(invalid, len(values))

    def test_signed_64_bit_boundaries(self):
        """The signed 64-bit maximum is accepted and larger values rejected."""
        maximum = MAX_WATCH_COUNT
        over = maximum + 1
        path = self.write_dataset([
            f'{{"repo_name": "owner/max-int", "watch_count": {maximum}}}',
            f'{{"repo_name": "owner/max-text", "watch_count": "{maximum}"}}',
            f'{{"repo_name": "owner/over-int", "watch_count": {over}}}',
            f'{{"repo_name": "owner/over-text", "watch_count": "{over}"}}',
            '{"repo_name": "owner/huge", "watch_count": 99999999999999999999}',
        ])

        repositories, invalid = load_repositories(path)

        self.assertEqual(
            repositories,
            [("owner/max-int", maximum), ("owner/max-text", maximum)],
        )
        self.assertEqual(invalid, 3)

    def test_blank_lines_and_byte_order_mark(self):
        """Blank lines are skipped and a UTF-8 BOM is accepted."""
        path = self.write_dataset(
            [
                '{"repo_name": "google/guava", "watch_count": 1}',
                "",
                "   ",
                "\t",
                '{"repo_name": "facebook/react", "watch_count": 2}',
            ],
            encoding="utf-8-sig",
        )

        repositories, invalid = load_repositories(path)

        self.assertEqual(
            repositories,
            [("google/guava", 1), ("facebook/react", 2)],
        )
        self.assertEqual(invalid, 0)

    def test_maximum_record_limit(self):
        """Loading stops after MAX_RECORDS valid records."""
        path = self.write_dataset([
            '{"repo_name": "owner/repo1", "watch_count": 1}',
            "bad line",
            '{"repo_name": "owner/repo2", "watch_count": 2}',
            '{"repo_name": "owner/repo3", "watch_count": 3}',
            "bad line after limit",
            '{"repo_name": "owner/repo4", "watch_count": 4}',
        ])

        with patch.object(sqlite_import, "MAX_RECORDS", 3):
            repositories, invalid = load_repositories(path)

        self.assertEqual(
            [name for name, _ in repositories],
            ["owner/repo1", "owner/repo2", "owner/repo3"],
        )
        # Lines after the limit are never read.
        self.assertEqual(invalid, 1)

    def test_missing_dataset_raises_file_not_found(self):
        """A missing dataset raises FileNotFoundError."""
        missing = Path(self.temp_dir.name) / "missing.json"

        with self.assertRaises(FileNotFoundError):
            load_repositories(missing)


class TestInsertRepositories(DatasetTestCase):
    """Verify batch inserts, duplicate handling, and rollback."""

    def setUp(self):
        super().setUp()
        initialize_schema(self.connection)

    def test_insert_counts_new_and_existing_records(self):
        """Existing repositories are skipped and counted separately."""
        insert_repositories(self.connection, [("google/guava", 100)])

        inserted, existing = insert_repositories(
            self.connection,
            [("google/guava", 999), ("facebook/react", 50)],
        )

        self.assertEqual((inserted, existing), (1, 1))
        self.assertEqual(
            self.stored_rows(),
            [("facebook/react", 50), ("google/guava", 100)],
        )

    def test_duplicates_within_one_batch(self):
        """Only the first copy of a repository in a batch is stored."""
        inserted, existing = insert_repositories(
            self.connection,
            [("google/guava", 1), ("google/guava", 2)],
        )

        self.assertEqual((inserted, existing), (1, 1))
        self.assertEqual(self.stored_rows(), [("google/guava", 1)])

    def test_empty_batch(self):
        """An empty batch inserts nothing and reports zero counts."""
        self.assertEqual(insert_repositories(self.connection, []), (0, 0))

    def test_failed_batch_is_rolled_back(self):
        """A constraint failure rolls back every row in the batch."""
        insert_repositories(self.connection, [("existing/repo", 7)])

        with self.assertRaises(sqlite3.IntegrityError):
            insert_repositories(
                self.connection,
                [("google/guava", 1), ("facebook/react", -5)],
            )

        self.assertEqual(self.stored_rows(), [("existing/repo", 7)])
        self.assertFalse(self.connection.in_transaction)


class TestImportRepositories(DatasetTestCase):
    """Verify the complete import workflow and connection ownership."""

    def setUp(self):
        super().setUp()
        self.dataset = self.write_dataset([
            '{"repo_name": "google/guava", "watch_count": "100"}',
            '{"repo_name": "facebook/react", "watch_count": "250"}',
            "malformed",
            '{"repo_name": "google/gson", "watch_count": "75"}',
        ])

    def test_import_creates_schema_and_reports_summary(self):
        """A first import creates the table and inserts valid records."""
        summary, output = self.run_import(self.dataset)

        self.assertEqual(
            summary,
            {
                "valid_records": 3,
                "invalid_records": 1,
                "inserted_records": 3,
                "existing_records": 0,
                "total_records": 3,
            },
        )
        self.assertIn("SQLite import completed successfully.", output)
        self.assertIn("New records inserted: 3", output)

    def test_repeated_import_skips_existing_records(self):
        """Running the import again inserts nothing new."""
        self.run_import(self.dataset)
        summary, _ = self.run_import(self.dataset)

        self.assertEqual(summary["inserted_records"], 0)
        self.assertEqual(summary["existing_records"], 3)
        self.assertEqual(summary["total_records"], 3)

    def test_reimport_preserves_modified_values(self):
        """A reimport does not overwrite a changed watch count."""
        self.run_import(self.dataset)

        with self.connection:
            self.connection.execute(
                "UPDATE repositories SET watch_count = 99999 "
                "WHERE repo_name = 'google/guava'"
            )

        self.run_import(self.dataset)

        self.assertIn(("google/guava", 99999), self.stored_rows())

    def test_insert_failure_rolls_back_import(self):
        """An insertion error leaves the database unchanged."""
        self.run_import(self.dataset)
        before = self.stored_rows()

        with patch.object(
            sqlite_import,
            "load_repositories",
            return_value=([("new/repo", 1), ("bad/repo", -1)], 0),
        ):
            with self.assertRaises(sqlite3.IntegrityError):
                self.run_import(self.dataset)

        self.assertEqual(self.stored_rows(), before)

    def test_missing_dataset_does_not_open_connection(self):
        """A missing dataset fails before any connection is opened."""
        missing = Path(self.temp_dir.name) / "missing.json"

        with patch.object(sqlite_import, "get_sqlite_connection") as factory:
            with self.assertRaises(FileNotFoundError):
                import_repositories(data_file=missing)

        factory.assert_not_called()

    def test_owned_connection_is_closed(self):
        """A connection created by the importer is closed afterwards."""
        owned = get_sqlite_connection(":memory:")

        with patch.object(
            sqlite_import, "get_sqlite_connection", return_value=owned
        ):
            with redirect_stdout(io.StringIO()):
                summary = import_repositories(data_file=self.dataset)

        self.assertEqual(summary["inserted_records"], 3)
        with self.assertRaises(sqlite3.ProgrammingError):
            owned.execute("SELECT 1")

    def test_owned_connection_is_closed_after_failure(self):
        """The importer closes its own connection when an insert fails."""
        owned = get_sqlite_connection(":memory:")

        with patch.object(
            sqlite_import, "get_sqlite_connection", return_value=owned
        ), patch.object(
            sqlite_import,
            "load_repositories",
            return_value=([("bad/repo", -1)], 0),
        ):
            with self.assertRaises(sqlite3.IntegrityError), \
                    redirect_stdout(io.StringIO()):
                import_repositories()

        with self.assertRaises(sqlite3.ProgrammingError):
            owned.execute("SELECT 1")

    def test_supplied_connection_stays_open(self):
        """A caller-supplied connection is not closed by the importer."""
        self.run_import(self.dataset, connection=self.connection)

        count = self.connection.execute(
            "SELECT COUNT(*) FROM repositories"
        ).fetchone()[0]
        self.assertEqual(count, 3)

    def test_import_to_file_database_persists(self):
        """Imported records persist in a file database after closing."""
        path = Path(self.temp_dir.name) / "persist.db"

        with patch.object(
            sqlite_import,
            "get_sqlite_connection",
            side_effect=lambda: get_sqlite_connection(str(path)),
        ):
            with redirect_stdout(io.StringIO()):
                import_repositories(data_file=self.dataset)

        reopened = sqlite3.connect(path)
        try:
            count = reopened.execute(
                "SELECT COUNT(*) FROM repositories"
            ).fetchone()[0]
        finally:
            reopened.close()

        self.assertEqual(count, 3)


if __name__ == "__main__":
    unittest.main()
