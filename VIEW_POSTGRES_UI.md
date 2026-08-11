# How to View cart_items Table in PostgreSQL UI

## ✅ Option 1: Web UI (EASIEST) 🌐

### Step 1: Install Flask
```bash
pip install flask
```

### Step 2: Run the Web UI
```bash
cd C:\Users\Riaan\eclipse-workspace
python postgres_web_ui.py
```

### Step 3: Open Browser
- Browser automatically opens at: **http://localhost:5000**
- Or manually visit: http://localhost:5000

### Step 4: View Cart Items
- Click on "🛒 Cart Items" tab
- See all cart items with:
  - Product ID
  - User Email
  - Quantity
  - Added timestamp

**✅ ADVANTAGES:**
- ✅ Beautiful UI
- ✅ No command line needed
- ✅ Real-time refresh button
- ✅ See user information with each item
- ✅ View users, sessions, statistics
- ✅ Mobile-friendly interface

---

## ✅ Option 2: pgAdmin (PROFESSIONAL) 🖥️

### Step 1: Download pgAdmin
```
Download from: https://www.pgadmin.org/download/
```

### Step 2: Install pgAdmin
- Run the installer
- Create a master password
- pgAdmin opens in browser (usually port 5050)

### Step 3: Connect to Database
1. In pgAdmin, click **Add New Server**
2. Fill in details:
   - **Name:** modernmobilz
   - **Host name/address:** localhost
   - **Port:** 5432
   - **Username:** postgres
   - **Password:** postgres

3. Click **Save**

### Step 4: View cart_items Table
1. Navigate: **Servers → modernmobilz → Databases → modernmobilz → Schemas → public → Tables → cart_items**
2. Right-click on **cart_items** → **View/Edit Data** → **All Rows**

**✅ ADVANTAGES:**
- ✅ Professional database manager
- ✅ Edit data directly
- ✅ Run SQL queries
- ✅ Manage indexes, constraints
- ✅ View table structure
- ✅ Export data

---

## ✅ Option 3: DBeaver (POWERFUL) 💪

### Step 1: Download DBeaver
```
Download from: https://dbeaver.io/download/
```

### Step 2: Install DBeaver
- Run the installer
- DBeaver will open

### Step 3: Connect to Database
1. Go to **Database** → **New Database Connection**
2. Select **PostgreSQL**
3. Fill in:
   - **Server Host:** localhost
   - **Port:** 5432
   - **Database:** modernmobilz
   - **Username:** postgres
   - **Password:** postgres
4. Click **Test Connection** → **Finish**

### Step 4: View cart_items
1. In left panel: **modernmobilz → public → Tables → cart_items**
2. Double-click **cart_items** to see data

**✅ ADVANTAGES:**
- ✅ Most powerful GUI tool
- ✅ Advanced SQL editor
- ✅ Visual query builder
- ✅ Database modeling
- ✅ Performance monitoring
- ✅ Free community version

---

## ✅ Option 4: Command Line (FASTEST) ⚡

### Simple Way - One Command
```bash
psql -U postgres -d modernmobilz -c "SELECT * FROM cart_items;"
```

### Interactive Way
```bash
# Connect to database
psql -U postgres -d modernmobilz

# View all cart items
SELECT * FROM cart_items;

# View with user names
SELECT ci.*, u.email FROM cart_items ci JOIN users u ON ci.user_id = u.id;

# View specific user's cart
SELECT * FROM cart_items WHERE user_id = 1;

# Count items
SELECT COUNT(*) FROM cart_items;

# Exit
\q
```

**✅ ADVANTAGES:**
- ✅ No installation needed (psql already with PostgreSQL)
- ✅ Fastest
- ✅ Run complex queries
- ✅ Scriptable

---

## 📊 Quick Comparison

| Feature | Web UI | pgAdmin | DBeaver | Command Line |
|---------|--------|---------|---------|--------------|
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **GUI** | ✅ Yes | ✅ Yes | ✅ Yes | ❌ No |
| **Installation** | pip flask | Standalone app | Standalone app | Already included |
| **Speed** | Fast | Medium | Fast | Fastest |
| **Features** | Basic | Advanced | Very Advanced | Full control |
| **Edit Data** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| **Run SQL** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |

---

## 🎯 RECOMMENDED APPROACH

### For Quick Viewing: **Web UI** (Option 1)
```bash
python postgres_web_ui.py
```
Perfect for checking cart items quickly from browser!

### For Professional Use: **DBeaver** (Option 3)
Most powerful and professional-grade tool.

### For Advanced Users: **Command Line** (Option 4)
Fastest, most direct access to data.

---

## 🔍 Sample Queries for cart_items

### View All Cart Items
```sql
SELECT * FROM cart_items ORDER BY added_at DESC;
```

### View with User Info
```sql
SELECT 
    ci.id,
    u.email,
    ci.product_id,
    ci.quantity,
    ci.added_at
FROM cart_items ci
JOIN users u ON ci.user_id = u.id
ORDER BY ci.added_at DESC;
```

### View Specific User's Cart
```sql
SELECT ci.* 
FROM cart_items ci
WHERE ci.user_id = (SELECT id FROM users WHERE email = 'test@example.com');
```

### Count Items in Cart
```sql
SELECT COUNT(*) as total_items FROM cart_items;
```

### Group by Product
```sql
SELECT 
    product_id, 
    COUNT(*) as how_many_users,
    SUM(quantity) as total_quantity
FROM cart_items
GROUP BY product_id;
```

### Recent Additions
```sql
SELECT * FROM cart_items 
WHERE added_at > CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY added_at DESC;
```

---

## 🚀 I Recommend: Web UI First!

### Why?
1. **Simplest to use** - Just one command
2. **Beautiful interface** - Professional looking
3. **No extra software** - Uses Flask (lightweight)
4. **Real-time refresh** - Click button to update
5. **Shows relationships** - User email with each item

### Start with:
```bash
pip install flask
python postgres_web_ui.py
```

Browser automatically opens! ✅

---

## 📝 Troubleshooting

### "Connection refused"
- Make sure PostgreSQL is running
- Check port 5432 is correct

### "Database does not exist"
- Run: `createdb -U postgres modernmobilz`
- Run migration: `python migrate_to_postgres.py`

### "Web UI won't open"
- Make sure Flask is installed: `pip install flask`
- Try opening manually: `http://localhost:5000`

### "No data showing"
- Add items to cart in dashboard first
- Click "Refresh" button
- Wait a few seconds

---

**QUICK START:**
```bash
# Install Flask
pip install flask

# Run Web UI
python postgres_web_ui.py

# Browser opens automatically → Click "🛒 Cart Items" tab → View all cart data! ✅
```
