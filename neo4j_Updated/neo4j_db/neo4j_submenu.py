from neo4j_db.neo4j_crud import (
    create_repository,
    delete_repository,
    read_repositories,
    update_repository_watch_count,
)
from neo4j_db.neo4j_import import import_repositories
from neo4j_db.owner_analysis import analyze_repository_owners

try:
    from neo4j_db.popularity_analysis import analyze_repository_popularity
except ImportError:
    analyze_repository_popularity = None

from neo4j_db.related_repo_analysis import analyze_related_repositories

try:
    import input_validation as iv
except ImportError:
    iv = None


def _prompt_non_empty(prompt_text: str) -> str:
    if iv and hasattr(iv, "get_non_empty_string"):
        return iv.get_non_empty_string(prompt_text)
    while True:
        val = input(prompt_text).strip()
        if val:
            return val
        print("Input cannot be empty.")


def _prompt_non_negative_int(prompt_text: str) -> int:
    if iv and hasattr(iv, "get_non_negative_int"):
        return iv.get_non_negative_int(prompt_text)
    while True:
        raw = input(prompt_text).strip()
        try:
            num = int(raw)
            if num >= 0:
                return num
            print("Enter a non-negative integer (0 or greater).")
        except ValueError:
            print("Invalid number. Enter a whole number.")


def neo4j_submenu(database: str | None = None):
    while True:
        print("\n==== Neo4j Repository Menu ====")
        print("1. Import repositories")
        print("2. Create repository")
        print("3. Read repositories")
        print("4. Update repository")
        print("5. Delete repository")
        print("6. Feature 1: Repository Popularity Analysis")
        print("7. Feature 2: Repository Owner Relationship Analysis")
        print("8. Feature 3: Related Repository Analysis")
        print("9. Return to Main Menu")

        choice = input("Choose an option (1-9): ").strip()

        if choice == "1":
            import_repositories()
        elif choice == "2":
            repo_name = _prompt_non_empty("Repository name (e.g. owner/repo): ")
            watches = _prompt_non_negative_int("Watch count: ")
            print(create_repository(repo_name, watches, database=database))
        elif choice == "3":
            for repo in read_repositories(database=database):
                print(repo)
        elif choice == "4":
            repo_name = _prompt_non_empty("Repository name to update: ")
            watches = _prompt_non_negative_int("New watch count: ")
            print(update_repository_watch_count(repo_name, watches, database=database))
        elif choice == "5":
            repo_name = _prompt_non_empty("Repository name to delete: ")
            print("Deleted:", delete_repository(repo_name, database=database))
        elif choice == "6":
            if analyze_repository_popularity:
                analyze_repository_popularity()
            else:
                print("Popularity analysis module not connected yet.")
        elif choice == "7":
            analyze_repository_owners()
        elif choice == "8":
            repo_name = _prompt_non_empty("Target repository name: ")
            for item in analyze_related_repositories(repo_name, database=database):
                print(item)
        elif choice == "9":
            break
        else:
            print("Invalid option.")