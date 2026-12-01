
# Author: Anosha Naseri
# Course: SDC435L
# Date: December 1, 2026
# Unit tests for Neo4j Repository Popularity Analysis

import unittest
from unittest.mock import Mock, patch
from io import StringIO

from neo4j_db.neo4j_popularity import (
    get_top_repositories,
    display_top_repositories,
)


class TestNeo4jPopularity(unittest.TestCase):

    def setUp(self):
        self.session = Mock()

        self.repositories = [
            {
                "repository": "FreeCodeCamp/FreeCodeCamp",
                "owner": "FreeCodeCamp",
                "watch_count": 90457,
            },
            {
                "repository": "firehol/netdata",
                "owner": "firehol",
                "watch_count": 13208,
            },
        ]

    def test_top_repositories(self):
        """Verify repository results are returned."""
        self.session.run.return_value.data.return_value = (
            self.repositories
        )

        result = get_top_repositories(self.session)

        self.assertEqual(result, self.repositories)

    def test_parameterized_limit(self):
        """Verify the requested limit is passed to Cypher."""
        get_top_repositories(self.session, limit=5)

        args, kwargs = self.session.run.call_args

        self.assertIn("LIMIT $limit", args[0])
        self.assertEqual(kwargs["limit"], 5)

    def test_descending_order_query(self):
        """Verify ranking and graph relationship query."""
        get_top_repositories(self.session)

        query = self.session.run.call_args[0][0]

        self.assertIn("ORDER BY watch_count DESC", query)
        self.assertIn("[:OWNS]", query)

    def test_empty_results(self):
        """Verify empty results are handled correctly."""
        with patch("sys.stdout", new_callable=StringIO) as output:
            display_top_repositories([])

        self.assertIn(
            "No repository records found.",
            output.getvalue()
        )

    def test_output_formatting(self):
        """Verify repository names and watch counts."""
        with patch("sys.stdout", new_callable=StringIO) as output:
            display_top_repositories(self.repositories)

        self.assertIn(
            "FreeCodeCamp/FreeCodeCamp",
            output.getvalue()
        )
        self.assertIn("90,457", output.getvalue())


if __name__ == "__main__":
    unittest.main()
