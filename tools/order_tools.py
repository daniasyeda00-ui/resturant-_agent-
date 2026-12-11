import os
import re
import sqlite3
from datetime import datetime, timedelta
from langchain_core.tools import tool
from database.db import get_connection
from whatsapp_sender import send_order_confirmation

PAYMENT_METHODS = {"cod": "COD", "cash": "COD", "cash on delivery": "COD",
                   "card": "Card", "online": "Online"}
CANCELLABLE = {"Processing Order", "Pending Processing"}


def _clean_phone(phone: str) -> str:
    """Number ko WhatsApp format (923001234567) mein badalta hai."""
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("00"):
        digits = digits[2:]
    if digits.startswith("0") and len(digits) == 11:   # 03001234567
        digits = "92" + digits[1:]
    if len(digits) == 10 and digits.startswith("3"):    # 3001234567
        digits = "92" + digits
    return digits


def _validate(name, phone, email, location):
    errors = []
    if len((name or "").strip()) < 2:
        errors.append("customer ka poora naam")
    if len(phone) < 11:
        errors.append("sahi phone number (jaise 03001234567)")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", (email or "").strip()):
        errors.append("sahi email address")
    if len((location or "").strip()) < 5:
        errors.append("mukammal delivery address (area aur city ke saath)")
    return errors


def _order_limit_error(db, phone, product_id, quantity):
    """Sirf bahut chhoti window (default 60 second) mein bilkul wahi order block karta hai,
    jo agent ke loop se bar bar save hone se rokta hai. Dobara order (kuch der baad) allowed hai."""
    window = int(os.getenv("DUPLICATE_WINDOW_SECONDS", "60"))
    if window <= 0:
        return None
    cutoff = (datetime.now() - timedelta(seconds=window)).isoformat(timespec="seconds")
    dup = db.execute(
        """SELECT o.id FROM orders o JOIN customers c ON c.id=o.customer_id
           WHERE c.phone=? AND o.product_id=? AND o.quantity=?
             AND o.status!='cancelled' AND o.created_at>=?
           ORDER BY o.id DESC LIMIT 1""",
        (phone, product_id, quantity, cutoff)).fetchone()
    if dup:
        return (f"Yeh order abhi abhi place ho chuka hai (Order #{dup[0]}). "
                "Dobara save nahi kiya gaya.")
    return None


def _get_or_create_customer(db, name, phone, email, location):
    """Phone ya email se purana customer dhoondo, warna naya banao.
    Agar naam kisi aur customer ka ho to ValueError uthata hai."""
    row = db.execute("SELECT id FROM customers WHERE phone=? OR lower(email)=lower(?)",
                     (phone, email)).fetchone()
    try:
        if row:
            db.execute("UPDATE customers SET name=?, phone=?, email=?, location=? WHERE id=?",
                       (name, phone, email, location, row[0]))
            return row[0]
        cur = db.execute("INSERT INTO customers(name, email, phone, location) VALUES(?,?,?,?)",
                         (name, email, phone, location))
        return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(
            f"Naam '{name}' pehle se kisi aur customer ke naam se save hai. "
            "Customer se poora naam ya koi alag naam poochein."
        )


def _send_whatsapp(phone, name, order_id, product, quantity, total):
    """WhatsApp confirmation 3 baar try karta hai."""
    for attempt in range(3):
        try:
            result = send_order_confirmation(phone, name, order_id, product, quantity, total)
            if result is not False:
                return "WhatsApp confirmation bhej di gayi hai."
            print(f"WhatsApp attempt {attempt + 1} failed: sender ne False return kiya")
        except Exception as e:
            print(f"WhatsApp attempt {attempt + 1} failed:", e)
    return "WhatsApp confirmation nahi ja saki, lekin order save ho gaya hai."


@tool
def show_menu() -> str:
    """Restaurant ka menu, qeemat aur available stock dikhayein. Order se pehle customer ko menu dikhane ke liye use karein."""
    with get_connection() as db:
        rows = db.execute("SELECT name, category, description, price, stock FROM products "
                          "ORDER BY category, name").fetchall()
    if not rows:
        return "Menu abhi khali hai."
    lines = []
    for name, cat, desc, price, stock in rows:
        status = "Available" if stock > 0 else "Sold out"
        lines.append(f"- {name} ({cat}) - ${price:.2f} - {desc or ''} [{status}]")
    return "Our Menu:\n" + "\n".join(lines)


@tool
def place_order(customer_name: str, phone: str, email: str, location: str,
                product_name: str, quantity: int = 1, payment_method: str = "COD") -> str:
    """Food order place karein. Order se PEHLE customer se yeh sab zaroor poochein:
    poora naam, phone number, email, mukammal delivery address (location), item ka naam,
    quantity aur payment method (COD, Card ya Online; default COD).
    Customer khud database mein save/update hota hai aur WhatsApp confirmation jati hai."""
    name = (customer_name or "").strip()
    phone = _clean_phone(phone)
    email = (email or "").strip().lower()
    location = (location or "").strip()

    errors = _validate(name, phone, email, location)
    if errors:
        return "Order abhi place nahi hua. Customer se yeh maangein: " + ", ".join(errors) + "."
    if quantity <= 0:
        return "Quantity kam az kam 1 honi chahiye."

    method = PAYMENT_METHODS.get((payment_method or "COD").strip().lower())
    if not method:
        return "Payment method sirf COD, Card ya Online ho sakta hai."

    with get_connection() as db:
        product = db.execute("SELECT id, name, price, stock FROM products WHERE lower(name)=lower(?)",
                             (product_name.strip(),)).fetchone()
        if not product:
            return f"'{product_name}' menu mein nahi hai. Customer ko show_menu se menu dikhayein."
        product_id, real_name, price, stock = product
        if stock < quantity:
            return f"Maazrat, {real_name} ke sirf {stock} available hain."

        limit_error = _order_limit_error(db, phone, product_id, quantity)
        if limit_error:
            return limit_error

        try:
            customer_id = _get_or_create_customer(db, name, phone, email, location)
        except ValueError as exc:
            return str(exc)

        total = round(price * quantity, 2)
        now = datetime.now().isoformat(timespec="seconds")
        cur = db.execute(
            """INSERT INTO orders(customer_id, product_id, quantity, total, status,
                                  tracking_status, created_at, payment_method)
               VALUES(?,?,?,?,?,?,?,?)""",
            (customer_id, product_id, quantity, total, "placed", "Processing Order", now, method))
        order_id = cur.lastrowid
        db.execute("UPDATE products SET stock=stock-? WHERE id=?", (quantity, product_id))

    whatsapp = _send_whatsapp(phone, name, order_id, real_name, quantity, total)

    return (f"Order #{order_id} confirmed!\n"
            f"Customer: {name} | Phone: {phone} | Email: {email}\n"
            f"Delivery address: {location}\n"
            f"Item: {quantity} x {real_name} | Total: ${total:.2f}\n"
            f"Payment: {method} | Tracking: Processing Order\n{whatsapp}")


@tool
def get_order_status(order_id: int) -> str:
    """Order ID se order ki poori tafseel aur tracking status check karein."""
    with get_connection() as db:
        row = db.execute(
            """SELECT o.id, c.name, c.phone, c.location, p.name, o.quantity, o.total,
                      o.status, o.tracking_status, o.created_at, o.payment_method
               FROM orders o JOIN customers c ON c.id=o.customer_id
               JOIN products p ON p.id=o.product_id WHERE o.id=?""", (order_id,)).fetchone()
    if not row:
        return f"Order #{order_id} nahi mila."
    return (f"Order #{row[0]} | Customer: {row[1]} | Phone: {row[2]} | Address: {row[3]} | "
            f"{row[4]} x{row[5]} | Total: ${row[6]:.2f} | Payment: {row[10] or 'COD'} | "
            f"Status: {row[7]} | Tracking: {row[8]} | Date: {row[9]}")


@tool
def show_customer_orders(phone_or_name: str) -> str:
    """Customer ke phone number ya naam se us ke tamam orders dikhayein."""
    key = phone_or_name.strip()
    phone_key = _clean_phone(key)
    with get_connection() as db:
        rows = db.execute(
            """SELECT o.id, p.name, o.quantity, o.total, o.status, o.tracking_status, o.payment_method
               FROM orders o JOIN customers c ON c.id=o.customer_id
               JOIN products p ON p.id=o.product_id
               WHERE (? <> '' AND c.phone=?) OR lower(c.name)=lower(?)
               ORDER BY o.id DESC""",
            (phone_key, phone_key, key)).fetchall()
    if not rows:
        return f"'{phone_or_name}' ke liye koi order nahi mila."
    return "\n".join(f"Order #{r[0]} | {r[1]} x{r[2]} | ${r[3]:.2f} | Payment: {r[6] or 'COD'} | "
                     f"Status: {r[4]} | Tracking: {r[5]}" for r in rows)


@tool
def update_tracking_status(order_id: int, new_tracking_status: str) -> str:
    """Order tracking update karein, jaise Preparing, Out for Delivery, Delivered."""
    with get_connection() as db:
        row = db.execute("SELECT status FROM orders WHERE id=?", (order_id,)).fetchone()
        if not row:
            return f"Order #{order_id} nahi mila."
        if row[0] == "cancelled":
            return "Cancelled order ka tracking update nahi ho sakta."
        status = "delivered" if new_tracking_status.strip().lower() == "delivered" else row[0]
        db.execute("UPDATE orders SET tracking_status=?, status=? WHERE id=?",
                   (new_tracking_status.strip(), status, order_id))
    return f"Order #{order_id} ka tracking '{new_tracking_status}' kar diya gaya."


@tool
def cancel_order(order_id: int) -> str:
    """Order cancel karein agar kitchen mein abhi tayyar hona shuru nahi hua; stock wapas ho jata hai."""
    with get_connection() as db:
        row = db.execute("SELECT product_id, quantity, status, tracking_status FROM orders WHERE id=?",
                         (order_id,)).fetchone()
        if not row:
            return f"Order #{order_id} nahi mila."
        if row[2] != "placed" or row[3] not in CANCELLABLE:
            return f"Order #{order_id} cancel nahi ho sakta, kyun ke woh tayyar ho raha hai ya bhej diya gaya hai."
        db.execute("UPDATE orders SET status='cancelled', tracking_status='Cancelled' WHERE id=?", (order_id,))
        db.execute("UPDATE products SET stock=stock+? WHERE id=?", (row[1], row[0]))
    return f"Order #{order_id} cancel ho gaya aur stock wapas aa gaya."