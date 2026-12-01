
# Author: Anosha Naseri
# Course: SDC435L
# Date: December 1, 2026
# Week 4 - Feature 1: Repository Popularity Analysis
# Objective: Identify the top 10 GitHub repositories by watch count.

import os
from neo4j.exceptions import Neo4jError, DriverError
from neo4j_db.neo4j_connection import get_neo4j_driver


def get_top_repositories(session, limit=10):
    """Retrieve the most popular repositories using Cypher."""

    query = """
    MATCH (o:Owner)-[:OWNS]->(r:Repository)
    RETURN r.repo_name AS repository,
           o.name AS owner,
           r.watch_count AS watch_count
    ORDER BY watch_count DESC, repository ASC
    LIMIT $limit
    """

    return session.run(query, limit=limit).data()


def display_top_repositories(repositories):
    """Display repository popularity results in a formatted table."""

    print("\n" + "=" * 90)
    print("TOP 10 GITHUB REPOSITORIES BY WATCH COUNT")
    print("=" * 90)

    if not repositories:
        print("No repository records found.")
        return

    print(f"{'Rank':<6}{'Repository':<45}{'Owner':<22}{'Watches':>12}")
    print("-" * 90)

    for rank, repo in enumerate(repositories, start=1):
        print(
            f"{rank:<6}"
            f"{repo['repository']:<45}"
            f"{repo['owner']:<22}"
            f"{repo['watch_count']:>12,}"
        )

    print("=" * 90)


def analyze_repository_popularity():
    """Connect to Neo4j and execute the popularity analysis."""

    database = os.getenv("NEO4J_DATABASE", "neo4j")

    try:
        with get_neo4j_driver() as driver:
            with driver.session(database=database) as session:
                repositories = get_top_repositories(session)

        display_top_repositories(repositories)

    except (Neo4jError, DriverError, ValueError) as error:
        print(f"Neo4j popularity analysis failed: {error}")


if __name__ == "__main__":
    analyze_repository_popularity()
