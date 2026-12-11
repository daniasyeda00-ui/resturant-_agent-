import sqlite3
from langchain_core.tools import tool
from database.db import get_connection

@tool
def add_customer(name: str, favorite_category: str = "General", email: str = "", phone: str = "", location: str = "") -> str:
    """Naya customer add karein. Zaroori hai: poora delivery address (ghar/flat number, street, area, shehar) aur email ya phone mein se kam az kam ek. In mein se kuch na ho to customer add na karein aur pehle maangein."""
    if not (location or "").strip():
        return f"Customer '{name}' ko add nahi kiya ja sakta. Pehle poora delivery address maangein (ghar/flat number, street, area, shehar)."
    if not (email or "").strip() and not (phone or "").strip():
        return f"Customer '{name}' ko add nahi kiya ja sakta. Pehle phone number (country code ke saath) ya email maangein."
    try:
        with get_connection() as db:
            db.execute("INSERT INTO customers(name,email,phone,location,favorite_category) VALUES(?,?,?,?,?)",
                       (name.strip(), email.strip(), phone.strip(), location.strip(), favorite_category))
        return f"Customer '{name}' added successfully."
    except sqlite3.IntegrityError:
        return f"Customer '{name}' already exists."

@tool
def find_customer(name: str) -> str:
    """Customer ko name se search karke contact aur delivery address return karein."""
    with get_connection() as db:
        row = db.execute("SELECT id,name,email,phone,location,favorite_category FROM customers WHERE lower(name)=lower(?)",
                         (name.strip(),)).fetchone()
    if not row:
        return f"Customer '{name}' was not found."
    return f"ID: {row[0]} | Name: {row[1]} | Email: {row[2] or 'N/A'} | Phone: {row[3] or 'N/A'} | Address: {row[4] or 'N/A'} | Favorite: {row[5]}"

@tool
def show_customers() -> str:
    """Database mein mojood tamam customers list karein."""
    with get_connection() as db:
        rows = db.execute("SELECT id,name,email,phone,location,favorite_category FROM customers ORDER BY id").fetchall()
    if not rows:
        return "There are no customers in the database."
    return "\n".join(f"ID: {r[0]} | Name: {r[1]} | Email: {r[2] or 'N/A'} | Phone: {r[3] or 'N/A'} | Address: {r[4] or 'N/A'} | Favorite: {r[5]}" for r in rows)

@tool
def update_customer(name: str, new_category: str = "", new_email: str = "", new_phone: str = "", new_location: str = "") -> str:
    """Customer ki category, email, phone ya delivery address update karein; blank fields unchanged rahengi."""
    fields, values = [], []
    for value, column in [(new_category, "favorite_category"), (new_email, "email"), (new_phone, "phone"), (new_location, "location")]:
        if value:
            fields.append(f"{column}=?")
            values.append(value.strip())
    if not fields:
        return "Update ke liye kam az kam aik non-empty field dein."
    values.append(name.strip())
    with get_connection() as db:
        cur = db.execute(f"UPDATE customers SET {', '.join(fields)} WHERE lower(name)=lower(?)", values)
    return f"Customer '{name}' updated." if cur.rowcount else f"Customer '{name}' was not found."

@tool
def delete_customer(name: str) -> str:
    """Customer ko delete karein; existing orders hon to database delete rok sakta hai."""
    try:
        with get_connection() as db:
            cur = db.execute("DELETE FROM customers WHERE lower(name)=lower(?)", (name.strip(),))
        return f"Customer '{name}' deleted." if cur.rowcount else f"Customer '{name}' was not found."
    except sqlite3.IntegrityError:
        return "Customer ke orders mojood hain; pehle order records handle karein."