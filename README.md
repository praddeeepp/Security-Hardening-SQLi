# Security Hardening Web Application

**Project Title:** Security Hardening of Web Applications Against SQL Injection and XSS Attacks

A comprehensive web application demonstrating advanced security practices to protect against common web vulnerabilities, following OWASP Top 10 security standards.

---

## 🎯 Project Overview

This project is a **pure cybersecurity application** focused on:
- **SQL Injection Prevention** - Using parameterized queries and input validation
- **XSS (Cross-Site Scripting) Prevention** - Through input sanitization and output encoding
- **Advanced Security Features** - CSRF protection, rate limiting, secure session management
- **Dynamic Attack Logging** - All attacks logged to MySQL database
- **Admin Dashboard** - Comprehensive monitoring and analysis tools

**Important:** This is NOT a Machine Learning or Data Science project. It focuses exclusively on cybersecurity best practices and real-world security implementations.

---

## 🛡️ Security Features

### 1. SQL Injection Prevention
- **Parameterized Queries**: All database operations use prepared statements
- **Input Validation**: Comprehensive validation before database operations
- **Pattern Detection**: Advanced detection of SQL injection attempts
- **Secure Connection Handling**: Context managers for safe database connections

### 2. XSS (Cross-Site Scripting) Prevention
- **Input Sanitization**: HTML entity encoding and pattern removal
- **Output Encoding**: All user-generated content is encoded before display
- **Content Security Policy (CSP)**: Strict CSP headers implemented
- **XSS Pattern Detection**: Comprehensive detection of XSS attack patterns

### 3. Additional Security Features
- **CSRF Protection**: Token-based CSRF protection for all forms
- **Rate Limiting**: Prevents brute-force attacks (10 requests/minute, 100/hour)
- **Secure Session Management**: HTTP-only, secure cookies with SameSite protection
- **Password Hashing**: SHA-256 hashing (upgradeable to bcrypt/Argon2)
- **Security Headers**: Comprehensive security headers (CSP, X-Frame-Options, etc.)

### 4. Attack Logging & Monitoring
- **MySQL-Based Logging**: All attacks logged dynamically to database
- **Comprehensive Logging**: IP address, attack type, payload, user agent, referer
- **Admin Dashboard**: Real-time statistics and log viewing
- **Filtering Capabilities**: Filter by attack type, IP address, date range

---

## 📋 Prerequisites

Before running this application, ensure you have:

1. **Python 3.8+** installed
2. **MySQL Server** installed and running
3. **MySQL User** with appropriate privileges

---

## 🚀 Installation & Setup

> **⚠️ Having MySQL connection issues?** See [QUICK_START.md](QUICK_START.md) for detailed troubleshooting steps.

### Step 1: Clone/Extract the Project

```bash
# If you have the ZIP file, extract it
# Navigate to the project directory
cd security-web-app-phase3
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure MySQL Database

**Option A: Interactive Setup (Recommended for first-time setup)**

Run the setup wizard:
```bash
python setup_database.py
```

This will guide you through:
- Testing MySQL connection
- Configuring database credentials
- Initializing the database
- Creating admin account

**Option B: Manual Configuration**

1. **Start MySQL Server**:
   ```bash
   # On Windows (if MySQL is installed as service, it should be running)
   # On Linux/Mac:
   sudo systemctl start mysql
   # or
   sudo service mysql start
   ```

2. **Update Database Credentials** in `config.py`:
   ```python
   DB_HOST = 'localhost'
   DB_USER = 'root'
   DB_PASSWORD = 'your_mysql_password'  # Update this!
   DB_NAME = 'security_db'
   ```

   Or set environment variables:
   ```bash
   export DB_HOST=localhost
   export DB_USER=root
   export DB_PASSWORD=your_password
   export DB_NAME=security_db
   ```

### Step 4: Initialize Database

**Option A: Automatic (on first run)**
The database will be automatically initialized when you run the application.

**Option B: Manual initialization**
```bash
python init_db.py
```

The initialization will:
- Create the database if it doesn't exist
- Create all required tables (users, user_inputs, attack_logs, admin_accounts)
- Create a default admin account

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

⚠️ **Important:** Change the default admin password in production!

**If you encounter login issues**, you can reset the admin account:
```bash
# Reset to default credentials
python reset_admin.py

# Or set custom credentials
python reset_admin.py --username admin --password your_new_password
```

### Step 5: Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

---

## 📖 Usage Guide

### For Users

1. **Home Page** (`/`):
   - Enter any text input to test security
   - Try malicious inputs like:
     - SQL Injection: `' OR '1'='1` or `SELECT * FROM users`
     - XSS: `<script>alert('XSS')</script>` or `javascript:alert(1)`
   - Submit to see attack detection in action

2. **Result Page**:
   - Shows whether an attack was detected
   - Displays the attack type if detected
   - Safe inputs are stored in the database

### For Administrators

1. **Admin Login** (`/admin/login`):
   - Use default credentials: `admin` / `admin123`
   - Secure login with rate limiting

2. **Admin Dashboard** (`/admin/dashboard`):
   - View attack statistics:
     - Total attacks
     - SQL Injection count
     - XSS count
     - Attacks in last 24 hours
   - View recent attack logs
   - See top attacking IP addresses

3. **Attack Logs** (`/admin/logs`):
   - View all attack logs from MySQL database
   - Filter by:
     - Attack type (SQL Injection, XSS, etc.)
     - IP address
     - Date range (from/to)
   - Export-friendly table format

---

## 🗄️ Database Schema

The application uses the following MySQL tables:

### `users`
- Stores user accounts (for future user authentication features)
- Fields: id, username, email, password_hash, created_at, last_login, is_active

### `user_inputs`
- Stores all user inputs (both safe and malicious)
- Fields: id, user_id, content, sanitized_content, ip_address, created_at

### `attack_logs`
- Stores all detected security attacks
- Fields: id, ip_address, attack_type, payload, user_agent, referer, created_at
- Indexed for fast queries

### `admin_accounts`
- Stores admin user accounts
- Fields: id, username, password_hash, email, created_at, last_login, is_active, failed_login_attempts, locked_until

---

## 🔧 Project Structure

```
security-web-app-phase3/
│
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── static/
│   └── css/
│       └── style.css     # Modern, responsive stylesheet
│
├── templates/
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── result.html       # Result page
│   ├── error.html        # Error pages
│   └── admin/
│       ├── login.html    # Admin login
│       ├── dashboard.html # Admin dashboard
│       └── logs.html     # Attack logs
│
└── utils/
    ├── db.py             # Database utilities (parameterized queries)
    ├── security.py       # Security functions (validation, sanitization)
    └── logger.py         # Attack logging utilities
```

---

## 🔒 Security Best Practices Implemented

### OWASP Top 10 Alignment

1. **A01:2021 – Broken Access Control**
   - Admin authentication required for sensitive routes
   - Session-based access control

2. **A02:2021 – Cryptographic Failures**
   - Password hashing (SHA-256, upgradeable)
   - Secure session management

3. **A03:2021 – Injection**
   - Parameterized queries prevent SQL injection
   - Input validation and sanitization
   - Command injection detection

4. **A04:2021 – Insecure Design**
   - Security-first design approach
   - Defense in depth (multiple security layers)

5. **A05:2021 – Security Misconfiguration**
   - Secure default configurations
   - Security headers properly set

6. **A06:2021 – Vulnerable Components**
   - Up-to-date dependencies
   - Minimal attack surface

7. **A07:2021 – Authentication Failures**
   - Rate limiting on login
   - Secure password storage
   - Session management

8. **A08:2021 – Software and Data Integrity**
   - CSRF protection
   - Input validation

9. **A09:2021 – Security Logging Failures**
   - Comprehensive attack logging
   - Log storage in database
   - Admin monitoring dashboard

10. **A10:2021 – Server-Side Request Forgery**
    - Input validation prevents SSRF patterns

---

## 🎓 Academic Justification

### Why No Machine Learning?

This project focuses on **traditional cybersecurity practices** because:

1. **Real-World Relevance**: Most production systems use rule-based security, not ML
2. **Explainability**: Security decisions are transparent and explainable
3. **Performance**: Rule-based detection is faster and more reliable
4. **Maintainability**: Easier to understand, modify, and audit
5. **Industry Standard**: OWASP recommendations are rule-based

### Why This Approach is Strong:

- **Demonstrates Core Security Concepts**: SQL injection prevention, XSS mitigation
- **Production-Ready Patterns**: Uses industry-standard security practices
- **Comprehensive Coverage**: Multiple security layers (defense in depth)
- **Practical Implementation**: Real database integration, not mock data
- **Viva-Ready**: All features are explainable and demonstrable

---

## 🧪 Testing Security Features

### Test SQL Injection Prevention

Try these inputs:
```
' OR '1'='1
SELECT * FROM users
UNION SELECT * FROM passwords
DROP TABLE users
```

### Test XSS Prevention

Try these inputs:
```
<script>alert('XSS')</script>
<img src=x onerror=alert(1)>
javascript:alert('XSS')
<svg onload=alert(1)>
```

All attacks will be:
1. Detected and logged
2. Blocked from execution
3. Stored in the attack_logs table
4. Visible in the admin dashboard

---

## 🐛 Troubleshooting

### Database Connection Error

**Problem**: `Error connecting to MySQL`

**Solutions**:
1. Ensure MySQL server is running
2. Check database credentials in `config.py`
3. Verify MySQL user has CREATE DATABASE privileges
4. Test connection: `mysql -u root -p`

### Admin Login Issues

**Problem**: `Invalid username or password`

**Solutions**:
1. Ensure database is initialized: `python init_db.py`
2. Reset admin credentials: `python reset_admin.py`
3. Check if admin account exists in database
4. Verify you're using the correct credentials (default: `admin` / `admin123`)

### Port Already in Use

**Problem**: `Address already in use`

**Solution**: Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Module Not Found

**Problem**: `ModuleNotFoundError`

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

---

## 📝 Notes for Production

Before deploying to production:

1. **Change Secret Key**: Update `SECRET_KEY` in `config.py`
2. **Change Admin Password**: Update default admin credentials
3. **Use HTTPS**: Set `SESSION_COOKIE_SECURE = True`
4. **Use Production WSGI Server**: Use Gunicorn or uWSGI instead of Flask dev server
5. **Upgrade Password Hashing**: Use bcrypt or Argon2 instead of SHA-256
6. **Database Security**: Use strong database passwords and restrict access
7. **Environment Variables**: Store sensitive config in environment variables
8. **Rate Limiting**: Consider Redis for distributed rate limiting
9. **Logging**: Implement proper logging to files/external services
10. **Backup**: Regular database backups

---

## 📚 References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/latest/security/)

---

## 👨‍💻 Development

### Adding New Security Features

1. Add detection patterns in `utils/security.py` → `detect_attack()`
2. Update database schema in `utils/db.py` → `init_database()` if needed
3. Add logging in `utils/logger.py`
4. Update admin dashboard to display new attack types

### Code Style

- Follow PEP 8 Python style guide
- Add comments explaining security logic
- Use type hints where appropriate
- Document all functions

---

## 📄 License

This project is for educational purposes as part of a final-year cybersecurity project.

---

## 🙏 Acknowledgments

- OWASP for security guidelines
- Flask community for excellent documentation
- MySQL for robust database support

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Consult OWASP documentation

---

**Built with security in mind. Stay safe! 🛡️**
