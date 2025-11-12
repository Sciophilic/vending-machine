import sqlite3
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('vending_machine.db', check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                category TEXT NOT NULL,
                emoji TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                amount_inserted TEXT NOT NULL,
                change_returned TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        
        self.conn.commit()
        self.initialize_products()
    
    def initialize_products(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] == 0:
            products = [
                ('11', 'Chocolate Cake', 45.00, 10, 'cakes', '🍰'),
                ('12', 'Vanilla Cupcake', 35.00, 15, 'cakes', '🍰'),
                ('13', 'Fruit Tart', 40.00, 8, 'cakes', '🍰'),
                ('14', 'Croissant', 25.00, 20, 'cakes', '🍰'),
                ('15', 'Sandwich', 50.00, 12, 'snacks', '🍿'),
                ('16', 'Coca Cola', 25.00, 20, 'drinks', '🥤'),
                ('17', 'Sprite', 25.00, 18, 'drinks', '🥤'),
                ('18', 'Fanta', 25.00, 15, 'drinks', '🥤'),
                ('19', 'Water', 15.00, 30, 'drinks', '🥤'),
                ('20', 'Chips', 20.00, 25, 'snacks', '🍿'),
                ('21', 'Chocolate Bar', 15.00, 20, 'candy', '🍬'),
                ('22', 'Gummy Bears', 12.00, 30, 'candy', '🍬'),
            ]
            cursor.executemany('INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)', products)
            self.conn.commit()
    
    def get_all_products(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY category, id")
        return cursor.fetchall()
    
    def get_product(self, product_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        return cursor.fetchone()
    
    def update_product_quantity(self, product_id, new_quantity):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE products SET quantity = ? WHERE id = ?", (new_quantity, product_id))
        self.conn.commit()
    
    def add_product(self, product_id, name, price, quantity, category, emoji):
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO products (id, name, price, quantity, category, emoji)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (product_id, name, price, quantity, category, emoji))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def delete_product(self, product_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def add_transaction(self, product_id, product_name, amount_inserted, change_returned):
        cursor = self.conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO transactions (product_id, product_name, amount_inserted, change_returned, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (product_id, product_name, amount_inserted, change_returned, timestamp))
        self.conn.commit()
    
    def get_transactions(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transactions ORDER BY timestamp DESC")
        return cursor.fetchall()
