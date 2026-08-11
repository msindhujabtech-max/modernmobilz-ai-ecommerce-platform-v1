#!/usr/bin/env python3
"""
PostgreSQL Web UI - View cart_items and other data in browser
Simple Flask web interface to visualize PostgreSQL tables
"""
from flask import Flask, render_template_string, jsonify, request
import psycopg2
import psycopg2.extras
from datetime import datetime
import json

app = Flask(__name__)

# PostgreSQL connection config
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

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PostgreSQL UI - ModernMobilz Database Viewer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            background: white;
            padding: 20px 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .logo {
            font-size: 24px;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .status {
            display: flex;
            gap: 10px;
            align-items: center;
            font-size: 14px;
        }
        
        .status-dot {
            width: 12px;
            height: 12px;
            background: #10b981;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .nav-tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        .nav-btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            background: white;
            cursor: pointer;
            font-weight: 600;
            color: #667eea;
            transition: all 0.3s;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .nav-btn.active {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .nav-btn:hover {
            transform: translateY(-2px);
        }
        
        .content {
            display: none;
        }
        
        .content.active {
            display: block;
            animation: fadeIn 0.3s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .card {
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        
        .card-title {
            font-size: 20px;
            font-weight: 700;
            color: #1f2937;
            margin-bottom: 20px;
            border-bottom: 2px solid #f3f4f6;
            padding-bottom: 15px;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }
        
        th {
            background: #f9fafb;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #374151;
            border-bottom: 2px solid #e5e7eb;
        }
        
        td {
            padding: 12px 15px;
            border-bottom: 1px solid #e5e7eb;
            color: #6b7280;
        }
        
        tr:hover {
            background: #f9fafb;
        }
        
        .empty {
            text-align: center;
            padding: 40px;
            color: #9ca3af;
            font-size: 16px;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-box {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        
        .stat-number {
            font-size: 32px;
            font-weight: 700;
            margin-bottom: 5px;
        }
        
        .stat-label {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .refresh-btn {
            padding: 10px 20px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
        }
        
        .refresh-btn:hover {
            transform: scale(1.05);
        }
        
        .header-actions {
            display: flex;
            gap: 10px;
            align-items: center;
        }
        
        .product-tag {
            display: inline-block;
            background: #dbeafe;
            color: #1e40af;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .user-tag {
            display: inline-block;
            background: #fce7f3;
            color: #be185d;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .no-data {
            text-align: center;
            padding: 60px 20px;
            color: #9ca3af;
        }
        
        .no-data-icon {
            font-size: 48px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo">📊 PostgreSQL Database Viewer</div>
            <div class="status">
                <span class="status-dot"></span>
                <span>Connected to modernmobilz</span>
            </div>
        </header>
        
        <div class="nav-tabs">
            <button class="nav-btn active" onclick="switchTab('stats')">📈 Statistics</button>
            <button class="nav-btn" onclick="switchTab('cart')">🛒 Cart Items</button>
            <button class="nav-btn" onclick="switchTab('users')">👥 Users</button>
            <button class="nav-btn" onclick="switchTab('sessions')">🔐 Sessions</button>
            <button class="nav-btn" onclick="switchTab('help')">❓ Help</button>
        </div>
        
        <!-- Statistics Tab -->
        <div id="stats" class="content active">
            <div class="header-actions" style="margin-bottom: 30px;">
                <button class="refresh-btn" onclick="loadStats()">🔄 Refresh</button>
            </div>
            <div id="stats-container"></div>
        </div>
        
        <!-- Cart Items Tab -->
        <div id="cart" class="content">
            <div class="header-actions" style="margin-bottom: 30px;">
                <button class="refresh-btn" onclick="loadCart()">🔄 Refresh</button>
            </div>
            <div class="card">
                <div class="card-title">🛒 Shopping Cart Items</div>
                <div id="cart-container"></div>
            </div>
        </div>
        
        <!-- Users Tab -->
        <div id="users" class="content">
            <div class="header-actions" style="margin-bottom: 30px;">
                <button class="refresh-btn" onclick="loadUsers()">🔄 Refresh</button>
            </div>
            <div class="card">
                <div class="card-title">👥 Users</div>
                <div id="users-container"></div>
            </div>
        </div>
        
        <!-- Sessions Tab -->
        <div id="sessions" class="content">
            <div class="header-actions" style="margin-bottom: 30px;">
                <button class="refresh-btn" onclick="loadSessions()">🔄 Refresh</button>
            </div>
            <div class="card">
                <div class="card-title">🔐 Active Sessions</div>
                <div id="sessions-container"></div>
            </div>
        </div>
        
        <!-- Help Tab -->
        <div id="help" class="content">
            <div class="card">
                <div class="card-title">❓ How to Use</div>
                <div style="line-height: 1.8; color: #6b7280;">
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">📊 Statistics Tab</h3>
                    <p>Shows overall database statistics including total users, cart items, and sessions.</p>
                    
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">🛒 Cart Items Tab</h3>
                    <p>View all shopping cart items with user information. Each row shows:</p>
                    <ul style="margin-left: 20px;">
                        <li><strong>Product ID:</strong> Which product is in the cart</li>
                        <li><strong>User Email:</strong> Which user owns the cart item</li>
                        <li><strong>Quantity:</strong> How many of this product</li>
                        <li><strong>Added At:</strong> When the item was added</li>
                    </ul>
                    
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">👥 Users Tab</h3>
                    <p>View all registered users in the system.</p>
                    
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">🔐 Sessions Tab</h3>
                    <p>View active login sessions with user information.</p>
                    
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">🔄 Real-Time Updates</h3>
                    <p>Click "Refresh" button to reload data from PostgreSQL database.</p>
                    
                    <h3 style="color: #1f2937; margin: 20px 0 10px 0;">💡 Tips</h3>
                    <ul style="margin-left: 20px;">
                        <li>Add items to cart in the dashboard and refresh to see them here</li>
                        <li>All data is stored in PostgreSQL database</li>
                        <li>Each user has their own isolated cart</li>
                        <li>Cart persists even after logout/login</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function switchTab(tabName) {
            document.querySelectorAll('.content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.nav-btn').forEach(el => el.classList.remove('active'));
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
            
            if (tabName === 'stats') loadStats();
            if (tabName === 'cart') loadCart();
            if (tabName === 'users') loadUsers();
            if (tabName === 'sessions') loadSessions();
        }
        
        async function loadStats() {
            try {
                const response = await fetch('/api/stats');
                const data = await response.json();
                
                const html = `
                    <div class="stats">
                        <div class="stat-box">
                            <div class="stat-number">${data.users}</div>
                            <div class="stat-label">Total Users</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">${data.cart_items}</div>
                            <div class="stat-label">Cart Items</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">${data.sessions}</div>
                            <div class="stat-label">Active Sessions</div>
                        </div>
                    </div>
                    <div class="card">
                        <div class="card-title">Database Info</div>
                        <table>
                            <tr>
                                <th>Metric</th>
                                <th>Value</th>
                            </tr>
                            <tr>
                                <td>Database Name</td>
                                <td><strong>modernmobilz</strong></td>
                            </tr>
                            <tr>
                                <td>Database Type</td>
                                <td><strong>PostgreSQL</strong></td>
                            </tr>
                            <tr>
                                <td>Total Tables</td>
                                <td><strong>3</strong> (users, sessions, cart_items)</td>
                            </tr>
                            <tr>
                                <td>Last Updated</td>
                                <td><strong>${new Date().toLocaleString()}</strong></td>
                            </tr>
                        </table>
                    </div>
                `;
                
                document.getElementById('stats-container').innerHTML = html;
            } catch (error) {
                document.getElementById('stats-container').innerHTML = `<div class="empty">❌ Error loading stats: ${error.message}</div>`;
            }
        }
        
        async function loadCart() {
            try {
                const response = await fetch('/api/cart');
                const data = await response.json();
                
                if (data.items.length === 0) {
                    document.getElementById('cart-container').innerHTML = `
                        <div class="no-data">
                            <div class="no-data-icon">🛒</div>
                            <div>No items in cart yet</div>
                            <p style="margin-top: 10px; font-size: 12px;">Add items to cart from the dashboard to see them here</p>
                        </div>
                    `;
                    return;
                }
                
                const html = `
                    <table>
                        <tr>
                            <th>Product ID</th>
                            <th>User Email</th>
                            <th>Quantity</th>
                            <th>Added At</th>
                        </tr>
                        ${data.items.map(item => `
                            <tr>
                                <td><span class="product-tag">Product #${item.product_id}</span></td>
                                <td><span class="user-tag">${item.email}</span></td>
                                <td><strong>${item.quantity}</strong></td>
                                <td>${new Date(item.added_at).toLocaleString()}</td>
                            </tr>
                        `).join('')}
                    </table>
                    <div style="margin-top: 20px; padding: 15px; background: #f0fdf4; border-radius: 8px; color: #166534;">
                        <strong>Total Items in Cart:</strong> ${data.items.length}
                    </div>
                `;
                
                document.getElementById('cart-container').innerHTML = html;
            } catch (error) {
                document.getElementById('cart-container').innerHTML = `<div class="empty">❌ Error loading cart: ${error.message}</div>`;
            }
        }
        
        async function loadUsers() {
            try {
                const response = await fetch('/api/users');
                const data = await response.json();
                
                if (data.users.length === 0) {
                    document.getElementById('users-container').innerHTML = `
                        <div class="no-data">
                            <div class="no-data-icon">👥</div>
                            <div>No users yet</div>
                            <p style="margin-top: 10px; font-size: 12px;">Register in the dashboard to see users here</p>
                        </div>
                    `;
                    return;
                }
                
                const html = `
                    <table>
                        <tr>
                            <th>ID</th>
                            <th>Email</th>
                            <th>Name</th>
                            <th>Joined</th>
                        </tr>
                        ${data.users.map(user => `
                            <tr>
                                <td><strong>${user.id}</strong></td>
                                <td>${user.email}</td>
                                <td>${user.name || '-'}</td>
                                <td>${new Date(user.created_at).toLocaleString()}</td>
                            </tr>
                        `).join('')}
                    </table>
                    <div style="margin-top: 20px; padding: 15px; background: #fef3c7; border-radius: 8px; color: #92400e;">
                        <strong>Total Users:</strong> ${data.users.length}
                    </div>
                `;
                
                document.getElementById('users-container').innerHTML = html;
            } catch (error) {
                document.getElementById('users-container').innerHTML = `<div class="empty">❌ Error loading users: ${error.message}</div>`;
            }
        }
        
        async function loadSessions() {
            try {
                const response = await fetch('/api/sessions');
                const data = await response.json();
                
                if (data.sessions.length === 0) {
                    document.getElementById('sessions-container').innerHTML = `
                        <div class="no-data">
                            <div class="no-data-icon">🔐</div>
                            <div>No active sessions</div>
                            <p style="margin-top: 10px; font-size: 12px;">Login to the dashboard to see sessions here</p>
                        </div>
                    `;
                    return;
                }
                
                const html = `
                    <table>
                        <tr>
                            <th>Session ID</th>
                            <th>User Email</th>
                            <th>Created At</th>
                            <th>Expires At</th>
                        </tr>
                        ${data.sessions.map(session => `
                            <tr>
                                <td><code style="font-size: 11px;">${session.id}</code></td>
                                <td>${session.email}</td>
                                <td>${new Date(session.created_at).toLocaleString()}</td>
                                <td>${session.expires_at ? new Date(session.expires_at).toLocaleString() : 'No expiry'}</td>
                            </tr>
                        `).join('')}
                    </table>
                    <div style="margin-top: 20px; padding: 15px; background: #dbeafe; border-radius: 8px; color: #1e40af;">
                        <strong>Active Sessions:</strong> ${data.sessions.length}
                    </div>
                `;
                
                document.getElementById('sessions-container').innerHTML = html;
            } catch (error) {
                document.getElementById('sessions-container').innerHTML = `<div class="empty">❌ Error loading sessions: ${error.message}</div>`;
            }
        }
        
        // Load initial data
        window.addEventListener('load', loadStats);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/stats')
def get_stats():
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('SELECT COUNT(*) as count FROM users')
        users = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM cart_items')
        cart_items = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM sessions')
        sessions = cursor.fetchone()['count']
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'users': users,
            'cart_items': cart_items,
            'sessions': sessions
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cart')
def get_cart_items():
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('''
            SELECT 
                ci.id,
                ci.product_id,
                ci.quantity,
                ci.added_at,
                u.email
            FROM cart_items ci
            JOIN users u ON ci.user_id = u.id
            ORDER BY ci.added_at DESC
        ''')
        
        items = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({'items': items})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/users')
def get_users():
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('SELECT id, email, name, created_at FROM users ORDER BY created_at DESC')
        users = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({'users': users})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sessions')
def get_sessions():
    try:
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        cursor.execute('''
            SELECT 
                s.id,
                s.created_at,
                s.expires_at,
                u.email
            FROM sessions s
            JOIN users u ON s.user_id = u.id
            ORDER BY s.created_at DESC
        ''')
        
        sessions = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({'sessions': sessions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🌐 PostgreSQL Web UI - Database Viewer")
    print("="*70)
    print("\n✅ Opening browser at http://localhost:5000")
    print("\n📊 Features:")
    print("   • View cart_items table with user details")
    print("   • View users table")
    print("   • View active sessions")
    print("   • See database statistics")
    print("   • Real-time refresh")
    print("\n⌨️  Press Ctrl+C to stop server\n")
    print("="*70 + "\n")
    
    import webbrowser
    import time
    import threading
    
    def open_browser():
        time.sleep(2)
        webbrowser.open('http://localhost:5000')
    
    thread = threading.Thread(target=open_browser, daemon=True)
    thread.start()
    
    app.run(debug=False, port=5000, host='localhost')
