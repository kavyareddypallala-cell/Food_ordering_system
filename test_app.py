import unittest
import os
import tempfile
import sys
from werkzeug.security import generate_password_hash

# Ensure current directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from utils.database import init_db, get_db_connection, query_db, execute_db

class OnlineFoodOrderingTestCase(unittest.TestCase):

    def setUp(self):
        """Set up temporary database and test client before each test."""
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test_secret_key'
        app.config['DATABASE_PATH'] = self.db_path

        self.app = app.test_client()

        # Re-initialize test DB
        with app.app_context():
            init_db(db_path=self.db_path)

    def tearDown(self):
        """Clean up temporary database after each test."""
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    # ----------------- HELPER METHODS ----------------- #

    def register_user(self, username, email, password, full_name, phone="1234567890", address="123 Test St"):
        return self.app.post('/register', data=dict(
            username=username,
            email=email,
            password=password,
            confirm_password=password,
            full_name=full_name,
            phone=phone,
            address=address
        ), follow_redirects=True)

    def login(self, username_or_email, password):
        return self.app.post('/login', data=dict(
            username_or_email=username_or_email,
            password=password
        ), follow_redirects=True)

    def logout(self):
        return self.app.get('/logout', follow_redirects=True)

    # ----------------- TESTS ----------------- #

    def test_database_initialization_and_seed(self):
        """Test database table creation and initial seed data."""
        with app.app_context():
            categories = query_db("SELECT * FROM categories", db_path=self.db_path)
            self.assertGreaterEqual(len(categories), 6)

            food_items = query_db("SELECT * FROM food_items", db_path=self.db_path)
            self.assertGreaterEqual(len(food_items), 15)

            admin = query_db("SELECT * FROM users WHERE username = 'admin'", db_path=self.db_path, one=True)
            self.assertIsNotNone(admin)
            self.assertEqual(admin['role'], 'admin')

    def test_homepage(self):
        """Test home page loads successfully."""
        rv = self.app.get('/')
        self.assertEqual(rv.status_code, 200)
        self.assertIn(b'Savor', rv.data)
        self.assertIn(b'Explore Categories', rv.data)

    def test_user_registration_and_login(self):
        """Test user registration, duplicate prevention, and login flow."""
        # 1. Register new user
        rv = self.register_user('alice', 'alice@example.com', 'password123', 'Alice Cooper')
        self.assertIn(b'Registration successful', rv.data)

        # 2. Prevent duplicate username
        rv_dup = self.register_user('alice', 'another@example.com', 'password123', 'Alice Duplicate')
        self.assertIn(b'already taken', rv_dup.data)

        # 3. Log in with new user
        rv_login = self.login('alice', 'password123')
        self.assertIn(b'Welcome back, Alice Cooper', rv_login.data)

        # 4. Log out
        rv_logout = self.logout()
        self.assertIn(b'logged out successfully', rv_logout.data)

    def test_menu_search_and_filter(self):
        """Test menu page search and category filtering."""
        # Search query
        rv_search = self.app.get('/menu?q=Margherita')
        self.assertEqual(rv_search.status_code, 200)
        self.assertIn(b'Margherita Supreme', rv_search.data)

        # Category filter (e.g. Pizza category ID 1)
        rv_cat = self.app.get('/menu?category=1')
        self.assertEqual(rv_cat.status_code, 200)
        self.assertIn(b'Pizza', rv_cat.data)

    def test_cart_operations(self):
        """Test adding, updating, and removing items in shopping cart."""
        # Add item 1 to cart
        rv_add = self.app.post('/cart/add', data=dict(item_id=1, quantity=2), follow_redirects=True)
        self.assertEqual(rv_add.status_code, 200)
        self.assertIn(b'Added 2x', rv_add.data)

        # View cart
        rv_cart = self.app.get('/cart')
        self.assertIn(b'Shopping Cart', rv_cart.data)
        self.assertIn(b'Margherita Supreme', rv_cart.data)

        # Update cart quantity (increase)
        rv_update = self.app.post('/cart/update', data=dict(item_id=1, action='increase'), follow_redirects=True)
        self.assertIn(b'Cart updated', rv_update.data)

        # Remove item from cart
        rv_remove = self.app.post('/cart/remove', data=dict(item_id=1), follow_redirects=True)
        self.assertIn(b'Item removed from cart', rv_remove.data)

    def test_checkout_and_order_placement(self):
        """Test order placement workflow from cart to confirmation."""
        # Log in as demo customer
        self.login('john_doe', 'password123')

        # Add food item to cart
        self.app.post('/cart/add', data=dict(item_id=1, quantity=2), follow_redirects=True)

        # Submit checkout form
        rv_checkout = self.app.post('/checkout', data=dict(
            customer_name='John Doe',
            customer_phone='+1 555-0198',
            delivery_address='123 Test Avenue, Suite 100',
            notes='Leave at front porch'
        ), follow_redirects=True)

        self.assertEqual(rv_checkout.status_code, 200)
        self.assertIn(b'Order Successfully Placed', rv_checkout.data)

    def test_admin_authorization(self):
        """Test protection of admin routes against unauthorized users."""
        # 1. Anonymous user trying to access admin dashboard
        rv = self.app.get('/admin', follow_redirects=True)
        self.assertIn(b'Please log in to access', rv.data)

        # 2. Customer user trying to access admin dashboard
        self.register_user('customer_bob', 'bob@example.com', 'password123', 'Bob Customer')
        self.login('customer_bob', 'password123')
        rv_cust = self.app.get('/admin', follow_redirects=True)
        self.assertIn(b'Access denied. Administrator privileges required.', rv_cust.data)

        # 3. Admin user accessing admin dashboard
        self.logout()
        self.login('admin', 'admin123')
        rv_admin = self.app.get('/admin')
        self.assertEqual(rv_admin.status_code, 200)
        self.assertIn(b'System Overview', rv_admin.data)

    def test_admin_food_management(self):
        """Test admin adding, editing, toggling, and deleting food items."""
        self.login('admin', 'admin123')

        # Add food item
        rv_add = self.app.post('/admin/food-items/add', data=dict(
            name='Test Garlic Bread',
            category_id=1,
            price=6.99,
            description='Crispy baked garlic baguette',
            image_path='static/images/pizza_margherita.jpg',
            is_available='1'
        ), follow_redirects=True)
        self.assertIn(b'created successfully', rv_add.data)

        # Edit food item (assume item ID 21 or query created item)
        rv_edit = self.app.post('/admin/food-items/1/edit', data=dict(
            name='Margherita Supreme Ultra',
            category_id=1,
            price=15.99,
            description='Updated description',
            image_path='static/images/pizza_margherita.jpg',
            is_available='1'
        ), follow_redirects=True)
        self.assertIn(b'updated successfully', rv_edit.data)

        # Toggle availability
        rv_toggle = self.app.post('/admin/food-items/1/toggle', follow_redirects=True)
        self.assertIn(b'marked as', rv_toggle.data)

if __name__ == '__main__':
    unittest.main()
