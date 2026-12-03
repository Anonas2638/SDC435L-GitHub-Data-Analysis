from neo4j_db.neo4j_crud import (
    create_repository,
    delete_repository,
    read_repositories,
    update_repository_watch_count,
)
from neo4j_db.neo4j_import import import_repositories
from neo4j_db.owner_analysis import analyze_repository_owners
from neo4j_db.related_repo_analysis import analyze_related_repositories


def neo4j_menu():
    while True:
        print("\n==== Neo4j Repository Menu ====")
        print("1. Import repositories")
        print("2. Create repository")
        print("3. Read repositories")
        print("4. Update repository watch count")
        print("5. Delete repository")
        print("6. Analyze repository owners")
        print("7. Related repository analysis")
        print("8. Back / Exit")
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            import_repositories()
        elif choice == "2":
            name = input("Repository name: ").strip()
            owner = input("Owner name: ").strip()
            language = input("Language: ").strip()
            watches = int(input("Watch count: ").strip() or "0")
            print(create_repository(name, owner, language, watches))
        elif choice == "3":
            for repo in read_repositories():
                print(repo)
        elif choice == "4":
            name = input("Repository name: ").strip()
            watches = int(input("New watch count: ").strip())
            print(update_repository_watch_count(name, watches))
        elif choice == "5":
            name = input("Repository name to delete: ").strip()
            print("Deleted:", delete_repository(name))
        elif choice == "6":
            analyze_repository_owners()
        elif choice == "7":
            name = input("Target repository name: ").strip()
            for item in analyze_related_repositories(name):
                print(item)
        elif choice == "8":
            break
        else:
            print("Invalid option.")