#!/usr/bin/env python3
"""
PostgreSQL Real-Time Cart Verification
Shows how data flows from dashboard → API → PostgreSQL
"""
import psycopg2
import psycopg2.extras
from datetime import datetime
import time

# PostgreSQL connection
DB_CONFIG = {
    'host': 'localhost',
    'database': 'modernmobilz',
    'user': 'postgres',
    'password': 'postgres',
    'port': 5432
}

def get_connection():
    """Create PostgreSQL connection"""
    return psycopg2.connect(**DB_CONFIG)

def show_users():
    """Display all users"""
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('SELECT id, email, name, created_at FROM users ORDER BY created_at DESC')
        users = cursor.fetchall()
        
        if not users:
            print("\n📋 NO USERS YET")
            print("   → Create a user by signing up in the dashboard")
        else:
            print("\n👥 USERS IN DATABASE:")
            print("   " + "="*80)
            for user in users:
                print(f"   ID: {user['id']:<5} | Email: {user['email']:<30} | Name: {user['name']:<20} | Joined: {user['created_at']}")
            print("   " + "="*80)
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"   ❌ Error: {e}")

def show_cart_items():
    """Display all cart items with user details"""
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # Query cart items with user info
        cursor.execute('''
            SELECT 
                ci.id,
                ci.product_id,
                ci.quantity,
                ci.added_at,
                u.email,
                u.name
            FROM cart_items ci
            JOIN users u ON ci.user_id = u.id
            ORDER BY ci.added_at DESC
        ''')
        
        items = cursor.fetchall()
        
        if not items:
            print("\n🛒 CART IS EMPTY")
            print("   → Add items to cart from the dashboard")
        else:
            print("\n🛒 CART ITEMS IN DATABASE:")
            print("   " + "="*100)
            print(f"   {'Product ID':<12} {'Qty':<5} {'User Email':<30} {'User Name':<20} {'Added At':<20}")
            print("   " + "="*100)
            for item in items:
                print(f"   {item['product_id']:<12} {item['quantity']:<5} {item['email']:<30} {item['name']:<20} {item['added_at']}")
            print("   " + "="*100)
        
        cursor.close()
        conn.close()
        return len(items) if items else 0
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return 0

def show_sessions():
    """Display active sessions"""
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('''
            SELECT 
                s.id,
                s.token,
                s.created_at,
                u.email,
                u.name
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            ORDER BY s.created_at DESC
            LIMIT 5
        ''')
        
        sessions = cursor.fetchall()
        
        if not sessions:
            print("\n🔐 NO ACTIVE SESSIONS")
        else:
            print("\n🔐 ACTIVE SESSIONS (Last 5):")
            print("   " + "="*100)
            print(f"   {'Session ID':<12} {'Email':<30} {'Name':<20} {'Created':<20}")
            print("   " + "="*100)
            for session in sessions:
                token_preview = session['token'][:20] + "..." if len(session['token']) > 20 else session['token']
                print(f"   {session['id']:<12} {session['email']:<30} {session['name']:<20} {session['created_at']}")
            print("   " + "="*100)
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"   ❌ Error: {e}")

def show_statistics():
    """Show database statistics"""
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('SELECT COUNT(*) as count FROM users')
        user_count = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM cart_items')
        cart_count = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM sessions')
        session_count = cursor.fetchone()['count']
        
        print("\n📊 DATABASE STATISTICS:")
        print("   " + "="*50)
        print(f"   Total Users:        {user_count}")
        print(f"   Total Cart Items:   {cart_count}")
        print(f"   Total Sessions:     {session_count}")
        print("   " + "="*50)
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"   ❌ Error: {e}")

def monitor_cart_changes():
    """Monitor cart in real-time"""
    print("\n⏱️  MONITORING CART FOR CHANGES (30 seconds)...")
    print("   Add items to cart in the dashboard while this runs!")
    print("   " + "="*50)
    
    previous_count = show_cart_items()
    
    for i in range(6):
        time.sleep(5)
        current_count = show_cart_items()
        
        if current_count > previous_count:
            print(f"\n✅ NEW ITEM ADDED! ({previous_count} → {current_count} items)")
            previous_count = current_count
        
        if i < 5:
            print(f"   Checking again in 5 seconds...")

if __name__ == "__main__":
    print("\n" + "="*100)
    print("🔍 PostgreSQL Real-Time Data Viewer - ModernMobilz")
    print("="*100)
    
    print("\n🔄 Data Flow:")
    print("   Dashboard → API Request → PostgreSQL Database")
    print("   When you add an item: Cart Item → Saved to PostgreSQL immediately ✅")
    
    try:
        # Show all data
        show_users()
        show_cart_items()
        show_sessions()
        show_statistics()
        
        # Option to monitor
        print("\n" + "="*100)
        print("📝 OPTIONS:")
        print("   1. Items in cart are IMMEDIATELY saved to PostgreSQL")
        print("   2. Each item is linked to a user_id")
        print("   3. You can view them in psql with:")
        print("      psql -U postgres -d modernmobilz")
        print("      SELECT * FROM cart_items;")
        print("="*100)
        
        response = input("\nMonitor cart in real-time? (y/n): ").strip().lower()
        if response == 'y':
            monitor_cart_changes()
        
    except Exception as e:
        print(f"\n❌ Connection Error: {e}")
        print("\n📝 Make sure:")
        print("   1. PostgreSQL is installed and running")
        print("   2. Database 'modernmobilz' exists")
        print("   3. Tables are created (run migrate_to_postgres.py)")
        print("   4. Update DB_CONFIG with correct credentials")
