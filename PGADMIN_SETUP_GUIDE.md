# PGADMIN COMPLETE SETUP & TROUBLESHOOTING GUIDE

## ⚠️ ISSUE: Can't find cart_items table in pgAdmin

This usually happens because:
1. ❌ PostgreSQL service is NOT running
2. ❌ Database 'modernmobilz' hasn't been created
3. ❌ Tables haven't been created
4. ❌ Not navigating to the correct location in pgAdmin

---

## 🚀 SOLUTION: Complete Setup Guide

### STEP 1: Start PostgreSQL Service

#### On Windows:
**Method 1 - Using Services:**
```
1. Press Windows + R
2. Type: services.msc
3. Press Enter
4. Find: "postgresql-x64-14" (or similar)
5. Right-click → Start
6. Wait for status to become "Running"
```

**Method 2 - Command Line (Admin):**
```bash
# Open Command Prompt as Administrator
net start postgresql-x64-14

# Or using PowerShell (Admin):
Start-Service postgresql-x64-14
```

**Verify it's running:**
```bash
psql -U postgres -c "SELECT version()"
```

If you see version info → PostgreSQL is running! ✅

---

### STEP 2: Create Database (if not exists)

**Open Command Prompt and run:**
```bash
psql -U postgres
```

**Then type these commands:**
```sql
CREATE DATABASE modernmobilz;
\c modernmobilz
```

**You should see:**
```
CREATE DATABASE
You are now connected to database "modernmobilz" as user "postgres".
```

---

### STEP 3: Create Tables

**Still in psql, run this SQL:**

```sql
-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

-- Create cart_items table
CREATE TABLE IF NOT EXISTS cart_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, product_id)
);
```

**You should see:**
```
CREATE TABLE
CREATE TABLE
CREATE TABLE
```

**Exit psql:**
```sql
\q
```

---

### STEP 4: Open pgAdmin and Connect

**1. Open pgAdmin:**
   - URL: http://localhost:5050
   - Login with your credentials

**2. Create Server Connection:**
   - Right-click "Servers" in left sidebar
   - Click "Create" → "Server..."

**3. Fill in Details:**

   **General Tab:**
   - Name: `modernmobilz`
   - Comment: `My E-commerce Database`

   **Connection Tab:**
   - Host name/address: `localhost`
   - Port: `5432`
   - Username: `postgres`
   - Password: `postgres`
   - Save password?: ✓ (check it)

   **Click "Save"**

**4. Wait for Connection:**
   - Server should show under "Servers" in sidebar
   - It should say "Connected" next to it

---

### STEP 5: Navigate to cart_items Table

**In pgAdmin Left Sidebar:**

```
Servers
  └─ modernmobilz (connected)
     └─ Databases
        └─ modernmobilz
           └─ Schemas
              └─ public
                 └─ Tables
                    └─ cart_items ✅
```

**To Navigate:**
1. Click "Servers" to expand
2. Click "modernmobilz" to expand (should say Connected)
3. Click "Databases" to expand
4. Click "modernmobilz" to expand
5. Click "Schemas" to expand
6. Click "public" to expand
7. Click "Tables" to expand
8. You'll see "cart_items"! ✅

---

### STEP 6: View cart_items Data

**Right-click "cart_items":**
```
View/Edit Data → All Rows
```

**You'll see columns:**
- id
- user_id
- product_id
- quantity
- added_at

If it's empty, add items to cart in the dashboard first!

---

## ❓ TROUBLESHOOTING

### Problem: "Connection refused"

**Solution:**
1. Make sure PostgreSQL service is running
2. Try: `psql -U postgres`
3. If fails, restart PostgreSQL service

### Problem: "Database does not exist"

**Solution:**
```bash
psql -U postgres
CREATE DATABASE modernmobilz;
\q
```

### Problem: "Tables don't exist"

**Solution:**
```bash
psql -U postgres -d modernmobilz
# Then paste the SQL table creation commands from STEP 3
\q
```

### Problem: "Server won't connect in pgAdmin"

**Solution:**
1. Right-click the server
2. Click "Connect"
3. Enter password again if prompted
4. Wait 5 seconds
5. Refresh (F5)

### Problem: "I see databases but not modernmobilz"

**Solution:**
1. Refresh pgAdmin (F5)
2. Or restart pgAdmin browser tab
3. If still missing, create database using psql

### Problem: "I see modernmobilz but no Schemas folder"

**Solution:**
1. Click on "modernmobilz" database name to expand
2. Then you'll see Schemas

### Problem: "Still can't find cart_items"

**Solution:**
Run this in terminal to verify table exists:
```bash
psql -U postgres -d modernmobilz -c "\dt"
```

You should see:
```
          List of relations
 Schema |    Name    | Type  | Owner
--------+------------+-------+----------
 public | cart_items | table | postgres
 public | sessions   | table | postgres
 public | users      | table | postgres
```

---

## 🎯 QUICK CHECKLIST

Before opening pgAdmin, verify:

```bash
# 1. PostgreSQL is running
psql -U postgres -c "SELECT version()"
# Should show version info ✅

# 2. Database exists
psql -U postgres -c "SELECT datname FROM pg_database WHERE datname='modernmobilz'"
# Should show: modernmobilz ✅

# 3. Tables exist
psql -U postgres -d modernmobilz -c "\dt"
# Should show: users, sessions, cart_items ✅

# 4. cart_items is accessible
psql -U postgres -d modernmobilz -c "SELECT * FROM cart_items LIMIT 1"
# Should work (even if empty) ✅
```

---

## 🔄 REFRESHING IN PGADMIN

After adding items to cart in dashboard:

**In pgAdmin:**
1. Click on cart_items table
2. Press F5 to refresh
3. Or right-click → Refresh
4. New items will appear! ✅

---

## 📝 MANUAL SQL SETUP (If commands above don't work)

**Copy and paste all at once into psql:**

```bash
psql -U postgres -d postgres -c "
DROP DATABASE IF EXISTS modernmobilz;
CREATE DATABASE modernmobilz;
"

psql -U postgres -d modernmobilz -c "
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    token VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE TABLE cart_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, product_id)
);
"
```

---

## ✅ SUCCESS CONFIRMATION

When you see this in pgAdmin:
- ✅ Server connected
- ✅ Database modernmobilz visible
- ✅ Tables folder expanded
- ✅ cart_items table visible with data
- ✅ Can see id, user_id, product_id, quantity, added_at columns

**You're all set!** 🎉

---

## 💡 NEXT STEPS

1. **Add items to cart** in the dashboard
2. **Refresh pgAdmin** (F5)
3. **See new items appear** in cart_items table ✅
4. **Edit or delete** items directly in pgAdmin if needed

---

## 📞 STILL HAVING ISSUES?

Run this diagnostic command:
```bash
psql -U postgres -d modernmobilz -c "SELECT * FROM information_schema.tables WHERE table_schema = 'public';"
```

This shows all tables in the database. If cart_items is there, the issue is just navigation in pgAdmin.

