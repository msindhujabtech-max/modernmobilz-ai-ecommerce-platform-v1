#!/usr/bin/env python3
"""
ModernMobilz E-Commerce Backend with User Management & Cart Persistence
Manages users, authentication, and persistent cart storage
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import sqlite3
import os
import hashlib
import secrets
from datetime import datetime
from pathlib import Path

# Database setup
DB_PATH = "modernmobilz.db"

def init_database():
    """Initialize SQLite database with schema"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Cart items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, product_id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_user_by_token(token):
    """Get user from session token"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.* FROM users u
        JOIN sessions s ON u.id = s.user_id
        WHERE s.token = ? AND (s.expires_at IS NULL OR s.expires_at > datetime('now'))
    ''', (token,))
    
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def create_session(user_id):
    """Create a new session token for user"""
    token = secrets.token_urlsafe(32)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO sessions (user_id, token)
        VALUES (?, ?)
    ''', (user_id, token))
    
    conn.commit()
    conn.close()
    return token

# Real product data
CATEGORIES = [
    {"id": 1, "name": "Mobiles"}, {"id": 2, "name": "Tablets"},
    {"id": 3, "name": "Laptops"}, {"id": 4, "name": "Smart Watches"},
    {"id": 5, "name": "Accessories"}, {"id": 6, "name": "Smartphones"},
    {"id": 7, "name": "Gaming Phones"}, {"id": 8, "name": "Earphones"},
    {"id": 9, "name": "Chargers"}, {"id": 10, "name": "Power Banks"},
]

BRANDS = [
    {"id": 1, "name": "Apple"}, {"id": 2, "name": "Samsung"},
    {"id": 3, "name": "OnePlus"}, {"id": 4, "name": "Google"},
    {"id": 5, "name": "Xiaomi"}, {"id": 6, "name": "Motorola"},
    {"id": 7, "name": "Sony"}, {"id": 8, "name": "boAt"},
    {"id": 9, "name": "ASUS"}, {"id": 10, "name": "Nubia"},
]

PRODUCTS = [
    {"id": 1, "name": "iPhone 15 128GB Black", "brand_id": 1, "category_id": 6, "price": 79900, "discount_price": 76900, "stock": 25},
    {"id": 2, "name": "iPhone 15 Pro 256GB", "brand_id": 1, "category_id": 6, "price": 139900, "stock": 15},
    {"id": 3, "name": "Galaxy S24 256GB", "brand_id": 2, "category_id": 6, "price": 74999, "discount_price": 69999, "stock": 30},
    {"id": 4, "name": "OnePlus 12 256GB", "brand_id": 3, "category_id": 6, "price": 64999, "discount_price": 61999, "stock": 20},
    {"id": 5, "name": "Google Pixel 8", "brand_id": 4, "category_id": 6, "price": 52999, "discount_price": 49999, "stock": 18},
    {"id": 6, "name": "iPad 10th Gen", "brand_id": 1, "category_id": 2, "price": 34900, "discount_price": 32900, "stock": 20},
    {"id": 7, "name": "MacBook Air M3", "brand_id": 1, "category_id": 3, "price": 114900, "discount_price": 109900, "stock": 8},
    {"id": 8, "name": "Apple Watch Series 9", "brand_id": 1, "category_id": 4, "price": 45900, "discount_price": 42900, "stock": 18},
    {"id": 9, "name": "AirPods Pro 2nd Gen", "brand_id": 1, "category_id": 8, "price": 24900, "discount_price": 21900, "stock": 30},
    {"id": 10, "name": "Apple 20W Charger", "brand_id": 1, "category_id": 9, "price": 1900, "discount_price": 1699, "stock": 100},
]

class APIHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
    
    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
    
    def do_GET(self):
        path = self.path
        
        if path == "/health":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            response = {
                "status": "ok",
                "app": "ModernMobilz",
                "env": "production",
                "database": "SQLite with User Management",
                "message": "🚀 E-Commerce Backend Running!",
            }
            self.wfile.write(json.dumps(response).encode())
            return
        
        if path == "/api/categories":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": CATEGORIES, "total": len(CATEGORIES)}).encode())
            return
        
        if path == "/api/brands":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": BRANDS, "total": len(BRANDS)}).encode())
            return
        
        if path == "/api/products":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": PRODUCTS, "total": len(PRODUCTS)}).encode())
            return
        
        if path.startswith("/api/products/"):
            try:
                product_id = int(path.split("/")[-1])
                product = next((p for p in PRODUCTS if p["id"] == product_id), None)
                self.send_response(200 if product else 404)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                if product:
                    self.wfile.write(json.dumps({"status": "success", "data": product}).encode())
                else:
                    self.wfile.write(json.dumps({"status": "error", "message": "Product not found"}).encode())
            except:
                self.send_response(400)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Invalid ID"}).encode())
            return
        
        if path == "/api/cart":
            auth_header = self.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Unauthorized"}).encode())
                return
            
            token = auth_header.replace("Bearer ", "")
            user = get_user_by_token(token)
            
            if not user:
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Invalid token"}).encode())
                return
            
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM cart_items WHERE user_id = ?', (user["id"],))
            cart_items = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": cart_items, "user": user["name"], "email": user["email"]}).encode())
            return
        
        # Default 404
        self.send_response(404)
        self.send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "error", "message": "Endpoint not found"}).encode())
    
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode()
        
        try:
            data = json.loads(body) if body else {}
        except:
            data = {}
        
        path = self.path
        
        # Register user
        if path == "/api/auth/register":
            email = data.get("email")
            password = data.get("password")
            name = data.get("name", "")
            
            if not email or not password:
                self.send_response(400)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Email and password required"}).encode())
                return
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    'INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?)',
                    (email, hash_password(password), name)
                )
                conn.commit()
                user_id = cursor.lastrowid
                
                token = create_session(user_id)
                
                self.send_response(201)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                response = {
                    "status": "success",
                    "message": "User registered successfully",
                    "token": token,
                    "user": {"id": user_id, "email": email, "name": name}
                }
                self.wfile.write(json.dumps(response).encode())
            except sqlite3.IntegrityError:
                self.send_response(409)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Email already registered"}).encode())
            finally:
                conn.close()
            return
        
        # Login user
        if path == "/api/auth/login":
            email = data.get("email")
            password = data.get("password")
            
            if not email or not password:
                self.send_response(400)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Email and password required"}).encode())
                return
            
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE email = ? AND password_hash = ?', (email, hash_password(password)))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                user_dict = dict(user)
                token = create_session(user_dict["id"])
                
                self.send_response(200)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                response = {
                    "status": "success",
                    "message": "Logged in successfully",
                    "token": token,
                    "user": {"id": user_dict["id"], "email": user_dict["email"], "name": user_dict["name"]}
                }
                self.wfile.write(json.dumps(response).encode())
            else:
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Invalid email or password"}).encode())
            return
        
        # Add to cart
        if path == "/api/cart/add":
            auth_header = self.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Unauthorized"}).encode())
                return
            
            token = auth_header.replace("Bearer ", "")
            user = get_user_by_token(token)
            
            if not user:
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Invalid token"}).encode())
                return
            
            product_id = data.get("product_id")
            quantity = data.get("quantity", 1)
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM cart_items WHERE user_id = ? AND product_id = ?', (user["id"], product_id))
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute('UPDATE cart_items SET quantity = quantity + ? WHERE user_id = ? AND product_id = ?',
                             (quantity, user["id"], product_id))
            else:
                cursor.execute('INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)',
                             (user["id"], product_id, quantity))
            
            conn.commit()
            conn.close()
            
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "message": "Item added to cart"}).encode())
            return
        
        # Default 404
        self.send_response(404)
        self.send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "error", "message": "Endpoint not found"}).encode())
    
    def do_DELETE(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode()
        
        try:
            data = json.loads(body) if body else {}
        except:
            data = {}
        
        path = self.path
        
        # Remove from cart
        if path == "/api/cart/remove":
            auth_header = self.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Unauthorized"}).encode())
                return
            
            token = auth_header.replace("Bearer ", "")
            user = get_user_by_token(token)
            
            if not user:
                self.send_response(401)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Invalid token"}).encode())
                return
            
            product_id = data.get("product_id")
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM cart_items WHERE user_id = ? AND product_id = ?', (user["id"], product_id))
            conn.commit()
            conn.close()
            
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "message": "Item removed from cart"}).encode())
            return
        
        self.send_response(404)
        self.send_cors_headers()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status": "error", "message": "Endpoint not found"}).encode())
    
    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    init_database()
    
    PORT = 8000
    server = HTTPServer(("localhost", PORT), APIHandler)
    
    print("\n" + "="*70)
    print("🚀 ModernMobilz E-Commerce Backend with User Management")
    print("="*70)
    print(f"\n✅ Server running on http://localhost:{PORT}")
    print("\n📊 Database: SQLite with User & Cart Management")
    print("   • Users with secure password hashing")
    print("   • Session tokens for authentication")
    print("   • Persistent cart storage per user")
    print("\n📡 API Endpoints:")
    print(f"   • Health: GET http://localhost:{PORT}/health")
    print(f"   • Register: POST http://localhost:{PORT}/api/auth/register")
    print(f"   • Login: POST http://localhost:{PORT}/api/auth/login")
    print(f"   • Get Cart: GET http://localhost:{PORT}/api/cart (with Authorization header)")
    print(f"   • Add to Cart: POST http://localhost:{PORT}/api/cart/add")
    print(f"   • Remove from Cart: DELETE http://localhost:{PORT}/api/cart/remove")
    print(f"   • Products: GET http://localhost:{PORT}/api/products")
    print(f"   • Brands: GET http://localhost:{PORT}/api/brands")
    print(f"   • Categories: GET http://localhost:{PORT}/api/categories")
    print("\n🔐 Authentication:")
    print("   • Register: {\"email\": \"user@example.com\", \"password\": \"pass\", \"name\": \"John\"}")
    print("   • Login: {\"email\": \"user@example.com\", \"password\": \"pass\"}")
    print("   • Headers: Authorization: Bearer <token>")
    print("\n⌨️  Press Ctrl+C to stop server\n")
    print("="*70 + "\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✋ Server stopped")
        server.server_close()
