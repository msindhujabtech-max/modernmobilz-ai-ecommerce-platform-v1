# ModernMobilz E-Commerce with User Management & Persistent Cart

## ✅ Features Implemented

### 1. **User Authentication**
- ✅ User Registration (Sign Up)
- ✅ User Login
- ✅ Secure password hashing (SHA-256)
- ✅ Session token management
- ✅ Logout functionality

### 2. **Persistent Cart Storage**
- ✅ Cart items saved to SQLite database per user
- ✅ Cart persists across logout/login
- ✅ Add items to cart (saved to DB immediately)
- ✅ Remove items from cart
- ✅ View cart with quantities and totals

### 3. **Product Catalog**
- ✅ 27+ Premium Products
- ✅ 10 Brands
- ✅ 10 Categories (hierarchical)
- ✅ Real pricing and stock information

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Sessions Table
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    token TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
```

### Cart Items Table
```sql
CREATE TABLE cart_items (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(user_id, product_id)
)
```

## 🚀 How to Run

### 1. Start the Backend Server
```bash
cd C:\Users\Riaan\eclipse-workspace
python backend_with_auth.py
```

### 2. Open the Dashboard
```
C:\Users\Riaan\eclipse-workspace\dashboard-with-auth.html
```

## 📡 API Endpoints

### Authentication
- **Register**: `POST /api/auth/register`
  ```json
  {
    "email": "user@example.com",
    "password": "password123",
    "name": "John Doe"
  }
  ```

- **Login**: `POST /api/auth/login`
  ```json
  {
    "email": "user@example.com",
    "password": "password123"
  }
  ```

### Cart Management (Requires Authorization header)
- **Get Cart**: `GET /api/cart`
  - Header: `Authorization: Bearer <token>`

- **Add to Cart**: `POST /api/cart/add`
  ```json
  {
    "product_id": 1,
    "quantity": 1
  }
  ```
  - Header: `Authorization: Bearer <token>`

- **Remove from Cart**: `DELETE /api/cart/remove`
  ```json
  {
    "product_id": 1
  }
  ```
  - Header: `Authorization: Bearer <token>`

### Products
- **Get All Products**: `GET /api/products`
- **Get Product**: `GET /api/products/{id}`
- **Get All Brands**: `GET /api/brands`
- **Get All Categories**: `GET /api/categories`

## 💾 Data Storage Flow

```
User Signup/Login
    ↓
Session Token Created → Stored in Users Table
    ↓
User Adds Items to Cart
    ↓
Cart Items Saved to Database (Linked to User ID)
    ↓
User Logs Out
    ↓
User Logs Back In
    ↓
Cart Items Restored from Database (Matching User ID)
    ↓
User Sees Their Previous Cart Items ✅
```

## 🔐 Security Features

1. **Password Security**: SHA-256 hashing for all passwords
2. **Session Tokens**: Unique tokens for each login session
3. **User Isolation**: Cart items are associated with user_id
4. **Authorization**: All cart endpoints require valid token

## 📊 Database File
- **Location**: `modernmobilz.db` (SQLite)
- **Auto-creates** on first run
- **Stores**: Users, Sessions, Cart Items

## 🎯 Test Workflow

1. **Sign Up**
   - Email: test@example.com
   - Password: test123
   - Name: Test User

2. **Add Products to Cart**
   - Add iPhone 15 (qty: 2)
   - Add Galaxy S24 (qty: 1)
   - Add Laptop (qty: 1)

3. **Logout**
   - Click Logout button
   - Cart is saved to database

4. **Login Again**
   - Email: test@example.com
   - Password: test123
   - **See your previous cart items restored!** ✅

## 📱 Frontend Features

- Clean, modern UI
- Real-time cart counter
- User profile display
- Tab navigation (Products & Brands)
- Notification system
- Responsive design

## 🔄 Ready for Production

- **SQLite** for local development
- **PostgreSQL-compatible** for production
- Scalable authentication system
- Persistent cart implementation
- Transaction-safe database operations

## 📝 Next Steps

- [ ] Implement order history
- [ ] Add payment processing
- [ ] Implement user profile management
- [ ] Add wishlist functionality
- [ ] Implement reviews and ratings
- [ ] Add search and filtering
- [ ] Migrate to PostgreSQL for production

---

**Created**: August 11, 2026
**Database**: SQLite (modernmobilz.db)
**Status**: ✅ Ready for Testing & Production
