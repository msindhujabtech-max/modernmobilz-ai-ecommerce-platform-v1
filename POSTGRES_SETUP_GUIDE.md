# PostgreSQL Setup & Migration Guide

## 📋 Step-by-Step Setup

### Step 1: Install PostgreSQL

#### Windows
1. Download from: https://www.postgresql.org/download/windows/
2. Run the installer
3. During installation:
   - Default port: 5432
   - Set password for `postgres` user (e.g., "postgres")
   - Remember this password!

#### After Installation
```bash
# Verify PostgreSQL is running
psql --version

# Connect to PostgreSQL (opens psql terminal)
psql -U postgres
```

### Step 2: Create Database

```bash
# Using psql terminal
psql -U postgres

# Then in psql:
CREATE DATABASE modernmobilz;
\c modernmobilz
```

Or use one command:
```bash
createdb -U postgres modernmobilz
```

### Step 3: Run Migration Script

```bash
cd C:\Users\Riaan\eclipse-workspace
python migrate_to_postgres.py
```

This will:
- ✅ Create tables in PostgreSQL
- ✅ Migrate all users from SQLite
- ✅ Migrate all sessions from SQLite
- ✅ Migrate all cart items from SQLite

### Step 4: Verify Data in PostgreSQL

```bash
# Connect to database
psql -U postgres -d modernmobilz

# View all tables
\dt

# View users
SELECT * FROM users;

# View sessions
SELECT * FROM sessions;

# View cart items
SELECT * FROM cart_items;

# Exit
\q
```

## 🚀 Use PostgreSQL Backend

### Stop the SQLite Backend
```bash
# Press Ctrl+C in terminal running backend_with_auth.py
```

### Start the PostgreSQL Backend
```bash
cd C:\Users\Riaan\eclipse-workspace
python backend_postgres.py
```

The dashboard will still work the same, but now all data is stored in PostgreSQL!

## 🔍 Query Your User Data

### Connect to PostgreSQL
```bash
psql -U postgres -d modernmobilz
```

### View All Users
```sql
SELECT id, email, name, created_at FROM users;
```

### View Specific User's Cart
```sql
SELECT ci.*, p.name as product_name 
FROM cart_items ci
JOIN users u ON ci.user_id = u.id
WHERE u.email = 'test@example.com';
```

### View User Sessions
```sql
SELECT u.email, u.name, s.token, s.created_at, s.expires_at 
FROM sessions s
JOIN users u ON s.user_id = u.id
ORDER BY s.created_at DESC;
```

### View All Cart Items
```sql
SELECT ci.*, u.email, p.name 
FROM cart_items ci
JOIN users u ON ci.user_id = u.id
LEFT JOIN (SELECT id, name FROM products_info) p ON ci.product_id = p.id
ORDER BY ci.added_at DESC;
```

## 📊 Database Schema in PostgreSQL

```sql
-- Users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sessions
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

-- Cart Items
CREATE TABLE cart_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, product_id)
);
```

## 🔧 Configuration

Edit `backend_postgres.py` to change database credentials:

```python
DB_CONFIG = {
    'host': 'localhost',      # PostgreSQL server host
    'database': 'modernmobilz', # Database name
    'user': 'postgres',       # PostgreSQL user
    'password': 'postgres',   # PostgreSQL password
    'port': 5432              # PostgreSQL port
}
```

## ✅ Troubleshooting

### Connection Refused
```
Error: could not connect to server: Connection refused
```
- Make sure PostgreSQL service is running
- Check port 5432 is correct
- Verify credentials

### Database Does Not Exist
```
FATAL:  database "modernmobilz" does not exist
```
- Run: `createdb -U postgres modernmobilz`

### User Already Exists
- This is normal when re-running migration
- Data will only be inserted once (UNIQUE constraints prevent duplicates)

### Permission Denied
- Verify username and password in DB_CONFIG
- Check PostgreSQL user has proper permissions

## 📝 Useful psql Commands

```bash
# List all databases
\l

# Connect to database
\c modernmobilz

# List all tables
\dt

# Describe table
\d users

# Show table data with formatting
SELECT * FROM users \gx

# Count records
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM cart_items;

# Exit
\q
```

## 🔐 Production Setup

For production:
1. Use strong passwords
2. Enable SSL connections
3. Set up proper backups
4. Use connection pooling (pgBouncer)
5. Monitor database performance

---

**After completing this setup, all your user accounts and shopping carts will be stored in PostgreSQL!** ✅
