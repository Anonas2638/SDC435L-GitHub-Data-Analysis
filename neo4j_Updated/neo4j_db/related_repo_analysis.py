from neo4j_db.neo4j_connection import get_neo4j_driver


def analyze_related_repositories(repo_name: str, limit: int = 10, database: str | None = None):
    query = """
    MATCH (target:Repository {repo_name: $repo_name})
    MATCH (target)<-[:OWNS]-(owner:Owner)-[:OWNS]->(related:Repository)
    WHERE related.repo_name <> target.repo_name
    RETURN related.repo_name AS related_repo,
           owner.name AS shared_owner,
           related.watch_count AS watch_count
    ORDER BY related.watch_count DESC
    LIMIT $limit
    """
    with get_neo4j_driver() as driver:
        with driver.session(database=database) as session:
            return [dict(row) for row in session.run(query, repo_name=repo_name, limit=limit)]