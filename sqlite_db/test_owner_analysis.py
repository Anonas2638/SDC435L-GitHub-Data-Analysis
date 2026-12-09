"""
Unit tests for the SQLite repository owner analysis.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

import io
import sqlite3
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from sqlite_db import owner_analysis
from sqlite_db.owner_analysis import (
    analyze_repository_owners,
    display_owner_distribution,
    display_ownership_overview,
    display_top_owners,
    get_owner_distribution,
    get_ownership_overview,
    get_top_owners,
)
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema

# google: 3 repositories; airbnb and facebook tie with 2;
# alpha and zeta own one repository each.
SAMPLE_REPOSITORIES = [
    ("google/guava", 100),
    ("google/gson", 200),
    ("google/protobuf", 300),
    ("facebook/react", 50),
    ("facebook/jest", 51),
    ("airbnb/javascript", 10),
    ("airbnb/lottie", 20),
    ("zeta/tool", 1),
    ("alpha/tool", 3),
]


def capture_output(function, *args, **kwargs):
    """Run a function and return everything it printed."""
    output = io.StringIO()

    with redirect_stdout(output):
        function(*args, **kwargs)

    return output.getvalue()


class OwnerAnalysisTestCase(unittest.TestCase):
    """Provide an in-memory database loaded with sample repositories."""

    def setUp(self):
        self.connection = get_sqlite_connection(":memory:")
        self.addCleanup(self.connection.close)
        initialize_schema(self.connection)

        with self.connection:
            self.connection.executemany(
                "INSERT INTO repositories VALUES (?, ?)",
                SAMPLE_REPOSITORIES,
            )

    def clear_repositories(self):
        with self.connection:
            self.connection.execute("DELETE FROM repositories")


class TestOwnerQueries(OwnerAnalysisTestCase):
    """Verify the SQL aggregation queries."""

    def test_ownership_overview(self):
        """Totals count every repository and each distinct owner."""
        overview = get_ownership_overview(self.connection)

        self.assertEqual(overview["total_repositories"], 9)
        self.assertEqual(overview["total_owners"], 5)

    def test_top_owner_ranking_and_tie_breaking(self):
        """Owners rank by repository count, then alphabetically."""
        owners = get_top_owners(self.connection)

        self.assertEqual(
            [(row["owner_name"], row["repository_count"]) for row in owners],
            [
                ("google", 3),
                ("airbnb", 2),
                ("facebook", 2),
                ("alpha", 1),
                ("zeta", 1),
            ],
        )

    def test_total_and_average_watch_counts(self):
        """Each owner's total and average watch counts are correct."""
        owners = {
            row["owner_name"]: row
            for row in get_top_owners(self.connection)
        }

        self.assertEqual(owners["google"]["total_watches"], 600)
        self.assertAlmostEqual(owners["google"]["average_watches"], 200.0)
        self.assertEqual(owners["facebook"]["total_watches"], 101)
        self.assertAlmostEqual(owners["facebook"]["average_watches"], 50.5)
        self.assertEqual(owners["airbnb"]["total_watches"], 30)
        self.assertAlmostEqual(owners["airbnb"]["average_watches"], 15.0)

    def test_average_is_rounded_to_two_decimals(self):
        """Average watch counts are rounded to two decimal places."""
        # alpha: (3 + 1 + 0) / 3 = 1.333... rounds to 1.33.
        with self.connection:
            self.connection.executemany(
                "INSERT INTO repositories VALUES (?, ?)",
                [("alpha/second", 1), ("alpha/third", 0)],
            )

        owners = {
            row["owner_name"]: row
            for row in get_top_owners(self.connection)
        }
        self.assertEqual(owners["alpha"]["average_watches"], 1.33)

    def test_parameterized_limit(self):
        """The limit controls how many owners are returned."""
        for limit, expected in ((1, 1), (3, 3), (100, 5)):
            with self.subTest(limit=limit):
                self.assertEqual(
                    len(get_top_owners(self.connection, limit)), expected
                )

    def test_invalid_limits_rejected(self):
        """Non-positive, non-integer, and boolean limits are rejected."""
        for limit in (0, -1, 2.5, "10", None, True, False):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    get_top_owners(self.connection, limit)

    def test_owner_names_are_case_sensitive(self):
        """Owners differing only by case are counted separately."""
        with self.connection:
            self.connection.execute(
                "INSERT INTO repositories VALUES ('Google/other', 5)"
            )

        overview = get_ownership_overview(self.connection)
        self.assertEqual(overview["total_owners"], 6)

    def test_ownership_distribution(self):
        """Single and multiple ownership statistics are correct."""
        distribution = get_owner_distribution(self.connection)

        self.assertEqual(distribution["total_owners"], 5)
        self.assertEqual(distribution["single_repository_owners"], 2)
        self.assertEqual(distribution["multiple_repository_owners"], 3)
        self.assertAlmostEqual(distribution["average_repositories"], 1.8)
        self.assertEqual(distribution["maximum_repositories"], 3)

    def test_empty_database(self):
        """Queries on an empty table return zeros and no owners."""
        self.clear_repositories()

        overview = get_ownership_overview(self.connection)
        distribution = get_owner_distribution(self.connection)

        self.assertEqual(tuple(overview), (0, 0))
        self.assertEqual(get_top_owners(self.connection), [])
        self.assertEqual(tuple(distribution), (0, 0, 0, 0, 0))


class TestOwnerDisplay(OwnerAnalysisTestCase):
    """Verify formatted console output."""

    def test_overview_output(self):
        output = capture_output(
            display_ownership_overview,
            get_ownership_overview(self.connection),
        )

        self.assertIn("Total repositories: 9", output)
        self.assertIn("Unique owners: 5", output)

    def test_top_owner_table_output(self):
        output = capture_output(
            display_top_owners, get_top_owners(self.connection)
        )
        lines = output.splitlines()
        google_line = next(line for line in lines if "google" in line)

        self.assertIn("TOP REPOSITORY OWNERS", output)
        self.assertTrue(google_line.startswith("1"))
        self.assertIn("600", google_line)
        self.assertIn("200.00", google_line)
        self.assertLess(
            output.index("airbnb"), output.index("facebook")
        )

    def test_large_numbers_use_thousands_separators(self):
        with self.connection:
            self.connection.execute(
                "UPDATE repositories SET watch_count = 1234567 "
                "WHERE repo_name = 'zeta/tool'"
            )

        output = capture_output(
            display_top_owners, get_top_owners(self.connection)
        )

        self.assertIn("1,234,567", output)
        self.assertIn("1,234,567.00", output)

    def test_distribution_output(self):
        output = capture_output(
            display_owner_distribution,
            get_owner_distribution(self.connection),
        )

        self.assertIn("Owners with one repository: 2 (40.00%)", output)
        self.assertIn("Owners with multiple repositories: 3 (60.00%)", output)
        self.assertIn("Average repositories per owner: 1.80", output)
        self.assertIn("Maximum repositories owned: 3", output)

    def test_empty_database_output(self):
        """An empty table prints zeros without dividing by zero."""
        self.clear_repositories()

        output = capture_output(analyze_repository_owners, self.connection)

        self.assertIn("Total repositories: 0", output)
        self.assertIn("No repository owners found.", output)
        self.assertIn("Owners with one repository: 0 (0.00%)", output)
        self.assertNotIn("failed", output)


class TestAnalyzeRepositoryOwners(OwnerAnalysisTestCase):
    """Verify the complete analysis, error handling, and connections."""

    def test_complete_analysis_output(self):
        output = capture_output(analyze_repository_owners, self.connection)

        self.assertIn("REPOSITORY OWNERSHIP OVERVIEW", output)
        self.assertIn("TOP REPOSITORY OWNERS", output)
        self.assertIn("REPOSITORY OWNERSHIP DISTRIBUTION", output)
        self.assertNotIn("failed", output)

    def test_missing_table_is_reported(self):
        """A missing repositories table is reported, not raised."""
        with self.connection:
            self.connection.execute("DROP TABLE repositories")

        output = capture_output(analyze_repository_owners, self.connection)

        self.assertIn("Repository owner analysis failed", output)
        self.assertIn("no such table", output)

    def test_integer_overflow_is_reported(self):
        """A SUM overflow from extreme watch counts is reported."""
        maximum = 9223372036854775807

        with self.connection:
            self.connection.execute(
                "INSERT INTO repositories VALUES ('big/one', ?)", (maximum,)
            )
            self.connection.execute(
                "INSERT INTO repositories VALUES ('big/two', ?)", (maximum,)
            )

        output = capture_output(analyze_repository_owners, self.connection)

        self.assertIn(
            "Repository owner analysis failed: integer overflow", output
        )

    def test_connection_failure_is_reported(self):
        """A failure to open the database is reported, not raised."""
        with patch.object(
            owner_analysis,
            "get_sqlite_connection",
            side_effect=sqlite3.OperationalError("unable to open database"),
        ):
            output = capture_output(analyze_repository_owners)

        self.assertIn(
            "Repository owner analysis failed: unable to open database",
            output,
        )

    def test_supplied_connection_stays_open(self):
        """A caller-supplied connection is not closed by the analysis."""
        capture_output(analyze_repository_owners, self.connection)

        count = self.connection.execute(
            "SELECT COUNT(*) FROM repositories"
        ).fetchone()[0]
        self.assertEqual(count, 9)

    def test_owned_connection_is_closed(self):
        """A connection opened by the analysis is closed afterwards."""
        owned = get_sqlite_connection(":memory:")
        initialize_schema(owned)

        with patch.object(
            owner_analysis, "get_sqlite_connection", return_value=owned
        ):
            capture_output(analyze_repository_owners)

        with self.assertRaises(sqlite3.ProgrammingError):
            owned.execute("SELECT 1")

    def test_owned_connection_is_closed_after_error(self):
        """The analysis closes its own connection after a query error."""
        owned = get_sqlite_connection(":memory:")

        with patch.object(
            owner_analysis, "get_sqlite_connection", return_value=owned
        ):
            output = capture_output(analyze_repository_owners)

        self.assertIn("Repository owner analysis failed", output)
        with self.assertRaises(sqlite3.ProgrammingError):
            owned.execute("SELECT 1")


if __name__ == "__main__":
    unittest.main()
