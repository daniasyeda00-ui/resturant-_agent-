from langchain_core.tools import tool

def make_policy_tool(policy_store):
    @tool
    def search_store_policies(question: str) -> str:
        """FAISS policy knowledge base se refund, delivery, allergy, payment, cancellation, hours etc ka jawab dhoondein."""
        docs = policy_store.similarity_search(question, k=2)
        return "\n\n".join(doc.page_content for doc in docs) if docs else "No policy information found."
    return search_store_policies
