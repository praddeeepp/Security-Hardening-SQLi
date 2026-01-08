"""
Reset Admin Credentials Script
Use this script to reset or create the admin account.

Usage:
    python reset_admin.py
    python reset_admin.py --username admin --password newpassword
"""

import sys
import argparse
from utils.db import get_db_connection, init_database
import hashlib

def reset_admin(username="admin", password="admin123"):
    """Reset admin account credentials."""
    try:
        # Test connection first
        print("Testing database connection...")
        from config import Config
        import mysql.connector
        
        try:
            conn = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )
            conn.close()
            print("✅ Connection successful!")
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print("\n💡 Please run 'python setup_database.py' to configure MySQL credentials.")
            print("   Or update config.py with your MySQL username and password.")
            sys.exit(1)
        
        # Initialize database
        print("\nInitializing database...")
        init_database()
        
        # Connect and update admin account
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Hash password
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Update or insert admin account
            cursor.execute("""
                INSERT INTO admin_accounts (username, password_hash, email, is_active)
                VALUES (%s, %s, %s, TRUE)
                ON DUPLICATE KEY UPDATE 
                    password_hash = VALUES(password_hash),
                    is_active = TRUE,
                    failed_login_attempts = 0,
                    locked_until = NULL
            """, (username, password_hash, f"{username}@security.local"))
            
            conn.commit()
            print(f"\n✅ Admin account updated successfully!")
            print(f"\nCredentials:")
            print(f"  Username: {username}")
            print(f"  Password: {password}")
            print(f"\n⚠️  Please change the password in production!")
            
    except Exception as e:
        print(f"\n❌ Error resetting admin account: {e}")
        print("\nPlease ensure:")
        print("  1. MySQL server is running")
        print("  2. Database credentials in config.py are correct")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Reset admin credentials')
    parser.add_argument('--username', default='admin', help='Admin username (default: admin)')
    parser.add_argument('--password', default='admin123', help='Admin password (default: admin123)')
    
    args = parser.parse_args()
    
    reset_admin(args.username, args.password)
