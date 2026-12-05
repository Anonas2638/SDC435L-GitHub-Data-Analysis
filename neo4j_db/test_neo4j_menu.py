"""Unit tests for related repository analysis and the Neo4j menu."""

import unittest
from io import StringIO
from unittest.mock import Mock, patch

from neo4j.exceptions import ServiceUnavailable

from neo4j_db import neo4j_menu
from neo4j_db.related_repo_analysis import (
    analyze_related_repositories,
    get_related_repositories,
)

TARGET = {"repo_name": "google/guava", "owner": "google", "watch_count": 100}
RELATED = [
    {"repository": "google/gson", "owner": "google", "watch_count": 900},
    {"repository": "google/auto", "owner": "google", "watch_count": 50},
]


class TestRelatedRepositoryAnalysis(unittest.TestCase):
    """Verify shared-owner repository lookups."""

    def test_query_uses_repo_name_and_excludes_target(self):
        session = Mock()
        session.run.return_value.data.return_value = RELATED

        result = get_related_repositories(session, "google/guava", limit=5)

        self.assertEqual(result, RELATED)
        query = session.run.call_args.args[0]
        self.assertIn("repo_name: $repo_name", query)
        self.assertIn("related <> target", query)
        self.assertEqual(session.run.call_args.kwargs["limit"], 5)

    @patch("sys.stdout", new_callable=StringIO)
    @patch("neo4j_db.related_repo_analysis.get_related_repositories")
    @patch("neo4j_db.related_repo_analysis.read_repository")
    def test_displays_related_repositories(
        self, mock_read, mock_related, mock_stdout
    ):
        mock_read.return_value = TARGET
        mock_related.return_value = RELATED

        analyze_related_repositories(Mock(), "google/guava")

        output = mock_stdout.getvalue()
        self.assertIn("Owner: google", output)
        self.assertIn("google/gson", output)
        self.assertIn("900", output)

    @patch("sys.stdout", new_callable=StringIO)
    @patch("neo4j_db.related_repo_analysis.get_related_repositories")
    @patch("neo4j_db.related_repo_analysis.read_repository")
    def test_missing_target_is_reported(
        self, mock_read, mock_related, mock_stdout
    ):
        mock_read.return_value = None

        analyze_related_repositories(Mock(), "google/missing")

        self.assertIn("Repository not found", mock_stdout.getvalue())
        mock_related.assert_not_called()

    @patch("sys.stdout", new_callable=StringIO)
    @patch("neo4j_db.related_repo_analysis.get_related_repositories")
    @patch("neo4j_db.related_repo_analysis.read_repository")
    def test_no_related_repositories(
        self, mock_read, mock_related, mock_stdout
    ):
        mock_read.return_value = TARGET
        mock_related.return_value = []

        analyze_related_repositories(Mock(), "google/guava")

        self.assertIn("No other repositories", mock_stdout.getvalue())


class TestNeo4jMenu(unittest.TestCase):
    """Verify menu routing, input validation, and error handling."""

    @patch("sys.stdout", new_callable=StringIO)
    @patch("builtins.input", side_effect=["bad name", "google/guava", "abc", "10"])
    @patch.object(neo4j_menu, "create_repository", return_value=True)
    def test_create_reprompts_until_input_is_valid(
        self, mock_create, _mock_input, mock_stdout
    ):
        session = Mock()

        self.assertTrue(neo4j_menu.handle_choice("2", session))

        mock_create.assert_called_once_with(session, "google/guava", 10)
        output = mock_stdout.getvalue()
        self.assertIn("owner/repository format", output)
        self.assertIn("Repository created successfully.", output)

    @patch("sys.stdout", new_callable=StringIO)
    @patch("builtins.input", side_effect=["google/guava", "no"])
    @patch.object(neo4j_menu, "delete_repository")
    def test_delete_requires_confirmation(
        self, mock_delete, _mock_input, mock_stdout
    ):
        neo4j_menu.handle_choice("5", Mock())

        mock_delete.assert_not_called()
        self.assertIn("Deletion cancelled.", mock_stdout.getvalue())

    @patch.object(neo4j_menu, "analyze_repository_popularity")
    @patch.object(neo4j_menu, "analyze_repository_owners")
    def test_analysis_options_are_routed(self, mock_owners, mock_popularity):
        neo4j_menu.handle_choice("6", Mock())
        neo4j_menu.handle_choice("7", Mock())

        mock_popularity.assert_called_once()
        mock_owners.assert_called_once()

    @patch("sys.stdout", new_callable=StringIO)
    def test_exit_and_invalid_options(self, mock_stdout):
        self.assertFalse(neo4j_menu.handle_choice("9", Mock()))
        self.assertTrue(neo4j_menu.handle_choice("x", Mock()))
        self.assertIn("Invalid option", mock_stdout.getvalue())

    @patch("sys.stdout", new_callable=StringIO)
    @patch("builtins.input", side_effect=["3", "google/guava", "9"])
    @patch.object(neo4j_menu, "read_repository")
    @patch.object(neo4j_menu, "get_neo4j_driver")
    def test_database_errors_do_not_exit_menu(
        self, mock_driver, mock_read, _mock_input, mock_stdout
    ):
        mock_read.side_effect = ServiceUnavailable("connection lost")

        neo4j_menu.neo4j_menu()

        output = mock_stdout.getvalue()
        self.assertIn("Database operation failed: connection lost", output)
        self.assertIn("Returning to main menu.", output)
        mock_driver.return_value.__exit__.assert_called_once()

    @patch("sys.stdout", new_callable=StringIO)
    @patch.object(
        neo4j_menu,
        "get_neo4j_driver",
        side_effect=ValueError("NEO4J_PASSWORD environment variable is required."),
    )
    def test_missing_password_is_reported(self, _mock_driver, mock_stdout):
        neo4j_menu.neo4j_menu()

        self.assertIn(
            "Unable to connect to Neo4j: NEO4J_PASSWORD", mock_stdout.getvalue()
        )


if __name__ == "__main__":
    unittest.main()
