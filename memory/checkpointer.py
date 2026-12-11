from langgraph.checkpoint.memory import MemorySaver

def get_checkpointer():
    """MemorySaver process ke andar thread_id-wise chat history rakhta hai."""
    return MemorySaver()
