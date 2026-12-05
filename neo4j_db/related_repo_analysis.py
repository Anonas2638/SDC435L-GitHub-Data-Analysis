"""Find repositories related to a target through a shared owner.

Based on the related repository analysis contributed by Omari Johnson
(PR #13), updated to use the repo_name property from the graph model.
"""

import os

from neo4j.exceptions import Neo4jError, DriverError

from input_validation import validate_repository_name
from neo4j_db.neo4j_connection import get_neo4j_driver
from neo4j_db.neo4j_crud import read_repository


def get_related_repositories(session, repo_name, limit=10):
    """Return other repositories owned by the target repository's owner."""
    repo_name = validate_repository_name(repo_name)

    query = """
    MATCH (target:Repository {repo_name: $repo_name})
          <-[:OWNS]-(owner:Owner)-[:OWNS]->(related:Repository)
    WHERE related <> target
    RETURN related.repo_name AS repository,
           owner.name AS owner,
           related.watch_count AS watch_count
    ORDER BY watch_count DESC, repository ASC
    LIMIT $limit
    """

    return session.run(query, repo_name=repo_name, limit=limit).data()


def display_related_repositories(target, related):
    """Display related repositories in a formatted table."""
    print("\n" + "=" * 80)
    print("RELATED REPOSITORIES BY SHARED OWNER")
    print("=" * 80)

    print(f"Target repository: {target['repo_name']}")
    print(f"Owner: {target['owner']}")

    if not related:
        print("\nNo other repositories share this owner.")
        print("=" * 80)
        return

    print(f"\n{'Rank':<6}{'Repository':<55}{'Watches':>12}")
    print("-" * 80)

    for rank, repo in enumerate(related, start=1):
        print(
            f"{rank:<6}"
            f"{repo['repository']:<55}"
            f"{repo['watch_count']:>12,}"
        )

    print("=" * 80)


def analyze_related_repositories(session, repo_name):
    """Look up a repository and display repositories with the same owner."""
    target = read_repository(session, repo_name)

    if target is None:
        print(f"Repository not found: {repo_name}")
        return

    related = get_related_repositories(session, target["repo_name"])
    display_related_repositories(target, related)


def main():
    """Prompt for a repository and run the analysis."""
    database = os.getenv("NEO4J_DATABASE", "neo4j")
    repo_name = input("Enter repository name (owner/repository): ")

    try:
        with get_neo4j_driver() as driver:
            with driver.session(database=database) as session:
                analyze_related_repositories(session, repo_name)

    except (Neo4jError, DriverError, ValueError) as error:
        print(f"Related repository analysis failed: {error}")


if __name__ == "__main__":
    main()
