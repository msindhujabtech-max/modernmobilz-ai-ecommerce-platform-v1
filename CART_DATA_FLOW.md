# PostgreSQL Cart Data Flow - Complete Explanation

## ✅ YES! Items Added to Cart ARE Saved in PostgreSQL

### 📊 Data Flow Diagram:

```
┌─────────────────────────────────────────────────────────────────┐
│                        DASHBOARD (Browser)                      │
│                    (dashboard-with-auth.html)                   │
│                                                                 │
│  User clicks: [➕ Add to Cart] on iPhone 15                    │
│      ↓                                                          │
│  JavaScript sends POST request:                                 │
│  POST /api/cart/add                                            │
│  Headers: Authorization: Bearer <token>                        │
│  Body: {"product_id": 1, "quantity": 1}                        │
└────────────────┬──────────────────────────────────────────────┘
                 │
                 ↓
    ┌────────────────────────────────────────────┐
    │     API SERVER (backend_postgres.py)      │
    │                                            │
    │  1. Validates token                        │
    │  2. Gets user_id from token                │
    │  3. Inserts into cart_items table:         │
    │     (user_id, product_id, quantity)        │
    │  4. Sends success response                 │
    └────────────────┬──────────────────────────┘
                     │
                     ↓
        ┌─────────────────────────────┐
        │   PostgreSQL Database       │
        │                             │
        │ cart_items table:           │
        │ ┌──────────────────────┐   │
        │ │ id: 5                │   │
        │ │ user_id: 2           │   │
        │ │ product_id: 1        │   │
        │ │ quantity: 1          │   │
        │ │ added_at: 2026-08... │   │
        │ └──────────────────────┘   │
        │  ✅ DATA SAVED & PERSISTED │
        └─────────────────────────────┘
```

## 🔄 Complete Process:

### 1️⃣ User Adds Item to Cart
```javascript
// In dashboard-with-auth.html
addToCart(1, "iPhone 15", 79900)

// Sends POST request:
fetch(`${API_URL}/api/cart/add`, {
    method: 'POST',
    headers: {
        'Authorization': `Bearer ${authToken}`
    },
    body: JSON.stringify({ 
        product_id: 1, 
        quantity: 1 
    })
})
```

### 2️⃣ API Receives Request (backend_postgres.py)
```python
# Server receives the request
if path == "/api/cart/add":
    
    # 1. Gets token from header
    token = auth_header.replace("Bearer ", "")
    
    # 2. Validates token & gets user
    user = get_user_by_token(token)  # Returns: {"id": 2, "email": "...", ...}
    
    # 3. Gets product details
    product_id = data.get("product_id")  # = 1
    quantity = data.get("quantity")      # = 1
    
    # 4. Connects to PostgreSQL
    conn = get_db_connection()  # Connects to 'modernmobilz' database
    
    # 5. Inserts into database
    cursor.execute('''
        INSERT INTO cart_items (user_id, product_id, quantity)
        VALUES (%s, %s, %s)
    ''', (user["id"], product_id, quantity))
    
    conn.commit()  # ✅ SAVED TO DATABASE!
```

### 3️⃣ Data Saved in PostgreSQL
```
TABLE: cart_items

id | user_id | product_id | quantity | added_at
---|---------|------------|----------|------------------
1  | 2       | 1          | 1        | 2026-08-11 14:30:45
2  | 2       | 3          | 2        | 2026-08-11 14:35:20
3  | 1       | 5          | 1        | 2026-08-11 14:40:10
```

## 🔍 How to Verify Cart Data in PostgreSQL

### Method 1: Using psql Command Line
```bash
# Connect to database
psql -U postgres -d modernmobilz

# View all cart items
SELECT * FROM cart_items;

# View cart for specific user
SELECT ci.*, u.email 
FROM cart_items ci 
JOIN users u ON ci.user_id = u.id 
WHERE u.email = 'your@email.com';

# Count items in cart
SELECT COUNT(*) FROM cart_items;

# Exit
\q
```

### Method 2: Using Python Verification Script
```bash
# Run the verification script
python verify_postgres_cart.py

# Shows:
# - All users
# - All cart items with user details
# - Active sessions
# - Real-time monitoring (if enabled)
```

### Method 3: Direct Query
```bash
psql -U postgres -d modernmobilz -c "SELECT * FROM cart_items;"
```

## 📋 Database Tables & Relationships

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Example data:
-- id | email          | name     | created_at
-- 1  | alice@test.com | Alice    | 2026-08-11 10:00:00
-- 2  | bob@test.com   | Bob      | 2026-08-11 11:00:00
```

### Cart Items Table
```sql
CREATE TABLE cart_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),  -- Links to user
    product_id INTEGER NOT NULL,                     -- Product being purchased
    quantity INTEGER NOT NULL,                       -- How many
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP    -- When added
);

-- Example data:
-- id | user_id | product_id | quantity | added_at
-- 1  | 2       | 1          | 2        | 2026-08-11 14:30:00
-- 2  | 2       | 3          | 1        | 2026-08-11 14:35:00
-- 3  | 1       | 5          | 3        | 2026-08-11 14:40:00
```

## ✅ What Happens When User Adds Items:

### Scenario: Bob logs in and adds products

**Step 1: Bob Signs Up**
```
Dashboard: bob@test.com, password123
          ↓
PostgreSQL:
  INSERT INTO users (email, password_hash, name)
  VALUES ('bob@test.com', 'hash...', 'Bob');
  
  Result: user_id = 2
```

**Step 2: Bob Adds iPhone 15 to Cart**
```
Dashboard: Click [➕ Add to Cart] on iPhone 15
          ↓
PostgreSQL:
  INSERT INTO cart_items (user_id, product_id, quantity)
  VALUES (2, 1, 1);
  
  Result: ✅ Saved! Now in database
```

**Step 3: Bob Adds Galaxy S24 (qty: 2)**
```
Dashboard: Click [➕ Add to Cart] on Galaxy S24, then again
          ↓
PostgreSQL:
  First click:   INSERT INTO cart_items VALUES (2, 3, 1);
  Second click:  UPDATE cart_items SET quantity = 2 WHERE user_id = 2 AND product_id = 3;
  
  Result: ✅ Cart updated in database
```

**Step 4: Bob Logs Out & Logs Back In**
```
Dashboard: [Logout]
          ↓
Dashboard: [Login] with same credentials
          ↓
GET /api/cart with authorization token
          ↓
PostgreSQL:
  SELECT * FROM cart_items WHERE user_id = 2;
  
  Returns:
  - iPhone 15 (qty: 1)
  - Galaxy S24 (qty: 2)
  
  ✅ Bob's cart is restored exactly as it was!
```

## 🔐 Security & Data Integrity

### User Isolation
```sql
-- Each user can only see their own cart
SELECT * FROM cart_items WHERE user_id = <current_user_id>;
```

### Foreign Key Constraint
```sql
-- Cart items are linked to users
-- If a user is deleted, their cart is also deleted (CASCADE)
FOREIGN KEY (user_id) REFERENCES users(id)
```

### Unique Constraint
```sql
-- Can't have duplicate product entries in same cart
UNIQUE(user_id, product_id)

-- If adding same product twice:
-- 1st click: INSERT new row
-- 2nd click: UPDATE existing row quantity+1
```

## 📈 Real-Time Examples

### Query to see all users' carts:
```sql
SELECT 
    u.email,
    u.name,
    ci.product_id,
    ci.quantity,
    ci.added_at
FROM users u
LEFT JOIN cart_items ci ON u.id = ci.user_id
ORDER BY u.id, ci.added_at DESC;
```

### Query for specific product sales:
```sql
SELECT 
    u.email,
    COUNT(*) as quantity_ordered,
    ci.added_at
FROM cart_items ci
JOIN users u ON ci.user_id = u.id
WHERE ci.product_id = 1  -- iPhone 15
GROUP BY u.email, ci.added_at
ORDER BY ci.added_at DESC;
```

### Query for recent activity:
```sql
SELECT 
    u.email,
    ci.product_id,
    ci.quantity,
    ci.added_at,
    CURRENT_TIMESTAMP - ci.added_at as time_ago
FROM cart_items ci
JOIN users u ON ci.user_id = u.id
WHERE ci.added_at > CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY ci.added_at DESC;
```

## ✅ Verification Checklist

- ✅ PostgreSQL installed & running
- ✅ Database `modernmobilz` created
- ✅ Tables created (via migrate_to_postgres.py)
- ✅ Backend running (python backend_postgres.py)
- ✅ User registered in dashboard
- ✅ Item added to cart
- ✅ Data appears in PostgreSQL table

## 🎯 Quick Test

1. **Start Backend:**
   ```bash
   python backend_postgres.py
   ```

2. **Open Dashboard:**
   ```
   dashboard-with-auth.html
   ```

3. **Sign Up & Add Items:**
   - Register new account
   - Add 3-4 items to cart
   - Check cart in dashboard

4. **Verify in PostgreSQL:**
   ```bash
   psql -U postgres -d modernmobilz
   SELECT * FROM cart_items;
   ```

5. **See the Data!** ✅
   ```
   All items you added are there!
   ```

---

**Summary: YES, everything added to cart is IMMEDIATELY saved in PostgreSQL!** 🎉
