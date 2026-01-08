"""
Database utilities with secure MySQL connection handling and parameterized queries.
All database operations use prepared statements to prevent SQL injection.
"""

import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from config import Config
import hashlib
from datetime import datetime


@contextmanager
def get_db_connection():
    """
    Context manager for secure database connections.
    Ensures proper connection cleanup and error handling.
    """
    conn = None
    try:
        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            autocommit=False
        )
        yield conn
    except Error as e:
        print(f"Database connection error: {e}")
        raise
    finally:
        if conn and conn.is_connected():
            conn.close()


def init_database():
    """
    Initialize database schema with all required tables.
    Creates tables for users, user_inputs, attack_logs, and admin_accounts.
    """
    try:
        # First connect without database to create it if needed
        try:
            conn = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )
        except Error as e:
            if e.errno == 1045:  # Access denied
                raise Error(
                    f"MySQL Access Denied: {e}\n\n"
                    "Please check your MySQL credentials in config.py or run:\n"
                    "  python setup_database.py\n\n"
                    "Common solutions:\n"
                    "  1. Update DB_PASSWORD in config.py\n"
                    "  2. Ensure MySQL server is running\n"
                    "  3. Verify username and password are correct"
                )
            raise
        cursor = conn.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        cursor.execute(f"USE {Config.DB_NAME}")
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                is_active BOOLEAN DEFAULT TRUE,
                INDEX idx_username (username),
                INDEX idx_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Create user_inputs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_inputs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                content TEXT NOT NULL,
                sanitized_content TEXT NOT NULL,
                ip_address VARCHAR(45) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
                INDEX idx_ip (ip_address),
                INDEX idx_created (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Create attack_logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attack_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ip_address VARCHAR(45) NOT NULL,
                attack_type VARCHAR(50) NOT NULL,
                payload TEXT NOT NULL,
                user_agent TEXT,
                referer VARCHAR(500),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_ip (ip_address),
                INDEX idx_type (attack_type),
                INDEX idx_created (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Create admin_accounts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin_accounts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP NULL,
                is_active BOOLEAN DEFAULT TRUE,
                failed_login_attempts INT DEFAULT 0,
                locked_until TIMESTAMP NULL,
                INDEX idx_username (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        # Create or update default admin account
        default_admin_password = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute("""
            INSERT INTO admin_accounts (username, password_hash, email, is_active)
            VALUES (%s, %s, %s, TRUE)
            ON DUPLICATE KEY UPDATE 
                password_hash = VALUES(password_hash),
                is_active = TRUE,
                failed_login_attempts = 0
        """, ("admin", default_admin_password, "admin@security.local"))
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully!")
        
    except Error as e:
        print(f"Error initializing database: {e}")
        raise


def insert_safe_query(content, user_id=None, ip_address=None):
    """
    Insert user input safely using parameterized queries.
    
    Args:
        content: The user input content
        user_id: Optional user ID if user is logged in
        ip_address: IP address of the user
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            # Store both original and sanitized content for analysis
            sanitized = content  # Will be sanitized before calling this
            cursor.execute("""
                INSERT INTO user_inputs (user_id, content, sanitized_content, ip_address)
                VALUES (%s, %s, %s, %s)
            """, (user_id, content, sanitized, ip_address))
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        print(f"Error inserting user input: {e}")
        raise


def log_attack_to_db(ip_address, attack_type, payload, user_agent=None, referer=None):
    """
    Log security attack to database using parameterized queries.
    
    Args:
        ip_address: IP address of the attacker
        attack_type: Type of attack (SQL Injection, XSS, etc.)
        payload: The malicious payload
        user_agent: User agent string
        referer: Referer header
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO attack_logs (ip_address, attack_type, payload, user_agent, referer)
                VALUES (%s, %s, %s, %s, %s)
            """, (ip_address, attack_type, payload, user_agent, referer))
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        print(f"Error logging attack: {e}")
        raise


def get_attack_logs(attack_type=None, ip_address=None, date_from=None, date_to=None, limit=100):
    """
    Retrieve attack logs from database with filtering options.
    Uses parameterized queries for all filters.
    
    Args:
        attack_type: Filter by attack type
        ip_address: Filter by IP address
        date_from: Filter from date (YYYY-MM-DD)
        date_to: Filter to date (YYYY-MM-DD)
        limit: Maximum number of records to return
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            
            query = "SELECT * FROM attack_logs WHERE 1=1"
            params = []
            
            if attack_type:
                query += " AND attack_type = %s"
                params.append(attack_type)
            
            if ip_address:
                query += " AND ip_address = %s"
                params.append(ip_address)
            
            if date_from:
                query += " AND DATE(created_at) >= %s"
                params.append(date_from)
            
            if date_to:
                query += " AND DATE(created_at) <= %s"
                params.append(date_to)
            
            query += " ORDER BY created_at DESC LIMIT %s"
            params.append(limit)
            
            cursor.execute(query, params)
            return cursor.fetchall()
    except Error as e:
        print(f"Error retrieving attack logs: {e}")
        return []


def get_attack_statistics():
    """
    Get dashboard statistics for attack logs.
    Returns total attacks, SQLi count, XSS count, and recent activity.
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            
            # Total attacks
            cursor.execute("SELECT COUNT(*) as total FROM attack_logs")
            total = cursor.fetchone()['total']
            
            # SQL Injection count
            cursor.execute("SELECT COUNT(*) as count FROM attack_logs WHERE attack_type = %s", 
                         ("SQL Injection",))
            sqli_count = cursor.fetchone()['count']
            
            # XSS count
            cursor.execute("SELECT COUNT(*) as count FROM attack_logs WHERE attack_type = %s", 
                         ("XSS",))
            xss_count = cursor.fetchone()['count']
            
            # Attacks in last 24 hours
            cursor.execute("""
                SELECT COUNT(*) as count FROM attack_logs 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
            """)
            recent_24h = cursor.fetchone()['count']
            
            # Top attacking IPs
            cursor.execute("""
                SELECT ip_address, COUNT(*) as count 
                FROM attack_logs 
                GROUP BY ip_address 
                ORDER BY count DESC 
                LIMIT 5
            """)
            top_ips = cursor.fetchall()
            
            return {
                'total': total,
                'sqli_count': sqli_count,
                'xss_count': xss_count,
                'recent_24h': recent_24h,
                'top_ips': top_ips
            }
    except Error as e:
        print(f"Error retrieving statistics: {e}")
        return {
            'total': 0,
            'sqli_count': 0,
            'xss_count': 0,
            'recent_24h': 0,
            'top_ips': []
        }


def verify_admin_credentials(username, password):
    """
    Verify admin credentials using secure password hashing.
    
    Args:
        username: Admin username
        password: Plain text password
        
    Returns:
        Admin record if credentials are valid, None otherwise
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            
            # Get admin account
            cursor.execute("""
                SELECT * FROM admin_accounts 
                WHERE username = %s AND is_active = TRUE
            """, (username,))
            admin = cursor.fetchone()
            
            if admin:
                # Verify password hash
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                if admin['password_hash'] == password_hash:
                    # Update last login
                    cursor.execute("""
                        UPDATE admin_accounts 
                        SET last_login = NOW(), failed_login_attempts = 0 
                        WHERE id = %s
                    """, (admin['id'],))
                    conn.commit()
                    return admin
                else:
                    # Increment failed login attempts
                    cursor.execute("""
                        UPDATE admin_accounts 
                        SET failed_login_attempts = failed_login_attempts + 1 
                        WHERE id = %s
                    """, (admin['id'],))
                    conn.commit()
            
            return None
    except Error as e:
        print(f"Error verifying admin credentials: {e}")
        return None
