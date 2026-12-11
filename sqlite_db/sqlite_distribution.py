from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema


def get_watch_count_distribution(connection=None, db_path=None):
    owns_conn = False
    if connection is None:
        connection = get_sqlite_connection(db_path)
        initialize_schema(connection)
        owns_conn = True

    query = """
        SELECT
            CASE
                WHEN watch_count = 0 THEN '0'
                WHEN watch_count BETWEEN 1 AND 10 THEN '1-10'
                WHEN watch_count BETWEEN 11 AND 100 THEN '11-100'
                WHEN watch_count BETWEEN 101 AND 1000 THEN '101-1000'
                ELSE '1001+'
            END AS bucket,
            COUNT(*) AS repo_count,
            MIN(watch_count) AS min_watches,
            MAX(watch_count) AS max_watches,
            ROUND(AVG(watch_count), 2) AS avg_watches
        FROM repositories
        GROUP BY bucket
        ORDER BY MIN(watch_count) ASC
    """
    try:
        cur = connection.execute(query)
        return [dict(row) for row in cur.fetchall()]
    finally:
        if owns_conn:
            connection.close()