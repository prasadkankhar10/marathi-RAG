from langchain_groq import ChatGroq
from ..core.config import settings

def get_llm(model_name: str = "llama-3.1-8b-instant"):
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in environment.")
    
    # Defaults to Llama 3 on Groq
    return ChatGroq(
        temperature=0.1,
        groq_api_key=settings.GROQ_API_KEY,
        model_name=model_name
    )
