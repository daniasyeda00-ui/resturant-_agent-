
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = os.getenv(
    "DATABASE_PATH",
    str(BASE_DIR / "data" / "restaurant.db")
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash"
)

GOOGLE_EMBEDDING_MODEL = os.getenv(
    "GOOGLE_EMBEDDING_MODEL",
    "gemini-embedding-001"
)
