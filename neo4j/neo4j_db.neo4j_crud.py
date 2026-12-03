from neo4j_db.neo4j_connection import get_neo4j_driver


def create_repository(name, owner="", language="", watch_count=0):
    driver = get_neo4j_driver()
    query = """
    MERGE (o:Owner {name: $owner})
    MERGE (r:Repository {name: $name})
    SET r.language = $language, r.watch_count = $watch_count
    MERGE (o)-[:OWNS]->(r)
    RETURN r.name AS name, r.language AS language, r.watch_count AS watch_count
    """
    with driver.session() as session:
        rec = session.run(
            query, name=name, owner=owner, language=language, watch_count=watch_count
        ).single()
        return dict(rec) if rec else None


def read_repositories(limit=20):
    driver = get_neo4j_driver()
    query = """
    MATCH (r:Repository)
    OPTIONAL MATCH (o:Owner)-[:OWNS]->(r)
    RETURN r.name AS name, o.name AS owner, r.language AS language, r.watch_count AS watch_count
    LIMIT $limit
    """
    with driver.session() as session:
        return [dict(row) for row in session.run(query, limit=limit)]


def update_repository_watch_count(name, watch_count):
    driver = get_neo4j_driver()
    query = """
    MATCH (r:Repository {name: $name})
    SET r.watch_count = $watch_count
    RETURN r.name AS name, r.watch_count AS watch_count
    """
    with driver.session() as session:
        rec = session.run(query, name=name, watch_count=watch_count).single()
        return dict(rec) if rec else None


def delete_repository(name):
    driver = get_neo4j_driver()
    query = """
    MATCH (r:Repository {name: $name})
    DETACH DELETE r
    RETURN count(r) AS deleted
    """
    with driver.session() as session:
        rec = session.run(query, name=name).single()
        return rec["deleted"] if rec else 0