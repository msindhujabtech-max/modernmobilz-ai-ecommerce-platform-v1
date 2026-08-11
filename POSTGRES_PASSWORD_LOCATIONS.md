# PostgreSQL Connection - Visual Reference Map

## 🗺️ WHERE YOUR PASSWORD IS USED - QUICK MAP

```
Your PostgreSQL Installation
    Username: postgres
    Password: postgres ← YOU SET THIS DURING INSTALL
    ↓
    ├─── backend_postgres.py
    │    DB_CONFIG = {
    │        'user': 'postgres',
    │        'password': 'postgres'  ← USED HERE (Line 23)
    │    }
    │
    ├─── migrate_to_postgres.py
    │    PG_PASSWORD = "postgres"    ← USED HERE (Line 17)
    │
    ├─── postgres_web_ui.py
    │    DB_CONFIG = {
    │        'password': 'postgres'  ← USED HERE (Line 18)
    │    }
    │
    ├─── setup_pgadmin.py
    │    ['psql', '-U', 'postgres']  ← USERNAME USED HERE
    │
    ├─── pgAdmin Web UI (http://localhost:5050)
    │    Password field: postgres    ← ENTERED HERE
    │
    └─── Command Line (Terminal)
         psql -U postgres           ← USERNAME USED HERE
         Password prompt: postgres  ← TYPED HERE
```

---

## 📍 FILE LOCATIONS - EXACT LINE NUMBERS

| File | Component | Line | Value |
|------|-----------|------|-------|
| backend_postgres.py | DB_CONFIG password | 23 | 'postgres' |
| migrate_to_postgres.py | PG_PASSWORD | 17 | "postgres" |
| postgres_web_ui.py | DB_CONFIG password | 18 | 'postgres' |
| pgAdmin UI | Connection Password | - | postgres |
| psql CLI | User flag | - | -U postgres |

---

## 🔍 QUICK FIND: Search These Files for "postgres"

### Backend Files with Password Config:

**File 1: backend_postgres.py (Line 17-23)**
```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',
    'password': 'postgres',
    'port': 5432
}
```

**File 2: migrate_to_postgres.py (Line 12-18)**
```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',
    'password': 'postgres',
    'port': 5432
}
```

**File 3: postgres_web_ui.py (Line 13-19)**
```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',
    'password': 'postgres',
    'port': 5432
}
```

**File 4: setup_pgadmin.py (Line 10-30)**
Uses: `psql -U postgres` (username only)

---

## ⚙️ HOW TO CHANGE THE PASSWORD

### If you want to change from "postgres" to something else:

#### Step 1: Change in PostgreSQL
```bash
psql -U postgres
ALTER USER postgres WITH PASSWORD 'mynewpassword';
\q
```

#### Step 2: Update All Python Files

**backend_postgres.py - Line 23:**
```python
# OLD:
'password': 'postgres',

# NEW:
'password': 'mynewpassword',
```

**migrate_to_postgres.py - Line 17:**
```python
# OLD:
PG_PASSWORD = "postgres"

# NEW:
PG_PASSWORD = "mynewpassword"
```

**postgres_web_ui.py - Line 18:**
```python
# OLD:
'password': 'postgres',

# NEW:
'password': 'mynewpassword',
```

#### Step 3: Update pgAdmin Connection
- Open pgAdmin: http://localhost:5050
- Right-click server → Edit
- Connection tab → Password field → Enter new password

---

## 🧪 TEST YOUR CONNECTION

### Method 1: Command Line Test
```bash
psql -U postgres -h localhost -p 5432 -c "SELECT version()"
```

Should print PostgreSQL version → ✅ Password correct!

### Method 2: Python Test
```python
import psycopg2

conn = psycopg2.connect(
    host='localhost',
    user='postgres',
    password='postgres',
    port=5432
)
print("✅ Connected!")
conn.close()
```

Run it:
```bash
python test.py
```

### Method 3: pgAdmin Test
1. Open http://localhost:5050
2. Right-click server → Properties
3. Connection tab → Click "Advanced" → Click "Test"
4. Should say "Connected" ✅

---

## 📊 CONNECTION HIERARCHY

```
Level 1: PostgreSQL Installation
└─ Username: postgres (set during install)
└─ Password: postgres (your choice)
└─ Port: 5432

Level 2: Scripts & Applications
├─ backend_postgres.py → Uses password for API
├─ migrate_to_postgres.py → Uses password for migration
├─ postgres_web_ui.py → Uses password for web UI
└─ psql CLI → Uses password for command line

Level 3: Databases
└─ modernmobilz
   ├─ users table
   ├─ sessions table
   └─ cart_items table

Level 4: Data
└─ User accounts
└─ Shopping cart items
```

---

## 🔐 SECURITY NOTES

### Current Setup (Development):
- ✅ Simple password: `postgres`
- ✅ Local connection only: localhost
- ✅ Default port: 5432
- ⚠️ Password hardcoded in files

### Production Setup (Recommended):
```python
# Use environment variables instead
import os
DB_CONFIG = {
    'password': os.getenv('DB_PASSWORD')
}
```

Create `.env` file:
```
DB_PASSWORD=secure_password_here
```

Add to `.gitignore`:
```
.env
```

---

## 🚨 TROUBLESHOOTING

### Error: "password authentication failed"

**Causes:**
1. Wrong password entered
2. PostgreSQL service not running
3. User account doesn't exist

**Solution:**
```bash
# 1. Verify service is running
Get-Service postgresql-x64-14

# 2. Verify username and password
psql -U postgres -h localhost

# 3. If password wrong, reset it
psql -U postgres
ALTER USER postgres WITH PASSWORD 'correctpassword';
```

### Error: "connection refused"

**Causes:**
1. PostgreSQL not running
2. Wrong host/port

**Solution:**
```bash
# Start service
net start postgresql-x64-14

# Test connection
psql -U postgres -h localhost -p 5432
```

### Error: "database does not exist"

**Solution:**
```bash
# Create database
createdb -U postgres modernmobilz

# Verify
psql -U postgres -l
```

---

## ✅ VERIFICATION CHECKLIST

Before using any script, verify:

```bash
# 1. PostgreSQL running?
psql -U postgres -c "SELECT version()"

# 2. Database exists?
psql -U postgres -c "SELECT datname FROM pg_database WHERE datname='modernmobilz'"

# 3. Tables exist?
psql -U postgres -d modernmobilz -c "\dt"

# 4. Can connect with correct config?
# Run: python3 -c "import psycopg2; psycopg2.connect(host='localhost', user='postgres', password='postgres', port=5432); print('✅ OK')"
```

All should succeed! ✅

---

## 📝 SUMMARY

| Item | Value | Location |
|------|-------|----------|
| Username | postgres | All Python files, pgAdmin, psql |
| Password | postgres | All Python files, pgAdmin, psql |
| Host | localhost | All Python files, pgAdmin |
| Port | 5432 | All Python files, pgAdmin |
| Database | modernmobilz | Python files (for queries) |

**Key Files with Configuration:**
1. ✅ backend_postgres.py (Line 17-23)
2. ✅ migrate_to_postgres.py (Line 12-18)
3. ✅ postgres_web_ui.py (Line 13-19)
4. ✅ pgAdmin UI (Manual entry)
5. ✅ psql CLI (Command line)

