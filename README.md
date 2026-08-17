# Savor & Bite - Online Food Ordering System

A full-stack, responsive, and secure web application for online food ordering built with **Python 3**, **Flask**, **SQLite**, **Jinja2**, **HTML5**, **Vanilla CSS3**, and **JavaScript**.

---

## 🌟 Project Overview

**Savor & Bite** is an Online Food Ordering System designed for modern restaurant ordering. It allows customers to browse food menus, search and filter dishes by category, manage a real-time persistent shopping cart, submit delivery details, place orders, and track order statuses. It also features a protected Administrator Panel allowing restaurant managers to manage food menu items, track all customer orders, update delivery statuses, and view registered user accounts.

---

## ✨ Key Features

### 👤 Customer Features
- **User Authentication**: Secure registration and login with Werkzeug password hashing and Flask session management.
- **Interactive Food Menu**: Browse food categories (*Pizza, Burgers, Indian, Chinese, Desserts, Beverages*), filter by cuisine, and search by keywords.
- **Food Detail View**: View item descriptions, prices, availability badges, and select item quantities.
- **Persistent Shopping Cart**: Real-time cart calculations (subtotal, 8% tax, delivery fees), quantity increase/decrease controls, and instant item removal.
- **Streamlined Checkout**: Pre-filled customer profile details, validation of required delivery fields, and atomic order creation.
- **Order Tracking & History**: View personal order history with order ID, date, status badges (*Pending, Confirmed, Preparing, Out for Delivery, Delivered, Cancelled*), and itemized order breakdowns.
- **Custom Error Handling**: Friendly HTML error pages for 404 Not Found, 403 Forbidden, and 500 Internal Server Error.

### 🛡️ Restaurant Admin Features
- **Admin Dashboard**: System metrics overview displaying total revenue, order counts, pending order alerts, food menu item counts, and registered user stats.
- **Order Management**: View all customer orders across the platform, filter by status, and update live order fulfillment statuses.
- **Menu Management**: Add new food items, edit item details/prices, delete items, and toggle item availability (Available / Sold Out).
- **User Directory**: View all registered customer accounts, email addresses, phone numbers, and registration timestamps.
- **Authorization Enforcement**: Route decorators ensuring customers cannot access administrator features.

---

## 🛠️ Technology Stack

- **Backend**: Python 3, Flask, Werkzeug
- **Database**: SQLite3 with thread-safe connection context handlers and parameterized SQL queries
- **Frontend**: HTML5, Jinja2 template engine, Vanilla CSS3 (Custom Properties, Flexbox, CSS Grid), JavaScript (ES6)
- **Icons & Media**: FontAwesome vector icons & custom SVG food illustrations
- **Testing**: Python `unittest` framework

---

## 📁 Project Structure

```
event_food_ordering/
│
├── app.py                      # Main Flask application & route handlers
├── requirements.txt            # Project dependencies (Flask, Werkzeug)
├── README.md                   # Complete system documentation
├── .gitignore                  # Git ignore file for temp files & DBs
├── test_app.py                 # Automated unit test suite
├── generate_assets.py          # SVG graphics generator script
├── food_ordering.db            # SQLite Database (auto-generated on app start)
│
├── utils/
│   ├── __init__.py
│   └── database.py             # SQLite helper module, schema & seed data
│
├── templates/
│   ├── base.html               # Main layout template with navbar & footer
│   ├── index.html              # Homepage with hero section & featured items
│   ├── login.html              # User login page
│   ├── register.html           # User registration page
│   ├── menu.html               # Food menu with search & category filters
│   ├── food_detail.html        # Individual food item details page
│   ├── cart.html               # Shopping cart & order summary
│   ├── checkout.html           # Delivery details checkout form
│   ├── order_confirmation.html # Order success page
│   ├── orders.html             # User order history
│   ├── order_detail.html       # Itemized order detail page
│   ├── 404.html                # Custom 404 Not Found page
│   ├── 403.html                # Custom 403 Forbidden page
│   ├── 500.html                # Custom 500 Server Error page
│   └── admin/
│       ├── admin_base.html     # Admin layout template with sidebar navigation
│       ├── dashboard.html      # Admin dashboard stats & recent orders
│       ├── orders.html         # Admin order management & status updates
│       ├── food_items.html     # Admin food items menu management
│       ├── food_form.html      # Shared form for adding/editing food items
│       └── users.html          # Registered users directory
│
└── static/
    ├── css/
    │   └── style.css           # Custom modern responsive CSS styles
    ├── js/
    │   └── script.js           # Client-side interactive scripts
    └── images/                 # Local SVG/JPG food and category images
```

---

## 🚀 Setup & Installation Instructions

### 1. Prerequisites
- Python 3.8 or higher installed on your system.

### 2. Navigate to Project Directory
```bash
cd event_food_ordering
```

### 3. Create & Activate Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Generate Image Assets (Optional / Automatic)
```bash
python generate_assets.py
```

---

## 🔑 Database Initialization & Default Credentials

The database initializes automatically when `app.py` is executed for the first time.

### Default Seed Accounts:

| Account Type | Username | Password | Role | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | `admin` | Full access to `/admin` dashboard, order status updates, & menu editing. |
| **Customer** | `john_doe` | `password123` | `customer` | Pre-populated demo customer with sample address & phone. |

---

## 🏃 Running the Application

To start the Flask development server:

```bash
python app.py
```

Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧪 Running Automated Unit Tests

To run the complete test suite:

```bash
python -m unittest test_app.py
```

The test suite validates database initialization, user registration, authentication, search/filtering, cart operations, checkout processing, order history authorization, and admin controls.

---

## 🔒 Security Practices Implemented

- **Password Hashing**: Stored using Werkzeug's `generate_password_hash` with secure PBKDF2/SHA256 salt hashing.
- **SQL Injection Prevention**: All SQLite queries use parameterized placeholders (`?`).
- **Session Security**: Session data stored server-side with configurable secret key (`FLASK_SECRET_KEY`).
- **Authorization Guardrails**: Protected endpoints use `@login_required` and `@admin_required` decorators.
- **Cross-User Data Isolation**: Order details endpoint verifies user ownership before displaying order data.

---

## 👤 Author & Acknowledgments

- **Project**: Online Food Ordering System
- **Framework**: Python Flask & SQLite
- **Developed for**: Portfolio / Internship Demonstration
