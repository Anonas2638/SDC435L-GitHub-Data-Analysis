"""Interactive Neo4j repository management and analysis menu.

Based on the Neo4j submenu contributed by Omari Johnson (PR #13).
"""

import os

from neo4j.exceptions import Neo4jError, DriverError

from input_validation import parse_watch_count, validate_repository_name
from neo4j_db.neo4j_connection import get_neo4j_driver
from neo4j_db.neo4j_crud import (
    create_repository,
    read_repository,
    update_repository,
    delete_repository,
    validate_neo4j_watch_count,
)
from neo4j_db.neo4j_import import import_repositories
from neo4j_db.neo4j_popularity import analyze_repository_popularity
from neo4j_db.owner_analysis import analyze_repository_owners
from neo4j_db.related_repo_analysis import analyze_related_repositories


def get_repo_name():
    """Prompt for a repository name in owner/repository format."""
    while True:
        try:
            return validate_repository_name(
                input("Enter repository name (owner/repository): ")
            )
        except ValueError as error:
            print(error)


def get_watch_count():
    """Prompt for a valid, nonnegative Neo4j integer."""
    while True:
        try:
            return validate_neo4j_watch_count(
                parse_watch_count(input("Enter watch count: "))
            )
        except ValueError as error:
            print(error)


def print_menu():
    """Display the Neo4j menu options."""
    print("\n===== Neo4j Repository Menu =====")
    print("1. Import repository data")
    print("2. Create repository")
    print("3. Read repository")
    print("4. Update repository watch count")
    print("5. Delete repository")
    print("6. Top 10 repositories by watch count")
    print("7. Repository owner analysis")
    print("8. Related repositories by shared owner")
    print("9. Return to main menu")


def handle_choice(choice, session):
    """Run one menu action. Return False when the user exits."""
    if choice == "1":
        import_repositories()

    elif choice == "2":
        name = get_repo_name()
        count = get_watch_count()

        if create_repository(session, name, count):
            print("Repository created successfully.")
        else:
            print("Repository already exists.")

    elif choice == "3":
        name = get_repo_name()
        repository = read_repository(session, name)

        if repository:
            print(f"Repository: {repository['repo_name']}")
            print(f"Owner: {repository['owner']}")
            print(f"Watch count: {repository['watch_count']:,}")
        else:
            print("Repository not found.")

    elif choice == "4":
        name = get_repo_name()
        count = get_watch_count()

        if update_repository(session, name, count):
            print("Repository updated successfully.")
        else:
            print("Repository not found.")

    elif choice == "5":
        name = get_repo_name()
        confirm = input(f"Delete '{name}'? (yes/no): ").strip().lower()

        if confirm != "yes":
            print("Deletion cancelled.")
        elif delete_repository(session, name):
            print("Repository deleted successfully.")
        else:
            print("Repository not found.")

    # Feature 1 - Repository popularity analysis (Anosha Naseri)
    elif choice == "6":
        analyze_repository_popularity()

    # Feature 2 - Repository owner relationship analysis (Sherika Fayson)
    elif choice == "7":
        analyze_repository_owners()

    # Feature 3 - Related repository analysis (Omari Johnson)
    elif choice == "8":
        analyze_related_repositories(session, get_repo_name())

    elif choice == "9":
        print("Returning to main menu.")
        return False

    else:
        print("Invalid option. Choose 1-9.")

    return True


def neo4j_menu():
    """Run the interactive Neo4j CRUD and analysis menu."""
    database = os.getenv("NEO4J_DATABASE", "neo4j")

    try:
        with get_neo4j_driver() as driver:
            print("\nConnected to Neo4j successfully!")

            with driver.session(database=database) as session:
                running = True

                while running:
                    print_menu()
                    choice = input("Choose an option (1-9): ").strip()

                    try:
                        running = handle_choice(choice, session)

                    except (Neo4jError, DriverError, ValueError) as error:
                        print(f"Database operation failed: {error}")

    except (Neo4jError, DriverError, ValueError) as error:
        print(f"Unable to connect to Neo4j: {error}")


if __name__ == "__main__":
    neo4j_menu()
