from neo4j_db.neo4j_connection import get_neo4j_driver


def extract_owner_from_repo(repo_name: str) -> str:
    if "/" in repo_name:
        return repo_name.split("/", 1)[0].strip()
    return repo_name.strip()


def create_repository(repo_name: str, watch_count: int = 0, database: str | None = None):
    owner_name = extract_owner_from_repo(repo_name)
    query = """
    MERGE (o:Owner {name: $owner_name})
    MERGE (r:Repository {repo_name: $repo_name})
    SET r.watch_count = $watch_count
    MERGE (o)-[:OWNS]->(r)
    RETURN r.repo_name AS repo_name, o.name AS owner, r.watch_count AS watch_count
    """
    with get_neo4j_driver() as driver:
        with driver.session(database=database) as session:
            rec = session.run(
                query,
                repo_name=repo_name,
                owner_name=owner_name,
                watch_count=watch_count,
            ).single()
            return dict(rec) if rec else None


def read_repositories(limit: int = 20, database: str | None = None):
    query = """
    MATCH (r:Repository)
    OPTIONAL MATCH (o:Owner)-[:OWNS]->(r)
    RETURN r.repo_name AS repo_name, o.name AS owner, r.watch_count AS watch_count
    LIMIT $limit
    """
    with get_neo4j_driver() as driver:
        with driver.session(database=database) as session:
            return [dict(row) for row in session.run(query, limit=limit)]


def update_repository_watch_count(repo_name: str, watch_count: int, database: str | None = None):
    query = """
    MATCH (r:Repository {repo_name: $repo_name})
    SET r.watch_count = $watch_count
    RETURN r.repo_name AS repo_name, r.watch_count AS watch_count
    """
    with get_neo4j_driver() as driver:
        with driver.session(database=database) as session:
            rec = session.run(query, repo_name=repo_name, watch_count=watch_count).single()
            return dict(rec) if rec else None


def delete_repository(repo_name: str, database: str | None = None) -> int:
    query = """
    MATCH (r:Repository {repo_name: $repo_name})
    DETACH DELETE r
    RETURN count(r) AS deleted
    """
    with get_neo4j_driver() as driver:
        with driver.session(database=database) as session:
            rec = session.run(query, repo_name=repo_name).single()
            return rec["deleted"] if rec else 0