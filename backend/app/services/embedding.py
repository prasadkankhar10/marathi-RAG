from langchain_huggingface import HuggingFaceEmbeddings
from ..core.config import settings

def get_embedding_model():
    # l3cube-pune/marathi-sentence-bert-base
    embeddings = HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    return embeddings
