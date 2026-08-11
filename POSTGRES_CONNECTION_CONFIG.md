# PostgreSQL Connection Configuration - Complete Guide

## 🔍 WHERE PostgreSQL Password "postgres" is Used

### Summary of All Connection Points:

```
Password Location Matrix:
┌─────────────────────────────┬─────────────┬──────────┐
│ File/Component              │ User        │ Password │
├─────────────────────────────┼─────────────┼──────────┤
│ backend_postgres.py         │ postgres    │ postgres │
│ migrate_to_postgres.py      │ postgres    │ postgres │
│ postgres_web_ui.py          │ postgres    │ postgres │
│ setup_pgadmin.py            │ postgres    │ postgres │
│ pgAdmin UI (Web)            │ postgres    │ postgres │
│ Command Line (psql)         │ postgres    │ postgres │
└─────────────────────────────┴─────────────┴──────────┘
```

---

## 📍 EXACT LOCATIONS IN CODE

### 1. backend_postgres.py (Line 17-23)

```python
# PostgreSQL connection config
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',           # ← USERNAME
    'password': 'postgres',       # ← PASSWORD HERE
    'port': 5432
}
```

**How it's used:**
```python
def get_connection():
    """Create PostgreSQL connection"""
    return psycopg2.connect(**DB_CONFIG)
```

---

### 2. migrate_to_postgres.py (Line 12-18)

```python
# PostgreSQL connection details
PG_HOST = "localhost"
PG_USER = "postgres"            # ← USERNAME
PG_PASSWORD = "postgres"        # ← PASSWORD HERE
PG_DATABASE = "modernmobilz"
PG_PORT = 5432
```

**How it's used:**
```python
conn = psycopg2.connect(
    host=PG_HOST,
    user=PG_USER,
    password=PG_PASSWORD,       # ← USED HERE
    database=PG_DATABASE,
    port=PG_PORT
)
```

---

### 3. postgres_web_ui.py (Line 13-19)

```python
# PostgreSQL connection config
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',           # ← USERNAME
    'password': 'postgres',       # ← PASSWORD HERE
    'port': 5432
}
```

---

### 4. setup_pgadmin.py (Line 10-13)

```python
def run_psql_command(command, description=""):
    """Run a psql command"""
    try:
        result = subprocess.run(
            ['psql', '-U', 'postgres', '-c', command],
                    # ↑ USERNAME USED HERE
            capture_output=True,
            text=True,
            timeout=10
        )
```

---

### 5. pgAdmin Web UI Configuration (http://localhost:5050)

When you create a server connection in pgAdmin, you enter:

```
Connection Settings:
┌──────────────────────────────┐
│ Host name/address: localhost │
│ Port: 5432                   │
│ Username: postgres           │ ← USER
│ Password: postgres           │ ← PASSWORD
│ Save password?: ✓            │
└──────────────────────────────┘
```

---

### 6. Command Line (psql) Usage

When you run:
```bash
psql -U postgres -d modernmobilz
```

The `-U` flag specifies the username `postgres`

When prompted for password, you enter: `postgres`

---

## 🔑 DEFAULT POSTGRESQL CREDENTIALS

```
╔════════════════════════════════════╗
║ PostgreSQL Default Setup           ║
╠════════════════════════════════════╣
║ Host:     localhost (or 127.0.0.1) ║
║ Port:     5432                     ║
║ Username: postgres (superuser)     ║
║ Password: postgres (what you set)  ║
║ Database: modernmobilz             ║
╚════════════════════════════════════╝
```

---

## ✅ HOW TO VERIFY YOUR PASSWORD

### Method 1: Test Connection from Command Line

```bash
psql -U postgres -h localhost -p 5432
```

When prompted:
```
Password for user postgres:
```

Enter: `postgres`

If you see the `postgres=#` prompt → ✅ Password is correct!

---

### Method 2: Test Connection Using Python

Create a test file `test_connection.py`:

```python
import psycopg2

try:
    conn = psycopg2.connect(
        host='localhost',
        database='postgres',
        user='postgres',
        password='postgres',
        port=5432
    )
    cursor = conn.cursor()
    cursor.execute('SELECT version()')
    version = cursor.fetchone()[0]
    print("✅ Connection successful!")
    print(f"PostgreSQL Version: {version}")
    cursor.close()
    conn.close()
except Exception as e:
    print(f"❌ Connection failed!")
    print(f"Error: {e}")
    print("\n💡 Make sure:")
    print("   - PostgreSQL is running")
    print("   - Username is: postgres")
    print("   - Password is: postgres")
    print("   - Host is: localhost")
    print("   - Port is: 5432")
```

Run it:
```bash
python test_connection.py
```

---

### Method 3: Check PostgreSQL Service Status

```bash
# Windows - Check service
Get-Service postgresql-x64-14 | Select-Object Status

# Should show: Running

# Or try connecting
psql -U postgres -c "SELECT version()"
```

---

## 🔄 CHANGING THE PASSWORD

If you need to change the PostgreSQL password:

### Step 1: Connect as postgres

```bash
psql -U postgres
```

### Step 2: Change Password

```sql
ALTER USER postgres WITH PASSWORD 'newpassword';
```

### Step 3: Update All Config Files

You'll need to update the password in:
1. `backend_postgres.py` - Line 23
2. `migrate_to_postgres.py` - Line 17
3. `postgres_web_ui.py` - Line 18
4. `setup_pgadmin.py` - Uses psql command
5. pgAdmin connection settings

**Example - updating backend_postgres.py:**

```python
# OLD:
DB_CONFIG = {
    'password': 'postgres',
}

# NEW:
DB_CONFIG = {
    'password': 'newpassword',
}
```

---

## 📊 CONFIGURATION HIERARCHY

```
PostgreSQL Installation
    ↓
Default User: postgres
Default Password: (what you entered during install)
    ↓
Connection Strings
    ├─ backend_postgres.py
    ├─ migrate_to_postgres.py
    ├─ postgres_web_ui.py
    ├─ setup_pgadmin.py
    └─ pgAdmin UI
    ↓
Database: modernmobilz
    ├─ Table: users
    ├─ Table: sessions
    └─ Table: cart_items
```

---

## 🔐 SECURITY BEST PRACTICE

### For Development (What we're using):
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'postgres',  # Simple password for local dev
    'port': 5432
}
```

### For Production (Recommended):
```python
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),  # From .env file
    'port': os.getenv('DB_PORT')
}
```

Create `.env` file:
```
DB_HOST=localhost
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_PORT=5432
```

---

## 🎯 CONNECTION FLOW DIAGRAM

```
┌─────────────────────────────────────────────────┐
│           Your Python Script                    │
│  (backend_postgres.py, postgres_web_ui.py, etc)│
└────────────────────┬────────────────────────────┘
                     │
                     │ Uses DB_CONFIG:
                     │ {
                     │   'user': 'postgres',
                     │   'password': 'postgres'
                     │ }
                     ↓
        ┌────────────────────────────┐
        │  PostgreSQL Driver         │
        │  (psycopg2.connect)        │
        └────────────┬───────────────┘
                     │
                     │ Sends credentials to:
                     ↓
        ┌────────────────────────────┐
        │  PostgreSQL Server         │
        │  (localhost:5432)          │
        │                            │
        │ Validates:                 │
        │ - Username: postgres ✓     │
        │ - Password: postgres ✓     │
        │ - Database: modernmobilz   │
        └────────────┬───────────────┘
                     │
                     ↓
        ┌────────────────────────────┐
        │  Connected!                │
        │  Ready to query            │
        │  (users, cart_items, etc)  │
        └────────────────────────────┘
```

---

## 📋 ALL CONNECTION STRINGS USED

### Python Files:

**1. Direct Connection (backend_postgres.py)**
```python
psycopg2.connect(
    host='localhost',
    database='modernmobilz',
    user='postgres',
    password='postgres',
    port=5432
)
```

**2. Connection to PostgreSQL (for database/table creation)**
```python
psycopg2.connect(
    host='localhost',
    user='postgres',
    password='postgres',
    port=5432
)
```

### Command Line:

**1. Connect to PostgreSQL**
```bash
psql -U postgres -h localhost -p 5432
```

**2. Connect to specific database**
```bash
psql -U postgres -d modernmobilz -h localhost -p 5432
```

**3. Execute single command**
```bash
psql -U postgres -c "SELECT version()"
```

### pgAdmin Web UI:

**Connection tab:**
- Host: `localhost`
- Port: `5432`
- Username: `postgres`
- Password: `postgres`

---

## 🧪 QUICK TEST: Verify All Connections

Run each command to verify:

```bash
# 1. Test basic psql connection
psql -U postgres -c "SELECT version()"

# 2. Test database connection
psql -U postgres -d modernmobilz -c "SELECT COUNT(*) FROM users;"

# 3. Test table access
psql -U postgres -d modernmobilz -c "\dt"

# 4. Test cart_items table
psql -U postgres -d modernmobilz -c "SELECT * FROM cart_items LIMIT 1;"
```

All should work if credentials are correct! ✅

---

## 📝 CONFIGURATION CHECKLIST

Before running any script, verify:

- [ ] PostgreSQL service is RUNNING
- [ ] Username: `postgres` (or your custom username)
- [ ] Password: `postgres` (or what you set during install)
- [ ] Host: `localhost` (or your server IP)
- [ ] Port: `5432` (default)
- [ ] Database: `modernmobilz` (created)
- [ ] Tables: `users`, `sessions`, `cart_items` (created)

---

## 💡 IF YOU FORGOT YOUR PASSWORD

**Reset PostgreSQL Password:**

```bash
# 1. Edit postgresql.conf to allow password-less connection
# 2. Restart PostgreSQL
# 3. Connect: psql -U postgres
# 4. ALTER USER postgres WITH PASSWORD 'newpassword';
# 5. Restart PostgreSQL again
```

Or on Windows, reinstall PostgreSQL and set new password during installation.

