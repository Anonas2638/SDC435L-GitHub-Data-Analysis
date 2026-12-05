"""Unit tests for Neo4j repository CRUD operations."""

import unittest
from unittest.mock import Mock

from neo4j_db.neo4j_crud import (
    MAX_NEO4J_INTEGER,
    create_repository,
    delete_repository,
    get_owner_name,
    read_repository,
    update_repository,
    validate_neo4j_watch_count,
)


def make_session(transaction):
    """Create a mock session that runs write functions with a transaction."""
    session = Mock()
    session.execute_write.side_effect = (
        lambda function, *args: function(transaction, *args)
    )
    return session


class TestNeo4jWatchCountValidation(unittest.TestCase):
    """Verify Neo4j integer limits."""

    def test_accepts_zero_and_maximum(self):
        self.assertEqual(validate_neo4j_watch_count(0), 0)
        self.assertEqual(
            validate_neo4j_watch_count(MAX_NEO4J_INTEGER),
            MAX_NEO4J_INTEGER,
        )

    def test_rejects_values_beyond_limit(self):
        for value in (MAX_NEO4J_INTEGER + 1, -1, "10", True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_neo4j_watch_count(value)

    def test_owner_name_comes_from_repository_name(self):
        self.assertEqual(get_owner_name("google/guava"), "google")


class TestNeo4jCreate(unittest.TestCase):
    """Verify repository creation."""

    def test_create_new_repository(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = {
            "repo_name": "google/guava"
        }
        session = make_session(transaction)

        self.assertTrue(create_repository(session, " google/guava ", 100))

        query = transaction.run.call_args.args[0]
        kwargs = transaction.run.call_args.kwargs
        self.assertIn("Repository {repo_name: $repo_name", query)
        self.assertNotIn("r.name", query)
        self.assertEqual(kwargs["repo_name"], "google/guava")
        self.assertEqual(kwargs["owner_name"], "google")
        self.assertEqual(kwargs["watch_count"], 100)

    def test_create_existing_repository_returns_false(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = None
        session = make_session(transaction)

        self.assertFalse(create_repository(session, "google/guava", 100))

    def test_invalid_input_is_rejected_before_database_access(self):
        session = Mock()

        for name, count in (("no-owner", 1), ("", 1), ("a/b", -5)):
            with self.subTest(name=name, count=count):
                with self.assertRaises(ValueError):
                    create_repository(session, name, count)

        session.execute_write.assert_not_called()


class TestNeo4jRead(unittest.TestCase):
    """Verify repository lookup."""

    def test_read_existing_repository(self):
        session = Mock()
        record = Mock()
        record.data.return_value = {
            "repo_name": "google/guava",
            "owner": "google",
            "watch_count": 100,
        }
        session.run.return_value.single.return_value = record

        result = read_repository(session, "google/guava")

        self.assertEqual(result["owner"], "google")
        query = session.run.call_args.args[0]
        self.assertIn("repo_name: $repo_name", query)
        self.assertEqual(
            session.run.call_args.kwargs["repo_name"], "google/guava"
        )

    def test_read_missing_repository_returns_none(self):
        session = Mock()
        session.run.return_value.single.return_value = None

        self.assertIsNone(read_repository(session, "google/missing"))

    def test_read_rejects_invalid_name(self):
        session = Mock()

        with self.assertRaises(ValueError):
            read_repository(session, "bad name")

        session.run.assert_not_called()


class TestNeo4jUpdate(unittest.TestCase):
    """Verify watch count updates."""

    def test_update_existing_repository(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = {
            "repo_name": "google/guava"
        }
        session = make_session(transaction)

        self.assertTrue(update_repository(session, "google/guava", 250))
        self.assertEqual(transaction.run.call_args.kwargs["watch_count"], 250)

    def test_update_missing_repository_returns_false(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = None
        session = make_session(transaction)

        self.assertFalse(update_repository(session, "google/missing", 250))

    def test_update_rejects_out_of_range_count(self):
        session = Mock()

        with self.assertRaises(ValueError):
            update_repository(session, "google/guava", MAX_NEO4J_INTEGER + 1)

        session.execute_write.assert_not_called()


class TestNeo4jDelete(unittest.TestCase):
    """Verify repository deletion and owner cleanup."""

    def test_delete_existing_repository_cleans_up_owner(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = {
            "owner_name": "google"
        }
        session = make_session(transaction)

        self.assertTrue(delete_repository(session, "google/guava"))

        self.assertEqual(transaction.run.call_count, 2)
        cleanup_call = transaction.run.call_args_list[1]
        self.assertIn("NOT (o)-[:OWNS]->()", cleanup_call.args[0])
        self.assertEqual(cleanup_call.kwargs["owner_name"], "google")

    def test_delete_missing_repository_returns_false(self):
        transaction = Mock()
        transaction.run.return_value.single.return_value = None
        session = make_session(transaction)

        self.assertFalse(delete_repository(session, "google/missing"))
        self.assertEqual(transaction.run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
