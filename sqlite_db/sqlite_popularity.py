
"""
SQLite Repository Popularity Analysis
Author: Anosha Naseri
Course: SDC435L - Week 5
"""

import sqlite3


def get_top_repositories(connection, limit=10):
    """Retrieve the most popular repositories and their watch percentages."""

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    query = """
        SELECT
            repo_name,
            watch_count,
            COALESCE(
                ROUND(
                    watch_count * 100.0 /
                    NULLIF((SELECT SUM(watch_count)
                            FROM repositories), 0),
                    2
                ),
                0.0
            ) AS watch_percentage
        FROM repositories
        ORDER BY watch_count DESC, repo_name ASC
        LIMIT ?
    """

    cursor = connection.execute(query, (limit,))
    return cursor.fetchall()


def display_top_repositories(connection, limit=10):
    """Display repository popularity analysis."""

    try:
        repositories = get_top_repositories(connection, limit)

        print("\n" + "=" * 95)
        print("TOP GITHUB REPOSITORIES BY WATCH COUNT")
        print("=" * 95)

        if not repositories:
            print("No repositories found.")
            return

        print(f"{'Rank':<6}{'Repository':<60}"
              f"{'Watches':>14}{'Share (%)':>15}")

        print("-" * 95)

        for rank, (name, watches, percentage) in enumerate(
                repositories, start=1):

            print(f"{rank:<6}{name:<60}"
                  f"{watches:>14,}{percentage:>14.2f}%")

        total_watches = connection.execute(
            "SELECT COALESCE(SUM(watch_count), 0) FROM repositories"
        ).fetchone()[0]

        top_watches = sum(row[1] for row in repositories)

        contribution = (
            top_watches / total_watches * 100
            if total_watches else 0
        )

        print("-" * 95)
        print(f"Total dataset watches: {total_watches:,}")
        print(f"Top repositories watches: {top_watches:,}")
        print(f"Combined contribution: {contribution:.2f}%")
        print("=" * 95)

    except (sqlite3.Error, ValueError) as error:
        print(f"Popularity analysis failed: {error}")
