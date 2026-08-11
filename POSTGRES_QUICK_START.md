# PostgreSQL Quick Start Guide

## ⚡ Quick Setup (5 minutes)

### 1. Install PostgreSQL
Download & Install: https://www.postgresql.org/download/windows/

### 2. Create Database
```bash
psql -U postgres
CREATE DATABASE modernmobilz;
\q
```

### 3. Migrate SQLite Data to PostgreSQL
```bash
cd C:\Users\Riaan\eclipse-workspace
python migrate_to_postgres.py
```

### 4. Start PostgreSQL Backend
```bash
python backend_postgres.py
```

### 5. View Your User Data
```bash
psql -U postgres -d modernmobilz
SELECT * FROM users;
SELECT * FROM cart_items;
\q
```

---

## 📊 Sample Queries

### See All Users
```sql
SELECT id, email, name, created_at FROM users;
```

### See User's Cart
```sql
SELECT * FROM cart_items WHERE user_id = 1;
```

### See All Sessions
```sql
SELECT * FROM sessions;
```

### Count Users
```sql
SELECT COUNT(*) as total_users FROM users;
```

### Delete a User (⚠️ Use Caution)
```sql
DELETE FROM users WHERE email = 'test@example.com';
```

---

## 🔄 Switching Databases

**Use SQLite (Default):**
```bash
python backend_with_auth.py
```

**Use PostgreSQL (Production):**
```bash
python backend_postgres.py
```

---

## 📁 Files Created

- `migrate_to_postgres.py` - Migration script
- `backend_postgres.py` - PostgreSQL backend
- `POSTGRES_SETUP_GUIDE.md` - Full setup guide
- `POSTGRES_QUICK_START.md` - This file

---

## ✅ Verification

Check if everything is working:

```bash
# Test API health
curl http://localhost:8000/health

# Should show PostgreSQL as database
```

---

**All user data is now persistent in PostgreSQL!** 🎉
