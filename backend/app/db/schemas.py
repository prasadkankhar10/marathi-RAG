from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

class DocumentBase(BaseModel):
    filename: str
    status: str
    
class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: int
    upload_date: datetime
    file_path: str
    metadata_json: Optional[str] = None
    
    class Config:
        from_attributes = True

class QueryRequest(BaseModel):
    query: str
    experiment_name: Optional[str] = "default"
    top_k: Optional[int] = 5

class QueryResponse(BaseModel):
    answer: str
    sources: List[Any]
