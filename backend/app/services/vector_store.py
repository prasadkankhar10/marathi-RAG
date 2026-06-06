import faiss
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS
from .embedding import get_embedding_model
from ..core.config import settings
import os

embedding_model = get_embedding_model()

def get_vector_store():
    if os.path.exists(settings.FAISS_INDEX_PATH):
        try:
            return FAISS.load_local(
                settings.FAISS_INDEX_PATH, 
                embedding_model, 
                allow_dangerous_deserialization=True
            )
        except Exception as e:
            print(f"Error loading FAISS index: {e}")
            
    # Initialize a new FAISS index
    sample_embedding = embedding_model.embed_query("test")
    index = faiss.IndexFlatL2(len(sample_embedding))
    vector_store = FAISS(
        embedding_function=embedding_model,
        index=index,
        docstore=InMemoryDocstore(),
        index_to_docstore_id={},
    )
    return vector_store

def save_vector_store(vector_store: FAISS):
    vector_store.save_local(settings.FAISS_INDEX_PATH)
