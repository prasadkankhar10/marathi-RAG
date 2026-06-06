from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "MaraRAG"
    API_V1_STR: str = "/api/v1"
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # DB
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./mararag.db"

    # LLM & Embedding
    GROQ_API_KEY: str = ""
    EMBEDDING_MODEL: str = "l3cube-pune/marathi-sentence-bert-nli"
    FAISS_INDEX_PATH: str = "./faiss_index"

    model_config = SettingsConfigDict(env_file=".env", extra='ignore')

settings = Settings()
