from .vector_store import get_vector_store
from langchain_core.documents import Document

def retrieve_chunks(query: str, top_k: int = 5):
    vector_store = get_vector_store()
    # Using similarity search with score
    results = vector_store.similarity_search_with_score(query, k=top_k)
    return results
