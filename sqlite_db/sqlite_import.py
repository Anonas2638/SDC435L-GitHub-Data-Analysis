
"""
Import GitHub repository data into the SQLite database.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

from pathlib import Path
import sqlite3

import orjson

from input_validation import (
    validate_repository_name,
    parse_watch_count,
)
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema


DATA_FILE = Path(__file__).resolve().parent.parent / "Sample_Repos.json"
MAX_RECORDS = 1000
MAX_WATCH_COUNT = 9223372036854775807


def load_repositories(data_file=None):
    """Read and validate repository records from the JSON Lines dataset."""

    if data_file is None:
        data_file = DATA_FILE

    repositories = []
    invalid_records = 0

    with Path(data_file).open("r", encoding="utf-8-sig") as file:
        for line in file:

            if len(repositories) >= MAX_RECORDS:
                break

            if not line.strip():
                continue

            try:
                record = orjson.loads(line)

                repo_name = validate_repository_name(
                    record.get("repo_name")
                )

                watch_count = parse_watch_count(
                    record.get("watch_count")
                )

                # SQLite stores integers as signed 64-bit values.
                if watch_count > MAX_WATCH_COUNT:
                    raise ValueError(
                        "Watch count exceeds SQLite integer limit."
                    )

                repositories.append(
                    (repo_name, watch_count)
                )

            except (ValueError, TypeError, AttributeError):
                invalid_records += 1

    return repositories, invalid_records


def insert_repositories(connection, repositories):
    """Insert validated records without overwriting existing data."""

    query = """
        INSERT INTO repositories (repo_name, watch_count)
        VALUES (?, ?)
        ON CONFLICT(repo_name) DO NOTHING
    """

    # Execute all inserts within a single transaction.
    with connection:
        cursor = connection.executemany(
            query,
            repositories
        )

    inserted_records = cursor.rowcount
    existing_records = len(repositories) - inserted_records

    return inserted_records, existing_records


def import_repositories(connection=None, data_file=None):
    """Initialize the schema and import validated repository records."""

    owns_connection = connection is None

    try:
        repositories, invalid_records = load_repositories(data_file)

        if owns_connection:
            connection = get_sqlite_connection()

        initialize_schema(connection)

        inserted_records, existing_records = insert_repositories(
            connection,
            repositories
        )

        total_records = connection.execute(
            "SELECT COUNT(*) FROM repositories"
        ).fetchone()[0]

        print("\nSQLite import completed successfully.")
        print(f"Valid records processed: {len(repositories):,}")
        print(f"Invalid records skipped: {invalid_records:,}")
        print(f"New records inserted: {inserted_records:,}")
        print(f"Existing records skipped: {existing_records:,}")
        print(f"Total database records: {total_records:,}")

        return {
            "valid_records": len(repositories),
            "invalid_records": invalid_records,
            "inserted_records": inserted_records,
            "existing_records": existing_records,
            "total_records": total_records,
        }

    finally:
        # Close only connections created by this function.
        if owns_connection and connection is not None:
            connection.close()


if __name__ == "__main__":
    try:
        import_repositories()

    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"SQLite import failed: {error}")
        raise SystemExit(1)
