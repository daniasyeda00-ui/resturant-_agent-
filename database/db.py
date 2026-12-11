import sqlite3
from pathlib import Path
from datetime import datetime
from config import DB_PATH


def get_connection():
    """Create a safe SQLite database connection."""
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def _table_columns(db, table):
    return {row[1] for row in db.execute(f"PRAGMA table_info({table})").fetchall()}


def _migrate(db):
    """Purane database mein naye columns add karta hai. Purana data delete nahi hota."""
    if "location" not in _table_columns(db, "customers"):
        db.execute("ALTER TABLE customers ADD COLUMN location TEXT NOT NULL DEFAULT ''")
    if "payment_method" not in _table_columns(db, "orders"):
        db.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT NOT NULL DEFAULT 'COD'")
    try:
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_customers_name ON customers(name)")
    except sqlite3.IntegrityError:
        pass  # purane data mein same naam wale customers hon to index skip


def initialize_database():
    """Create all restaurant database tables."""

    with get_connection() as db:

        # CUSTOMERS TABLE
        db.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL DEFAULT '',
            phone TEXT NOT NULL DEFAULT '',
            location TEXT NOT NULL DEFAULT '',
            favorite_category TEXT DEFAULT 'General'
        )
        """)

        # PRODUCTS TABLE (menu items)
        db.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL CHECK(price >= 0),
            stock INTEGER NOT NULL CHECK(stock >= 0)
        )
        """)

        # ORDERS TABLE
        db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            tracking_status TEXT NOT NULL DEFAULT 'Pending Processing',
            payment_method TEXT NOT NULL DEFAULT 'COD',
            created_at TEXT NOT NULL,
            FOREIGN KEY(customer_id) REFERENCES customers(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """)

        # Purani table mein naye columns add karein
        _migrate(db)

        # SAMPLE RESTAURANT MENU (allergen wali info zaroori hai, allergy ke sawalon ke liye)
        samples = [
            ("Chicken Biryani", "main course", "Fragrant basmati rice cooked with spiced halal chicken, served with raita and salad. Contains dairy.", 9.99, 40),
            ("Chicken Karahi", "main course", "Halal chicken slow cooked with tomatoes, ginger and green chilies. Served with naan. Spicy.", 12.99, 25),
            ("Beef Burger", "fast food", "Halal beef patty with cheese, lettuce, tomato and special sauce on a toasted bun. Contains gluten and dairy.", 8.49, 60),
            ("Margherita Pizza", "pizza", "Thin crust pizza with tomato sauce, fresh mozzarella and basil. Vegetarian. Contains gluten and dairy.", 10.99, 30),
            ("Caesar Salad", "salad", "Crisp romaine lettuce, parmesan, croutons and Caesar dressing. Vegetarian. Contains gluten, dairy and eggs.", 6.99, 50),
            ("Veggie Wrap", "fast food", "Grilled seasonal vegetables with hummus in a soft tortilla. Vegetarian. Contains gluten.", 7.49, 45),
            ("Mango Lassi", "beverage", "Chilled yogurt drink blended with ripe mango and a hint of cardamom. Vegetarian. Contains dairy.", 3.49, 100),
            ("Chocolate Brownie", "dessert", "Warm dark chocolate brownie with walnuts. Contains nuts, gluten, dairy and eggs.", 4.99, 35),
        ]

        db.executemany("""
            INSERT OR IGNORE INTO products
            (name, category, description, price, stock)
            VALUES (?, ?, ?, ?, ?)
        """, samples)


# ADD CUSTOMER
def add_customer(name, email, phone, location):

    name = name.strip()
    email = email.strip()
    phone = phone.strip()
    location = location.strip()

    if not all([name, email, phone, location]):
        raise ValueError(
            "Name, email, phone and location are required."
        )

    with get_connection() as db:

        existing = db.execute(
            "SELECT id FROM customers WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            raise ValueError("Customer email already exists.")

        cursor = db.execute("""
            INSERT INTO customers
            (name, email, phone, location)
            VALUES (?, ?, ?, ?)
        """, (name, email, phone, location))

        return cursor.lastrowid


# GET ALL CUSTOMERS
def get_all_customers():

    with get_connection() as db:

        return db.execute("""
            SELECT id, name, email, phone, location,
                   favorite_category
            FROM customers
            ORDER BY id DESC
        """).fetchall()


# GET CUSTOMER BY ID
def get_customer(customer_id):

    with get_connection() as db:

        return db.execute("""
            SELECT id, name, email, phone, location,
                   favorite_category
            FROM customers
            WHERE id = ?
        """, (customer_id,)).fetchone()


# UPDATE CUSTOMER
def update_customer(customer_id, name, email, phone, location):

    if not all([
        name.strip(),
        email.strip(),
        phone.strip(),
        location.strip()
    ]):
        raise ValueError("All customer fields are required.")

    with get_connection() as db:

        db.execute("""
            UPDATE customers
            SET name = ?, email = ?, phone = ?, location = ?
            WHERE id = ?
        """, (
            name.strip(),
            email.strip(),
            phone.strip(),
            location.strip(),
            customer_id
        ))


# GET ALL PRODUCTS
def get_all_products():

    with get_connection() as db:

        return db.execute("""
            SELECT id, name, category, description, price, stock
            FROM products
            ORDER BY name
        """).fetchall()


# ADD ORDER
def add_order(customer_id, product_id, quantity):

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    with get_connection() as db:

        product = db.execute("""
            SELECT price, stock
            FROM products
            WHERE id = ?
        """, (product_id,)).fetchone()

        if not product:
            raise ValueError("Product not found.")

        price, stock = product

        if stock < quantity:
            raise ValueError("Not enough stock available.")

        customer = db.execute(
            "SELECT id FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if not customer:
            raise ValueError("Customer not found.")

        total = price * quantity

        cursor = db.execute("""
            INSERT INTO orders
            (customer_id, product_id, quantity, total,
             status, tracking_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            customer_id,
            product_id,
            quantity,
            total,
            "Pending",
            "Pending Processing",
            datetime.now().isoformat(timespec="seconds")
        ))

        db.execute("""
            UPDATE products
            SET stock = stock - ?
            WHERE id = ?
        """, (quantity, product_id))

        return cursor.lastrowid


# GET ALL ORDERS
def get_all_orders():

    with get_connection() as db:

        return db.execute("""
            SELECT
                orders.id,
                customers.name,
                customers.phone,
                customers.location,
                products.name,
                orders.quantity,
                orders.total,
                orders.status,
                orders.tracking_status,
                orders.created_at
            FROM orders
            JOIN customers
                ON orders.customer_id = customers.id
            JOIN products
                ON orders.product_id = products.id
            ORDER BY orders.id DESC
        """).fetchall()


# UPDATE ORDER STATUS
def update_order_status(order_id, status):

    allowed_statuses = [
        "Pending",
        "Preparing",
        "Delivered",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid order status.")

    with get_connection() as db:

        db.execute("""
            UPDATE orders
            SET status = ?, tracking_status = ?
            WHERE id = ?
        """, (status, status, order_id))


# CUSTOMER DHOONDO, NA MILE TO NAYA BANAO
def get_or_create_customer(name, email, phone, location):
    with get_connection() as db:
        row = db.execute(
            "SELECT id FROM customers WHERE email = ?", (email.strip(),)
        ).fetchone()
        if row:
            db.execute(
                "UPDATE customers SET name=?, phone=?, location=? WHERE id=?",
                (name.strip(), phone.strip(), location.strip(), row[0]),
            )
            return row[0]
    return add_customer(name, email, phone, location)