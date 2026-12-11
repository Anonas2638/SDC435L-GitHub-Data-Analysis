# SDC435L – GitHub Data Analysis Group Project

## Project Overview

This ECPI University SDC435L group project develops a modular
Python command-line application to explore GitHub Archive
repository data using five database technologies over five weeks:

- Redis (key-value)
- MongoDB (document)
- Cassandra (wide-column)
- Neo4j (graph)
- SQLite (relational)

The application provides a centralized entry point through
`main.py`, with separate modules for database connectivity,
dataset imports, CRUD operations, and repository data analysis.

Weeks 1, 2, and 3 have been implemented, tested, and submitted.
Week 4 introduces Neo4j graph database integration. Database
connectivity, graph schema initialization, dataset importing,
CRUD operations, three graph analysis features, and central menu
integration have been implemented and tested locally.

Week 5 completes SQLite relational database integration, including
connection, schema, JSON Lines import, CRUD, three analysis
features, and central menu integration. All five database
integrations are implemented. Final SQLite runtime validation was
completed in VCASTLE Windows on December 11, 2026. Full
cross-database runtime regression testing remains
environment-dependent.

## Development Status

| Week | Database | Status |
| --- | --- | --- |
| 1 | Redis | Complete and submitted |
| 2 | MongoDB | Complete and submitted |
| 3 | Cassandra | Complete and submitted |
| 4 | Neo4j | Implemented; local integration and VCASTLE Windows Neo4j testing complete |
| 5 | SQLite | Implemented; Windows SQLite and main-menu navigation tested |

---

## Week 1: Redis Integration

Redis stores repository records as JSON strings using keys
formatted as `github:repo:owner/repository`.

### Redis Implemented Features

- Local Redis connection and connectivity verification.
- JSON Lines dataset import of up to 1,000 valid records.
- Interactive Create, Read, Update, and Delete operations.
- Duplicate repository prevention.
- Repository popularity analysis.
- Top 10 repository owners.
- Repository watch count statistics.
- Repository name length analysis module.
- Integration with the central application menu.

### Data Import

The `redis_db/import_repositories.py` module reads
`Sample_Repos.json` from the project root.

The importer validates repository names and watch counts,
skips invalid records, and uses conditional insertion
(`nx=True`) to prevent existing records from being overwritten.

Import results report:

- Valid records processed.
- Newly imported repositories.
- Existing repositories.
- Invalid records skipped.

### Redis Analysis Modules

| Module | Purpose |
| -------- | --------- |
| `repository_popularity.py` | Top 10 repositories by watch count |
| `owner_analysis.py` | Top 10 repository owners |
| `repository_statistics.py` | Watch count descriptive statistics |
| `repo_name_length_analysis.py` | Repository name length analysis |

The original Redis popularity analysis was also tested
against 277,771 records in the initial development environment.

The integrated application uses a reproducible
1,000-record sample.

---

## Week 2: MongoDB Integration

MongoDB stores repository records as BSON documents in the
`GitHubArchive` database and `Repositories` collection.

Default connection:

`mongodb://localhost:27017/`

### Connection and Import

- Reusable database connection and collection functions.
- Connectivity verification and error handling.
- Repository name and watch count validation.
- Integer conversion for watch counts.
- Non-destructive imports using `$setOnInsert` and upsert.
- Unique ascending index on `repo_name`.
- Descending index on `watch_count`.

### CRUD Operations

The `mongodb_db/mongo_crud.py` module provides interactive
repository management using:

- `insert_one()`
- `find_one()`
- `update_one()`
- `delete_one()`

The application validates repository identifiers and watch
counts, rejects duplicates, requests confirmation before
deletion, and handles missing repositories.

### MongoDB Analysis Modules

| Module | Purpose |
| -------- | --------- |
| `mongo_repository_analysis.py` | Top 10 repositories by watch count |
| `mongo_name_analysis.py` | Five longest and shortest repository names |
| `mongo_watch_distribution.py` | Watch count distribution and percentages |

The original MongoDB popularity analysis was tested with
400,000 records before being refactored to use the shared
database connection and existing collection data.

The integrated implementation was tested using 1,000 documents.

---

## Week 3: Cassandra Integration

Cassandra stores repository records using a wide-column
database model and Cassandra Query Language (CQL).

### Database Configuration

| Setting | Value |
| --------- | ------- |
| Host | 127.0.0.1 |
| Port | 9042 |
| Keyspace | github_archive |
| Table | repositories |
| Primary key | repo_name |
| Repository name type | TEXT |
| Watch count type | INT |
| Replication factor | 1 |
| Consistency level | ONE |

The replication and consistency settings are intended for
the local, single-node development environment rather than
a production deployment.

### Cassandra Implemented Features

- Reusable Cassandra connection and session management.
- Optional `PlainTextAuthProvider` authentication using
  environment-based credentials.
- Keyspace and table configuration.
- JSON Lines dataset import.
- Prepared CQL statements.
- Conditional insertion using `IF NOT EXISTS`.
- Interactive Create, Read, Update, and Delete operations.
- Repository name and watch count validation.
- Cassandra integer range validation.
- Three repository analysis features.
- Central application menu integration.
- Automated watch count distribution tests.

### Analysis Features

The `cassandra_db/cassandra_analysis.py` module provides:

1. Top 10 repositories ranked by watch count.
2. Longest and shortest repository names, including
   average repository name length.
3. Watch count distribution across defined ranges.

The watch count distribution implementation was corrected
to ensure each repository is assigned to the appropriate
watch count range.

### Development Environments

Cassandra development was performed using two environments:

| Component | Local macOS | ECPI VCASTLE |
| ----------- | ------------- | -------------- |
| Operating system | macOS | Ubuntu Linux |
| Python | 3.13 | 3.8.10 |
| Cassandra | 5.0.9 | 4.0.5 |
| Deployment | Docker | Local installation |
| Python driver | 3.29.3 | 3.29.3 |

Dependency compatibility should be verified when installing
the updated application in either environment.

---

## Week 4: Neo4j Integration

Week 4 introduces Neo4j, a graph database used to model and
analyze relationships between GitHub repository owners and
their repositories.

Unlike the previous database implementations, Neo4j represents
data using nodes, relationships, and properties. Cypher queries
allow the application to analyze connected data directly.

### Neo4j Database Configuration

| Configuration | Value |
| --- | --- |
| Database | Neo4j Community Edition |
| Server Version | 5.26.33 |
| Python Driver | neo4j 5.28.2 |
| Database Name | neo4j |
| Bolt URI | bolt://localhost:7687 |
| Browser URL | <http://localhost:7474> |
| Import Record Limit | 1,000 |
| Import Batch Size | 100 |

Database credentials are configured through environment
variables rather than hardcoded into the application.

### Graph Database Design

The graph consists of two node labels and one relationship type.

#### Owner Node

- Label: `Owner`
- Property: `name`
- Unique identifier: `name`

#### Repository Node

- Label: `Repository`
- Property: `repo_name`
- Property: `watch_count`
- Unique identifier: `repo_name`

#### Ownership Relationship

- Type: `OWNS`
- Direction: Owner to Repository
- Cardinality: One-to-many

```mermaid
graph LR
    O["Owner: google"] -->|OWNS| R1["Repository: google/repo1"]
    O -->|OWNS| R2["Repository: google/repo2"]
    O -->|OWNS| R3["Repository: google/repo3"]
```

The intended graph model assigns each repository to one owner, while
an owner may own multiple repositories. The diagram uses illustrative
repository names. Ownership cardinality is maintained by application
logic rather than the uniqueness constraints alone.

The following uniqueness constraints prevent duplicate
owner and repository identifiers:

- `owner_name_unique`
- `repository_name_unique`

### Connection and Schema Initialization

The `neo4j_connection.py` module provides a reusable database
driver configured through environment variables.

The connection module:

- Requires a database password through an environment variable.
- Verifies connectivity before returning the driver.
- Releases driver resources if connectivity verification fails.
- Supports configurable connection and database settings.

The `neo4j_schema.py` module initializes uniqueness constraints
using `CREATE CONSTRAINT IF NOT EXISTS`, allowing schema
initialization to be repeated safely.

### Neo4j Data Import

The `neo4j_import.py` module imports repository records from
`Sample_Repos.json` into Neo4j.

The import process:

- Uses `orjson` for optimized JSON decoding.
- Reuses the shared repository name and watch count validators.
- Extracts owner names from repository identifiers.
- Converts numeric watch count strings into integers.
- Rejects watch counts exceeding Neo4j's signed 64-bit
  integer limit.
- Processes up to 1,000 valid records.
- Writes records in batches of 100 using parameterized
  Cypher queries.
- Uses `MERGE` to prevent duplicate nodes and ownership
  relationships during repeated imports.
- Uses `ON CREATE SET` to preserve existing repository
  watch counts.
- Reports valid records, invalid records, newly created
  nodes, and newly created relationships.

### Neo4j Implemented Features

| Feature | Module | Status |
| --- | --- | --- |
| Database connection | neo4j_connection.py | Complete |
| Graph schema initialization | neo4j_schema.py | Complete |
| JSON dataset import | neo4j_import.py | Complete |
| Feature 1: Top repositories by watch count | neo4j_popularity.py | Complete |
| Feature 2: Repository Owner Relationship Analysis | owner_analysis.py | Complete |
| Feature 3: Related repository analysis | related_repo_analysis.py | Complete |
| CRUD operations | neo4j_crud.py | Complete |
| Interactive menu integration | neo4j_menu.py | Complete |

### Neo4j CRUD Operations

The `neo4j_crud.py` module manages repositories using the same graph
model as the importer and analyses:
`(:Owner {name})-[:OWNS]->(:Repository {repo_name, watch_count})`.

- **Create** adds a repository and links it to its owner. The owner
  is derived from the `owner/repository` name, as in the importer.
  Existing repositories are not overwritten.
- **Read** returns the repository name, owner, and watch count.
- **Update** changes the watch count of an existing repository.
- **Delete** removes the repository and its `OWNS` relationship. An
  owner left without repositories is also removed, so owner counts in
  the analyses stay accurate.

Repository names and watch counts are checked with the shared
validators before any database access. Watch counts are limited to
Neo4j's signed 64-bit integer range. Write operations run in managed
transactions, so a delete and its owner cleanup succeed or fail
together.

### Feature 3: Related Repository Analysis

The `related_repo_analysis.py` module follows `OWNS` relationships
from a target repository to its owner and back out to the owner's
other repositories. Results are ranked by watch count. The analysis
reports when the target repository does not exist or when no other
repositories share its owner.

### Neo4j Menu

The `neo4j_menu.py` module provides option 4 of the main menu:

```text
===== Neo4j Repository Menu =====
1. Import repository data
2. Create repository
3. Read repository
4. Update repository watch count
5. Delete repository
6. Top 10 repositories by watch count
7. Repository owner analysis
8. Related repositories by shared owner
9. Return to main menu
```

Invalid repository names and watch counts are re-prompted. Deletion
requires confirmation. Database errors are reported without leaving
the menu, and one driver connection is reused for the whole session.

### Feature 2: Repository Owner Relationship Analysis

The `owner_analysis.py` module uses Cypher queries to analyze
ownership relationships between repository owners and their
repositories.

The analysis provides three categories of results:

#### Ownership Overview

- Total connected owners.
- Total connected repositories.
- Total ownership relationships.

#### Top 10 Repository Owners

- Owner ranking by repository count.
- Number of repositories per owner.
- Combined repository watch counts.
- Average watch count per repository.
- Deterministic ordering for owners with equal repository counts.

#### Ownership Distribution

- Number and percentage of single-repository owners.
- Number and percentage of multiple-repository owners.
- Average repositories per owner.
- Maximum repositories owned by a single owner.

The analysis separates database queries from output formatting
to improve maintainability and automated testability.

Results represent the imported dataset rather than the entire
GitHub platform. Owners without connected repositories are
excluded from the ownership analysis.

### Development Environment

The Neo4j connection, schema initialization, dataset import,
and repository owner analysis were developed and tested
locally using:

- macOS on Apple Silicon.
- Python 3.13.15.
- Docker Desktop.
- Neo4j Community Edition 5.26.33.
- Neo4j Python driver 5.28.2.
- Visual Studio Code.

Installation compatibility for the Neo4j Python driver was
checked using a Python 3.8.10 dependency installation
simulation.

Local integration testing through the main menu is complete.
Neo4j submenu runtime testing in VCASTLE Windows 11 is also
complete. Full cross-database runtime testing in Windows remains
limited by dependency compatibility.

## Week 5: SQLite Integration

SQLite stores repository records in a relational table inside a
single database file. Python's built-in `sqlite3` module is used, so
no additional database server or Python dependency is required.

### SQLite Database Configuration

| Setting | Value |
| --- | --- |
| Database engine | SQLite (3.54.0 tested locally) |
| Python module | Built-in `sqlite3` |
| Default database file | `sqlite_db/github_archive.db` |
| Path override | `SQLITE_DB_PATH` environment variable |
| Table | `repositories` |
| Import record limit | 1,000 valid records |

The `sqlite_connection.py` module provides a reusable connection:

- Uses an explicit path argument when one is supplied, otherwise
  `SQLITE_DB_PATH`, otherwise the default database file.
- Falls back to the default file when `SQLITE_DB_PATH` is set but
  empty. Without this check, `sqlite3.connect("")` would open a
  temporary database that is discarded when the connection closes.
- Returns rows as `sqlite3.Row`, so columns can be read by name or
  by position.
- Enables foreign key enforcement for future schema extensions.
- Waits up to 10 seconds for a locked database before failing.

### Database Schema and Constraints

```sql
CREATE TABLE IF NOT EXISTS repositories (
    repo_name TEXT PRIMARY KEY NOT NULL,
    watch_count INTEGER NOT NULL
        CHECK (
            typeof(watch_count) = 'integer'
            AND watch_count >= 0
        )
);
```

| Constraint | Effect |
| --- | --- |
| `PRIMARY KEY` on `repo_name` | Rejects duplicate repositories |
| `NOT NULL` | Rejects missing names and watch counts |
| `typeof(watch_count) = 'integer'` | Rejects decimal and non-numeric values |
| `watch_count >= 0` | Rejects negative watch counts |

SQLite's INTEGER column affinity converts a value to an integer before
the CHECK constraint runs whenever the conversion is lossless. Numeric
text such as `'10'` and whole-number floats such as `10.0` are
therefore stored as the integer `10` and pass the constraint. Python
Boolean values are bound as the integers `0` and `1`. Values that
cannot be converted without loss, such as `2.5`, `'1.5'`, and `'abc'`,
fail the CHECK constraint. Before any insert, the shared input
validators convert valid numeric text such as `'10'` to integers and
reject whole-number floats, decimals, Boolean values, and invalid
text. The validators are therefore the primary safeguard for watch
count types, and the constraints act as a second layer of protection.

### Database Indexes

| Index | Columns | Purpose |
| --- | --- | --- |
| `sqlite_autoindex_repositories_1` | `repo_name` | Created automatically for the primary key |
| `idx_repositories_watch_count` | `watch_count DESC` | Supports popularity ranking |

`EXPLAIN QUERY PLAN` confirmed that the top-repositories query scans
`idx_repositories_watch_count` instead of sorting the full table.

`CREATE TABLE IF NOT EXISTS` and `CREATE INDEX IF NOT EXISTS` allow
schema initialization to be repeated safely without affecting
existing records.

### SQLite Data Import

The `sqlite_import.py` module imports repository records from
`Sample_Repos.json`, a JSON Lines file with one record per line.

The import process:

- Uses `orjson` for optimized JSON decoding.
- Reuses the shared `validate_repository_name` and
  `parse_watch_count` validators.
- Rejects watch counts above the signed 64-bit maximum,
  9,223,372,036,854,775,807.
- Skips blank lines and accepts a UTF-8 byte order mark.
- Counts malformed JSON, non-object records, missing fields, and
  invalid values as invalid records instead of stopping the import.
- Stops after 1,000 valid records.
- Initializes the schema automatically before inserting.
- Uses parameterized SQL for every insert.

#### Duplicate Prevention and Data Preservation

Records are inserted with:

```sql
INSERT INTO repositories (repo_name, watch_count)
VALUES (?, ?)
ON CONFLICT(repo_name) DO NOTHING
```

Existing repositories are never overwritten, so repeated imports
preserve watch counts that have been changed since the first import.
All inserts run in one transaction. If any insert fails, the whole
batch is rolled back and the database is left unchanged.

The importer closes connections it opens itself, including after a
failure, and leaves caller-supplied connections open.

| Metric | Initial import | Repeated import |
| --- | ---: | ---: |
| Valid records processed | 1,000 | 1,000 |
| Invalid records skipped | 0 | 0 |
| New records inserted | 1,000 | 0 |
| Existing records skipped | 0 | 1,000 |
| Total database records | 1,000 | 1,000 |

### SQLite Implemented Features

| Feature | Module | Status |
| --- | --- | --- |
| Database connection | `sqlite_connection.py` | Complete |
| Schema, constraints, and indexes | `sqlite_schema.py` | Complete |
| JSON Lines dataset import | `sqlite_import.py` | Complete |
| Feature 1: Repository owner analysis (Sherika Fayson) | `owner_analysis.py` | Complete |
| Feature 2: Watch count distribution (Omari Johnson) | `sqlite_distribution.py` | Complete |
| Feature 3: Repository popularity analysis (Anosha Naseri) | `sqlite_popularity.py` | Complete with 10 unit tests |
| CRUD operations | `sqlite_crud.py` | Complete |
| Main menu integration | `sqlite_menu.py`, `main.py` | Complete |

### Feature 1: SQL Repository Owner Analysis

The `owner_analysis.py` module uses SQL aggregation to analyze
repository ownership. Each owner is derived from the part of
`repo_name` before the `/`.

The analysis reports:

- Total repositories and distinct owners.
- The top 10 owners ranked by repository count, with ties ordered
  alphabetically by owner name.
- Total and average watch counts for each ranked owner.
- Single-repository and multiple-repository owner counts and
  percentages.
- Average and maximum repositories per owner.

The ranking limit is parameterized and must be a positive integer;
Boolean values are rejected. Empty databases display zero values
without division errors. Database errors, including a missing table,
an unopenable database, or integer overflow when summing extreme
watch counts, are reported instead of stopping the application.
Connections opened by the analysis are always closed, and
caller-supplied connections remain open.

#### Verified Owner Analysis Results

| Metric | Result |
| --- | ---: |
| Total repositories | 1,000 |
| Unique owners | 828 |
| Owners with one repository | 745 (89.98%) |
| Owners with multiple repositories | 83 (10.02%) |
| Average repositories per owner | 1.21 |
| Maximum repositories owned | 22 |

| Rank | Owner | Repositories | Total watches | Average watches |
| --- | --- | ---: | ---: | ---: |
| 1 | google | 22 | 56,092 | 2,549.64 |
| 2 | facebook | 19 | 56,208 | 2,958.32 |
| 3 | Ramotion | 8 | 12,835 | 1,604.38 |
| 4 | gaearon | 7 | 10,829 | 1,547.00 |
| 5 | reactjs | 7 | 15,302 | 2,186.00 |
| 6 | Microsoft | 6 | 25,074 | 4,179.00 |
| 7 | angular | 6 | 18,167 | 3,027.83 |
| 8 | github | 5 | 14,304 | 2,860.80 |
| 9 | sindresorhus | 5 | 20,582 | 4,116.40 |
| 10 | airbnb | 4 | 20,704 | 5,176.00 |

These results match an independent calculation from the source
dataset using Python's standard `json` library and the previously
verified Neo4j owner analysis.

### Feature 2: SQL Watch Count Distribution

Implemented by Omari Johnson.

The `sqlite_distribution.py` module uses SQL `CASE` and `GROUP BY`
to calculate the repository count and the minimum, maximum, and
average watch counts for each range. The menu also displays each
range's percentage of all repositories.

| Range | Repositories | Percentage |
| --- | ---: | ---: |
| 1001+ | 1,000 | 100.00% |

Minimum: 1,083; maximum: 90,457; average: 2,383.13. The other ranges
(0, 1–10, 11–100, and 101–1000) contain no records in this sample.
Empty ranges are not displayed. More granular ranges above 1,000 are
a possible future improvement.

### SQLite CRUD and Menu

The `sqlite_crud.py` module implements parameterized create, read,
update, and delete operations using the shared validators and the
SQLite connection and schema modules. Duplicate inserts are
rejected, missing repositories are handled, and deletion requires
confirmation. The menu requires the full word `yes` before deleting.

```text
===== SQLite Repository Menu =====
1. Import repository data
2. Create repository
3. Read repository
4. Update repository watch count
5. Delete repository
6. Top 10 repositories by watch count
7. Repository owner analysis
8. Repository watch count distribution
9. Return to main menu
```

### Feature 3: SQL Repository Popularity Analysis

Implemented by Anosha Naseri.

The `sqlite_popularity.py` module ranks repositories by watch count
using SQL, with ties ordered alphabetically by repository name. For
each ranked repository it calculates the percentage share of all
watches in the database, and it reports the combined contribution of
the ranked repositories. The result limit is parameterized, empty
databases and zero watch totals are handled without division errors,
and database errors are reported instead of stopping the application.

### SQLite Generated Files

The database file is created locally by the importer and is not
tracked in Git. `.gitignore` excludes:

```text
sqlite_db/*.db
sqlite_db/*.db-journal
sqlite_db/*.db-wal
sqlite_db/*.db-shm
```

These patterns cover the database file and SQLite's rollback journal
and write-ahead log files. A database stored elsewhere through
`SQLITE_DB_PATH` is not covered by these patterns.

### SQLite Platform Compatibility

- SQLite is included with Python, so no separate database server
  installation is required on macOS, Windows, or Ubuntu.
- `ON CONFLICT ... DO NOTHING` requires SQLite 3.24.0 or later.
  Check the SQLite library version used by Python with
  `python -c "import sqlite3; print(sqlite3.sqlite_version)"`.
- The SQLite modules and tests use only Python 3.8-compatible syntax.
- Runtime testing has been completed on macOS with Python 3.13.15
  and SQLite 3.54.0. VCASTLE Windows runtime testing was completed
  using Python 3.14.2. SQLite runtime testing on Ubuntu remains
  unverified.
- Tests close every SQLite connection before deleting temporary
  files, which Windows requires.

### SQLite Integration and Compatibility

- CRUD uses the shared repository name and watch count validators.
- The SQLite menu handles SQLite errors, invalid input, `OSError`
  (including a missing dataset), and `RuntimeError`.
- SQLite CRUD does not apply the signed 64-bit limit that the
  importer enforces. A watch count above 9,223,372,036,854,775,807
  raises `OverflowError`, which the menu does not currently catch.
- SQLite 3.24.0 or later is required. No separate SQLite server or
  driver is needed; dataset importing still requires `orjson`.
- The central menu loads each database module only when it is
  selected. Import errors are reported, and control returns to the
  main menu.
- The pinned Cassandra driver 3.29.3 was unavailable in the Windows
  Python 3.14.2 environment. Lazy imports allow SQLite to run
  independently but do not fix Cassandra connectivity. Cassandra was
  previously tested on Ubuntu.

## Project Structure

```text
SDC435L-GitHub-Data-Analysis/
├── .github/
│   └── workflows/
│       └── unit-tests.yml
├── main.py
├── input_validation.py
├── test_input_validation.py
├── redis_db/
│   ├── __init__.py
│   ├── import_repositories.py
│   ├── owner_analysis.py
│   ├── redis_crud.py
│   ├── redis_menu.py
│   ├── repo_name_length_analysis.py
│   ├── repository_popularity.py
│   └── repository_statistics.py
├── mongodb_db/
│   ├── __init__.py
│   ├── mongo_connection.py
│   ├── mongo_crud.py
│   ├── mongo_import.py
│   ├── mongo_menu.py
│   ├── mongo_name_analysis.py
│   ├── mongo_repository_analysis.py
│   └── mongo_watch_distribution.py
├── cassandra_db/
│   ├── __init__.py
│   ├── cassandra_analysis.py
│   ├── cassandra_connection.py
│   ├── cassandra_crud.py
│   ├── cassandra_import.py
│   ├── cassandra_menu.py
│   ├── test_cassandra_analysis.py
│   ├── test_cassandra_connection.py
│   └── test_cassandra_crud.py
├── neo4j_db/
│   ├── __init__.py
│   ├── neo4j_connection.py
│   ├── neo4j_schema.py
│   ├── neo4j_import.py
│   ├── owner_analysis.py
│   ├── neo4j_crud.py
│   ├── neo4j_menu.py
│   ├── neo4j_popularity.py
│   ├── related_repo_analysis.py
│   ├── test_neo4j_crud.py
│   ├── test_neo4j_import.py
│   ├── test_neo4j_menu.py
│   ├── test_neo4j_popularity.py
│   └── test_owner_analysis.py
├── sqlite_db/
│   ├── __init__.py
│   ├── sqlite_connection.py
│   ├── sqlite_schema.py
│   ├── sqlite_import.py
│   ├── owner_analysis.py
│   ├── sqlite_popularity.py
│   ├── sqlite_menu.py
│   ├── sqlite_crud.py
│   ├── sqlite_distribution.py
│   ├── test_owner_analysis.py
│   ├── test_sqlite_connection.py
│   ├── test_sqlite_import.py
│   ├── test_sqlite_popularity.py
│   └── test_sqlite_week5_crud_distribution.py
├── requirements.txt
├── README.md
├── .gitignore
└── Sample_Repos.json
```

The dataset is provided through the course and is not
tracked in Git.

Local environment files, virtual environments, Python cache
directories, and generated SQLite database files are excluded
through `.gitignore`.

---

## Requirements

- Python 3
- Git
- Redis server
- MongoDB Community Server
- Apache Cassandra
- Neo4j Community Edition (5.26 tested locally)
- SQLite 3.24.0 or later (included with Python)
- Docker Desktop for local containerized deployments on macOS
  (not required when database servers are already installed in VCASTLE)
- GitHub Archive `Sample_Repos.json` dataset

### Python Dependencies

Dependencies are managed through `requirements.txt`.

```text
redis==6.1.1
pymongo==4.10.1
cassandra-driver==3.29.3
orjson>=3.10.7,<4
neo4j==5.28.2
```

---

## Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Anonas2638/SDC435L-GitHub-Data-Analysis.git

cd SDC435L-GitHub-Data-Analysis
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Start Redis

On macOS using Homebrew:

```bash
brew install redis
brew services start redis
```

Verify the connection:

```bash
redis-cli ping
```

Expected output:

```text
PONG
```

### 4. Start MongoDB

On macOS using Homebrew:

```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

Verify the connection:

```bash
mongosh --eval 'db.adminCommand({ ping: 1 })'
```

MongoDB should return `ok: 1`.

### 5. Start Cassandra

For local development using Docker Desktop:

```bash
docker run -d \
  --name cassandra-week3 \
  -p 127.0.0.1:9042:9042 \
  -e MAX_HEAP_SIZE=1G \
  -e HEAP_NEWSIZE=200M \
  -v cassandra-week3-data:/var/lib/cassandra \
  cassandra:5.0
```

If the container already exists, start it instead:

```bash
docker start cassandra-week3
```

Allow Cassandra sufficient time to initialize.

Verify the node status:

```bash
docker exec cassandra-week3 nodetool status
```

Connect to Cassandra:

```bash
docker exec -it cassandra-week3 cqlsh
```

Create the development keyspace and table if they do not
already exist:

```sql
CREATE KEYSPACE IF NOT EXISTS github_archive
WITH replication = {
    'class': 'SimpleStrategy',
    'replication_factor': 1
};

USE github_archive;

CREATE TABLE IF NOT EXISTS repositories (
    repo_name TEXT PRIMARY KEY,
    watch_count INT
);
```

Exit CQLSH:

```sql
EXIT;
```

For ECPI VCASTLE environments with Cassandra already
installed, verify the running service using:

```bash
nodetool status
```

Then connect using:

```bash
cqlsh
```

Use the same keyspace and table configuration.

#### Cassandra authentication (optional)

The connection module supports username and password
authentication through the driver's `PlainTextAuthProvider`.
Credentials are read from environment variables rather than
hardcoded into the application:

| Variable | Default | Purpose |
| --- | --- | --- |
| `CASSANDRA_HOST` | `127.0.0.1` | Cassandra contact point |
| `CASSANDRA_PORT` | `9042` | CQL native transport port |
| `CASSANDRA_USERNAME` | not set | Login role name |
| `CASSANDRA_PASSWORD` | not set | Login role password |

When neither credential is set, the application connects without
authentication, which matches the default Docker configuration.
Setting only one of the two raises a clear error.

To enable authentication on a node, set
`authenticator: PasswordAuthenticator` in `cassandra.yaml` and
restart Cassandra. Enabling `authorizer: CassandraAuthorizer` as
well allows permissions to be limited per role.

Create a dedicated application role instead of using the default
`cassandra` superuser. In `cqlsh`, logged in as a superuser:

```sql
CREATE ROLE github_app
WITH PASSWORD = 'choose-a-strong-password' AND LOGIN = true;

GRANT SELECT ON KEYSPACE github_archive TO github_app;
GRANT MODIFY ON KEYSPACE github_archive TO github_app;
```

Change the default `cassandra` superuser password after setup.

Then supply credentials without displaying the password (macOS zsh):

```bash
export CASSANDRA_USERNAME=github_app
read -s "CASSANDRA_PASSWORD?Enter Cassandra password: "
export CASSANDRA_PASSWORD
```

Verify the connection:

```bash
python -m cassandra_db.cassandra_connection
```

The output reports whether authentication is enabled.

### 6. Start Neo4j

#### Local Docker deployment

For local development using Docker Desktop, enter a password in
macOS zsh without displaying it:

```bash
read -s "NEO4J_PASSWORD?Enter Neo4j password: "
export NEO4J_PASSWORD
```

For Bash on Linux, use `read -rsp "Enter Neo4j password: " NEO4J_PASSWORD`
followed by `export NEO4J_PASSWORD` instead.

Use a password of at least eight characters. Create the container:

```bash
docker run -d \
  --name neo4j-week4 \
  -p 127.0.0.1:7474:7474 \
  -p 127.0.0.1:7687:7687 \
  -e "NEO4J_AUTH=neo4j/$NEO4J_PASSWORD" \
  -v neo4j-week4-data:/data \
  neo4j:5.26
```

If the container already exists, use `docker start neo4j-week4`
instead and enter its existing password. Wait for initialization:

```bash
docker logs neo4j-week4
```

Open <http://localhost:7474> and sign in using the username `neo4j`
and the configured password.

#### ECPI VCASTLE (Ubuntu Linux)

If Neo4j is already installed in VCASTLE, use that installation
instead of creating a Docker container. Follow the course guided
practice for the installed version and configuration.

Check the installed version:

```bash
neo4j --version
```

For a systemd-managed installation, check the service status:

```bash
systemctl status neo4j
```

If the service is stopped and you have permission to start it:

```bash
sudo systemctl start neo4j
```

For a standalone installation, use the appropriate installation
path and startup command, such as `neo4j start`. Use only the
startup method appropriate to your installation. If Neo4j is not
installed or permissions are restricted, follow the course guided
practice or contact the instructor.

Open <http://localhost:7474> in the VCASTLE browser if the local
HTTP connector is enabled. Use the configured database credentials.

From the project root, activate the virtual environment and install
the dependencies if not already completed in Step 2:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Configure the connection in the Ubuntu Bash terminal:

```bash
export NEO4J_URI="bolt://localhost:7687"
export NEO4J_USER="neo4j"
export NEO4J_DATABASE="neo4j"
read -r -s -p "Enter Neo4j password: " NEO4J_PASSWORD
echo
export NEO4J_PASSWORD
```

Adjust the URI, username and database name if the VCASTLE
installation uses different settings. Enter the existing database
password, not a new password for an already configured server.

The Neo4j driver installation was checked using a Python 3.8.10
simulation. Neo4j runtime testing succeeded in VCASTLE Windows 11;
Ubuntu Neo4j runtime compatibility remains unverified. The complete
requirements installation also depends on the other database drivers.

#### Shared connection settings and verification

Both Docker and VCASTLE users use the same Python modules and
connection settings.

| Environment variable | Default |
| --- | --- |
| `NEO4J_URI` | `bolt://localhost:7687` |
| `NEO4J_USER` | `neo4j` |
| `NEO4J_DATABASE` | `neo4j` |
| `NEO4J_PASSWORD` | Required; no default |

Export the password again in each new terminal session. Never commit
credentials or include them in screenshots. The Docker configuration
is intended for local development, not production secret management.

Verify connectivity and initialize the graph constraints:

```bash
python -m neo4j_db.neo4j_connection
python -m neo4j_db.neo4j_schema
```

### 7. Add the Dataset

Download and extract `Sample_Repos.json` from the SDC435L
Canvas course.

Place the dataset in the project root beside `main.py`.

### 8. Set Up SQLite

SQLite does not require a server. From the project root, with the
virtual environment active and the dataset in place:

```bash
python -m sqlite_db.sqlite_connection
python -m sqlite_db.sqlite_schema
python -m sqlite_db.sqlite_import
```

The importer creates `sqlite_db/github_archive.db` and initializes
the schema if needed. To use a different database file, set
`SQLITE_DB_PATH` first:

```bash
export SQLITE_DB_PATH=/path/to/github_archive.db
```

On Windows PowerShell, use
`$env:SQLITE_DB_PATH = "C:\path\to\github_archive.db"` instead.

---

## Running the Application

From the project root with the virtual environment activated:

```bash
python main.py
```

### Main Menu

```text
==================================================
         GITHUB DATA ANALYSIS
        SDC435L - Group Project
==================================================
1. Redis
2. MongoDB
3. Cassandra
4. Neo4j
5. SQLite
6. Exit
```

Select the database you want to use.

Each of the five databases in the main menu provides access to
repository imports, CRUD operations, analysis features, and navigation
back to the main menu.

Import repository data before running analyses if the
selected database is empty.

### Running Individual Modules

#### Redis

```bash
python -m redis_db.import_repositories
python -m redis_db.redis_crud
python -m redis_db.repository_popularity
python -m redis_db.owner_analysis
python -m redis_db.repository_statistics
```

#### MongoDB

```bash
python -m mongodb_db.mongo_import
python -m mongodb_db.mongo_crud
python -m mongodb_db.mongo_repository_analysis
python -m mongodb_db.mongo_name_analysis
python -m mongodb_db.mongo_watch_distribution
```

#### Cassandra

```bash
python -m cassandra_db.cassandra_import
python -m cassandra_db.test_cassandra_crud
```

Cassandra analysis features are accessible through option 3
of the main application menu.

#### Neo4j

With Neo4j running and the password exported, run:

```bash
python -m neo4j_db.neo4j_connection
python -m neo4j_db.neo4j_schema
python -m neo4j_db.neo4j_import
python -m neo4j_db.owner_analysis
python -m neo4j_db.neo4j_popularity
python -m neo4j_db.related_repo_analysis
python -m neo4j_db.neo4j_menu
```

The importer also initializes constraints automatically. All Neo4j
features are also available through option 4 of the main menu.

#### SQLite

```bash
python -m sqlite_db.sqlite_import
python -m sqlite_db.owner_analysis
```

Run the importer before the owner analysis. If the analysis runs
before any import, it reports that the `repositories` table does not
exist, and SQLite leaves an empty database file at the configured
path. All SQLite features are also available through option 5 of
the main menu or with `python -m sqlite_db.sqlite_menu`.

---

## Database Model Comparison

| Attribute | Redis | MongoDB | Cassandra | Neo4j | SQLite |
| --- | --- | --- | --- | --- | --- |
| Database model | Key-value | Document | Wide-column | Graph | Relational |
| Record representation | JSON string | BSON document | CQL row | Nodes and relationships | Table row |
| Repository identifier | Redis key | Unique repo_name field | Primary key | Unique Repository.repo_name | Primary key |
| Watch count type | String | Integer | 32-bit integer | 64-bit integer | 64-bit integer |
| Query approach | Redis commands | MongoDB queries | CQL | Cypher | SQL |
| Analysis approach | Python iteration | Aggregation queries | CQL + Python | Graph pattern matching and aggregation | SQL aggregation |
| Duplicate prevention | SET NX | Unique index/upsert | INSERT IF NOT EXISTS | Uniqueness constraints and MERGE | Primary key and ON CONFLICT DO NOTHING |

### Example Dataset Record

```json
{
    "repo_name": "FreeCodeCamp/FreeCodeCamp",
    "watch_count": "90457"
}
```

Redis preserves the JSON string representation.

MongoDB converts the watch count to an integer and
generates an `_id` field.

Cassandra stores the repository name as a TEXT primary key
and the watch count as an INT column.

Neo4j represents the example as an Owner node named `FreeCodeCamp`
connected by an `OWNS` relationship to a Repository node with
`repo_name` set to `FreeCodeCamp/FreeCodeCamp` and integer
`watch_count` set to 90457.

SQLite stores the example as a row in the `repositories` table with
`repo_name` as the TEXT primary key and `watch_count` stored as the
INTEGER 90457.

---

## Code Quality and Performance Improvements

Following instructor feedback, the application was refactored
to improve input validation, JSON decoding performance,
maintainability, and data integrity.

### Shared Input Validation

The `input_validation.py` module centralizes reusable
validation logic across Redis, MongoDB, Cassandra, Neo4j importing
and CRUD, and SQLite importing and CRUD.

The module:

- Validates repository names using the `owner/repository`
  format.
- Removes leading and trailing whitespace.
- Rejects unsupported characters and malformed names.
- Accepts only nonnegative integer watch counts.
- Rejects Boolean values, decimals, and invalid text.
- Converts valid numeric strings into integers.

Database-specific validation also enforces storage limits.

| Database | Maximum watch count enforced |
| ---------- | ------------------------------ |
| Redis | No database-specific integer limit |
| MongoDB | 9,223,372,036,854,775,807 |
| Cassandra | 2,147,483,647 |
| Neo4j (importer and CRUD) | 9,223,372,036,854,775,807 |
| SQLite (importer) | 9,223,372,036,854,775,807 |

The repository name validation rules are application-specific
and are not intended to implement every GitHub naming rule.

### Maintainability

- Shared validation functions reduce duplicated logic.
- Comments explain important implementation decisions.
- Docstrings describe function responsibilities.
- Validation is performed before database operations.
- Existing modular database architecture is preserved.

### Data Integrity

- Redis uses conditional insertion with `nx=True`.
- MongoDB uses `$setOnInsert` with upsert.
- Cassandra uses `INSERT IF NOT EXISTS`.
- Neo4j uses uniqueness constraints, `MERGE`, and `ON CREATE SET`
  to preserve existing watch counts during repeated imports.
- SQLite uses a primary key, `ON CONFLICT DO NOTHING`, CHECK
  constraints, and a single import transaction.
- Invalid dataset records are skipped during imports.
- Existing Redis JSON storage compatibility is maintained.
- Repeated imports preserve existing repository records.

---

## JSON Performance Benchmark

The application uses `orjson` for JSON decoding during
dataset imports and selected Redis retrieval and analysis
operations.

A local benchmark was performed on macOS using all 400,000
records from `Sample_Repos.json`.

Each JSON library was tested five times using the same
records. File loading was excluded from the timed operations,
and the median execution time was recorded.

### Benchmark Results

| Metric | Standard json | orjson |
| -------- | --------------- | -------- |
| Records decoded | 400,000 | 400,000 |
| Benchmark runs | 5 | 5 |
| Median decoding time | 0.3310 seconds | 0.0654 seconds |

Measured improvements:

- JSON decoding speedup: **5.06x**
- JSON decoding time reduction: **80.25%**

All 400,000 records were successfully decoded by both
libraries during the benchmark.

These measurements represent JSON decoding performance
only, not total database import execution time or overall
application performance.

Results may vary across hardware, operating systems,
Python versions, and dependency versions.

---

## Testing and Verification

### Automated Testing

Automated tests cover:

- Repository name normalization.
- Malformed and unsupported repository names.
- Invalid watch count values.
- Numeric string conversion.
- MongoDB integer boundaries.
- Cassandra integer boundaries.
- Validation before database access.
- Existing Redis JSON compatibility.
- Redis conditional import behavior.
- Cassandra watch count distribution.
- Neo4j importer validation, malformed JSON, integer boundaries,
  empty datasets, valid-record limits, and parameterized batch writes.
- Neo4j owner analysis queries, parameterized ranking limits,
  percentage calculations, empty results, and output formatting.
- Neo4j repository popularity ranking.
- Neo4j CRUD queries using `repo_name`, owner derivation, 64-bit
  integer limits, missing repositories, and owner cleanup on delete.
- Neo4j related repository analysis and menu routing, input
  re-prompting, delete confirmation, and error handling.
- SQLite connection paths, `SQLITE_DB_PATH` handling, row factory and
  foreign key configuration, schema columns, index, constraints,
  repeated initialization, and popularity analysis compatibility.
- SQLite importer validation, malformed and non-object JSON, signed
  64-bit boundaries, blank lines, record limits, duplicate
  prevention, preservation of modified values, transaction rollback,
  missing datasets, and connection ownership.
- SQLite owner analysis totals, rankings, tie-breaking, limits,
  watch count aggregates, ownership distribution, empty databases,
  output formatting, database errors, and connection lifecycle.
- SQLite popularity ranking, percentages, limits, and error handling.
- SQLite CRUD lifecycle, deletion confirmation, and watch count
  distribution.

Run the automated test suite from the project root:

```bash
python -m unittest discover -v
```

Test discovery finds every `unittest.TestCase` in files named
`test*.py`. The live CRUD script `cassandra_db/test_cassandra_crud.py`
is not a `TestCase` and is run separately against a live database.

#### Latest Automated Testing Results

The cumulative suite contains 148 tests. On December 11, 2026, all
148 passed locally on macOS with Python 3.13.15 against the
integrated Week 5 code, with no failures, errors, or skipped tests.
Before Omari Johnson's two CRUD and distribution tests were added,
the suite contained 146 tests, which also all passed. The GitHub
Actions result has not yet been confirmed. Windows runtime
validation is documented separately.

```text
Ran 148 tests

OK
```

| Test suite | Tests |
| --- | ---: |
| Shared input validation | 13 |
| Cassandra distribution | 4 |
| Cassandra authentication | 6 |
| Neo4j owner analysis | 7 |
| Neo4j importer | 15 |
| Neo4j popularity | 5 |
| Neo4j CRUD | 14 |
| Neo4j related analysis and menu | 10 |
| SQLite connection and schema | 19 |
| SQLite importer | 22 |
| SQLite owner analysis | 21 |
| SQLite popularity | 10 |
| SQLite CRUD and distribution | 2 |
| Total | 148 |

The automated tests do not require any database server. Redis,
MongoDB, Cassandra, and Neo4j operations are replaced with mocks.
SQLite tests use isolated in-memory SQLite databases and temporary
files, and never open the persistent `sqlite_db/github_archive.db`
database. These unit tests do not replace live database integration
testing. Local dependency checks reported no broken requirements, and
Python compilation succeeded.

#### Week 5 Mutation Checks

Seven mutation checks were performed separately from the automated
unit tests to confirm that the new SQLite tests detect real
defects. For each check, a single defect was temporarily introduced
into a backed-up copy of a SQLite module, the SQLite test suite was
run, and the original module was restored and verified as unchanged.
The mutation checks are not part of the automated test count.

| Introduced defect | Module | Failing tests | Detected |
| --- | --- | ---: | --- |
| Empty `SQLITE_DB_PATH` opens a temporary database | `sqlite_connection.py` | 1 | Yes |
| Import transaction removed | `sqlite_import.py` | 3 | Yes |
| Reimport overwrites existing watch counts | `sqlite_import.py` | 4 | Yes |
| Owner tie-breaking reversed | `owner_analysis.py` | 2 | Yes |
| Boolean ranking limit accepted | `owner_analysis.py` | 1 | Yes |
| Owned connection left open | `owner_analysis.py` | 2 | Yes |
| Negative watch count CHECK removed | `sqlite_schema.py` | 5 | Yes |

### Continuous Integration

The GitHub Actions workflow in `.github/workflows/unit-tests.yml`
runs the automated test suite on every push and on every pull
request targeting `main`. The workflow:

- Checks out the repository.
- Installs Python 3.13 and the packages in `requirements.txt`.
- Runs `python -m unittest discover -v`.

Because the unit tests mock database access, the pipeline does not
need Redis, MongoDB, Cassandra, or Neo4j servers. Results appear on
the repository's **Actions** tab and as a status check on each pull
request.

### Cassandra Authentication Testing

Authentication was verified against a Cassandra 5.0.9 node configured
with `PasswordAuthenticator` and `CassandraAuthorizer`. The application
connected as a dedicated `github_app` role that was granted only
`SELECT` and `MODIFY` on the `github_archive` keyspace.

| Scenario | Result |
| --- | --- |
| No credentials | Rejected: remote end requires authentication |
| Username without password | Rejected by the application before connecting |
| Wrong password | Rejected: bad credentials |
| Unknown user | Rejected: bad credentials |
| Valid `github_app` credentials | Connected, authentication enabled |
| `DROP TABLE` as `github_app` | Denied: unauthorized |

### Cassandra Live CRUD Testing

With Cassandra running and the keyspace and table configured:

```bash
python -m cassandra_db.test_cassandra_crud
```

The live test verifies:

1. Create a temporary repository.
2. Read and verify its watch count.
3. Update and verify its watch count.
4. Delete and verify its removal.

All four Cassandra CRUD operations passed.

### Import Regression Testing

Repeated imports were tested using the existing
1,000-record sample in each database.

| Database | Records processed | New | Existing |
| ---------- | ------------------- | ----- | ---------- |
| Redis | 1,000 | 0 | 1,000 |
| MongoDB | 1,000 | 0 | 1,000 |
| Cassandra | 1,000 | 0 | 1,000 |

Redis and MongoDB also reported zero invalid records
during their repeated import tests.

### Neo4j Live Import and Graph Verification

| Metric | Initial import | Repeated import |
| --- | ---: | ---: |
| Valid records processed | 1,000 | 1,000 |
| Invalid records skipped | 0 | 0 |
| New nodes created | 1,828 | 0 |
| New OWNS relationships | 1,000 | 0 |

A live preservation test temporarily changed the watch count of
`FreeCodeCamp/FreeCodeCamp` to 99999, repeated the import, verified
that the changed value remained, and restored the original 90457.

Read-only Cypher integrity checks returned zero for each of the
following conditions:

- Repositories without owners.
- Owners without repositories.
- Repositories with other than one incoming OWNS relationship.
- Owner names inconsistent with repository identifiers.
- Missing, non-integer, or negative watch counts.

The owner analysis results were independently checked against the
first 1,000 dataset records using Python's standard JSON library.
All ownership totals and top-ten owner statistics matched.

The uniqueness constraints alone do not enforce ownership
cardinality; application logic and integrity checks are required.

### Neo4j Live CRUD and Menu Testing

The complete Neo4j workflow was run through option 4 of `main.py`
against the imported graph, using the test repository
`zz-test-owner/demo`.

| Step | Result |
| --- | --- |
| Create with watch count `-3` | Rejected and re-prompted |
| Create with watch count 999,999 | Created with owner `zz-test-owner` |
| Create the same repository again | Reported as already existing |
| Top 10 repositories | Test repository ranked first; no errors |
| Owner analysis | 829 owners and 1,001 repositories |
| Read | Returned name, owner, and watch count |
| Update watch count to 123 | Updated and confirmed by read |
| Related repositories for `google/EarlGrey` | Ten other `google` repositories ranked by watch count |
| Delete with confirmation | Deleted |
| Read after delete | Not found |

After deletion, the graph returned to 828 owners, 1,000 repositories,
and 1,000 relationships. The test owner was removed, and no
repository nodes were missing `repo_name`.

VCASTLE Windows Neo4j runtime testing was completed successfully
through the standalone Neo4j menu. See the Windows validation
results below.

### Final Week 5 Windows Validation (December 11, 2026)

| Check | Result |
| --- | --- |
| SQLite automated suite after PR #19 changes | 74 passed (0.331 seconds) |
| Shared validation suite after menu integration | 13 passed (0.023 seconds) |
| Repeated import through the integrated menu | 0 inserted, 1,000 skipped, 0 invalid |
| CRUD | Create, read, update from 100 to 250, cancelled deletion, confirmed deletion, and read after deletion verified |
| Popularity, owner, and distribution analyses | Passed |
| Main menu option 5 and return through option 9 | Passed |
| Missing Cassandra dependency handling | Passed; returned to the main menu |
| Application exit | Passed |

The 74-test Windows result was recorded before the final menu edits.
After those edits, the 74 SQLite tests and the full 148-test
cumulative suite passed locally on macOS. The full cumulative suite
has not been run on Windows, where the Cassandra driver is
unavailable, so these results do not establish that every database
was retested in the final Windows environment.

### SQLite Live Verification

The persistent SQLite database was verified through a read-only
connection (`mode=ro`), so no records could be changed. A write
attempt through that connection was rejected, and the database file's
SHA-256 checksum was identical before and after testing.

| Check | Result |
| --- | --- |
| Database records | 1,000 |
| Records matching the source dataset (independent `json` parse) | 1,000 |
| Missing, extra, or mismatched records | 0 |
| `PRAGMA integrity_check` | ok |
| Non-integer, negative, or NULL values | 0 |
| Duplicate or malformed repository names | 0 |
| Watch count index used by popularity query | Yes |
| Repeated import on a copy of the database | 0 inserted, 1,000 skipped |

### Manual Regression Testing

| Test | Redis | MongoDB | Cassandra |
| ------ | ------- | --------- | ----------- |
| Database connection | Passed | Passed | Passed |
| Dataset import | Passed | Passed | Passed |
| Repeated import | Passed | Passed | Passed |
| Create repository | Passed | Passed | Passed |
| Read repository | Passed | Passed | Passed |
| Update repository | Passed | Passed | Passed |
| Delete repository | Passed | Passed | Passed |

Additional Redis verification included:

- Duplicate creation rejection.
- Invalid repository name rejection.
- Negative and decimal watch count rejection.
- Invalid update input rejection.
- Graceful error handling.
- Existing JSON storage compatibility.
- Matching SHA-256 checksums for a sampled repository
  before and after repeated import.
- Repository popularity and owner analysis regression tests.

A mocked importer test also verifies that conditional
insertion is requested and existing records are counted
correctly.

MongoDB invalid-input handling was manually retested.

The Cassandra watch count distribution is covered by
automated unit tests.

Not every previously implemented analysis feature was
rerun during the shared validation refactoring.

---

## Sample Analysis Results

The following results are based on the reproducible
1,000-record dataset sample.

### Top 10 Repositories by Watch Count

| Rank | Repository | Watch count |
| ------ | ------------ | ------------- |
| 1 | FreeCodeCamp/FreeCodeCamp | 90,457 |
| 2 | firehol/netdata | 13,208 |
| 3 | joshbuchea/HEAD | 13,125 |
| 4 | braydie/HowToBeAProgrammer | 12,019 |
| 5 | sindresorhus/awesome | 11,063 |
| 6 | tensorflow/tensorflow | 10,728 |
| 7 | facebook/react | 10,458 |
| 8 | ParsePlatform/parse-server | 10,339 |
| 9 | loverajoel/jstips | 9,585 |
| 10 | facebook/react-native | 9,437 |

These popularity results were observed across Redis, MongoDB,
Cassandra, Neo4j, and SQLite. The SQLite top ten account for 190,419
of 2,383,125 watches (7.99%).

### Redis Owner Analysis

| Rank | Owner | Repository count |
| ------ | ------- | ------------------ |
| 1 | google | 22 |
| 2 | facebook | 19 |
| 3 | Ramotion | 8 |
| 4 | gaearon | 7 |
| 5 | reactjs | 7 |
| 6 | angular | 6 |
| 7 | Microsoft | 6 |
| 8 | sindresorhus | 5 |
| 9 | github | 5 |
| 10 | airbnb | 4 |

### Redis Watch Count Statistics

| Metric | Value |
| -------- | ------- |
| Total repositories | 1,000 |
| Total watches | 2,383,125 |
| Average watches | 2,383.12 |
| Median watches | 1,693 |
| Minimum watches | 1,083 |
| Maximum watches | 90,457 |

### MongoDB Repository Name Analysis

#### Five Longest Repository Names

| Repository | Characters |
| ------------ | ------------ |
| MarshallOfSound/Google-Play-Music-Desktop-Player-UNOFFICIAL- | 60 |
| numbbbbb/the-swift-programming-language-in-chinese | 50 |
| SamyPesse/How-to-Make-a-Computer-Operating-System | 49 |
| ReactjsProgram/react-fundamentals-curriculum | 44 |
| h5bp/Front-end-Developer-Interview-Questions | 44 |

#### Five Shortest Repository Names

| Repository | Characters |
| ------------ | ------------ |
| tj/co | 5 |
| v8/v8 | 5 |
| wg/wrk | 6 |
| git/git | 7 |
| npm/npm | 7 |

### MongoDB Watch Count Distribution

| Watch count range | Repositories | Percentage |
| ------------------- | -------------- | ------------ |
| 0–999 | 0 | 0.00% |
| 1,000–2,499 | 711 | 71.10% |
| 2,500–4,999 | 224 | 22.40% |
| 5,000–9,999 | 57 | 5.70% |
| 10,000+ | 8 | 0.80% |
| Total | 1,000 | 100.00% |

### Cassandra Repository Name Analysis

| Metric | Result |
| -------- | -------- |
| Longest repository name length | 60 characters |
| Shortest repository name returned | v8/v8 |
| Shortest name length | 5 |
| Average repository name length | 19.90 |

Longest repository name:
`MarshallOfSound/Google-Play-Music-Desktop-Player-UNOFFICIAL-`

Multiple repositories may share the same name length.

### Cassandra Watch Count Distribution

| Watch count range | Repositories | Percentage |
| ------------------- | -------------- | ------------ |
| 0 | 0 | 0.00% |
| 1–100 | 0 | 0.00% |
| 101–1,000 | 0 | 0.00% |
| 1,001–10,000 | 992 | 99.20% |
| 10,001+ | 8 | 0.80% |
| Total | 1,000 | 100.00% |

MongoDB and Cassandra use different distribution ranges.
Their individual bucket counts are therefore not directly
comparable.

### Neo4j Repository Owner Relationship Analysis

| Metric | Result |
| --- | ---: |
| Connected owners | 828 |
| Connected repositories | 1,000 |
| OWNS relationships | 1,000 |
| Single-repository owners | 745 (89.98%) |
| Multiple-repository owners | 83 (10.02%) |
| Average repositories per owner | 1.21 |
| Maximum repositories per owner | 22 |

| Rank | Owner | Repositories | Total watches | Average watches |
| --- | --- | ---: | ---: | ---: |
| 1 | google | 22 | 56,092 | 2,549.64 |
| 2 | facebook | 19 | 56,208 | 2,958.32 |
| 3 | Ramotion | 8 | 12,835 | 1,604.38 |
| 4 | gaearon | 7 | 10,829 | 1,547.00 |
| 5 | reactjs | 7 | 15,302 | 2,186.00 |
| 6 | Microsoft | 6 | 25,074 | 4,179.00 |
| 7 | angular | 6 | 18,167 | 3,027.83 |
| 8 | github | 5 | 14,304 | 2,860.80 |
| 9 | sindresorhus | 5 | 20,582 | 4,116.40 |
| 10 | airbnb | 4 | 20,704 | 5,176.00 |

Google has the most repositories in the sample. Facebook has a
slightly higher combined watch count than Google. Airbnb has the
highest average watch count among these ten owners.

Owner repository counts match the Redis analysis; tie ordering may
differ because Neo4j sorts tied owners by case-sensitive name.

Sample analysis results depend on the imported dataset.

---

## Team Contributions

### Anosha Naseri

#### Week 1 — Anosha Naseri

- Created and configured the group GitHub repository.
- Invited collaborators and the instructor.
- Implemented the initial Redis connection and importer.
- Developed repository popularity analysis.
- Prepared README and progress report documentation.

#### Week 2 — Anosha Naseri

- Developed the original MongoDB repository popularity
  analysis.
- Tested the standalone implementation with 400,000 records.
- Updated the group README and progress report.

#### Week 3 — Anosha Naseri

- Configured Cassandra in the VCASTLE environment.
- Developed Cassandra repository popularity analysis.
- Developed repository name length analysis.
- Contributed to application integration and testing.
- Updated project documentation.

#### Week 5 — Anosha Naseri

- Implemented Feature 3: SQL Repository Popularity Analysis.
- Developed watch count percentage and combined contribution
  calculations.
- Developed and successfully tested 10 popularity analysis unit tests.
- Developed the initial SQLite submenu and completed all nine menu
  options.
- Reviewed and tested PRs #18 and #19 and merged the team
  contributions.
- Integrated SQLite into the central menu and added independent
  dependency loading and `ImportError` handling.
- Verified the SQLite CRUD lifecycle, three analyses, repeated
  import, and main-menu navigation in VCASTLE Windows.
- Updated final project documentation.

### Sherika Fayson

#### Week 1 — Sherika Fayson

- Implemented Redis CRUD and interactive management.
- Developed repository owner analysis.
- Developed watch count statistics.
- Integrated and restructured the Redis application.
- Performed testing and documentation updates.
- Created pull requests #1 and #2.

#### Week 2 — Sherika Fayson

- Configured the local MongoDB environment.
- Implemented reusable database connection functions.
- Developed document schema, indexes, and non-destructive
  dataset imports.
- Implemented CRUD operations and input validation.
- Refactored repository popularity analysis for integration.
- Developed repository name and watch count distribution
  analyses.
- Integrated Redis and MongoDB into the central menu.
- Performed application testing and documentation.

#### Week 3 — Sherika Fayson

- Configured Cassandra locally using Docker.
- Implemented Cassandra database connectivity.
- Configured the keyspace and table.
- Developed the JSON dataset importer.
- Implemented prepared CQL CRUD operations.
- Developed the interactive repository management menu.
- Performed Cassandra import and CRUD testing.
- Corrected Cassandra watch count distribution logic.
- Added automated distribution tests.
- Verified corrected distribution results.

#### Cross-Database Code Quality Improvements

- Implemented shared input validation.
- Added database-specific integer range validation.
- Integrated `orjson` for optimized JSON decoding.
- Improved Redis import data integrity.
- Added comments and documentation.
- Expanded automated test coverage.
- Performed cross-database regression testing.
- Conducted a 400,000-record JSON decoding benchmark.

#### Week 4: Sherika Fayson

- Configured Neo4j locally using Docker and persistent storage.
- Implemented reusable, environment-configured database connectivity.
- Designed Owner and Repository nodes and OWNS relationships.
- Implemented repeatable graph uniqueness constraints.
- Developed a validated, batched, non-destructive JSON importer.
- Implemented Feature 2: Repository Owner Relationship Analysis.
- Added 15 importer tests and 7 owner analysis tests.
- Verified graph integrity, repeated imports, and watch count preservation.
- Independently validated analysis results against the source dataset.
- Verified 39 passing cumulative unit tests and local dependencies.
- Updated Neo4j documentation and execution instructions.
- Added optional Cassandra `PlainTextAuthProvider` authentication with
  environment-based credentials, verified against a
  `PasswordAuthenticator` node using a least-privilege `github_app`
  role limited to `SELECT` and `MODIFY` on `github_archive`.
- Added six Cassandra authentication unit tests.
- Added the GitHub Actions continuous integration workflow that runs
  the automated test suite on pushes and pull requests.
- Refactored the Neo4j CRUD and related repository analysis to use
  the shared graph model, shared validators, and managed transactions,
  preserving credit for Omari Johnson's original contribution.
- Integrated the Neo4j menu into the central application menu.
- Added 24 additional Neo4j CRUD, related analysis, and menu tests.
- Performed final cumulative regression testing across Redis,
  MongoDB, Cassandra, and Neo4j with 74 passing unit tests.
- Created pull requests #14, #15, and #16.

#### Week 5 — Sherika Fayson

- Implemented reusable SQLite connection configuration with
  `SQLITE_DB_PATH` support.
- Designed the `repositories` schema with primary key, NOT NULL, and
  CHECK constraints and a watch count index.
- Developed a validated, transactional, non-destructive JSON Lines
  importer using the shared validators and `orjson`.
- Implemented Feature 1: SQL Repository Owner Analysis.
- Added 62 unit tests for the SQLite connection, schema, importer,
  and owner analysis.
- Verified all 1,000 imported records against the source dataset.
- Verified owner analysis results against an independent calculation
  and the Neo4j results.
- Excluded generated SQLite database and journal files from Git.
- Updated SQLite documentation and execution instructions.

### Omari Johnson

#### Week 2 — Omari Johnson

Assigned repository name length and watch count distribution
analyses. Contributions were not confirmed in the original
Week 2 documentation. Both features were implemented and
tested by Sherika Fayson.

#### Week 3 — Omari Johnson

- Contributed the initial Cassandra watch count distribution
  implementation and Redis repository name length analysis.

#### Week 4 — Omari Johnson

- Contributed the initial Neo4j CRUD, submenu, and related repository
  analysis implementation. The integrated implementation was
  subsequently corrected and validated by the team.

#### Week 5 — Omari Johnson

- Implemented SQLite CRUD and watch count distribution in separate
  modules.
- Reused the shared validators and the SQLite connection and schema
  functions.
- Added deletion confirmation and two automated tests.
- Revised PR #19 to preserve existing team implementations and tests.

---

## Future Development

All five database integrations are implemented. Week 4 Neo4j and
Week 5 SQLite runtime validation were completed in VCASTLE Windows.
Final group submission remains pending. Future work includes running
the complete cumulative test suite in VCASTLE, SQLite runtime testing
on Ubuntu, catching out-of-range watch counts in SQLite CRUD, and
resolving the Windows Cassandra driver limitation.

### Continued Improvements

- Reuse shared validation across future database modules.
- Expand automated test coverage.
- Add live database integration tests to the CI pipeline.
- Verify dependency compatibility across development
  environments.
- Maintain consistent documentation and database interfaces.
- Repeat full cross-database regression testing in a compatible
  environment.

---

## Course Information

- **Course:** SDC435L – NoSQL Databases Lab
- **Institution:** ECPI University
- **Instructor:** Schevon Joseph
- **Project:** GitHub Data Analysis
- **Repository:** <https://github.com/Anonas2638/SDC435L-GitHub-Data-Analysis>

## Week 4 - Repository Popularity Analysis

### Feature 1: Top 10 Repositories by Watch Count

Implemented by Anosha Naseri.

This feature uses Cypher graph queries to retrieve the
top 10 GitHub repositories by watch count through the
Owner-OWNS-Repository relationship.

Features:

- Descending watch count ranking.
- Repository and owner information.
- Parameterized query limits.
- Formatted console output.
- Empty result handling and exception handling.
- Reusable Neo4j database connection.

### Run the Analysis

```bash
python -m neo4j_db.neo4j_popularity
```

### Popularity Analysis Unit Tests

```bash
python -m unittest neo4j_db.test_neo4j_popularity -v
```

All 5 popularity analysis unit tests passed.

### VCASTLE Windows 11 Compatibility Testing

Environment:

- Windows 11
- Python 3.14
- Neo4j Desktop 2.1.1
- Neo4j Server 2026.10.2
- Neo4j Python Driver 5.28.2

Verified results:

- Successful database connectivity.
- Successful schema initialization.
- 1,000 repository nodes.
- 828 owner nodes.
- 1,000 OWNS relationships.
- Zero duplicate nodes or relationships on repeated import.
- Successful repository owner relationship analysis.
- Successful top 10 repository popularity analysis.
- All 22 existing Neo4j unit tests passed.
- All 5 new popularity analysis unit tests passed.

The full cumulative test suite could not run on Windows
because the Redis and Cassandra drivers were unavailable.
Those tests require separate verification on Ubuntu.

### Contributions - Anosha Naseri

- Reviewed, tested, approved, and merged Pull Request #11.
- Configured Neo4j in VCASTLE Windows 11.
- Verified database connectivity, schema, and dataset import.
- Verified duplicate prevention and owner analysis.
- Implemented Feature 1: Repository Popularity Analysis.
- Developed and successfully tested five automated unit tests.
- Documented Windows compatibility testing.

### Final VCASTLE Windows Neo4j Validation

The integrated Neo4j submenu was launched using
`python -m neo4j_db.neo4j_menu`. All three analysis options and the
complete CRUD lifecycle were exercised successfully.

| Operation | Observed result |
| --- | --- |
| Connection and menu | Passed |
| Top 10 repositories | Passed; `FreeCodeCamp/FreeCodeCamp` ranked first with 90,457 watches |
| Owner analysis | Passed; 828 owners, 1,000 repositories, 1,000 relationships |
| Related repositories | Passed; `facebook/react` returned ten other repositories owned by `facebook` |
| Create | `ECPIWeek4Test/ValidationRepo` created with 100 watches |
| Read | Correct owner and watch count returned |
| Update | Watch count changed to 250 and verified by read |
| Delete confirmation | Single-letter `y` cancelled deletion; full `yes` confirmed deletion |
| Read after delete | Repository not found |
| Post-delete analysis | Restored baseline of 828 connected owners, 1,000 repositories and 1,000 relationships |

The Windows test used the standalone Neo4j submenu because the
Cassandra dependency limited full application execution in that
environment. Local main-menu integration is documented separately.

### Additional Week 4 Contributions — Anosha Naseri

- Validated the integrated Neo4j menu, all three analyses, and the
  complete CRUD lifecycle in VCASTLE Windows.
- Verified post-deletion ownership totals and documented final
  testing results.
- Prepared final Week 4 documentation for group submission.
