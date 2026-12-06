### Neo4j CRUD, Submenu & Related Repository Analysis

- **Module Layout (`neo4j_db/`):**
  - `neo4j_crud.py`: Create, read, update (`watch_count`), and delete (`DETACH DELETE`) `Repository` nodes keyed by `repo_name`, linking `Owner` nodes via `[:OWNS]`.
  - `related_repo_analysis.py`: Queries repositories sharing an `Owner` (`[:OWNS]`) with a target repository, ordered by `watch_count`.
  - `neo4j_submenu.py`: Interactive CLI menu covering import, CRUD operations, analysis features (popularity, owner relationships, related repositories), and input validation.
- **Running Unit Tests:**
  ```bash
 python3 -m unittest discover -s Unit_Test -v

  **Unit tests:** Ran `python3 -m unittest discover -s tests -v` — all tests passed (`OK`).
* **Syntax & imports:** Ran `python3 -m py_compile neo4j_db/neo4j_crud.py neo4j_db/related_repo_analysis.py neo4j_db/neo4j_submenu.py tests/test_neo4j_db.py` with zero errors.
* **Submenu & Cypher checks:** Verified submenu options 1–9, input validation prompts (empty strings and negative/non-numeric watch counts), `repo_name` property usage across CRUD and related-repo queries, and session/driver cleanup