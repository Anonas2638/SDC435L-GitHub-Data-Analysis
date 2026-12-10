"""
Unit tests for the SQLite connection and schema modules.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

import io
import os
import sqlite3
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sqlite_db import sqlite_connection
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_popularity import (
    display_top_repositories,
    get_top_repositories,
)
from sqlite_db.sqlite_schema import display_schema, initialize_schema

MAX_SQLITE_INTEGER = 9223372036854775807


def environment_without_db_path():
    """Return a copy of the environment without SQLITE_DB_PATH."""
    return {
        key: value
        for key, value in os.environ.items()
        if key != "SQLITE_DB_PATH"
    }


def database_file(connection):
    """Return the file path of the connection's main database."""
    return connection.execute("PRAGMA database_list").fetchone()["file"]


class TestSQLiteConnection(unittest.TestCase):
    """Verify connection configuration and database path selection."""

    def test_in_memory_connection(self):
        """An explicit :memory: path opens a working connection."""
        connection = get_sqlite_connection(":memory:")

        try:
            result = connection.execute("SELECT 1 AS value").fetchone()
            self.assertEqual(result["value"], 1)
            self.assertEqual(database_file(connection), "")
        finally:
            connection.close()

    def test_explicit_database_path(self):
        """A supplied path is used and the database file is created."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "explicit.db"
            connection = get_sqlite_connection(str(path))

            try:
                self.assertEqual(
                    Path(database_file(connection)).resolve(),
                    path.resolve(),
                )
            finally:
                connection.close()

            self.assertTrue(path.exists())

    def test_environment_database_path(self):
        """SQLITE_DB_PATH overrides the default database location."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "environment.db"

            with patch.dict(os.environ, {"SQLITE_DB_PATH": str(path)}):
                connection = get_sqlite_connection()

            try:
                self.assertEqual(
                    Path(database_file(connection)).resolve(),
                    path.resolve(),
                )
            finally:
                connection.close()

    def test_explicit_path_takes_precedence_over_environment(self):
        """A path argument is used even when SQLITE_DB_PATH is set."""
        with TemporaryDirectory() as directory:
            env_path = Path(directory) / "environment.db"

            with patch.dict(os.environ, {"SQLITE_DB_PATH": str(env_path)}):
                connection = get_sqlite_connection(":memory:")

            try:
                self.assertEqual(database_file(connection), "")
                self.assertFalse(env_path.exists())
            finally:
                connection.close()

    def test_default_path_used_without_environment_variable(self):
        """Without SQLITE_DB_PATH the package default path is used."""
        with TemporaryDirectory() as directory:
            default_path = Path(directory) / "default.db"

            with patch.dict(
                os.environ, environment_without_db_path(), clear=True
            ), patch.object(
                sqlite_connection, "DEFAULT_DB_PATH", default_path
            ):
                connection = get_sqlite_connection()

            try:
                self.assertEqual(
                    Path(database_file(connection)).resolve(),
                    default_path.resolve(),
                )
            finally:
                connection.close()

    def test_empty_environment_variable_uses_default_path(self):
        """An empty SQLITE_DB_PATH does not open a temporary database."""
        with TemporaryDirectory() as directory:
            default_path = Path(directory) / "default.db"

            with patch.dict(
                os.environ, {"SQLITE_DB_PATH": ""}
            ), patch.object(
                sqlite_connection, "DEFAULT_DB_PATH", default_path
            ):
                connection = get_sqlite_connection()

            try:
                self.assertEqual(
                    Path(database_file(connection)).resolve(),
                    default_path.resolve(),
                )
            finally:
                connection.close()

    def test_row_factory_allows_name_and_index_access(self):
        """Rows support access by column name and by position."""
        connection = get_sqlite_connection(":memory:")

        try:
            self.assertIs(connection.row_factory, sqlite3.Row)
            row = connection.execute("SELECT 7 AS total").fetchone()
            self.assertEqual(row["total"], 7)
            self.assertEqual(row[0], 7)
        finally:
            connection.close()

    def test_foreign_keys_enabled(self):
        """Foreign key enforcement is turned on for each connection."""
        connection = get_sqlite_connection(":memory:")

        try:
            enabled = connection.execute("PRAGMA foreign_keys").fetchone()[0]
            self.assertEqual(enabled, 1)
        finally:
            connection.close()

    def test_unopenable_path_raises_sqlite_error(self):
        """A path in a missing directory raises a SQLite error."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing" / "database.db"

            with self.assertRaises(sqlite3.OperationalError):
                get_sqlite_connection(str(path))


class TestSQLiteSchema(unittest.TestCase):
    """Verify the repositories table, constraints, and index."""

    def setUp(self):
        self.connection = get_sqlite_connection(":memory:")
        initialize_schema(self.connection)

    def tearDown(self):
        self.connection.close()

    def insert(self, repo_name, watch_count):
        """Insert one repository inside a transaction."""
        with self.connection:
            self.connection.execute(
                "INSERT INTO repositories (repo_name, watch_count) "
                "VALUES (?, ?)",
                (repo_name, watch_count),
            )

    def test_table_columns(self):
        """The table has the expected columns, types, and keys."""
        columns = {
            row["name"]: row
            for row in self.connection.execute(
                "PRAGMA table_info(repositories)"
            )
        }

        self.assertEqual(set(columns), {"repo_name", "watch_count"})
        self.assertEqual(columns["repo_name"]["type"], "TEXT")
        self.assertEqual(columns["repo_name"]["pk"], 1)
        self.assertEqual(columns["repo_name"]["notnull"], 1)
        self.assertEqual(columns["watch_count"]["type"], "INTEGER")
        self.assertEqual(columns["watch_count"]["notnull"], 1)

    def test_watch_count_index(self):
        """The descending watch count index exists on watch_count."""
        indexes = [
            row["name"]
            for row in self.connection.execute(
                "PRAGMA index_list(repositories)"
            )
        ]
        self.assertIn("idx_repositories_watch_count", indexes)

        details = self.connection.execute(
            "PRAGMA index_xinfo(idx_repositories_watch_count)"
        ).fetchall()
        key_columns = [row for row in details if row["key"] == 1]

        self.assertEqual(len(key_columns), 1)
        self.assertEqual(key_columns[0]["name"], "watch_count")
        self.assertEqual(key_columns[0]["desc"], 1)

    def test_repeated_initialization_preserves_data(self):
        """Initializing an existing schema keeps tables and rows."""
        self.insert("google/guava", 100)

        initialize_schema(self.connection)
        initialize_schema(self.connection)

        count = self.connection.execute(
            "SELECT COUNT(*) FROM repositories"
        ).fetchone()[0]
        index_count = self.connection.execute(
            "SELECT COUNT(*) FROM sqlite_master "
            "WHERE type = 'index' AND name = 'idx_repositories_watch_count'"
        ).fetchone()[0]

        self.assertEqual(count, 1)
        self.assertEqual(index_count, 1)

    def test_duplicate_repository_rejected(self):
        """The primary key rejects a second row with the same name."""
        self.insert("google/guava", 100)

        with self.assertRaises(sqlite3.IntegrityError):
            self.insert("google/guava", 200)

        watch_count = self.connection.execute(
            "SELECT watch_count FROM repositories WHERE repo_name = ?",
            ("google/guava",),
        ).fetchone()[0]
        self.assertEqual(watch_count, 100)

    def test_invalid_watch_counts_rejected(self):
        """Negative, decimal, and text watch counts fail the CHECK."""
        for value in (-1, 2.5, "abc", "1.5"):
            with self.subTest(value=value):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.insert(f"owner/repo-{value}", value)

        count = self.connection.execute(
            "SELECT COUNT(*) FROM repositories"
        ).fetchone()[0]
        self.assertEqual(count, 0)

    def test_null_values_rejected(self):
        """NULL repository names and watch counts are rejected."""
        for repo_name, watch_count in ((None, 1), ("owner/repo", None)):
            with self.subTest(repo_name=repo_name, watch_count=watch_count):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.insert(repo_name, watch_count)

    def test_integer_boundaries(self):
        """Zero and the signed 64-bit maximum are stored as integers."""
        self.insert("owner/zero", 0)
        self.insert("owner/maximum", MAX_SQLITE_INTEGER)

        rows = self.connection.execute(
            "SELECT watch_count, typeof(watch_count) AS kind "
            "FROM repositories ORDER BY watch_count"
        ).fetchall()

        self.assertEqual(
            [(row[0], row[1]) for row in rows],
            [(0, "integer"), (MAX_SQLITE_INTEGER, "integer")],
        )

        # Values above the signed 64-bit range cannot be bound.
        with self.assertRaises(OverflowError):
            self.insert("owner/overflow", MAX_SQLITE_INTEGER + 1)

    def test_integer_affinity_converts_numeric_text(self):
        """Lossless numeric text is stored as an integer by SQLite.

        INTEGER column affinity converts '10' before the CHECK runs,
        so the importer's validation is the primary type safeguard.
        """
        self.insert("owner/text-number", "10")

        row = self.connection.execute(
            "SELECT watch_count, typeof(watch_count) FROM repositories"
        ).fetchone()
        self.assertEqual((row[0], row[1]), (10, "integer"))

    def test_display_schema_output(self):
        """The schema display lists both columns and the index."""
        output = io.StringIO()

        with redirect_stdout(output):
            display_schema(self.connection)

        text = output.getvalue()
        self.assertIn("repo_name", text)
        self.assertIn("watch_count", text)
        self.assertIn("idx_repositories_watch_count", text)

    def test_popularity_analysis_compatibility(self):
        """Anosha's popularity analysis works with this schema."""
        with self.connection:
            self.connection.executemany(
                "INSERT INTO repositories VALUES (?, ?)",
                [
                    ("google/guava", 500),
                    ("facebook/react", 300),
                    ("github/hub", 200),
                ],
            )

        results = get_top_repositories(self.connection, 2)

        self.assertEqual(
            [(row["repo_name"], row["watch_count"]) for row in results],
            [("google/guava", 500), ("facebook/react", 300)],
        )
        self.assertAlmostEqual(results[0]["watch_percentage"], 50.0)

        output = io.StringIO()
        with redirect_stdout(output):
            display_top_repositories(self.connection, 2)

        self.assertIn("Combined contribution: 80.00%", output.getvalue())
        self.assertNotIn("failed", output.getvalue())


if __name__ == "__main__":
    unittest.main()
