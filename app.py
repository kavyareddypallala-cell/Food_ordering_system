import os
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for, flash, session, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from utils.database import init_db, get_db_connection, query_db, execute_db

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'savor_and_bite_secret_key_2026_secure')

# Initialize DB on start
with app.app_context():
    init_db()

# Decorators for Authentication & Authorization
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access the administrator panel.', 'warning')
            return redirect(url_for('login', next=request.url))
        if session.get('role') != 'admin':
            flash('Access denied. Administrator privileges required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Context Processor for Global Template Variables
@app.context_processor
def inject_global_data():
    cart = session.get('cart', {})
    cart_count = sum(cart.values()) if isinstance(cart, dict) else 0
    categories = query_db("SELECT * FROM categories ORDER BY name ASC")
    
    current_user = None
    if 'user_id' in session:
        current_user = {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'full_name': session.get('full_name'),
            'role': session.get('role'),
            'email': session.get('email')
        }

    return dict(
        cart_count=cart_count,
        categories=categories,
        current_user=current_user
    )

# Helper function to compute cart details
def get_cart_details():
    cart = session.get('cart', {})
    cart_items = []
    subtotal = 0.0

    if not isinstance(cart, dict):
        cart = {}
        session['cart'] = cart

    # Remove non-existent or unavailable items gracefully
    items_to_remove = []

    for item_id_str, qty in list(cart.items()):
        try:
            item_id = int(item_id_str)
            qty = int(qty)
            if qty <= 0:
                items_to_remove.append(item_id_str)
                continue
        except (ValueError, TypeError):
            items_to_remove.append(item_id_str)
            continue

        item = query_db('''
            SELECT f.*, c.name as category_name 
            FROM food_items f
            JOIN categories c ON f.category_id = c.id
            WHERE f.id = ?
        ''', (item_id,), one=True)

        if item and item['is_available']:
            item_subtotal = item['price'] * qty
            subtotal += item_subtotal
            cart_items.append({
                'id': item['id'],
                'name': item['name'],
                'price': item['price'],
                'image_path': item['image_path'],
                'category_name': item['category_name'],
                'quantity': qty,
                'subtotal': item_subtotal
            })
        else:
            items_to_remove.append(item_id_str)

    # Clean up stale items in cart
    if items_to_remove:
        for key in items_to_remove:
            cart.pop(key, None)
        session['cart'] = cart
        session.modified = True

    tax = round(subtotal * 0.08, 2)
    delivery_fee = 3.99 if subtotal > 0 else 0.0
    total = round(subtotal + tax + delivery_fee, 2)

    return {
        'items': cart_items,
        'items_list': cart_items,
        'subtotal': round(subtotal, 2),
        'tax': tax,
        'delivery_fee': delivery_fee,
        'total': total
    }

# ----------------- USER ROUTES ----------------- #

@app.route('/')
def index():
    featured_items = query_db('''
        SELECT f.*, c.name as category_name 
        FROM food_items f
        JOIN categories c ON f.category_id = c.id
        WHERE f.is_available = 1
        ORDER BY f.id DESC LIMIT 6
    ''')
    cats = query_db("SELECT * FROM categories ORDER BY id ASC")
    return render_template('index.html', featured_items=featured_items, categories_list=cats)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        # Input validation
        if not username or not email or not password or not full_name:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')

        # Check existing user
        existing_username = query_db("SELECT id FROM users WHERE username = ?", (username,), one=True)
        if existing_username:
            flash('Username is already taken. Please choose another.', 'danger')
            return render_template('register.html')

        existing_email = query_db("SELECT id FROM users WHERE email = ?", (email,), one=True)
        if existing_email:
            flash('An account with this email address already exists.', 'danger')
            return render_template('register.html')

        # Insert user
        password_hash = generate_password_hash(password)
        user_id = execute_db('''
            INSERT INTO users (username, email, password_hash, full_name, phone, address, role)
            VALUES (?, ?, ?, ?, ?, ?, 'customer')
        ''', (username, email, password_hash, full_name, phone, address))

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))

    next_page = request.args.get('next')

    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip().lower()
        password = request.form.get('password', '')

        if not username_or_email or not password:
            flash('Please provide both username/email and password.', 'danger')
            return render_template('login.html', next=next_page)

        user = query_db('''
            SELECT * FROM users WHERE LOWER(username) = ? OR LOWER(email) = ?
        ''', (username_or_email, username_or_email), one=True)

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['email'] = user['email']
            session['role'] = user['role']

            flash(f'Welcome back, {user["full_name"]}!', 'success')
            if next_page and next_page.startswith('/'):
                return redirect(next_page)
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('index'))
        else:
            flash('Invalid username/email or password.', 'danger')
            return render_template('login.html', next=next_page)

    return render_template('login.html', next=next_page)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('full_name', None)
    session.pop('email', None)
    session.pop('role', None)
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/menu')
def menu():
    category_id = request.args.get('category', type=int)
    search_query = request.args.get('q', '').strip()
    sort_by = request.args.get('sort', 'name_asc')

    sql = '''
        SELECT f.*, c.name as category_name 
        FROM food_items f
        JOIN categories c ON f.category_id = c.id
        WHERE 1=1
    '''
    params = []

    if category_id:
        sql += " AND f.category_id = ?"
        params.append(category_id)

    if search_query:
        sql += " AND (f.name LIKE ? OR f.description LIKE ?)"
        params.append(f"%{search_query}%")
        params.append(f"%{search_query}%")

    if sort_by == 'price_asc':
        sql += " ORDER BY f.price ASC"
    elif sort_by == 'price_desc':
        sql += " ORDER BY f.price DESC"
    else:
        sql += " ORDER BY f.name ASC"

    food_items = query_db(sql, params)
    cats = query_db("SELECT * FROM categories ORDER BY name ASC")
    
    selected_category = None
    if category_id:
        selected_category = query_db("SELECT * FROM categories WHERE id = ?", (category_id,), one=True)

    return render_template(
        'menu.html',
        food_items=food_items,
        categories_list=cats,
        selected_category_id=category_id,
        selected_category=selected_category,
        search_query=search_query,
        sort_by=sort_by
    )

@app.route('/food/<int:item_id>')
def food_detail(item_id):
    item = query_db('''
        SELECT f.*, c.name as category_name, c.description as category_desc
        FROM food_items f
        JOIN categories c ON f.category_id = c.id
        WHERE f.id = ?
    ''', (item_id,), one=True)

    if not item:
        abort(404)

    related_items = query_db('''
        SELECT f.*, c.name as category_name
        FROM food_items f
        JOIN categories c ON f.category_id = c.id
        WHERE f.category_id = ? AND f.id != ? AND f.is_available = 1
        LIMIT 3
    ''', (item['category_id'], item_id))

    return render_template('food_detail.html', item=item, related_items=related_items)

# ----------------- CART & CHECKOUT ----------------- #

@app.route('/cart')
def view_cart():
    cart_details = get_cart_details()
    return render_template('cart.html', cart=cart_details)

@app.route('/cart/add', methods=['POST'])
def add_to_cart():
    item_id = request.form.get('item_id', type=int)
    try:
        quantity = int(request.form.get('quantity', 1))
    except ValueError:
        quantity = 1

    if quantity < 1:
        quantity = 1

    if not item_id:
        flash('Invalid product specified.', 'danger')
        return redirect(url_for('menu'))

    item = query_db("SELECT * FROM food_items WHERE id = ?", (item_id,), one=True)
    if not item or not item['is_available']:
        flash('Sorry, this food item is currently unavailable.', 'danger')
        return redirect(url_for('menu'))

    cart = session.get('cart', {})
    item_key = str(item_id)
    current_qty = cart.get(item_key, 0)
    cart[item_key] = current_qty + quantity

    session['cart'] = cart
    session.modified = True

    flash(f'Added {quantity}x "{item["name"]}" to your cart.', 'success')
    
    referrer = request.referrer
    if referrer and ('menu' in referrer or 'food' in referrer):
        return redirect(referrer)
    return redirect(url_for('view_cart'))

@app.route('/cart/update', methods=['POST'])
def update_cart():
    item_id = request.form.get('item_id', type=int)
    action = request.form.get('action')
    try:
        new_quantity = int(request.form.get('quantity', 0))
    except ValueError:
        new_quantity = 0

    if not item_id:
        return redirect(url_for('view_cart'))

    cart = session.get('cart', {})
    item_key = str(item_id)

    if item_key in cart:
        if action == 'increase':
            cart[item_key] += 1
        elif action == 'decrease':
            cart[item_key] -= 1
            if cart[item_key] <= 0:
                cart.pop(item_key)
        elif action == 'set':
            if new_quantity > 0:
                cart[item_key] = new_quantity
            else:
                cart.pop(item_key)

        session['cart'] = cart
        session.modified = True
        flash('Cart updated.', 'info')

    return redirect(url_for('view_cart'))

@app.route('/cart/remove', methods=['POST'])
def remove_from_cart():
    item_id = request.form.get('item_id', type=int)
    if item_id:
        cart = session.get('cart', {})
        item_key = str(item_id)
        if item_key in cart:
            cart.pop(item_key)
            session['cart'] = cart
            session.modified = True
            flash('Item removed from cart.', 'info')

    return redirect(url_for('view_cart'))

@app.route('/cart/clear', methods=['POST'])
def clear_cart():
    session['cart'] = {}
    session.modified = True
    flash('Your cart has been cleared.', 'info')
    return redirect(url_for('view_cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart_details = get_cart_details()
    if not cart_details['items']:
        flash('Your cart is empty. Please add food items before checking out.', 'warning')
        return redirect(url_for('menu'))

    user = query_db("SELECT * FROM users WHERE id = ?", (session['user_id'],), one=True)

    if request.method == 'POST':
        customer_name = request.form.get('customer_name', '').strip()
        customer_phone = request.form.get('customer_phone', '').strip()
        delivery_address = request.form.get('delivery_address', '').strip()
        notes = request.form.get('notes', '').strip()

        if not customer_name or not customer_phone or not delivery_address:
            flash('Please fill in all required delivery fields.', 'danger')
            return render_template('checkout.html', cart=cart_details, user=user)

        # Place Order inside DB Transaction
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO orders (user_id, total_amount, customer_name, customer_phone, delivery_address, notes, status)
                VALUES (?, ?, ?, ?, ?, ?, 'Pending')
            ''', (session['user_id'], cart_details['total'], customer_name, customer_phone, delivery_address, notes))

            order_id = cursor.lastrowid

            for item in cart_details['items']:
                cursor.execute('''
                    INSERT INTO order_items (order_id, food_item_id, item_name, unit_price, quantity, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (order_id, item['id'], item['name'], item['price'], item['quantity'], item['subtotal']))

            conn.commit()
            conn.close()

            # Clear cart after successful order
            session['cart'] = {}
            session.modified = True

            flash('Your order has been placed successfully!', 'success')
            return redirect(url_for('order_confirmation', order_id=order_id))

        except Exception as e:
            conn.rollback()
            conn.close()
            flash('An error occurred while processing your order. Please try again.', 'danger')
            return render_template('checkout.html', cart=cart_details, user=user)

    return render_template('checkout.html', cart=cart_details, user=user)

@app.route('/order-confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    order = query_db("SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, session['user_id']), one=True)
    if not order and session.get('role') != 'admin':
        abort(404)
    if not order:
        order = query_db("SELECT * FROM orders WHERE id = ?", (order_id,), one=True)
        if not order:
            abort(404)

    order_items = query_db("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
    return render_template('order_confirmation.html', order=order, order_items=order_items)

@app.route('/orders')
@login_required
def user_orders():
    orders = query_db('''
        SELECT o.*, COUNT(oi.id) as item_count 
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        WHERE o.user_id = ?
        GROUP BY o.id
        ORDER BY o.created_at DESC
    ''', (session['user_id'],))
    return render_template('orders.html', orders=orders)

@app.route('/orders/<int:order_id>')
@login_required
def user_order_detail(order_id):
    order = query_db("SELECT * FROM orders WHERE id = ?", (order_id,), one=True)
    if not order:
        abort(404)

    # Security check: User can only view their own order unless admin
    if order['user_id'] != session['user_id'] and session.get('role') != 'admin':
        flash('Unauthorized access to order details.', 'danger')
        return redirect(url_for('user_orders'))

    order_items = query_db("SELECT * FROM order_items WHERE order_id = ?", (order_id,))
    return render_template('order_detail.html', order=order, order_items=order_items)


# ----------------- ADMIN ROUTES ----------------- #

@app.route('/admin')
@admin_required
def admin_dashboard():
    total_sales = query_db("SELECT SUM(total_amount) as total FROM orders WHERE status != 'Cancelled'", one=True)['total'] or 0.0
    total_orders = query_db("SELECT COUNT(*) as count FROM orders", one=True)['count']
    pending_orders = query_db("SELECT COUNT(*) as count FROM orders WHERE status = 'Pending'", one=True)['count']
    total_food_items = query_db("SELECT COUNT(*) as count FROM food_items", one=True)['count']
    total_users = query_db("SELECT COUNT(*) as count FROM users WHERE role = 'customer'", one=True)['count']

    recent_orders = query_db('''
        SELECT o.*, u.username 
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC LIMIT 5
    ''')

    return render_template(
        'admin/dashboard.html',
        total_sales=round(total_sales, 2),
        total_orders=total_orders,
        pending_orders=pending_orders,
        total_food_items=total_food_items,
        total_users=total_users,
        recent_orders=recent_orders
    )

@app.route('/admin/orders')
@admin_required
def admin_orders():
    status_filter = request.args.get('status', '').strip()
    
    if status_filter:
        orders = query_db('''
            SELECT o.*, u.username, u.email 
            FROM orders o
            JOIN users u ON o.user_id = u.id
            WHERE o.status = ?
            ORDER BY o.created_at DESC
        ''', (status_filter,))
    else:
        orders = query_db('''
            SELECT o.*, u.username, u.email 
            FROM orders o
            JOIN users u ON o.user_id = u.id
            ORDER BY o.created_at DESC
        ''')

    statuses = ['Pending', 'Confirmed', 'Preparing', 'Out for Delivery', 'Delivered', 'Cancelled']
    return render_template('admin/orders.html', orders=orders, statuses=statuses, current_status=status_filter)

@app.route('/admin/orders/<int:order_id>/status', methods=['POST'])
@admin_required
def update_order_status(order_id):
    new_status = request.form.get('status')
    valid_statuses = ['Pending', 'Confirmed', 'Preparing', 'Out for Delivery', 'Delivered', 'Cancelled']
    
    if new_status in valid_statuses:
        execute_db('''
            UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (new_status, order_id))
        flash(f'Order #{order_id} status updated to "{new_status}".', 'success')
    else:
        flash('Invalid status provided.', 'danger')

    return redirect(request.referrer or url_for('admin_orders'))

@app.route('/admin/food-items')
@admin_required
def admin_food_items():
    food_items = query_db('''
        SELECT f.*, c.name as category_name 
        FROM food_items f
        JOIN categories c ON f.category_id = c.id
        ORDER BY c.name ASC, f.name ASC
    ''')
    return render_template('admin/food_items.html', food_items=food_items)

@app.route('/admin/food-items/add', methods=['GET', 'POST'])
@admin_required
def add_food_item():
    categories_list = query_db("SELECT * FROM categories ORDER BY name ASC")

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        category_id = request.form.get('category_id', type=int)
        try:
            price = float(request.form.get('price', 0))
        except ValueError:
            price = 0.0
        image_path = request.form.get('image_path', '').strip() or 'static/images/pizza_margherita.jpg'
        is_available = 1 if request.form.get('is_available') else 0

        if not name or not category_id or price <= 0:
            flash('Please provide a valid name, category, and positive price.', 'danger')
            return render_template('admin/food_form.html', categories_list=categories_list, item=None)

        execute_db('''
            INSERT INTO food_items (name, description, category_id, price, image_path, is_available)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, description, category_id, price, image_path, is_available))

        flash(f'Food item "{name}" created successfully.', 'success')
        return redirect(url_for('admin_food_items'))

    return render_template('admin/food_form.html', categories_list=categories_list, item=None)

@app.route('/admin/food-items/<int:item_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_food_item(item_id):
    item = query_db("SELECT * FROM food_items WHERE id = ?", (item_id,), one=True)
    if not item:
        abort(404)

    categories_list = query_db("SELECT * FROM categories ORDER BY name ASC")

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        category_id = request.form.get('category_id', type=int)
        try:
            price = float(request.form.get('price', 0))
        except ValueError:
            price = 0.0
        image_path = request.form.get('image_path', '').strip() or item['image_path']
        is_available = 1 if request.form.get('is_available') else 0

        if not name or not category_id or price <= 0:
            flash('Please provide a valid name, category, and positive price.', 'danger')
            return render_template('admin/food_form.html', categories_list=categories_list, item=item)

        execute_db('''
            UPDATE food_items 
            SET name = ?, description = ?, category_id = ?, price = ?, image_path = ?, is_available = ?
            WHERE id = ?
        ''', (name, description, category_id, price, image_path, is_available, item_id))

        flash(f'Food item "{name}" updated successfully.', 'success')
        return redirect(url_for('admin_food_items'))

    return render_template('admin/food_form.html', categories_list=categories_list, item=item)

@app.route('/admin/food-items/<int:item_id>/toggle', methods=['POST'])
@admin_required
def toggle_food_item_availability(item_id):
    item = query_db("SELECT * FROM food_items WHERE id = ?", (item_id,), one=True)
    if item:
        new_status = 0 if item['is_available'] else 1
        execute_db("UPDATE food_items SET is_available = ? WHERE id = ?", (new_status, item_id))
        status_str = "available" if new_status else "unavailable"
        flash(f'"{item["name"]}" marked as {status_str}.', 'info')
    return redirect(url_for('admin_food_items'))

@app.route('/admin/food-items/<int:item_id>/delete', methods=['POST'])
@admin_required
def delete_food_item(item_id):
    item = query_db("SELECT * FROM food_items WHERE id = ?", (item_id,), one=True)
    if item:
        execute_db("DELETE FROM food_items WHERE id = ?", (item_id,))
        flash(f'Food item "{item["name"]}" deleted.', 'success')
    return redirect(url_for('admin_food_items'))

@app.route('/admin/users')
@admin_required
def admin_users():
    users = query_db("SELECT * FROM users ORDER BY created_at DESC")
    return render_template('admin/users.html', users=users)

# ----------------- ERROR HANDLERS ----------------- #

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

def find_available_port(start_port=5000, max_attempts=50):
    import socket
    for p in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('127.0.0.1', p))
                return p
            except OSError:
                continue
    return start_port

if __name__ == '__main__':
    env_port = os.environ.get('PORT')
    if env_port:
        port = int(env_port)
    else:
        port = find_available_port(5000)
        os.environ['PORT'] = str(port)

    print(f" * Starting Savor & Bite Online Food Ordering System on http://127.0.0.1:{port}")
    app.run(host='127.0.0.1', port=port, debug=True)
