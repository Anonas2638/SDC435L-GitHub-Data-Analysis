
"""
Unit Tests for SQLite Popularity Analysis
Author: Anosha Naseri
Course: SDC435L - Week 5
"""

import sqlite3
import unittest
import io
from contextlib import redirect_stdout

from sqlite_db.sqlite_popularity import (
    get_top_repositories,
    display_top_repositories
)


class TestSQLitePopularity(unittest.TestCase):

    def setUp(self):
        """Create a temporary in-memory database."""

        self.connection = sqlite3.connect(":memory:")

        self.connection.execute("""
            CREATE TABLE repositories (
                repo_name TEXT PRIMARY KEY,
                watch_count INTEGER NOT NULL
            )
        """)

        self.connection.executemany(
            "INSERT INTO repositories VALUES (?, ?)",
            [
                ("google/repo1", 500),
                ("facebook/repo2", 300),
                ("github/repo3", 150),
                ("Microsoft/repo4", 50)
            ]
        )

        self.connection.commit()

    def tearDown(self):
        """Close the temporary database."""

        self.connection.close()

    def test_descending_order(self):
        """Verify repositories are ranked by watch count."""

        results = get_top_repositories(self.connection)

        self.assertEqual(results[0][0], "google/repo1")
        self.assertEqual(results[0][1], 500)
        self.assertEqual(results[-1][1], 50)

    def test_limit(self):
        """Verify the requested result limit."""

        results = get_top_repositories(self.connection, 2)

        self.assertEqual(len(results), 2)

    def test_watch_percentage(self):
        """Verify individual percentage calculations."""

        results = get_top_repositories(self.connection)

        self.assertAlmostEqual(results[0][2], 50.0)
        self.assertAlmostEqual(results[1][2], 30.0)

    def test_total_percentage(self):
        """Verify all repository percentages total 100."""

        results = get_top_repositories(self.connection)

        total = sum(row[2] for row in results)

        self.assertAlmostEqual(total, 100.0)

    def test_empty_database(self):
        """Verify empty database handling."""

        self.connection.execute("DELETE FROM repositories")

        results = get_top_repositories(self.connection)

        self.assertEqual(results, [])

    def test_zero_watch_counts(self):
        """Prevent division-by-zero errors."""

        self.connection.execute(
            "UPDATE repositories SET watch_count = 0"
        )

        results = get_top_repositories(self.connection)

        self.assertTrue(all(row[2] == 0 for row in results))

    def test_invalid_limit(self):
        """Reject invalid result limits."""

        for limit in (0, -1, "10", 2.5):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    get_top_repositories(
                        self.connection, limit
                    )

    def test_tie_breaking(self):
        """Verify alphabetical ordering for equal watches."""

        self.connection.execute(
            "UPDATE repositories SET watch_count = 100"
        )

        results = get_top_repositories(self.connection)

        names = [row[0] for row in results]

        self.assertEqual(names, sorted(names))

    def test_output_formatting(self):
        """Verify formatted analysis output."""

        output = io.StringIO()

        with redirect_stdout(output):
            display_top_repositories(self.connection, 2)

        result = output.getvalue()

        self.assertIn("google/repo1", result)
        self.assertIn("50.00%", result)
        self.assertIn("Combined contribution: 80.00%", result)

    def test_database_error_handling(self):
        """Verify database errors are handled gracefully."""

        self.connection.execute("DROP TABLE repositories")

        output = io.StringIO()

        with redirect_stdout(output):
            display_top_repositories(self.connection)

        self.assertIn(
            "Popularity analysis failed",
            output.getvalue()
        )


if __name__ == "__main__":
    unittest.main()
