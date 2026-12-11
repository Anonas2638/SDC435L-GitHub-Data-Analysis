import unittest

from sqlite_db.sqlite_crud import (
    create_repository,
    delete_repository,
    read_repository,
    update_repository_watch_count,
)
from sqlite_db.sqlite_distribution import get_watch_count_distribution
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema


class TestSqliteWeek5CrudAndDistribution(unittest.TestCase):
    def setUp(self):
        self.conn = get_sqlite_connection(":memory:")
        initialize_schema(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_crud_and_delete_confirmation(self):
        self.assertTrue(create_repository("octocat/Hello-World", 15, connection=self.conn))
        self.assertEqual(
            read_repository("octocat/Hello-World", connection=self.conn)["watch_count"],
            15,
        )
        self.assertTrue(
            update_repository_watch_count("octocat/Hello-World", 40, connection=self.conn)
        )
        with self.assertRaises(ValueError):
            delete_repository("octocat/Hello-World", confirm=False, connection=self.conn)
        self.assertTrue(
            delete_repository("octocat/Hello-World", confirm=True, connection=self.conn)
        )
        self.assertIsNone(read_repository("octocat/Hello-World", connection=self.conn))

    def test_watch_count_distribution(self):
        create_repository("a/r0", 0, connection=self.conn)
        create_repository("a/r1", 5, connection=self.conn)
        create_repository("a/r2", 250, connection=self.conn)

        rows = get_watch_count_distribution(connection=self.conn)
        buckets = {r["bucket"]: r["repo_count"] for r in rows}
        self.assertEqual(buckets, {"0": 1, "1-10": 1, "101-1000": 1})


if __name__ == "__main__":
    unittest.main()