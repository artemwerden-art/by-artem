import sqlite3

class Database:
    def __init__(self, db_name):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                category TEXT,
                image_url TEXT,
                available INTEGER DEFAULT 1
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_id INTEGER,
                quantity INTEGER,
                total_price REAL,
                status TEXT DEFAULT 'processing',
                special_instructions TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (item_id) REFERENCES menu_items (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TEXT,
                time TEXT,
                guests INTEGER,
                special_requests TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL,
                year INTEGER,
                country TEXT,
                image_url TEXT
            )
        ''')
        
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO users (username, password, role, email) VALUES (?, ?, ?, ?)",
                         ('admin', 'admin123', 'admin', 'admin@nightcity.com'))
            cursor.execute("INSERT INTO users (username, password, role, email) VALUES (?, ?, ?, ?)",
                         ('user', 'user123', 'user', 'user@nightcity.com'))
        
        cursor.execute("SELECT COUNT(*) FROM menu_items")
        if cursor.fetchone()[0] == 0:
            menu_data = [
                ('Synth-Burger 2077', 'Artificial beef with neon cheese and quantum sauce', 15.99, 'burgers', ''),
                ('Chrome Ramen', 'Traditional ramen with chrome-plated narutomaki', 12.99, 'ramen', ''),
                ('Cyber Sushi Roll', 'LED-illuminated sushi with digital wasabi', 18.99, 'sushi', ''),
                ('Neon Noodles', 'Glowing noodles with synthetic vegetables', 11.99, 'noodles', ''),
                ('Data Steak', 'Premium synthetic steak with data crystals', 25.99, 'steaks', ''),
                ('Holographic Pizza', '3D-projected pizza with real taste', 14.99, 'pizza', ''),
            ]
            cursor.executemany(
                "INSERT INTO menu_items (name, description, price, category, image_url) VALUES (?, ?, ?, ?, ?)",
                menu_data
            )
        
        cursor.execute("SELECT COUNT(*) FROM vines")
        if cursor.fetchone()[0] == 0:
            vines_data = [
                ('Neon Cabernet 2077', 'Synthetic red wine with neon aftertaste', 45.99, 2077, 'Night City', ''),
                ('Chrome Chardonnay', 'White wine with metallic finish', 38.99, 2076, 'Cyber California', ''),
                ('Digital Merlot', 'Red wine infused with data particles', 42.99, 2077, 'Neo France', ''),
                ('Quantum Rosé', 'Pink wine from quantum vineyards', 35.99, 2075, 'Mars Colony', ''),
            ]
            cursor.executemany(
                "INSERT INTO vines (name, description, price, year, country, image_url) VALUES (?, ?, ?, ?, ?, ?)",
                vines_data
            )
        
        self.conn.commit()
    
    def add_user(self, username, password, email):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
                      (username, password, email))
        self.conn.commit()
    
    def get_user_by_username(self, username):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cursor.fetchone()
    
    def get_all_menu_items(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM menu_items WHERE available = 1")
        return cursor.fetchall()
    
    def get_menu_item(self, item_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,))
        return cursor.fetchone()
    
    def add_menu_item(self, name, description, price, category, image_url):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO menu_items (name, description, price, category, image_url) VALUES (?, ?, ?, ?, ?)",
            (name, description, price, category, image_url)
        )
        self.conn.commit()
    
    def update_menu_item(self, item_id, name, description, price, category, image_url):
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE menu_items SET name=?, description=?, price=?, category=?, image_url=? WHERE id=?",
            (name, description, price, category, image_url, item_id)
        )
        self.conn.commit()
    
    def create_order(self, user_id, item_id, quantity, total_price, special_instructions):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO orders (user_id, item_id, quantity, total_price, special_instructions) VALUES (?, ?, ?, ?, ?)",
            (user_id, item_id, quantity, total_price, special_instructions)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_user_orders(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT orders.*, menu_items.name 
            FROM orders 
            JOIN menu_items ON orders.item_id = menu_items.id 
            WHERE orders.user_id = ? 
            ORDER BY orders.created_at DESC
        """, (user_id,))
        return cursor.fetchall()
    
    def get_order(self, order_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT orders.*, menu_items.name, menu_items.description
            FROM orders 
            JOIN menu_items ON orders.item_id = menu_items.id 
            WHERE orders.id = ?
        """, (order_id,))
        return cursor.fetchone()
    
    def create_reservation(self, user_id, date, time, guests, special_requests):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO reservations (user_id, date, time, guests, special_requests) VALUES (?, ?, ?, ?, ?)",
            (user_id, date, time, guests, special_requests)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_all_vines(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM vines")
        return cursor.fetchall()
    
    def __del__(self):
        self.conn.close()