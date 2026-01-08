"""
Database Setup Script
Helps configure MySQL connection and initialize the database.

Usage:
    python setup_database.py
"""

import getpass
import sys
import mysql.connector
from utils.db import get_db_connection, init_database
from config import Config

def test_connection(host, user, password, database=None):
    """Test MySQL connection with given credentials."""
    try:
        if database:
            conn = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
        else:
            conn = mysql.connector.connect(
                host=host,
                user=user,
                password=password
            )
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)

def setup_database():
    """Interactive database setup."""
    print("=" * 60)
    print("🔧 Database Setup Wizard")
    print("=" * 60)
    print("\nThis script will help you configure MySQL connection.\n")
    
    # Get MySQL credentials
    print("Enter MySQL connection details:")
    host = input(f"Host [{Config.DB_HOST}]: ").strip() or Config.DB_HOST
    user = input(f"Username [{Config.DB_USER}]: ").strip() or Config.DB_USER
    password = getpass.getpass(f"Password (current: {Config.DB_PASSWORD}): ").strip()
    if not password:
        password = Config.DB_PASSWORD
    
    # Test connection
    print("\n🔍 Testing connection...")
    import mysql.connector
    try:
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        print("✅ Connection successful!")
        conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nPlease check:")
        print("  1. MySQL server is running")
        print("  2. Username and password are correct")
        print("  3. User has necessary privileges")
        return False
    
    # Ask if user wants to update config
    print("\n" + "=" * 60)
    print("📝 Configuration Update")
    print("=" * 60)
    print("\nCurrent config.py settings:")
    print(f"  DB_HOST = '{Config.DB_HOST}'")
    print(f"  DB_USER = '{Config.DB_USER}'")
    print(f"  DB_PASSWORD = '{Config.DB_PASSWORD}'")
    print(f"  DB_NAME = '{Config.DB_NAME}'")
    
    update = input("\nUpdate config.py with these credentials? (y/n): ").strip().lower()
    
    if update == 'y':
        # Read current config
        with open('config.py', 'r') as f:
            config_content = f.read()
        
        # Update values
        config_content = config_content.replace(
            f"DB_HOST = os.environ.get('DB_HOST') or '{Config.DB_HOST}'",
            f"DB_HOST = os.environ.get('DB_HOST') or '{host}'"
        )
        config_content = config_content.replace(
            f"DB_USER = os.environ.get('DB_USER') or '{Config.DB_USER}'",
            f"DB_USER = os.environ.get('DB_USER') or '{user}'"
        )
        config_content = config_content.replace(
            f"DB_PASSWORD = os.environ.get('DB_PASSWORD') or '{Config.DB_PASSWORD}'",
            f"DB_PASSWORD = os.environ.get('DB_PASSWORD') or '{password}'"
        )
        
        # Write updated config
        with open('config.py', 'w') as f:
            f.write(config_content)
        
        print("✅ config.py updated successfully!")
        print("\n⚠️  Note: For security, consider using environment variables in production:")
        print(f"   export DB_PASSWORD='{password}'")
    else:
        print("\n💡 You can set environment variables instead:")
        print(f"   export DB_HOST='{host}'")
        print(f"   export DB_USER='{user}'")
        print(f"   export DB_PASSWORD='{password}'")
        print(f"   export DB_NAME='{Config.DB_NAME}'")
    
    # Initialize database
    print("\n" + "=" * 60)
    print("🗄️  Database Initialization")
    print("=" * 60)
    
    try:
        # Use environment variables for immediate effect
        import os
        os.environ['DB_HOST'] = host
        os.environ['DB_USER'] = user
        os.environ['DB_PASSWORD'] = password
        
        # Reload config to pick up environment variables
        import importlib
        import config
        importlib.reload(config)
        
        # Also update the Config in utils.db
        import utils.db as db_module
        db_module.Config.DB_HOST = host
        db_module.Config.DB_USER = user
        db_module.Config.DB_PASSWORD = password
        
        init_database()
        print("\n✅ Database initialized successfully!")
        print("\n📝 Default admin credentials:")
        print("   Username: admin")
        print("   Password: admin123")
        print("\n⚠️  Please change the default password in production!")
        return True
    except Exception as e:
        print(f"\n❌ Database initialization failed: {e}")
        return False

if __name__ == "__main__":
    try:
        success = setup_database()
        if success:
            print("\n" + "=" * 60)
            print("🎉 Setup Complete!")
            print("=" * 60)
            print("\nYou can now run the application:")
            print("   python app.py")
        else:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
