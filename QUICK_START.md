# 🚀 Quick Start Guide

## Fix MySQL Connection Issues

If you're getting **"Access denied"** errors, follow these steps:

### Option 1: Interactive Setup (Recommended)

Run the setup wizard to configure your MySQL credentials:

```bash
python setup_database.py
```

This will:
- Test your MySQL connection
- Help you configure the correct credentials
- Initialize the database
- Create the admin account

### Option 2: Manual Configuration

1. **Edit `config.py`** and update the MySQL credentials:

```python
DB_HOST = 'localhost'
DB_USER = 'root'           # Your MySQL username
DB_PASSWORD = 'your_password'  # Your MySQL password
DB_NAME = 'security_db'
```

2. **Initialize the database:**

```bash
python init_db.py
```

3. **Reset admin account (if needed):**

```bash
python reset_admin.py
```

### Option 3: Use Environment Variables

Set environment variables instead of editing config.py:

**Windows (PowerShell):**
```powershell
$env:DB_HOST = "localhost"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your_password"
$env:DB_NAME = "security_db"
```

**Windows (CMD):**
```cmd
set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=your_password
set DB_NAME=security_db
```

**Linux/Mac:**
```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=security_db
```

## Default Admin Credentials

After successful setup:
- **Username:** `admin`
- **Password:** `admin123`

⚠️ **Change this password in production!**

## Run the Application

```bash
python app.py
```

Then visit: `http://localhost:5000`

## Troubleshooting

### MySQL Server Not Running

**Windows:**
- Check Services: `services.msc` → Find "MySQL" → Start
- Or: `net start MySQL`

**Linux/Mac:**
```bash
sudo systemctl start mysql
# or
sudo service mysql start
```

### Forgot MySQL Root Password

**Windows:**
1. Stop MySQL service
2. Start MySQL with `--skip-grant-tables`
3. Reset password
4. Restart MySQL normally

**Linux/Mac:**
```bash
sudo mysql -u root
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
FLUSH PRIVILEGES;
```

### Still Having Issues?

1. Verify MySQL is installed and running
2. Test connection manually:
   ```bash
   mysql -u root -p
   ```
3. Check if user has CREATE DATABASE privilege
4. Run `python setup_database.py` for interactive help
