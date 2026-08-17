import sqlite3
import os
from werkzeug.security import generate_password_hash

# Default DB Path in the application root directory
DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'food_ordering.db')

def get_db_connection(db_path=None):
    """Establishes and returns a connection to the SQLite database."""
    if db_path is None:
        from flask import has_app_context, current_app
        if has_app_context() and current_app.config.get('DATABASE_PATH'):
            db_path = current_app.config['DATABASE_PATH']
        else:
            db_path = DEFAULT_DB_PATH
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db(db_path=None):
    """Initializes database tables if they do not exist and populates initial seed data."""
    if db_path is None:
        db_path = DEFAULT_DB_PATH

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    # Create Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            role TEXT NOT NULL DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')

    # Create Categories table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            icon TEXT,
            image_url TEXT
        );
    ''')

    # Create Food Items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            image_path TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        );
    ''')

    # Create Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            delivery_address TEXT NOT NULL,
            notes TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    ''')

    # Create Order Items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            food_item_id INTEGER,
            item_name TEXT NOT NULL,
            unit_price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            FOREIGN KEY (food_item_id) REFERENCES food_items(id) ON DELETE SET NULL
        );
    ''')

    conn.commit()

    # Seed database if users or categories are empty
    seed_db(conn)

    conn.close()

def seed_db(conn):
    """Populates the database with initial categories, sample menu items, admin user, and sample customer."""
    cursor = conn.cursor()

    # Seed Admin User if not exists
    cursor.execute("SELECT id FROM users WHERE username = ?", ('admin',))
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, phone, address, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            'admin',
            'admin@restaurant.com',
            generate_password_hash('admin123'),
            'System Administrator',
            '+1 555-0100',
            '777 Restaurant HQ Blvd, Gourmet City',
            'admin'
        ))

    # Seed Demo Customer User if not exists
    cursor.execute("SELECT id FROM users WHERE username = ?", ('john_doe',))
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, phone, address, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            'john_doe',
            'john@example.com',
            generate_password_hash('password123'),
            'John Doe',
            '+1 555-0198',
            '123 Main Street, Apt 4B, Metro City',
            'customer'
        ))

    # Seed Categories
    cursor.execute("SELECT COUNT(*) as count FROM categories")
    if cursor.fetchone()['count'] == 0:
        categories_data = [
            ('Pizza', 'Hand-crafted wood-fired pizzas with artisanal sauces & premium mozzarella', 'fa-pizza-slice', 'static/images/pizza_category.jpg'),
            ('Burgers', 'Juicy grilled gourmet burgers served on freshly baked brioche buns', 'fa-burger', 'static/images/burger_category.jpg'),
            ('Indian', 'Authentic Indian curries, rich biryanis & freshly baked tandoori naans', 'fa-bowl-rice', 'static/images/indian_category.jpg'),
            ('Chinese', 'Wok-tossed noodles, savory dim sum & traditional Asian favorites', 'fa-utensils', 'static/images/chinese_category.jpg'),
            ('Desserts', 'Decadent cakes, creamy cheesecakes & velvety artisanal ice creams', 'fa-ice-cream', 'static/images/dessert_category.jpg'),
            ('Beverages', 'Refreshing cold craft sodas, organic fruit juices & iced teas', 'fa-glass-water', 'static/images/beverage_category.jpg')
        ]
        cursor.executemany('''
            INSERT INTO categories (name, description, icon, image_url)
            VALUES (?, ?, ?, ?)
        ''', categories_data)

    # Seed Food Items
    cursor.execute("SELECT COUNT(*) as count FROM food_items")
    if cursor.fetchone()['count'] == 0:
        # Get category IDs
        cursor.execute("SELECT id, name FROM categories")
        cat_map = {row['name']: row['id'] for row in cursor.fetchall()}

        food_data = [
            # Pizza
            ('Margherita Supreme', 'Fresh mozzarella, vine-ripened tomatoes, sweet basil, extra virgin olive oil', cat_map.get('Pizza', 1), 14.99, 'static/images/pizza_margherita.jpg', 1),
            ('Pepperoni Passion', 'Loaded with crispy pepperoni slices, smoky marinara, melted mozzarella & oregano', cat_map.get('Pizza', 1), 16.99, 'static/images/pizza_pepperoni.jpg', 1),
            ('Truffle Wild Mushroom', 'Creamy garlic sauce, wild portobello mushrooms, truffle oil, arugula & parmesan', cat_map.get('Pizza', 1), 18.50, 'static/images/pizza_mushroom.jpg', 1),
            ('BBQ Chicken Feast', 'Grilled chicken breast, tangy BBQ sauce, red onions, cilantro & smoked gouda', cat_map.get('Pizza', 1), 17.50, 'static/images/pizza_bbq_chicken.jpg', 1),

            # Burgers
            ('Classic Angus Cheeseburger', 'Prime Angus beef patty, sharp cheddar, lettuce, tomato, pickles & signature burger sauce', cat_map.get('Burgers', 2), 12.99, 'static/images/burger_classic.jpg', 1),
            ('Bacon Avocado Smash', 'Double smashed beef patties, applewood smoked bacon, fresh avocado & pepper jack', cat_map.get('Burgers', 2), 15.50, 'static/images/burger_bacon_avocado.jpg', 1),
            ('Spicy Jalapeño Crunch', 'Crispy spicy chicken breast, pickled jalapeños, pepper jack, spicy sriracha mayo', cat_map.get('Burgers', 2), 13.99, 'static/images/burger_crispy_chicken.jpg', 1),
            ('Truffle Mushroom Swiss', 'Angus patty topped with sautéed wild mushrooms, Swiss cheese & truffle aioli', cat_map.get('Burgers', 2), 16.25, 'static/images/burger_truffle.jpg', 1),

            # Indian
            ('Butter Chicken (Murgh Makhani)', 'Tender chicken thighs simmered in a velvety tomato, butter & cashew cream sauce', cat_map.get('Indian', 3), 16.50, 'static/images/indian_butter_chicken.jpg', 1),
            ('Paneer Tikka Masala', 'Char-grilled cottage cheese cubes folded into a spiced onion-tomato gravy', cat_map.get('Indian', 3), 14.99, 'static/images/indian_paneer_tikka.jpg', 1),
            ('Hyderabadi Chicken Biryani', 'Aromatic long-grain basmati rice layered with marinated chicken, saffron & mint', cat_map.get('Indian', 3), 17.99, 'static/images/indian_biryani.jpg', 1),
            ('Garlic Butter Naan Basket', 'Freshly baked tandoori naan brushed with roasted garlic & melted ghee', cat_map.get('Indian', 3), 4.99, 'static/images/indian_garlic_naan.jpg', 1),

            # Chinese
            ('Kung Pao Chicken', 'Wok-seared diced chicken, roasted peanuts, chili peppers & zesty Sichuan sauce', cat_map.get('Chinese', 4), 15.25, 'static/images/chinese_kung_pao.jpg', 1),
            ('Vegetable Hakka Noodles', 'Classic wok-fried noodles with crisp bell peppers, cabbage, carrots & spring onions', cat_map.get('Chinese', 4), 12.50, 'static/images/chinese_hakka_noodles.jpg', 1),
            ('Steamed Pork & Shrimp Dim Sum', 'Hand-crafted delicate dumplings served with soy chili dipping sauce (6 pcs)', cat_map.get('Chinese', 4), 11.99, 'static/images/chinese_dim_sum.jpg', 1),
            ('Crispy Sesame Honey Beef', 'Crispy tender beef strips glazed in sweet sesame garlic honey sauce', cat_map.get('Chinese', 4), 16.99, 'static/images/chinese_crispy_beef.jpg', 1),

            # Desserts
            ('Molten Chocolate Lava Cake', 'Warm dark chocolate cake with a gooey flowing center, served with vanilla bean ice cream', cat_map.get('Desserts', 5), 8.50, 'static/images/dessert_lava_cake.jpg', 1),
            ('New York Baked Cheesecake', 'Rich creamy cheesecake on a graham cracker crust topped with fresh berry compote', cat_map.get('Desserts', 5), 7.99, 'static/images/dessert_cheesecake.jpg', 1),
            ('Classic Italian Tiramisu', 'Layered espresso-soaked ladyfingers, velvety mascarpone cream & dusted cocoa', cat_map.get('Desserts', 5), 8.25, 'static/images/dessert_tiramisu.jpg', 1),

            # Beverages
            ('Fresh Mango Passionfruit Smoothie', 'Blended real mango pulp, passionfruit nectar, Greek yogurt & honey', cat_map.get('Beverages', 6), 5.99, 'static/images/beverage_mango_smoothie.jpg', 1),
            ('Classic Mint Mojito (Non-Alcoholic)', 'Muddled lime, fresh garden mint, cane sugar & sparkling soda over crushed ice', cat_map.get('Beverages', 6), 4.99, 'static/images/beverage_mojito.jpg', 1),
            ('Cold Brew Iced Caramel Latte', 'Slow-steeped espresso coffee blended with creamy milk & sea salt caramel drizzle', cat_map.get('Beverages', 6), 5.50, 'static/images/beverage_iced_latte.jpg', 1)
        ]
        cursor.executemany('''
            INSERT INTO food_items (name, description, category_id, price, image_path, is_available)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', food_data)

    conn.commit()

# Helper query functions for database operations

def query_db(query, args=(), one=False, db_path=None):
    """Helper function to fetch rows using parameterized queries."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(query, args)
    rv = cursor.fetchall()
    conn.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(query, args=(), db_path=None):
    """Helper function to execute insert/update/delete parameterized queries and return lastrowid."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(query, args)
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id
