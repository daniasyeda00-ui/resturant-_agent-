
import os
from langchain_groq import ChatGroq


def get_llm():
    """Groq chat model initialize karta hai."""
    return ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY"),
    )
print("GROQ MODEL:", os.getenv("GROQ_MODEL"))
