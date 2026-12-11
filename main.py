
# Name: Sherika Fayson
# Course: SDC435L
# Project: GitHub Data Analysis
# Purpose: Central application entry point.
# Week 5 SQLite integration: Anosha Naseri
# Added independent database loading and error handling.


def main():
    """Provide navigation between database integrations."""

    while True:
        print("\n" + "=" * 50)
        print("         GITHUB DATA ANALYSIS")
        print("        SDC435L - Group Project")
        print("=" * 50)

        print("1. Redis")
        print("2. MongoDB")
        print("3. Cassandra")
        print("4. Neo4j")
        print("5. SQLite")
        print("6. Exit")

        choice = input("\nSelect a database: ").strip()

        try:
            if choice == "1":
                from redis_db.redis_menu import redis_menu
                redis_menu()

            elif choice == "2":
                from mongodb_db.mongo_menu import mongo_menu
                mongo_menu()

            elif choice == "3":
                from cassandra_db.cassandra_menu import cassandra_menu
                cassandra_menu()

            elif choice == "4":
                from neo4j_db.neo4j_menu import neo4j_menu
                neo4j_menu()

            elif choice == "5":
                from sqlite_db.sqlite_menu import sqlite_menu
                sqlite_menu()

            elif choice == "6":
                print("\nThank you for using GitHub Data Analysis!")
                break

            else:
                print("Invalid selection. Please try again.")

        except ImportError as error:
            print(f"\nRequired dependency unavailable: {error}")
            print("Please check the database setup and requirements.txt.")
            print("Returning to the main menu.")


if __name__ == "__main__":
    main()
