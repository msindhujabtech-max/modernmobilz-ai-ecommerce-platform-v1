#!/usr/bin/env python3
"""
Migrate data from SQLite to PostgreSQL
"""
import sqlite3
import psycopg2
from psycopg2.extras import execute_values

# SQLite connection
SQLITE_DB = "modernmobilz.db"

# PostgreSQL connection details
PG_HOST = "localhost"
PG_USER = "postgres"
PG_PASSWORD = "postgres"
PG_DATABASE = "modernmobilz"
PG_PORT = 5432

def create_postgres_tables():
    """Create tables in PostgreSQL"""
    conn = psycopg2.connect(
        host=PG_HOST,
        user=PG_USER,
        password=PG_PASSWORD,
        database=PG_DATABASE,
        port=PG_PORT
    )
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            name VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            token VARCHAR(255) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP
        )
    ''')
    
    # Create cart_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart_items (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, product_id)
        )
    ''')
    
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ PostgreSQL tables created")

def migrate_data():
    """Migrate data from SQLite to PostgreSQL"""
    
    # Connect to SQLite
    sqlite_conn = sqlite3.connect(SQLITE_DB)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # Connect to PostgreSQL
    pg_conn = psycopg2.connect(
        host=PG_HOST,
        user=PG_USER,
        password=PG_PASSWORD,
        database=PG_DATABASE,
        port=PG_PORT
    )
    pg_cursor = pg_conn.cursor()
    
    # Migrate users
    print("\n📋 Migrating Users...")
    sqlite_cursor.execute("SELECT id, email, password_hash, name, created_at FROM users")
    users = sqlite_cursor.fetchall()
    
    if users:
        users_data = [(row['email'], row['password_hash'], row['name'], row['created_at']) for row in users]
        execute_values(pg_cursor, 
            "INSERT INTO users (email, password_hash, name, created_at) VALUES %s ON CONFLICT (email) DO NOTHING",
            users_data)
        pg_conn.commit()
        print(f"   ✅ Migrated {pg_cursor.rowcount} users")
    else:
        print("   ℹ️  No users to migrate")
    
    # Migrate sessions
    print("\n📋 Migrating Sessions...")
    sqlite_cursor.execute("SELECT id, user_id, token, created_at, expires_at FROM sessions")
    sessions = sqlite_cursor.fetchall()
    
    if sessions:
        sessions_data = [(row['user_id'], row['token'], row['created_at'], row['expires_at']) for row in sessions]
        execute_values(pg_cursor,
            "INSERT INTO sessions (user_id, token, created_at, expires_at) VALUES %s",
            sessions_data)
        pg_conn.commit()
        print(f"   ✅ Migrated {pg_cursor.rowcount} sessions")
    else:
        print("   ℹ️  No sessions to migrate")
    
    # Migrate cart items
    print("\n📋 Migrating Cart Items...")
    sqlite_cursor.execute("SELECT id, user_id, product_id, quantity, added_at FROM cart_items")
    cart_items = sqlite_cursor.fetchall()
    
    if cart_items:
        cart_data = [(row['user_id'], row['product_id'], row['quantity'], row['added_at']) for row in cart_items]
        execute_values(pg_cursor,
            "INSERT INTO cart_items (user_id, product_id, quantity, added_at) VALUES %s ON CONFLICT (user_id, product_id) DO NOTHING",
            cart_data)
        pg_conn.commit()
        print(f"   ✅ Migrated {pg_cursor.rowcount} cart items")
    else:
        print("   ℹ️  No cart items to migrate")
    
    # Close connections
    sqlite_cursor.close()
    sqlite_conn.close()
    pg_cursor.close()
    pg_conn.close()

if __name__ == "__main__":
    print("="*60)
    print("🚀 SQLite → PostgreSQL Migration")
    print("="*60)
    
    try:
        create_postgres_tables()
        migrate_data()
        
        print("\n" + "="*60)
        print("✅ Migration Complete!")
        print("="*60)
        print("\n📊 Your data is now in PostgreSQL!")
        print("\n🔍 Query your data:")
        print("   psql -U postgres -d modernmobilz")
        print("\n   SELECT * FROM users;")
        print("   SELECT * FROM sessions;")
        print("   SELECT * FROM cart_items;")
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n📝 Make sure:")
        print("   1. PostgreSQL is installed and running")
        print("   2. Database 'modernmobilz' exists")
        print("   3. Update PG_HOST, PG_USER, PG_PASSWORD as needed")
