
"""
SQLite Repository Menu
Author: Anosha Naseri
Course: SDC435L - Week 5
"""

import sqlite3

from sqlite_db.sqlite_popularity import display_top_repositories


def print_menu():
    """Display SQLite menu options."""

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

    if choice == "6":
        display_top_repositories(connection)

    elif choice == "9":
        return False

    elif choice in ("1", "2", "3", "4", "5", "7", "8"):
        print("Feature pending team integration.")

    else:
        print("Invalid option. Choose 1-9.")

    return True


def sqlite_menu(connection=None):
    """Run the interactive SQLite repository menu."""

    if connection is None:
        print("\nSQLite database setup pending team integration.")
        return

    try:
        print("\nConnected to SQLite successfully!")

        running = True

        while running:
            print_menu()
            choice = input("Choose an option (1-9): ").strip()

            try:
                running = handle_choice(choice, connection)

            except (sqlite3.Error, ValueError) as error:
                print(f"Database operation failed: {error}")

    except (sqlite3.Error, ValueError) as error:
        print(f"SQLite operation failed: {error}")


if __name__ == "__main__":
    # Temporary in-memory database for independent testing.
    with sqlite3.connect(":memory:") as connection:
        connection.execute("""
            CREATE TABLE repositories (
                repo_name TEXT PRIMARY KEY,
                watch_count INTEGER NOT NULL
            )
        """)

        connection.executemany(
            "INSERT INTO repositories VALUES (?, ?)",
            [
                ("google/test-repo", 500),
                ("facebook/test-repo", 300),
                ("github/test-repo", 150),
                ("Microsoft/test-repo", 50)
            ]
        )

        sqlite_menu(connection)
