import unittest
from unittest.mock import MagicMock, patch

from neo4j_db.neo4j_crud import (
    create_repository,
    delete_repository,
    extract_owner_from_repo,
    read_repositories,
    update_repository_watch_count,
)
from neo4j_db.related_repo_analysis import analyze_related_repositories


class TestNeo4jDb(unittest.TestCase):
    def test_extract_owner_from_repo(self):
        self.assertEqual(extract_owner_from_repo("octocat/hello-world"), "octocat")
        self.assertEqual(extract_owner_from_repo("standalone-repo"), "standalone-repo")

    @patch("neo4j_db.neo4j_crud.get_neo4j_driver")
    def test_create_repository(self, mock_get_driver):
        mock_record = {"repo_name": "octocat/repo1", "owner": "octocat", "watch_count": 15}
        mock_session = MagicMock()
        mock_session.run.return_value.single.return_value = mock_record

        mock_driver = MagicMock()
        mock_driver.session.return_value.__enter__.return_value = mock_session
        mock_get_driver.return_value.__enter__.return_value = mock_driver

        result = create_repository("octocat/repo1", watch_count=15)
        self.assertEqual(result["repo_name"], "octocat/repo1")
        self.assertEqual(result["watch_count"], 15)

    @patch("neo4j_db.neo4j_crud.get_neo4j_driver")
    def test_read_update_delete_repository(self, mock_get_driver):
        mock_session = MagicMock()
        mock_session.run.return_value.__iter__.return_value = [
            {"repo_name": "octocat/repo1", "owner": "octocat", "watch_count": 15}
        ]
        mock_session.run.return_value.single.side_effect = [
            {"repo_name": "octocat/repo1", "watch_count": 42},
            {"deleted": 1},
        ]

        mock_driver = MagicMock()
        mock_driver.session.return_value.__enter__.return_value = mock_session
        mock_get_driver.return_value.__enter__.return_value = mock_driver

        rows = read_repositories(limit=5)
        self.assertEqual(len(rows), 1)

        updated = update_repository_watch_count("octocat/repo1", 42)
        self.assertEqual(updated["watch_count"], 42)

        deleted = delete_repository("octocat/repo1")
        self.assertEqual(deleted, 1)

    @patch("neo4j_db.related_repo_analysis.get_neo4j_driver")
    def test_analyze_related_repositories(self, mock_get_driver):
        mock_session = MagicMock()
        mock_session.run.return_value.__iter__.return_value = [
            {"related_repo": "octocat/repo2", "shared_owner": "octocat", "watch_count": 90}
        ]

        mock_driver = MagicMock()
        mock_driver.session.return_value.__enter__.return_value = mock_session
        mock_get_driver.return_value.__enter__.return_value = mock_driver

        related = analyze_related_repositories("octocat/repo1", limit=5)
        self.assertEqual(related[0]["related_repo"], "octocat/repo2")


if __name__ == "__main__":
    unittest.main()