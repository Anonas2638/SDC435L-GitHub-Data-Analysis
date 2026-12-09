
"""Reusable SQLite connection for the GitHub Data Analysis project."""

import os
import sqlite3
from pathlib import Path


# Store the database inside the SQLite package directory.
DEFAULT_DB_PATH = Path(__file__).resolve().parent / "github_archive.db"


def get_sqlite_connection(db_path=None):
    """Create and return a configured SQLite database connection."""

    # Allow custom database paths for testing and deployment.
    # An empty SQLITE_DB_PATH falls back to the default because
    # sqlite3.connect("") opens a temporary database that is
    # discarded when the connection closes.
    if db_path is None:
        db_path = os.getenv("SQLITE_DB_PATH") or str(DEFAULT_DB_PATH)

    connection = sqlite3.connect(db_path, timeout=10.0)

    try:
        # Allow query results to be accessed by column name.
        connection.row_factory = sqlite3.Row

        # Enforce foreign key constraints for future schema extensions.
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    except Exception:
        connection.close()
        raise


def test_connection():
    """Verify SQLite connectivity and display database information."""

    connection = get_sqlite_connection()

    try:
        result = connection.execute(
            "SELECT sqlite_version() AS version"
        ).fetchone()

        database = connection.execute(
            "PRAGMA database_list"
        ).fetchone()

        print("SQLite connection successful!")
        print(f"SQLite version: {result['version']}")
        print(f"Database path: {database['file']}")

    finally:
        connection.close()


if __name__ == "__main__":
    test_connection()
