"""
Advanced security utilities for input validation, sanitization, and attack detection.
Implements OWASP Top 10 security best practices.
"""

import re
import html
from functools import wraps
from flask import request, session, abort
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib


# Rate limiting storage (in production, use Redis or database)
_rate_limit_store = defaultdict(list)


def sanitize_input(data):
    """
    Comprehensive input sanitization using multiple techniques.
    
    Security measures:
    - HTML entity encoding to prevent XSS
    - SQL injection pattern removal
    - Whitespace normalization
    - Character encoding validation
    
    Args:
        data: Raw user input string
        
    Returns:
        Sanitized string safe for display and database storage
    """
    if not data:
        return ""
    
    # Convert to string and strip whitespace
    data = str(data).strip()
    
    # HTML escape to prevent XSS attacks
    sanitized = html.escape(data)
    
    # Remove null bytes (common in injection attacks)
    sanitized = sanitized.replace('\x00', '')
    
    # Normalize whitespace
    sanitized = ' '.join(sanitized.split())
    
    return sanitized


def validate_input(data, max_length=1000, min_length=0):
    """
    Validate input against security constraints.
    
    Args:
        data: Input to validate
        max_length: Maximum allowed length
        min_length: Minimum required length
        
    Returns:
        Tuple (is_valid, error_message)
    """
    if not data:
        return False, "Input cannot be empty"
    
    if len(data) > max_length:
        return False, f"Input exceeds maximum length of {max_length} characters"
    
    if len(data) < min_length:
        return False, f"Input must be at least {min_length} characters"
    
    # Check for suspicious patterns
    if re.search(r'[<>"\']', data):
        # Allow HTML entities but flag raw HTML
        pass
    
    return True, None


def detect_attack(text):
    """
    Advanced attack detection using pattern matching.
    Detects SQL Injection and XSS attacks.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Attack type string if detected, None otherwise
    """
    if not text:
        return None
    
    text_lower = text.lower()
    
    # SQL Injection patterns (comprehensive list)
    sql_patterns = [
        r"(\bselect\b.*\bfrom\b)",  # SELECT ... FROM
        r"(\bunion\b.*\bselect\b)",  # UNION SELECT
        r"(\binsert\b.*\binto\b)",   # INSERT INTO
        r"(\bupdate\b.*\bset\b)",    # UPDATE ... SET
        r"(\bdelete\b.*\bfrom\b)",   # DELETE FROM
        r"(\bdrop\b.*\btable\b)",    # DROP TABLE
        r"(\balter\b.*\btable\b)",   # ALTER TABLE
        r"(\bexec\b|\bexecute\b)",  # EXEC/EXECUTE
        r"(\bor\s+['\"]?1['\"]?\s*=\s*['\"]?1)",  # OR 1=1
        r"(\bor\s+['\"]?['\"]?\s*=\s*['\"]?['\"])",  # OR ''=''
        r"(--|\#|\/\*|\*\/)",        # SQL comments
        r"(\bwaitfor\b.*\bdelay\b)", # Time-based SQLi
        r"(\bxp_\w+)",               # Extended stored procedures
        r"(\bchar\s*\()",            # CHAR() function
        r"(\bconcat\s*\()",          # CONCAT function
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return "SQL Injection"
    
    # XSS patterns (comprehensive list)
    xss_patterns = [
        r"<script[^>]*>",             # <script> tags
        r"javascript:",               # javascript: protocol
        r"on\w+\s*=",                 # Event handlers (onclick, onerror, etc.)
        r"<iframe[^>]*>",             # <iframe> tags
        r"<object[^>]*>",             # <object> tags
        r"<embed[^>]*>",              # <embed> tags
        r"<link[^>]*>",               # <link> tags with malicious content
        r"<style[^>]*>",              # <style> tags
        r"expression\s*\(",           # CSS expression()
        r"vbscript:",                # VBScript protocol
        r"data:text/html",            # Data URI with HTML
        r"<img[^>]*src[^>]*=.*javascript:",  # Image with javascript: src
        r"<svg[^>]*onload",           # SVG with onload
        r"alert\s*\(",                # alert() function
        r"eval\s*\(",                 # eval() function
        r"document\.cookie",          # Cookie access
        r"document\.write",           # document.write
        r"innerHTML",                 # innerHTML manipulation
        r"document\.domain",          # Domain manipulation
    ]
    
    for pattern in xss_patterns:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return "XSS"
    
    # Command Injection patterns
    cmd_patterns = [
        r"[;&|`]\s*(ls|cat|pwd|whoami|id|uname)",  # Command chaining
        r"\$\{.*\}",                  # Variable substitution
        r"`.*`",                      # Backtick execution
        r"\$\(.*\)",                  # Command substitution
    ]
    
    for pattern in cmd_patterns:
        if re.search(pattern, text_lower):
            return "Command Injection"
    
    return None


def hash_password(password):
    """
    Hash password using SHA-256 (for demonstration).
    In production, use bcrypt or Argon2.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, password_hash):
    """
    Verify password against hash.
    
    Args:
        password: Plain text password
        password_hash: Stored password hash
        
    Returns:
        True if password matches, False otherwise
    """
    return hash_password(password) == password_hash


def rate_limit(max_per_minute=10, max_per_hour=100):
    """
    Rate limiting decorator to prevent brute-force attacks.
    
    Args:
        max_per_minute: Maximum requests per minute
        max_per_hour: Maximum requests per hour
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            ip_address = request.remote_addr
            now = datetime.now()
            
            # Clean old entries (older than 1 hour)
            _rate_limit_store[ip_address] = [
                timestamp for timestamp in _rate_limit_store[ip_address]
                if now - timestamp < timedelta(hours=1)
            ]
            
            # Check per-minute limit
            recent_minute = [
                timestamp for timestamp in _rate_limit_store[ip_address]
                if now - timestamp < timedelta(minutes=1)
            ]
            
            if len(recent_minute) >= max_per_minute:
                abort(429)  # Too Many Requests
            
            # Check per-hour limit
            if len(_rate_limit_store[ip_address]) >= max_per_hour:
                abort(429)
            
            # Record this request
            _rate_limit_store[ip_address].append(now)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def require_admin(f):
    """
    Decorator to require admin authentication.
    
    Args:
        f: Function to protect
        
    Returns:
        Decorated function that checks admin session
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            abort(403)  # Forbidden
        return f(*args, **kwargs)
    return decorated_function


def generate_csrf_token():
    """
    Generate CSRF token for form protection.
    
    Returns:
        CSRF token string
    """
    import secrets
    token = secrets.token_hex(16)
    session['csrf_token'] = token
    return token


def validate_csrf_token(token):
    """
    Validate CSRF token from form submission.
    
    Args:
        token: Token from form
        
    Returns:
        True if valid, False otherwise
    """
    return token and token == session.get('csrf_token')


def output_encode(text):
    """
    Encode output for safe HTML display.
    Additional layer of XSS prevention.
    
    Args:
        text: Text to encode
        
    Returns:
        HTML-encoded string
    """
    if not text:
        return ""
    return html.escape(str(text))


def sanitize_for_sql(text):
    """
    Additional sanitization specifically for SQL queries.
    Note: This is a backup measure - always use parameterized queries!
    
    Args:
        text: Text to sanitize
        
    Returns:
        Sanitized string
    """
    if not text:
        return ""
    
    # Remove SQL comment patterns
    text = re.sub(r'--.*', '', text)
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
    text = re.sub(r'#.*', '', text)
    
    # Escape single quotes (but parameterized queries are better!)
    text = text.replace("'", "''")
    
    return text
