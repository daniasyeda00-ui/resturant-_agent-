from dotenv import load_dotenv
load_dotenv()

import os
from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError
from langsmith import traceable

from database.db import initialize_database
from llm.groq_client import get_llm
from llm.embeddings import get_embeddings
from rag.policy_rag import build_policy_store
from rag.product_rag import build_product_store
from tools.registry import build_tools
from langgraph_agent.agent import build_agent
from guardrails import check_input, check_output


def build_app():
    """Database, FAISS indexes, tools aur LangGraph agent ek hi baar tayyar karta hai."""
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY .env file mein set karein.")
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError("GOOGLE_API_KEY (embeddings ke liye) .env file mein set karein.")

    initialize_database()
    embeddings = get_embeddings()
    policy_store = build_policy_store(embeddings)
    product_store = build_product_store(embeddings)

    llm = get_llm()
    tools = build_tools(policy_store, product_store)
    return build_agent(llm, tools)


@traceable(name="restaurant_agent")
def process_question(agent, question: str, thread_id: str = "customer_001") -> dict:
    """Input guardrail -> agent (tools + memory) -> output guardrail. LangSmith mein trace hota hai."""

    # STEP 1: Input guardrail
    allowed, reason = check_input(question)
    if not allowed:
        return {"answer": "Request blocked: " + reason, "blocked": True}

    # STEP 2: Agent execution
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}
    result = agent.invoke({"messages": [HumanMessage(content=question)]}, config=config)
    answer = result["messages"][-1].text

    # STEP 3: Output guardrail
    allowed, reason = check_output(answer)
    if not allowed:
        return {"answer": "Response blocked by security policy.", "blocked": True}

    # STEP 4: Final response
    return {"answer": answer, "blocked": False}


def main():
    agent = build_app()
    thread_id = input("Customer/session ID (Enter for customer_001): ").strip() or "customer_001"
    while True:
        user_input = input("\nCustomer: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not user_input:
            continue
        try:
            result = process_question(agent, user_input, thread_id=thread_id)
            print("\nAI:", result["answer"])
        except GraphRecursionError:
            print("\nAI: Please precise your question... short question")
        except Exception as exc:
            print(f"\nError: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()