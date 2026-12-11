from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from database.db import get_connection

def build_product_store(embeddings):
    """SQLite products ko documents mein badal kar semantic index banata hai."""
    with get_connection() as db:
        rows = db.execute(
            "SELECT name, category, description, price FROM products"
        ).fetchall()
    docs = [
        Document(
            page_content=f"{name}. Category: {category}. {description} Price: ${price:.2f}",
            metadata={"name": name},
        )
        for name, category, description, price in rows
    ]
    if not docs:
        raise RuntimeError("Product table empty hai; sample products insert nahi hue.")
    return FAISS.from_documents(docs, embeddings)
