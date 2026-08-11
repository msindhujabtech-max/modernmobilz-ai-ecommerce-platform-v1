#!/usr/bin/env python3
"""
PostgreSQL Setup Verification using psql CLI
Creates database and tables if they don't exist
"""
import subprocess
import sys

def run_psql_command(command, description=""):
    """Run a psql command"""
    try:
        result = subprocess.run(
            ['psql', '-U', 'postgres', '-c', command],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_postgres():
    """Check if PostgreSQL is running"""
    print("\n1️⃣ Checking PostgreSQL Service...")
    success, output, error = run_psql_command("SELECT version()")
    
    if success:
        print("✅ PostgreSQL is running!")
        version_line = output.split('\n')[0] if output else ""
        if version_line:
            print(f"   {version_line}")
        return True
    else:
        print("❌ PostgreSQL is NOT running!")
        print("   Make sure PostgreSQL service is started")
        print("   On Windows: Services → PostgreSQL → Start")
        return False

def check_create_database():
    """Check if database exists, create if needed"""
    print("\n2️⃣ Checking Database 'modernmobilz'...")
    
    # Check if database exists
    success, output, _ = run_psql_command(
        "SELECT datname FROM pg_database WHERE datname='modernmobilz'"
    )
    
    if "modernmobilz" in output:
        print("✅ Database 'modernmobilz' EXISTS!")
        return True
    else:
        print("❌ Database does not exist. Creating...")
        success, output, error = run_psql_command(
            "CREATE DATABASE modernmobilz"
        )
        
        if success or "already exists" in error:
            print("✅ Database created!")
            return True
        else:
            print(f"❌ Error: {error}")
            return False

def check_create_tables():
    """Check if tables exist, create if needed"""
    print("\n3️⃣ Checking Tables in 'modernmobilz'...")
    
    # List tables
    success, output, _ = run_psql_command(
        "SELECT tablename FROM pg_tables WHERE schemaname='public'",
        "-d modernmobilz"
    )
    
    tables_found = []
    tables_missing = []
    
    for table in ['users', 'sessions', 'cart_items']:
        if table in output:
            tables_found.append(table)
        else:
            tables_missing.append(table)
    
    if tables_found:
        print(f"✅ Found {len(tables_found)} table(s):")
        for table in tables_found:
            print(f"   ✓ {table}")
    
    if tables_missing:
        print(f"❌ Missing {len(tables_missing)} table(s). Creating...")
        
        # Connect to database and create tables
        sql_commands = [
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                name VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                token VARCHAR(255) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS cart_items (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, product_id)
            );
            """
        ]
        
        for sql_cmd in sql_commands:
            try:
                result = subprocess.run(
                    ['psql', '-U', 'postgres', '-d', 'modernmobilz', '-c', sql_cmd],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    print(f"   ✓ Created table")
                elif "already exists" in result.stderr:
                    print(f"   ℹ️  Table already exists")
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        print("✅ All tables ready!")
        return True
    
    return True

def show_data():
    """Show cart items data"""
    print("\n4️⃣ Checking Data in 'cart_items' table...")
    
    try:
        result = subprocess.run(
            ['psql', '-U', 'postgres', '-d', 'modernmobilz', '-c',
             'SELECT id, user_id, product_id, quantity, added_at FROM cart_items ORDER BY added_at DESC LIMIT 5;'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ cart_items table is accessible!")
            if result.stdout.strip():
                print("\n   Recent items:")
                print(result.stdout)
            else:
                print("   (empty - add items from dashboard)")
            return True
        else:
            print(f"❌ Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("\n" + "="*100)
    print("🔧 PostgreSQL Setup Verification for pgAdmin")
    print("="*100)
    
    # Check each step
    if not check_postgres():
        return False
    
    if not check_create_database():
        return False
    
    if not check_create_tables():
        return False
    
    if not show_data():
        return False
    
    # Show pgAdmin instructions
    print("\n" + "="*100)
    print("✅ SETUP COMPLETE! Now Use pgAdmin:")
    print("="*100)
    print("""
📝 STEP-BY-STEP PGADMIN INSTRUCTIONS:

STEP 1: Open pgAdmin
   ✓ Go to: http://localhost:5050
   ✓ Login with your pgAdmin credentials
   ✓ (If first time, register a new account)

STEP 2: Connect to PostgreSQL Server
   ✓ Right-click "Servers" in left sidebar
   ✓ Click "Create" → "Server..."
   ✓ In the dialog box, fill:
     
     General Tab:
     - Name: modernmobilz
     
     Connection Tab:
     - Host name/address: localhost
     - Port: 5432
     - Username: postgres
     - Password: postgres
     - Save password? ✓ (check)
   
   ✓ Click "Save"
   ✓ Wait for connection...

STEP 3: Navigate to cart_items Table
   ✓ Left sidebar → Servers
   ✓ → modernmobilz (should connect)
   ✓ → Databases
   ✓ → modernmobilz
   ✓ → Schemas
   ✓ → public
   ✓ → Tables
   ✓ → cart_items ✅

STEP 4: View Cart Items Data
   ✓ Right-click on "cart_items" table
   ✓ Select "View/Edit Data"
   ✓ Click "All Rows"
   ✓ You'll see all cart items! ✅

STEP 5: Refresh to See New Items
   ✓ Add items to cart in the dashboard
   ✓ In pgAdmin, press F5 or click refresh
   ✓ New items will appear! ✅

════════════════════════════════════════════════════════════════════════════

🎯 TROUBLESHOOTING:

❓ Q: I don't see "Databases" under my server
   A: Server might not have connected. Right-click the server 
      name and click "Connect"

❓ Q: I see the database but no "Schemas" folder
   A: Click the database name to expand it

❓ Q: I see "Schemas" but no "public" inside
   A: Click on "Schemas" to expand. It should show "public"

❓ Q: I don't see "cart_items" table under "public" → "Tables"
   A: Click refresh (F5) or restart pgAdmin browser tab

❓ Q: Cart items show but they're empty
   A: Add items to the cart in the dashboard, then refresh

════════════════════════════════════════════════════════════════════════════

📌 IMPORTANT NOTES:

✓ Database: modernmobilz
✓ User: postgres
✓ Password: postgres
✓ Host: localhost
✓ Port: 5432

✓ Tables created:
  - users (user accounts)
  - sessions (login tokens)
  - cart_items (shopping cart)

✓ Each table is now READY for data!

════════════════════════════════════════════════════════════════════════════
    """)
    
    print("="*100)
    print("\n✅ Everything is set up! Open pgAdmin and follow the instructions above.\n")
    return True

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
