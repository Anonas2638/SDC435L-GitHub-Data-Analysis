
"""
SQLite Repository Menu
Author: Anosha Naseri
Course: SDC435L - Week 5
"""

import sqlite3

from sqlite_db.sqlite_connection import get_sqlite_connection
from sqlite_db.sqlite_schema import initialize_schema
from sqlite_db.sqlite_import import import_repositories
from sqlite_db.sqlite_popularity import display_top_repositories
from sqlite_db.owner_analysis import analyze_repository_owners
from sqlite_db.sqlite_crud import (
    create_repository,
    read_repository,
    update_repository_watch_count,
    delete_repository,
)
from sqlite_db.sqlite_distribution import get_watch_count_distribution


def print_menu():
    """Display all SQLite menu options."""
    print("\n===== SQLite Repository Menu =====")
    print("1. Import repository data")
    print("2. Create repository")
    print("3. Read repository")
    print("4. Update repository watch count")
    print("5. Delete repository")
    print("6. Top 10 repositories by watch count")
    print("7. Repository owner analysis")
    print("8. Repository watch count distribution")
    print("9. Return to main menu")


def handle_choice(choice, connection):
    """Process the selected SQLite menu option."""

    if choice == "1":
        import_repositories(connection)

    elif choice == "2":
        name = input("Repository name (owner/repo): ").strip()
        watches = int(input("Watch count: "))
        create_repository(name, watches, connection=connection)
        print("Repository created successfully.")

    elif choice == "3":
        name = input("Repository name: ").strip()
        result = read_repository(name, connection=connection)

        if result:
            print(f"Repository: {result['repo_name']}")
            print(f"Watch count: {result['watch_count']:,}")
        else:
            print("Repository not found.")

    elif choice == "4":
        name = input("Repository name: ").strip()
        watches = int(input("New watch count: "))

        if update_repository_watch_count(
            name, watches, connection=connection
        ):
            print("Repository updated successfully.")
        else:
            print("Repository not found.")

    elif choice == "5":
        name = input("Repository name: ").strip()
        confirmation = input(
            "Type 'yes' to confirm deletion: "
        ).strip().lower()

        if confirmation != "yes":
            print("Deletion cancelled.")
        elif delete_repository(
            name, confirm=True, connection=connection
        ):
            print("Repository deleted successfully.")
        else:
            print("Repository not found.")

    elif choice == "6":
        display_top_repositories(connection)

    elif choice == "7":
        analyze_repository_owners(connection)

    elif choice == "8":
        rows = get_watch_count_distribution(
            connection=connection
        )

        print("\n===== Watch Count Distribution =====")

        if not rows:
            print("No repositories found.")
        else:
            total = sum(row["repo_count"] for row in rows)

            for row in rows:
                percentage = row["repo_count"] / total * 100

                print(f"\nWatch range: {row['bucket']}")
                print(f"Repositories: {row['repo_count']:,}")
                print(f"Percentage: {percentage:.2f}%")
                print(f"Minimum watches: {row['min_watches']:,}")
                print(f"Maximum watches: {row['max_watches']:,}")
                print(f"Average watches: {row['avg_watches']:,.2f}")

            print(f"\nTotal repositories: {total:,}")

    elif choice == "9":
        return False

    else:
        print("Invalid option. Choose 1-9.")

    return True


def sqlite_menu(connection=None):
    """Run the interactive SQLite repository menu."""

    owns_connection = connection is None

    try:
        if owns_connection:
            connection = get_sqlite_connection()

        initialize_schema(connection)

        print("\nConnected to SQLite successfully!")

        running = True

        while running:
            print_menu()
            choice = input("Choose an option (1-9): ").strip()

            try:
                running = handle_choice(choice, connection)

            except (sqlite3.Error, ValueError, OSError, RuntimeError) as error:
                print(f"Database operation failed: {error}")

    except (sqlite3.Error, ValueError, OSError, RuntimeError) as error:
        print(f"SQLite operation failed: {error}")

    finally:
        if owns_connection and connection is not None:
            connection.close()


if __name__ == "__main__":
    sqlite_menu()
