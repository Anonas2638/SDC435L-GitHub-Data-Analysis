"""CRUD operations for GitHub repositories stored in Neo4j.

Based on the Neo4j CRUD feature contributed by Omari Johnson (PR #13),
aligned with the graph model used by the importer and analyses:
(:Owner {name})-[:OWNS]->(:Repository {repo_name, watch_count}).
"""

from input_validation import validate_repository_name, validate_watch_count

# Neo4j stores integers as signed 64-bit values.
MAX_NEO4J_INTEGER = 9223372036854775807


def validate_neo4j_watch_count(watch_count):
    """Validate a watch count against Neo4j's integer limits."""
    count = validate_watch_count(watch_count)

    if count > MAX_NEO4J_INTEGER:
        raise ValueError(
            f"Watch count cannot exceed {MAX_NEO4J_INTEGER}."
        )

    return count


def get_owner_name(repo_name):
    """Return the owner portion of an owner/repository name."""
    return repo_name.split("/", 1)[0]


def _create_repository_tx(transaction, repo_name, owner_name, watch_count):
    """Create a repository and its ownership link if it does not exist."""
    query = """
    OPTIONAL MATCH (existing:Repository {repo_name: $repo_name})
    WITH existing
    WHERE existing IS NULL
    MERGE (o:Owner {name: $owner_name})
    CREATE (r:Repository {repo_name: $repo_name, watch_count: $watch_count})
    CREATE (o)-[:OWNS]->(r)
    RETURN r.repo_name AS repo_name
    """

    record = transaction.run(
        query,
        repo_name=repo_name,
        owner_name=owner_name,
        watch_count=watch_count,
    ).single()

    return record is not None


def create_repository(session, repo_name, watch_count):
    """Create a repository only if it does not already exist."""
    repo_name = validate_repository_name(repo_name)
    watch_count = validate_neo4j_watch_count(watch_count)

    return session.execute_write(
        _create_repository_tx,
        repo_name,
        get_owner_name(repo_name),
        watch_count,
    )


def read_repository(session, repo_name):
    """Retrieve a repository and its owner, or None if not found."""
    repo_name = validate_repository_name(repo_name)

    query = """
    MATCH (r:Repository {repo_name: $repo_name})
    OPTIONAL MATCH (o:Owner)-[:OWNS]->(r)
    RETURN r.repo_name AS repo_name,
           o.name AS owner,
           r.watch_count AS watch_count
    """

    record = session.run(query, repo_name=repo_name).single()
    return record.data() if record else None


def _update_repository_tx(transaction, repo_name, watch_count):
    """Set the watch count of an existing repository."""
    query = """
    MATCH (r:Repository {repo_name: $repo_name})
    SET r.watch_count = $watch_count
    RETURN r.repo_name AS repo_name
    """

    record = transaction.run(
        query,
        repo_name=repo_name,
        watch_count=watch_count,
    ).single()

    return record is not None


def update_repository(session, repo_name, watch_count):
    """Update an existing repository's watch count."""
    repo_name = validate_repository_name(repo_name)
    watch_count = validate_neo4j_watch_count(watch_count)

    return session.execute_write(
        _update_repository_tx,
        repo_name,
        watch_count,
    )


def _delete_repository_tx(transaction, repo_name):
    """Delete a repository and remove its owner if no repositories remain."""
    delete_query = """
    MATCH (r:Repository {repo_name: $repo_name})
    OPTIONAL MATCH (o:Owner)-[:OWNS]->(r)
    DETACH DELETE r
    RETURN o.name AS owner_name
    """

    record = transaction.run(delete_query, repo_name=repo_name).single()

    if record is None:
        return False

    # Remove owners left without repositories to keep the graph clean.
    if record["owner_name"] is not None:
        cleanup_query = """
        MATCH (o:Owner {name: $owner_name})
        WHERE NOT (o)-[:OWNS]->()
        DELETE o
        """
        transaction.run(
            cleanup_query,
            owner_name=record["owner_name"],
        ).consume()

    return True


def delete_repository(session, repo_name):
    """Delete a repository only if it exists."""
    repo_name = validate_repository_name(repo_name)

    return session.execute_write(_delete_repository_tx, repo_name)
