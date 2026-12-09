
"""
SQLite database schema for the GitHub Data Analysis project.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

from sqlite_db.sqlite_connection import get_sqlite_connection


def initialize_schema(connection):
    """Create the repositories table and analysis index."""

    with connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS repositories (
                repo_name TEXT PRIMARY KEY NOT NULL,
                watch_count INTEGER NOT NULL
                    CHECK (
                        typeof(watch_count) = 'integer'
                        AND watch_count >= 0
                    )
            )
        """)

        # Support popularity ranking and watch count analysis.
        connection.execute("""
            CREATE INDEX IF NOT EXISTS
                idx_repositories_watch_count
            ON repositories (watch_count DESC)
        """)


def display_schema(connection):
    """Display repository table columns and indexes."""

    print("\nSQLite Repository Table")
    print("=" * 60)

    columns = connection.execute(
        "PRAGMA table_info(repositories)"
    ).fetchall()

    for column in columns:
        print(
            f"Column: {column['name']:<15} "
            f"Type: {column['type']:<10} "
            f"Not null: {column['notnull']} "
            f"Primary key: {column['pk']}"
        )

    print("\nRepository Indexes")
    print("=" * 60)

    indexes = connection.execute(
        "PRAGMA index_list(repositories)"
    ).fetchall()

    for index in indexes:
        print(f"Index: {index['name']}")


def main():
    """Initialize and verify the SQLite database schema."""

    connection = get_sqlite_connection()

    try:
        initialize_schema(connection)
        print("SQLite database schema initialized successfully!")
        display_schema(connection)

    finally:
        connection.close()


if __name__ == "__main__":
    main()
