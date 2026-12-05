"""Unit tests for Cassandra authentication configuration."""

import os
import unittest
from unittest.mock import Mock, patch

from cassandra.auth import PlainTextAuthProvider

from cassandra_db import cassandra_connection
from cassandra_db.cassandra_connection import (
    get_auth_provider,
    get_cassandra_connection,
)

CREDENTIAL_VARIABLES = ("CASSANDRA_USERNAME", "CASSANDRA_PASSWORD")


def environment_without_credentials():
    """Return a copy of the environment with Cassandra credentials removed."""
    return {
        key: value
        for key, value in os.environ.items()
        if key not in CREDENTIAL_VARIABLES
    }


class TestCassandraAuthProvider(unittest.TestCase):
    """Verify that credentials are read from the environment correctly."""

    def test_no_credentials_returns_none(self):
        """Without credentials, connect without an auth provider."""
        with patch.dict(os.environ, environment_without_credentials(), clear=True):
            self.assertIsNone(get_auth_provider())

    def test_both_credentials_return_plain_text_provider(self):
        """A username and password create a PlainTextAuthProvider."""
        credentials = {
            "CASSANDRA_USERNAME": "github_app",
            "CASSANDRA_PASSWORD": "example-password",
        }

        with patch.dict(os.environ, credentials):
            provider = get_auth_provider()

        self.assertIsInstance(provider, PlainTextAuthProvider)
        self.assertEqual(provider.username, "github_app")
        self.assertEqual(provider.password, "example-password")

    def test_username_without_password_raises_error(self):
        """A partial configuration fails instead of connecting anonymously."""
        environment = environment_without_credentials()
        environment["CASSANDRA_USERNAME"] = "github_app"

        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaises(ValueError):
                get_auth_provider()

    def test_password_without_username_raises_error(self):
        """A password alone is rejected as an incomplete configuration."""
        environment = environment_without_credentials()
        environment["CASSANDRA_PASSWORD"] = "example-password"

        with patch.dict(os.environ, environment, clear=True):
            with self.assertRaises(ValueError):
                get_auth_provider()


class TestCassandraConnection(unittest.TestCase):
    """Verify that the cluster receives the configured auth provider."""

    @patch.object(cassandra_connection, "Cluster")
    def test_cluster_receives_auth_provider(self, mock_cluster_class):
        """The auth provider is passed to the Cassandra cluster."""
        credentials = {
            "CASSANDRA_USERNAME": "github_app",
            "CASSANDRA_PASSWORD": "example-password",
        }

        with patch.dict(os.environ, credentials):
            cluster, session = get_cassandra_connection()

        provider = mock_cluster_class.call_args.kwargs["auth_provider"]
        self.assertIsInstance(provider, PlainTextAuthProvider)
        self.assertIs(cluster, mock_cluster_class.return_value)
        self.assertIs(session, cluster.connect.return_value)

    @patch.object(cassandra_connection, "Cluster")
    def test_failed_connection_shuts_down_cluster(self, mock_cluster_class):
        """Cluster resources are released when authentication fails."""
        mock_cluster = Mock()
        mock_cluster.connect.side_effect = Exception("Bad credentials")
        mock_cluster_class.return_value = mock_cluster

        with patch.dict(os.environ, environment_without_credentials(), clear=True):
            with self.assertRaises(Exception):
                get_cassandra_connection()

        mock_cluster.shutdown.assert_called_once()


if __name__ == "__main__":
    unittest.main()
