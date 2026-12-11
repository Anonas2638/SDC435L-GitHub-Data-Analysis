import sqlite3

from input_validation import validate_repository_name, validate_watch_count
from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema


def _prepare_connection(connection=None, db_path=None):
    if connection is not None:
        return connection, False
    conn = get_sqlite_connection(db_path)
    initialize_schema(conn)
    return conn, True


def create_repository(repo_name, watch_count, connection=None, db_path=None):
    clean_name = validate_repository_name(repo_name)
    clean_watches = validate_watch_count(watch_count)
    conn, owns_conn = _prepare_connection(connection, db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO repositories (repo_name, watch_count) VALUES (?, ?)",
                (clean_name, clean_watches),
            )
        return True
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"Could not create repository '{clean_name}': {exc}") from exc
    finally:
        if owns_conn:
            conn.close()


def read_repository(repo_name, connection=None, db_path=None):
    clean_name = validate_repository_name(repo_name)
    conn, owns_conn = _prepare_connection(connection, db_path)
    try:
        cur = conn.execute(
            "SELECT repo_name, watch_count FROM repositories WHERE repo_name = ?",
            (clean_name,),
        )
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        if owns_conn:
            conn.close()


def update_repository_watch_count(repo_name, watch_count, connection=None, db_path=None):
    clean_name = validate_repository_name(repo_name)
    clean_watches = validate_watch_count(watch_count)
    conn, owns_conn = _prepare_connection(connection, db_path)
    try:
        with conn:
            cur = conn.execute(
                "UPDATE repositories SET watch_count = ? WHERE repo_name = ?",
                (clean_watches, clean_name),
            )
        return cur.rowcount > 0
    finally:
        if owns_conn:
            conn.close()


def delete_repository(repo_name, confirm=False, connection=None, db_path=None):
    if not confirm:
        raise ValueError("Deletion cancelled: confirmation is required before deleting a repository.")
    clean_name = validate_repository_name(repo_name)
    conn, owns_conn = _prepare_connection(connection, db_path)
    try:
        with conn:
            cur = conn.execute(
                "DELETE FROM repositories WHERE repo_name = ?",
                (clean_name,),
            )
        return cur.rowcount > 0
    finally:
        if owns_conn:
            conn.close()