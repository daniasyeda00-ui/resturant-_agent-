
import os
from langchain_groq import ChatGroq


def get_llm():
    """Groq model ko LangChain chat model ke taur par initialize karta hai."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY .env file mein set karein.")

    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=api_key,
    )
