import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import atexit
import time

# Color scheme for food-themed vending machine
COLORS = {
    'primary': '#FF6B6B',      # Vibrant red
    'secondary': '#4ECDC4',    # Teal
    'accent': '#FFD166',       # Yellow
    'background': '#F7FFF7',   # Light background
    'dark': '#1A535C',         # Dark blue-green
    'success': '#06D6A0',      # Green
    'warning': '#FF9E1F',      # Orange
    'text': '#2D3047',         # Dark text
    'light_text': '#FFFFFF',   # White text
    'card_bg': '#FFFFFF',      # White cards
    'border': '#E0E0E0',       # Light border
    'receipt_bg': '#FFFFFF'    # White receipt
}

# Category emojis - same for all products in category
CATEGORY_EMOJIS = {
    'cakes': '🍰',
    'drinks': '🥤', 
    'snacks': '🍿',
    'candy': '🍬'
}

class VendingMachine:
    def __init__(self, root):
        self.root = root
        self.root.title("Ebene Campus Vending Machine")
        self.root.geometry("1400x900")
        self.root.configure(bg=COLORS['background'])
        
        # Import Database class from database.py
        from database import Database
        self.db = Database()
        
        # Current state
        self.selected_product = None
        self.inserted_amount = 0.0
        self.denominations = [500, 200, 100, 50, 25, 20, 10, 5, 1]
        self.admin_mode = False
        
        # Register cleanup function
        atexit.register(self.cleanup)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_ui()
        self.load_products()
    
    def cleanup(self):
        """Properly close database connection"""
        if hasattr(self, 'db') and hasattr(self.db, 'conn'):
            self.db.conn.close()
            print("Database connection closed properly")
    
    def on_closing(self):
        """Handle window close event"""
        self.cleanup()
        self.root.destroy()
    
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header Section
        self.create_header(main_container)
        
        # Main Content Area - Three columns layout
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill='both', expand=True, pady=10)
        
        # Left Side - Products Display (60% width)
        left_frame = ttk.Frame(content_frame)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Right Side - Split into Control Panel and Receipt (40% width total)
        right_container = ttk.Frame(content_frame, width=560)
        right_container.pack(side='right', fill='both', padx=(10, 0))
        right_container.pack_propagate(False)
        
        # Control Panel (Top half of right side)
        control_frame = ttk.Frame(right_container)
        control_frame.pack(fill='both', expand=True, pady=(0, 5))
        
        # Receipt Panel (Bottom half of right side)
        receipt_frame = ttk.Frame(right_container)
        receipt_frame.pack(fill='both', expand=True, pady=(5, 0))
        
        self.create_products_section(left_frame)
        self.create_control_panel(control_frame)
        self.create_receipt_section(receipt_frame)
        
        # Admin section will be added when admin mode is activated
        self.admin_frame = None
    
    def create_header(self, parent):
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, 10))
        
        # Main title with luminous emojis
        title_label = tk.Label(header_frame, 
                              text="🌟 Ebene Campus Vending Machine 🌟",
                              font=('Segoe UI Emoji', 22, 'bold'),
                              fg=COLORS['primary'],
                              bg=COLORS['background'])
        title_label.pack(pady=5)
        
        # Status message area with luminous emojis
        self.status_label = tk.Label(header_frame,
                                    text="✨ Welcome! Select your favorite snacks and drinks! ✨",
                                    font=('Segoe UI Emoji', 13),
                                    fg=COLORS['dark'],
                                    bg=COLORS['background'],
                                    wraplength=1200)
        self.status_label.pack(fill='x', pady=5)
    
    def create_products_section(self, parent):
        # Products container with luminous emoji
        products_frame = ttk.LabelFrame(parent, text="🛍️ Available Products")
        products_frame.pack(fill='both', expand=True)
        
        # Create scrollable frame for products
        canvas = tk.Canvas(products_frame, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(products_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)
    
    def create_control_panel(self, parent):
        # Control Panel Frame with luminous emoji
        control_frame = ttk.LabelFrame(parent, text="🎛️ Control Panel")
        control_frame.pack(fill='both', expand=True)
        
        # Selected Product Info with luminous emoji
        selected_frame = ttk.LabelFrame(control_frame, text="📥 Selected Item")
        selected_frame.pack(fill='x', padx=10, pady=5)
        
        self.selected_label = tk.Label(selected_frame, 
                                     text="No product selected",
                                     font=('Segoe UI Emoji', 11),
                                     fg=COLORS['text'],
                                     bg=COLORS['card_bg'],
                                     wraplength=350,
                                     justify='left')
        self.selected_label.pack(fill='x', padx=5, pady=5)
        
        # Manual Input Section with luminous emoji
        manual_frame = ttk.LabelFrame(control_frame, text="⌨️ Manual Input")
        manual_frame.pack(fill='x', padx=10, pady=5)
        
        # Product ID input
        id_frame = ttk.Frame(manual_frame)
        id_frame.pack(fill='x', padx=5, pady=2)
        ttk.Label(id_frame, text="Product ID:").pack(side='left')
        self.product_id_entry = ttk.Entry(id_frame, width=10)
        self.product_id_entry.pack(side='left', padx=5)
        ttk.Button(id_frame, text="Select", 
                  command=self.manual_select_product, width=8).pack(side='left', padx=5)
        
        # Money Insertion Section with luminous emoji
        money_frame = ttk.LabelFrame(control_frame, text="💰 Insert Money")
        money_frame.pack(fill='x', padx=10, pady=5)
        
        # Current balance display
        balance_frame = ttk.Frame(money_frame)
        balance_frame.pack(fill='x', padx=5, pady=5)
        ttk.Label(balance_frame, text="Current Balance:", font=('Arial', 10, 'bold')).pack(side='left')
        self.balance_label = tk.Label(balance_frame, text="Rs 0.00", 
                                    font=('Arial', 12, 'bold'), fg=COLORS['primary'])
        self.balance_label.pack(side='left', padx=10)
        
        # Denomination buttons in 2 columns
        denom_frame = ttk.Frame(money_frame)
        denom_frame.pack(fill='x', padx=5, pady=5)
        
        col1 = ttk.Frame(denom_frame)
        col1.pack(side='left', fill='both', expand=True)
        col2 = ttk.Frame(denom_frame)
        col2.pack(side='left', fill='both', expand=True)
        
        for i, denom in enumerate(self.denominations):
            col = col1 if i % 2 == 0 else col2
            tk.Button(col, text=f"Rs {denom}", 
                     font=('Arial', 9),
                     bg=COLORS['accent'],
                     fg=COLORS['text'],
                     command=lambda d=denom: self.insert_money(d),
                     width=8, height=1).pack(pady=1, padx=2, fill='x')
        
        # Action Buttons with luminous emojis
        action_frame = ttk.Frame(control_frame)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(action_frame, text="🛒 Purchase", 
                 font=('Segoe UI Emoji', 12, 'bold'),
                 bg=COLORS['success'],
                 fg=COLORS['light_text'],
                 command=self.complete_purchase,
                 height=2).pack(fill='x', pady=2)
        
        tk.Button(action_frame, text="🔄 Reset", 
                 font=('Segoe UI Emoji', 11),
                 bg=COLORS['warning'],
                 fg=COLORS['light_text'],
                 command=self.reset_transaction,
                 height=1).pack(fill='x', pady=2)
        
        # Admin toggle with luminous emoji
        tk.Button(action_frame, text="👨‍💼 Admin Mode", 
                 font=('Segoe UI Emoji', 11),
                 bg=COLORS['secondary'],
                 fg=COLORS['light_text'],
                 command=self.toggle_admin_mode,
                 height=1).pack(fill='x', pady=2)
    
    def create_admin_section(self):
        """Create admin section that will be placed below the control panel"""
        if self.admin_frame:
            self.admin_frame.destroy()
        
        # Get the parent of the control panel (right_container)
        right_container = self.receipt_frame.master
        
        # Create admin frame that goes between control panel and receipt
        self.admin_frame = ttk.LabelFrame(right_container, text="🔧 Admin Panel")
        self.admin_frame.pack(fill='both', expand=True, pady=5, before=self.receipt_frame)
        
        # Admin controls - visible buttons at the top
        admin_controls = ttk.Frame(self.admin_frame)
        admin_controls.pack(fill='x', padx=10, pady=10)
        
        # Create admin buttons with luminous emojis
        button_style = {'font': ('Segoe UI Emoji', 10), 'width': 12, 'height': 1}
        
        tk.Button(admin_controls, text="🔄 Refresh", 
                 bg=COLORS['accent'], fg=COLORS['text'],
                 command=self.refresh_admin, **button_style).pack(side='left', padx=5)
        
        tk.Button(admin_controls, text="➕ Add Product", 
                 bg=COLORS['success'], fg=COLORS['light_text'],
                 command=self.add_product_dialog, **button_style).pack(side='left', padx=5)
        
        tk.Button(admin_controls, text="📦 Restock", 
                 bg=COLORS['primary'], fg=COLORS['light_text'],
                 command=self.restock_product, **button_style).pack(side='left', padx=5)
        
        tk.Button(admin_controls, text="🗑️ Delete", 
                 bg=COLORS['warning'], fg=COLORS['light_text'],
                 command=self.delete_product, **button_style).pack(side='left', padx=5)
        
        # Products treeview with scrollbar
        tree_frame = ttk.Frame(self.admin_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Create treeview with scrollbar - with category column only
        columns = ('ID', 'Name', 'Price', 'Qty', 'Category')
        self.admin_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
        
        # Define headings
        self.admin_tree.heading('ID', text='ID')
        self.admin_tree.heading('Name', text='Name')
        self.admin_tree.heading('Price', text='Price')
        self.admin_tree.heading('Qty', text='Qty')
        self.admin_tree.heading('Category', text='Category')
        
        # Define columns
        self.admin_tree.column('ID', width=60, anchor='center')
        self.admin_tree.column('Name', width=150, anchor='w')
        self.admin_tree.column('Price', width=80, anchor='e')
        self.admin_tree.column('Qty', width=60, anchor='center')
        self.admin_tree.column('Category', width=100, anchor='center')
        
        # Add scrollbar to treeview
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.admin_tree.yview)
        self.admin_tree.configure(yscrollcommand=tree_scrollbar.set)
        
        # Pack treeview and scrollbar
        self.admin_tree.pack(side="left", fill="both", expand=True)
        tree_scrollbar.pack(side="right", fill="y")
        
        # Load initial data
        self.refresh_admin()
    
    def create_receipt_section(self, parent):
        # Receipt Section with luminous emoji
        self.receipt_frame = ttk.LabelFrame(parent, text="🧾 Purchase Receipt")
        self.receipt_frame.pack(fill='both', expand=True)
        
        # Create a frame for receipt content - NO scrollbar, fixed height
        receipt_content_frame = tk.Frame(self.receipt_frame, bg=COLORS['receipt_bg'], relief='sunken', borderwidth=2)
        receipt_content_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Text widget for receipt - fixed height, no scrollbar
        self.receipt_text = tk.Text(receipt_content_frame, 
                                   height=12,
                                   width=45, 
                                   font=('Courier', 11),
                                   bg=COLORS['receipt_bg'], 
                                   relief='flat',
                                   wrap='word',
                                   padx=15,
                                   pady=15,
                                   spacing1=2,
                                   spacing2=1,
                                   spacing3=2)
        
        # Pack receipt text to fill the space
        self.receipt_text.pack(fill="both", expand=True)
        
        # Initial message in receipt with luminous emojis
        self.receipt_text.config(state='normal')
        self.receipt_text.insert(1.0, "\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n════════════════════════════════\n"
                                      "       WELCOME TO FOOD HUB       \n"
                                      "     Ebene Campus Vending          \n"
                                      "                                   \n"
                                      "   Make a purchase to see          \n"
                                      "       your receipt here!          \n"
                                      "              🌟✨               \n"
                                      "════════════════════════════════")
        self.receipt_text.config(state='disabled')
        self.receipt_text.tag_configure("center", justify='center')
        self.receipt_text.tag_add("center", "1.0", "end")
    
    def load_products(self):
        # Clear existing product frames
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        products = self.db.get_all_products()
        
        # Create 7 rows with exactly 4 products each (7 rows × 4 products = 28 products visible)
        for i in range(0, len(products), 4):
            row_frame = ttk.Frame(self.scrollable_frame)
            row_frame.pack(fill='x', pady=3, padx=5)
            
            # Get 4 products for this row (or less if at the end)
            row_products = products[i:i+4]
            
            for product in row_products:
                self.create_product_card(row_frame, product)
            
            # Add empty frames to fill remaining slots if less than 4 products
            for _ in range(4 - len(row_products)):
                empty_frame = tk.Frame(row_frame, width=190, height=155, bg=COLORS['background'])
                empty_frame.pack(side='left', padx=5, pady=3, fill='both', expand=True)
                empty_frame.pack_propagate(False)
    
    def create_product_card(self, parent, product):
        # Larger card frame to accommodate the button properly
        card_frame = tk.Frame(parent, 
                             relief='raised', 
                             borderwidth=2, 
                             bg=COLORS['card_bg'],
                             width=190,  # Increased width
                             height=155)  # Increased height
        card_frame.pack(side='left', padx=5, pady=3, fill='both', expand=True)
        card_frame.pack_propagate(False)
        
        # Container for content to center everything
        content_frame = tk.Frame(card_frame, bg=COLORS['card_bg'])
        content_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Category emoji
        category_emoji = CATEGORY_EMOJIS.get(product[4], '📦')
        emoji_label = tk.Label(content_frame, text=category_emoji, 
                              font=('Segoe UI Emoji', 26),  # Slightly smaller to make space
                              bg=COLORS['card_bg'])
        emoji_label.pack(pady=1)
        
        name_label = tk.Label(content_frame, text=product[1], font=('Arial', 8, 'bold'),
                             fg=COLORS['dark'], bg=COLORS['card_bg'], wraplength=160, justify='center')
        name_label.pack(pady=1)
        
        price_label = tk.Label(content_frame, text=f"Rs {product[2]:.2f}", 
                             font=('Arial', 9, 'bold'), fg=COLORS['primary'], bg=COLORS['card_bg'])
        price_label.pack(pady=1)
        
        # Stock and ID in one line
        info_frame = tk.Frame(content_frame, bg=COLORS['card_bg'])
        info_frame.pack(pady=1)
        
        qty_label = tk.Label(info_frame, text=f"Stock: {product[3]}", 
                           font=('Arial', 7), fg=COLORS['text'], bg=COLORS['card_bg'])
        qty_label.pack(side='left', padx=(0, 3))
        
        id_label = tk.Label(info_frame, text=f"ID: {product[0]}", 
                          font=('Arial', 7), fg=COLORS['dark'], bg=COLORS['card_bg'])
        id_label.pack(side='left')
        
        # Category name
        category_label = tk.Label(content_frame, text=product[4].title(), 
                                font=('Arial', 8), fg=COLORS['dark'], bg=COLORS['card_bg'])
        category_label.pack(pady=1)
        
        # FIXED: Select button - fully visible and vivid
        select_btn = tk.Button(content_frame, 
                              text="🛒 SELECT",  # Added emoji and uppercase for emphasis
                              font=('Arial', 9, 'bold'),  # Bold and slightly larger
                              bg=COLORS['secondary'], 
                              fg=COLORS['light_text'],
                              activebackground=COLORS['primary'],  # Hover effect
                              activeforeground=COLORS['light_text'],
                              relief='raised',
                              borderwidth=2,
                              cursor='hand2',  # Hand cursor on hover
                              command=lambda p=product: self.select_product(p),
                              width=12,  # Adequate width
                              height=1)
        select_btn.pack(pady=4)  # More padding around button
    
    def select_product(self, product):
        self.selected_product = product
        self.update_selected_display()
        self.update_status(f"✅ Selected: {product[1]} - Rs {product[2]:.2f}")
    
    def manual_select_product(self):
        product_id = self.product_id_entry.get().strip().upper()
        if not product_id:
            self.update_status("❌ Please enter a product ID")
            return
        
        product = self.db.get_product(product_id)
        if not product:
            self.update_status("❌ Product not found!")
            return
        
        self.selected_product = product
        self.update_selected_display()
        self.update_status(f"✅ Selected: {product[1]} - Rs {product[2]:.2f}")
    
    def update_selected_display(self):
        if self.selected_product:
            product = self.selected_product
            category_emoji = CATEGORY_EMOJIS.get(product[4], '📦')
            text = f"{category_emoji} {product[1]}\n💰 Price: Rs {product[2]:.2f}\n📦 Stock: {product[3]}\n🆔 ID: {product[0]}\n🏷️ {product[4].title()}"
            self.selected_label.config(text=text)
        else:
            self.selected_label.config(text="No product selected")
    
    def insert_money(self, amount):
        self.inserted_amount += amount
        self.balance_label.config(text=f"Rs {self.inserted_amount:.2f}")
        self.update_status(f"💰 Inserted Rs {amount}. Total: Rs {self.inserted_amount:.2f}")
    
    def reset_transaction(self):
        self.selected_product = None
        self.inserted_amount = 0.0
        self.balance_label.config(text="Rs 0.00")
        self.update_selected_display()
        self.update_status("🔄 Transaction reset. Select a new product.")
    
    def complete_purchase(self):
        if not self.selected_product:
            self.update_status("❌ Please select a product first!")
            return
        
        product = self.selected_product
        product_price = product[2]
        
        if product[3] <= 0:
            self.update_status("❌ Product out of stock!")
            return
        
        if self.inserted_amount < product_price:
            self.update_status(f"❌ Insufficient funds! Need Rs {product_price - self.inserted_amount:.2f} more")
            return
        
        # Calculate change
        change = self.inserted_amount - product_price
        
        # Update product quantity
        new_quantity = product[3] - 1
        self.db.update_product_quantity(product[0], new_quantity)
        
        # Log transaction
        amount_details = f"Total: Rs {self.inserted_amount:.2f}"
        change_details = f"Change: Rs {change:.2f}" if change > 0 else "No change"
        self.db.add_transaction(product[0], product[1], amount_details, change_details)
        
        # Show animated receipt
        self.show_animated_receipt(product, change)
        
        # Reset for next transaction
        self.inserted_amount = 0.0
        self.balance_label.config(text="Rs 0.00")
        self.selected_product = None
        self.update_selected_display()
        
        # Reload products to update quantities
        self.load_products()
        if self.admin_mode:
            self.refresh_admin()
    
    def show_animated_receipt(self, product, change):
        """Show animated receipt in the receipt section with perfect formatting"""
        # Clear receipt
        self.receipt_text.config(state='normal')
        self.receipt_text.delete(1.0, tk.END)
        
        # Get category emoji
        category_emoji = CATEGORY_EMOJIS.get(product[4], '📦')
        
        # Create receipt content with perfect formatting
        receipt_content = f"""
╔══════════════════════════════════╗
║           FOOD HUB               ║
║      Ebene Campus Vending        ║
║                                  ║
║        {category_emoji} PURCHASE RECEIPT {category_emoji}       ║
║                                  ║
╠══════════════════════════════════╣
║                                  ║
║  PRODUCT: {product[1]:<20} ║
║  PRICE:   Rs {product[2]:>8.2f}         ║
║  PAID:    Rs {self.inserted_amount:>8.2f}         ║
║                                  ║
╠══════════════════════════════════╣
║                                  ║
"""
        
        if change > 0:
            receipt_content += f"║  CHANGE:  Rs {change:>8.2f}         ║\n"
        else:
            receipt_content += "║  CHANGE:  No change            ║\n"
        
        receipt_content += f"""║                                  ║
╠══════════════════════════════════╣
║                                  ║
║     THANK YOU FOR YOUR           ║
║          PURCHASE! 🎉           ║
║                                  ║
╠══════════════════════════════════╣
║                                  ║
║  TIME: {datetime.now().strftime('%H:%M:%S'):<20} ║
║  DATE: {datetime.now().strftime('%Y-%m-%d'):<20} ║
║                                  ║
║     Please visit again! 😊       ║
║                                  ║
╚══════════════════════════════════╝
"""
        
        # Clear and center the receipt
        self.receipt_text.delete(1.0, tk.END)
        
        # Animate typing effect
        def type_receipt(char_index=0):
            if char_index < len(receipt_content):
                char = receipt_content[char_index]
                self.receipt_text.insert(tk.END, char)
                self.receipt_text.see(tk.END)
                # Faster animation for a better feel
                delay = 10 if char == '\n' else 5
                self.root.after(delay, type_receipt, char_index + 1)
            else:
                self.receipt_text.config(state='disabled')
                # Center the receipt content
                self.receipt_text.tag_configure("center", justify='center')
                self.receipt_text.tag_add("center", "1.0", "end")
        
        type_receipt()
    
    def toggle_admin_mode(self):
        self.admin_mode = not self.admin_mode
        if self.admin_mode:
            self.create_admin_section()
            self.update_status("🔧 Admin mode activated - Use the admin buttons below!")
        else:
            if self.admin_frame:
                self.admin_frame.destroy()
                self.admin_frame = None
            self.update_status("👋 Admin mode deactivated")
    
    def refresh_admin(self):
        if hasattr(self, 'admin_tree'):
            for item in self.admin_tree.get_children():
                self.admin_tree.delete(item)
            
            products = self.db.get_all_products()
            for product in products:
                # Show only category, not individual emoji
                product_data = (product[0], product[1], product[2], product[3], product[4])
                self.admin_tree.insert('', 'end', values=product_data)
            self.update_status("✅ Admin panel refreshed")
    
    def add_product_dialog(self):
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Product")
        dialog.geometry("400x400")
        dialog.resizable(False, False)
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Make dialog modal
        dialog.focus_set()
        
        # Center the dialog on screen
        dialog.update_idletasks()
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width - dialog.winfo_width()) // 2
        y = (screen_height - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Main frame
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Title with luminous emoji
        title_label = tk.Label(main_frame, text="➕ Add New Product", 
                              font=('Segoe UI Emoji', 16, 'bold'),
                              fg=COLORS['primary'],
                              bg=COLORS['background'])
        title_label.pack(pady=10)
        
        # Form fields
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill='x', pady=10)
        
        # Product ID
        id_frame = ttk.Frame(form_frame)
        id_frame.pack(fill='x', pady=8)
        ttk.Label(id_frame, text="Product ID:", font=('Arial', 10)).pack(side='left')
        id_entry = ttk.Entry(id_frame, width=20, font=('Arial', 10))
        id_entry.pack(side='right', padx=10)
        id_entry.focus()
        
        # Product Name
        name_frame = ttk.Frame(form_frame)
        name_frame.pack(fill='x', pady=8)
        ttk.Label(name_frame, text="Product Name:", font=('Arial', 10)).pack(side='left')
        name_entry = ttk.Entry(name_frame, width=20, font=('Arial', 10))
        name_entry.pack(side='right', padx=10)
        
        # Price
        price_frame = ttk.Frame(form_frame)
        price_frame.pack(fill='x', pady=8)
        ttk.Label(price_frame, text="Price (Rs):", font=('Arial', 10)).pack(side='left')
        price_entry = ttk.Entry(price_frame, width=20, font=('Arial', 10))
        price_entry.pack(side='right', padx=10)
        
        # Quantity
        qty_frame = ttk.Frame(form_frame)
        qty_frame.pack(fill='x', pady=8)
        ttk.Label(qty_frame, text="Quantity:", font=('Arial', 10)).pack(side='left')
        qty_entry = ttk.Entry(qty_frame, width=20, font=('Arial', 10))
        qty_entry.pack(side='right', padx=10)
        
        # Category with luminous emojis
        category_frame = ttk.Frame(form_frame)
        category_frame.pack(fill='x', pady=8)
        ttk.Label(category_frame, text="Category:", font=('Arial', 10)).pack(side='left')
        category_var = tk.StringVar(value="🍰 cakes")
        # Create category options with luminous emojis
        category_options = [
            "🍰 cakes",
            "🥤 drinks", 
            "🍿 snacks",
            "🍬 candy"
        ]
        category_combo = ttk.Combobox(category_frame, textvariable=category_var, 
                                    values=category_options, 
                                    state="readonly",
                                    width=17)
        category_combo.pack(side='right', padx=10)
        
        def save_product():
            # Get category without emoji
            selected_category = category_var.get().split(' ')[1]  # Get the part after emoji
            
            # Validation
            if not all([id_entry.get(), name_entry.get(), price_entry.get(), qty_entry.get()]):
                self.update_status("❌ All fields are required")
                return
            
            try:
                price = float(price_entry.get())
                quantity = int(qty_entry.get())
                if price <= 0 or quantity < 0:
                    self.update_status("❌ Price must be positive and Quantity must be non-negative")
                    return
            except ValueError:
                self.update_status("❌ Price must be a number and Quantity must be an integer")
                return
            
            # Add product to database - use category emoji
            category_emoji = CATEGORY_EMOJIS.get(selected_category, '📦')
            success = self.db.add_product(
                id_entry.get().upper(),
                name_entry.get(),
                price,
                quantity,
                selected_category,
                category_emoji
            )
            
            if success:
                self.update_status(f"✅ Product added: {name_entry.get()}")
                self.load_products()
                self.refresh_admin()
                dialog.destroy()
            else:
                self.update_status("❌ Product ID already exists!")
        
        # Button frame with luminous emojis
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Save Product", 
                 font=('Segoe UI Emoji', 11, 'bold'),
                 bg=COLORS['success'],
                 fg=COLORS['light_text'],
                 command=save_product,
                 width=15, height=1).pack(side='left', padx=10)
        
        tk.Button(button_frame, text="❌ Cancel", 
                 font=('Segoe UI Emoji', 11),
                 bg=COLORS['warning'],
                 fg=COLORS['light_text'],
                 command=dialog.destroy,
                 width=15, height=1).pack(side='left', padx=10)
        
        # Bind Enter key to save product
        dialog.bind('<Return>', lambda e: save_product())
        
        # Force the dialog to the front
        dialog.lift()
        dialog.attributes('-topmost', True)
        dialog.after_idle(lambda: dialog.attributes('-topmost', False))
    
    def restock_product(self):
        if not hasattr(self, 'admin_tree'):
            self.update_status("❌ Admin panel not active")
            return
            
        selected = self.admin_tree.selection()
        if not selected:
            self.update_status("❌ Please select a product to restock")
            return
        
        item = self.admin_tree.item(selected[0])
        product_id = item['values'][0]
        current_qty = item['values'][3]
        
        # Simple restock - add 10 units
        new_qty = current_qty + 10
        self.db.update_product_quantity(product_id, new_qty)
        
        self.update_status(f"✅ Restocked {item['values'][1]} to {new_qty} units")
        self.load_products()
        self.refresh_admin()
    
    def delete_product(self):
        if not hasattr(self, 'admin_tree'):
            self.update_status("❌ Admin panel not active")
            return
            
        selected = self.admin_tree.selection()
        if not selected:
            self.update_status("❌ Please select a product to delete")
            return
        
        item = self.admin_tree.item(selected[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        
        self.update_status(f"🗑️ Deleting product: {product_name}...")
        
        success = self.db.delete_product(product_id)
        if success:
            self.update_status(f"✅ Deleted product: {product_name}")
            self.load_products()
            self.refresh_admin()
        else:
            self.update_status("❌ Error deleting product")
    
    def update_status(self, message):
        self.status_label.config(text=message)

if __name__ == "__main__":
    root = tk.Tk()
    app = VendingMachine(root)
    root.mainloop()