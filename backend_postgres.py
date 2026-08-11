#!/usr/bin/env python3
"""
ModernMobilz Backend - PostgreSQL Version
Connect to PostgreSQL for production data storage
Production-ready with Azure support
"""
import os
import json
import psycopg2
import psycopg2.extras
import hashlib
import secrets
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS

# Load environment variables
load_dotenv()

# Flask app initialization
app = Flask(__name__)

# PostgreSQL connection details - Environment-aware
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'modernmobilz'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres'),
    'port': int(os.getenv('DB_PORT', 5432))
}

# CORS configuration - Allow Azure frontend
FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')
CORS(app, origins=[FRONTEND_URL, 'http://localhost:3000', 'http://localhost:8000'])

# Environment settings
DEBUG = os.getenv('FLASK_ENV') == 'development'
app.config['JSON_SORT_KEYS'] = False

def get_db_connection():
    """Create a PostgreSQL connection"""
    return psycopg2.connect(**DB_CONFIG)

def get_user_by_token(token):
    """Get user from session token"""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    cursor.execute('''
        SELECT u.* FROM users u
        JOIN sessions s ON u.id = s.user_id
        WHERE s.token = %s AND (s.expires_at IS NULL OR s.expires_at > NOW())
    ''', (token,))
    
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return dict(result) if result else None

def create_session(user_id):
    """Create a new session token for user"""
    token = secrets.token_urlsafe(32)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO sessions (user_id, token)
        VALUES (%s, %s)
    ''', (user_id, token))
    
    conn.commit()
    cursor.close()
    conn.close()
    return token

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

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
                "database": "PostgreSQL",
                "message": "🚀 E-Commerce Backend Running!",
            }
            self.wfile.write(json.dumps(response).encode())
            return
        
        if path == "/api/categories":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": CATEGORIES}).encode())
            return
        
        if path == "/api/brands":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": BRANDS}).encode())
            return
        
        if path == "/api/products":
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": PRODUCTS}).encode())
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
            
            conn = get_db_connection()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute('SELECT * FROM cart_items WHERE user_id = %s', (user["id"],))
            cart_items = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            conn.close()
            
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "data": cart_items, "user": user["name"], "email": user["email"]}).encode())
            return
        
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
            
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute(
                    'INSERT INTO users (email, password_hash, name) VALUES (%s, %s, %s) RETURNING id',
                    (email, hash_password(password), name)
                )
                user_id = cursor.fetchone()[0]
                conn.commit()
                cursor.close()
                conn.close()
                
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
            except psycopg2.IntegrityError:
                self.send_response(409)
                self.send_cors_headers()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": "Email already registered"}).encode())
            return
        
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
            
            conn = get_db_connection()
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s AND password_hash = %s', (email, hash_password(password)))
            user = cursor.fetchone()
            cursor.close()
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
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM cart_items WHERE user_id = %s AND product_id = %s', (user["id"], product_id))
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute('UPDATE cart_items SET quantity = quantity + %s WHERE user_id = %s AND product_id = %s',
                             (quantity, user["id"], product_id))
            else:
                cursor.execute('INSERT INTO cart_items (user_id, product_id, quantity) VALUES (%s, %s, %s)',
                             (user["id"], product_id, quantity))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "message": "Item added to cart"}).encode())
            return
        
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
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM cart_items WHERE user_id = %s AND product_id = %s', (user["id"], product_id))
            conn.commit()
            cursor.close()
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
    PORT = 8000
    server = HTTPServer(("localhost", PORT), APIHandler)
    
    print("\n" + "="*70)
    print("🚀 ModernMobilz E-Commerce Backend - PostgreSQL Version")
    print("="*70)
    print(f"\n✅ Server running on http://localhost:{PORT}")
    print(f"\n📊 Database: PostgreSQL ({DB_CONFIG['database']})")
    print(f"   Host: {DB_CONFIG['host']}")
    print(f"   User: {DB_CONFIG['user']}")
    print(f"   Port: {DB_CONFIG['port']}")
    print("\n📡 API Endpoints:")
    print(f"   • Health: GET http://localhost:{PORT}/health")
    print(f"   • Register: POST http://localhost:{PORT}/api/auth/register")
    print(f"   • Login: POST http://localhost:{PORT}/api/auth/login")
    print(f"   • Get Cart: GET http://localhost:{PORT}/api/cart")
    print(f"   • Add to Cart: POST http://localhost:{PORT}/api/cart/add")
    print(f"   • Remove from Cart: DELETE http://localhost:{PORT}/api/cart/remove")
    print(f"   • Products: GET http://localhost:{PORT}/api/products")
    print("\n⌨️  Press Ctrl+C to stop server\n")
    print("="*70 + "\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n✋ Server stopped")
        server.server_close()
