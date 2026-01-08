"""
Standalone database initialization script.
Run this script to initialize the database schema if needed.

Usage:
    python init_db.py
"""

from utils.db import init_database

if __name__ == "__main__":
    print("Initializing database...")
    try:
        init_database()
        print("\n✅ Database initialized successfully!")
        print("\nDefault admin credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\n⚠️  Please change the default password in production!")
    except Exception as e:
        print(f"\n❌ Error initializing database: {e}")
        print("\nPlease ensure:")
        print("  1. MySQL server is running")
        print("  2. Database credentials in config.py are correct")
        print("  3. MySQL user has CREATE DATABASE privileges")
