"""
Security Hardening Web Application
Main Flask application with comprehensive security features.

Security Features:
- SQL Injection prevention (parameterized queries)
- XSS prevention (input sanitization, output encoding)
- CSRF protection
- Rate limiting
- Secure session management
- Admin authentication
- Attack logging to MySQL
"""

from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
from config import Config
from utils.security import (
    sanitize_input, detect_attack, validate_input,
    rate_limit, require_admin, generate_csrf_token, validate_csrf_token,
    output_encode
)
from utils.db import (
    insert_safe_query, verify_admin_credentials, init_database
)
from utils.logger import log_attack, read_logs, get_statistics
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database on startup
try:
    init_database()
    print("✅ Database initialized successfully!")
    print("📝 Default admin credentials: admin / admin123")
    print("⚠️  Please change the default password in production!")
except Exception as e:
    print(f"⚠️  Warning: Database initialization failed: {e}")
    print("Please ensure MySQL is running and credentials are correct.")
    print("You can run 'python init_db.py' separately to initialize the database.")


@app.before_request
def before_request():
    """Security middleware executed before each request."""
    # Initialize session if needed
    if 'csrf_token' not in session:
        generate_csrf_token()


@app.after_request
def set_security_headers(response):
    """
    Set security headers for all responses.
    Implements OWASP security best practices.
    """
    # Content Security Policy
    response.headers['Content-Security-Policy'] = Config.CSP_POLICY
    
    # Prevent MIME type sniffing
    response.headers['X-Content-Type-Options'] = 'nosniff'
    
    # Prevent clickjacking
    response.headers['X-Frame-Options'] = 'DENY'
    
    # XSS Protection (legacy, but still useful)
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Referrer Policy
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    
    # Permissions Policy
    response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
    
    return response


@app.route("/")
def index():
    """Main page with input form."""
    csrf_token = session.get('csrf_token', generate_csrf_token())
    return render_template("index.html", csrf_token=csrf_token)


@app.route("/submit", methods=["POST"])
@rate_limit(max_per_minute=10, max_per_hour=100)
def submit():
    """
    Handle user input submission with security validation.
    Implements comprehensive attack detection and logging.
    """
    # CSRF protection
    csrf_token = request.form.get('csrf_token')
    if not validate_csrf_token(csrf_token):
        flash("Security error: Invalid request token", "error")
        return redirect(url_for('index'))
    
    user_input = request.form.get("user_input", "").strip()
    ip_address = request.remote_addr
    
    # Input validation
    is_valid, error_msg = validate_input(user_input, max_length=1000, min_length=1)
    if not is_valid:
        flash(error_msg, "error")
        return redirect(url_for('index'))
    
    # Sanitize input
    sanitized = sanitize_input(user_input)
    
    # Detect attacks
    attack_type = detect_attack(user_input)
    
    if attack_type:
        # Log attack to database
        log_attack(ip_address, user_input, attack_type)
        
        # Return result with attack information
        return render_template(
            "result.html",
            result="Security Alert: Attack Detected",
            attack=attack_type,
            input_preview=output_encode(user_input[:100])  # Show first 100 chars safely
        )
    
    # Safe input - store in database
    try:
        user_id = session.get('user_id')  # If user is logged in
        insert_safe_query(sanitized, user_id=user_id, ip_address=ip_address)
        
        return render_template(
            "result.html",
            result="Success: Input Processed Securely",
            attack=None,
            input_preview=output_encode(sanitized[:100])
        )
    except Exception as e:
        flash(f"Error processing input: {str(e)}", "error")
        return redirect(url_for('index'))


@app.route("/admin/login", methods=["GET", "POST"])
@rate_limit(max_per_minute=5, max_per_hour=20)  # Stricter rate limit for login
def admin_login():
    """Admin login page with secure authentication."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        csrf_token = request.form.get('csrf_token')
        
        # CSRF protection
        if not validate_csrf_token(csrf_token):
            flash("Security error: Invalid request token", "error")
            return render_template("admin/login.html", csrf_token=generate_csrf_token())
        
        # Validate input
        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("admin/login.html", csrf_token=generate_csrf_token())
        
        # Verify credentials
        admin = verify_admin_credentials(username, password)
        
        if admin:
            session['admin_logged_in'] = True
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            flash("Login successful!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid username or password", "error")
    
    csrf_token = session.get('csrf_token', generate_csrf_token())
    return render_template("admin/login.html", csrf_token=csrf_token)


@app.route("/admin/logout")
@require_admin
def admin_logout():
    """Admin logout."""
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for('admin_login'))


@app.route("/admin/dashboard")
@require_admin
def admin_dashboard():
    """Admin dashboard with attack statistics and logs."""
    # Get statistics
    stats = get_statistics()
    
    # Get recent logs (last 50)
    logs = read_logs(limit=50)
    
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_logs=logs[:10],  # Show last 10 in dashboard
        admin_username=session.get('admin_username', 'Admin')
    )


@app.route("/admin/logs")
@require_admin
def admin_logs():
    """
    Admin attack logs page with filtering capabilities.
    """
    # Get filter parameters
    attack_type = request.args.get('attack_type', '')
    ip_address = request.args.get('ip_address', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # Get filtered logs
    logs = read_logs(
        attack_type=attack_type if attack_type else None,
        ip_address=ip_address if ip_address else None,
        date_from=date_from if date_from else None,
        date_to=date_to if date_to else None
    )
    
    # Get unique attack types for filter dropdown
    all_logs = read_logs()
    attack_types = sorted(set(log['type'] for log in all_logs))
    
    return render_template(
        "admin/logs.html",
        logs=logs,
        attack_types=attack_types,
        current_filters={
            'attack_type': attack_type,
            'ip_address': ip_address,
            'date_from': date_from,
            'date_to': date_to
        }
    )


@app.route("/admin/api/stats")
@require_admin
def admin_api_stats():
    """API endpoint for dashboard statistics (for AJAX updates)."""
    stats = get_statistics()
    return jsonify(stats)


@app.errorhandler(403)
def forbidden(error):
    """Handle 403 Forbidden errors."""
    return render_template("error.html", error_code=403, 
                         error_message="Access Forbidden"), 403


@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found errors."""
    return render_template("error.html", error_code=404,
                         error_message="Page Not Found"), 404


@app.errorhandler(429)
def too_many_requests(error):
    """Handle 429 Too Many Requests (rate limiting)."""
    return render_template("error.html", error_code=429,
                         error_message="Too Many Requests. Please try again later."), 429


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server errors."""
    return render_template("error.html", error_code=500,
                         error_message="Internal Server Error"), 500


if __name__ == "__main__":
    # In production, set debug=False and use a proper WSGI server
    app.run(debug=True, host='0.0.0.0', port=5000)
