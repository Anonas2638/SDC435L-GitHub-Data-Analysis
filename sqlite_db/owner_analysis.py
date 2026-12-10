
"""
SQLite Repository Owner Analysis.
Author: Sherika Fayson
Course: SDC435L - Week 5
"""

import sqlite3

from sqlite_db.sqlite_connection import get_sqlite_connection


def get_ownership_overview(connection):
    """Retrieve total repositories and distinct repository owners."""

    query = """
        SELECT
            COUNT(*) AS total_repositories,
            COUNT(DISTINCT SUBSTR(
                repo_name, 1, INSTR(repo_name, '/') - 1
            )) AS total_owners
        FROM repositories
    """

    return connection.execute(query).fetchone()


def get_top_owners(connection, limit=10):
    """Rank repository owners by the number of repositories."""

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        raise ValueError("Limit must be a positive integer.")

    query = """
        SELECT
            SUBSTR(
                repo_name, 1, INSTR(repo_name, '/') - 1
            ) AS owner_name,
            COUNT(*) AS repository_count,
            SUM(watch_count) AS total_watches,
            ROUND(AVG(watch_count), 2) AS average_watches
        FROM repositories
        GROUP BY owner_name
        ORDER BY repository_count DESC, owner_name ASC
        LIMIT ?
    """

    return connection.execute(query, (limit,)).fetchall()


def get_owner_distribution(connection):
    """Calculate repository ownership distribution statistics."""

    query = """
        WITH owner_counts AS (
            SELECT
                SUBSTR(
                    repo_name, 1, INSTR(repo_name, '/') - 1
                ) AS owner_name,
                COUNT(*) AS repository_count
            FROM repositories
            GROUP BY owner_name
        )
        SELECT
            COUNT(*) AS total_owners,
            COALESCE(SUM(
                CASE WHEN repository_count = 1
                    THEN 1 ELSE 0 END
            ), 0) AS single_repository_owners,
            COALESCE(SUM(
                CASE WHEN repository_count > 1
                    THEN 1 ELSE 0 END
            ), 0) AS multiple_repository_owners,
            COALESCE(
                ROUND(AVG(repository_count), 2), 0
            ) AS average_repositories,
            COALESCE(
                MAX(repository_count), 0
            ) AS maximum_repositories
        FROM owner_counts
    """

    return connection.execute(query).fetchone()


def display_ownership_overview(overview):
    """Display general repository ownership statistics."""

    print("\n" + "=" * 80)
    print("REPOSITORY OWNERSHIP OVERVIEW")
    print("=" * 80)

    print(f"Total repositories: {overview[0]:,}")
    print(f"Unique owners: {overview[1]:,}")


def display_top_owners(owners):
    """Display the highest-ranked repository owners."""

    print("\n" + "=" * 80)
    print("TOP REPOSITORY OWNERS")
    print("=" * 80)

    if not owners:
        print("No repository owners found.")
        return

    print(
        f"{'Rank':<6}"
        f"{'Owner':<25}"
        f"{'Repositories':>14}"
        f"{'Total Watches':>17}"
        f"{'Avg Watches':>16}"
    )

    print("-" * 80)

    for rank, owner in enumerate(owners, start=1):
        name, count, total, average = owner

        print(
            f"{rank:<6}"
            f"{name:<25}"
            f"{count:>14,}"
            f"{total:>17,}"
            f"{average:>16,.2f}"
        )

    print("-" * 80)


def display_owner_distribution(distribution):
    """Display single and multiple repository ownership statistics."""

    total, single, multiple, average, maximum = distribution

    single_percentage = single / total * 100 if total else 0
    multiple_percentage = multiple / total * 100 if total else 0

    print("\n" + "=" * 80)
    print("REPOSITORY OWNERSHIP DISTRIBUTION")
    print("=" * 80)

    print(
        f"Owners with one repository: "
        f"{single:,} ({single_percentage:.2f}%)"
    )

    print(
        f"Owners with multiple repositories: "
        f"{multiple:,} ({multiple_percentage:.2f}%)"
    )

    print(f"Average repositories per owner: {average:.2f}")
    print(f"Maximum repositories owned: {maximum:,}")

    print("=" * 80)


def analyze_repository_owners(connection=None):
    """Execute and display all repository owner analyses."""

    owns_connection = connection is None

    try:
        if owns_connection:
            connection = get_sqlite_connection()

        overview = get_ownership_overview(connection)
        owners = get_top_owners(connection)
        distribution = get_owner_distribution(connection)

        display_ownership_overview(overview)
        display_top_owners(owners)
        display_owner_distribution(distribution)

    except (sqlite3.Error, ValueError) as error:
        print(f"Repository owner analysis failed: {error}")

    finally:
        if owns_connection and connection is not None:
            connection.close()


if __name__ == "__main__":
    analyze_repository_owners()
