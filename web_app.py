from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'vending-machine-secret-key-2024'

# Use your existing database
DATABASE = 'vending_machine.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DATABASE, check_same_thread=False)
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

# Initialize database
db = Database()

@app.route('/')
def index():
    products = db.get_all_products()
    return render_template('index.html', products=products)

@app.route('/select_product/<product_id>')
def select_product(product_id):
    product = db.get_product(product_id)
    if product:
        return jsonify({
            'success': True,
            'product': {
                'id': product[0],
                'name': product[1],
                'price': product[2],
                'quantity': product[3],
                'category': product[4],
                'emoji': product[5]
            }
        })
    return jsonify({'success': False})

@app.route('/purchase', methods=['POST'])
def purchase():
    data = request.json
    product_id = data.get('product_id')
    inserted_amount = float(data.get('amount', 0))
    
    product = db.get_product(product_id)
    if not product:
        return jsonify({'success': False, 'message': 'Product not found'})
    
    product_price = product[2]
    
    if product[3] <= 0:
        return jsonify({'success': False, 'message': 'Product out of stock!'})
    
    if inserted_amount < product_price:
        return jsonify({'success': False, 'message': f'Insufficient funds! Need Rs {product_price - inserted_amount:.2f} more'})
    
    # Process purchase
    change = inserted_amount - product_price
    new_quantity = product[3] - 1
    db.update_product_quantity(product_id, new_quantity)
    
    # Log transaction
    amount_details = f"Total: Rs {inserted_amount:.2f}"
    change_details = f"Change: Rs {change:.2f}" if change > 0 else "No change"
    db.add_transaction(product_id, product[1], amount_details, change_details)
    
    return jsonify({
        'success': True,
        'message': 'Purchase successful!',
        'change': change,
        'product_name': product[1],
        'product_price': product_price,
        'inserted_amount': inserted_amount
    })

@app.route('/admin')
def admin():
    products = db.get_all_products()
    transactions = db.get_transactions()
    return render_template('admin.html', products=products, transactions=transactions)

@app.route('/add_product', methods=['POST'])
def add_product():
    product_id = request.form['product_id'].upper()
    name = request.form['name']
    price = float(request.form['price'])
    quantity = int(request.form['quantity'])
    category = request.form['category']
    
    # Map category to emoji
    category_emojis = {
        'cakes': '🍰',
        'drinks': '🥤',
        'snacks': '🍿',
        'candy': '🍬'
    }
    emoji = category_emojis.get(category, '📦')
    
    success = db.add_product(product_id, name, price, quantity, category, emoji)
    if success:
        flash('Product added successfully!', 'success')
    else:
        flash('Product ID already exists!', 'error')
    
    return redirect(url_for('admin'))

@app.route('/delete_product/<product_id>')
def delete_product(product_id):
    success = db.delete_product(product_id)
    if success:
        flash('Product deleted successfully!', 'success')
    else:
        flash('Error deleting product', 'error')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)