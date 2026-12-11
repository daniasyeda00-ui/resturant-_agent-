<<<<<<< HEAD
import sqlite3

c = sqlite3.connect("data/restaurant.db")
try:
    c.execute("ALTER TABLE customers ADD COLUMN location TEXT")
    c.commit()
    print("Location added successfully!")
except Exception as e:
    print("Error:", e)

print(c.execute("PRAGMA table_info(customers)").fetchall())
c.close()
import sqlite3
c = sqlite3.connect("data/restaurant.db")
try:
    c.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'COD'")
    c.commit()
    print("payment_method added!")
except Exception as e:
    print("Error:", e)
c.close()
=======
import sqlite3

c = sqlite3.connect("data/restaurant.db")
try:
    c.execute("ALTER TABLE customers ADD COLUMN location TEXT")
    c.commit()
    print("Location added successfully!")
except Exception as e:
    print("Error:", e)

print(c.execute("PRAGMA table_info(customers)").fetchall())
c.close()
import sqlite3
c = sqlite3.connect("data/restaurant.db")
try:
    c.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'COD'")
    c.commit()
    print("payment_method added!")
except Exception as e:
    print("Error:", e)
c.close()
>>>>>>> 6d183189199c5f407ddf60c59a232f870570358e
