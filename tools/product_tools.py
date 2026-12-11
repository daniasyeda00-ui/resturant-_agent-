from langchain_core.tools import tool
from database.db import get_connection

def make_product_tools(product_store):
    @tool
    def search_products(keyword: str = "", category: str = "", max_price: float = 0) -> str:
        """Exact SQL filters se menu items search karein: keyword, category (e.g. main course, dessert, beverage), max_price."""
        query = "SELECT name,category,price,stock FROM products WHERE 1=1"
        params = []
        if keyword:
            query += " AND (name LIKE ? OR description LIKE ?)"
            params += [f"%{keyword}%", f"%{keyword}%"]
        if category:
            query += " AND lower(category)=?"
            params.append(category.lower())
        if max_price > 0:
            query += " AND price<=?"
            params.append(max_price)
        with get_connection() as db:
            rows = db.execute(query, params).fetchall()
        if not rows:
            return "No products matched those filters."
        return "\n".join(f"{r[0]} | Category: {r[1]} | Price: ${r[2]:.2f} | Stock: {r[3]}" for r in rows)

    @tool
    def recommend_products(need: str) -> str:
        """Customer ki natural-language need (e.g. vegetarian, spicy, light meal) ke mutabiq FAISS semantic menu recommendations dein."""
        docs = product_store.similarity_search(need, k=3)
        lines = []
        with get_connection() as db:
            for doc in docs:
                row = db.execute("SELECT name,price,stock,description FROM products WHERE name=?",
                                 (doc.metadata["name"],)).fetchone()
                if row:
                    lines.append(f"{row[0]} | ${row[1]:.2f} | Stock: {row[2]} | {row[3]}")
        return "\n".join(lines) if lines else "No similar products found."

    @tool
    def get_product_details(product_name: str) -> str:
        """Exact menu item name se complete details lein (ingredients, allergens, price)."""
        with get_connection() as db:
            row = db.execute("SELECT name,category,description,price,stock FROM products WHERE lower(name)=lower(?)",
                             (product_name.strip(),)).fetchone()
        if not row:
            return f"Product '{product_name}' was not found."
        return f"Name: {row[0]}\nCategory: {row[1]}\nDescription: {row[2]}\nPrice: ${row[3]:.2f}\nIn Stock: {row[4]}"

    return [search_products, recommend_products, get_product_details]
