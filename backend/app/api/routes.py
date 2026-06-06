import os
import uuid
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from ..db import database, models, schemas
from ..services.ingestion import extract_text
from ..services.chunking import create_chunks
from ..services.vector_store import get_vector_store, save_vector_store
from ..services.rag import generate_answer
from langchain_core.documents import Document

router = APIRouter()

@router.post("/upload", response_model=schemas.DocumentResponse)
def upload_document(file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    file_ext = os.path.splitext(file.filename)[1]
    temp_filename = f"temp_{uuid.uuid4().hex}{file_ext}"
    
    # Read file synchronously
    content = file.file.read()
    with open(temp_filename, "wb") as f:
        f.write(content)
        
    db_doc = models.Document(
        filename=file.filename,
        file_path=temp_filename,
        status="pending"
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    return db_doc

@router.get("/documents", response_model=List[schemas.DocumentResponse])
def get_documents(db: Session = Depends(database.get_db)):
    docs = db.query(models.Document).all()
    return docs

@router.post("/index")
def index_documents(doc_ids: List[int], db: Session = Depends(database.get_db)):
    vector_store = get_vector_store()
    
    for doc_id in doc_ids:
        doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
        if not doc or doc.status != "pending":
            continue
            
        doc.status = "processing"
        db.commit()
        
        try:
            text = extract_text(doc.file_path)
            chunks = create_chunks(text)
            lc_docs = [Document(page_content=chunk, metadata={"source": doc.filename, "doc_id": doc.id}) for chunk in chunks]
            vector_store.add_documents(lc_docs)
            
            doc.status = "processed"
            db.commit()
        except Exception as e:
            print(f"Error indexing {doc.filename}: {e}")
            doc.status = "error"
            db.commit()
            
    save_vector_store(vector_store)
    return {"status": "success"}

@router.post("/query")
def query_rag(request: schemas.QueryRequest):
    try:
        result = generate_answer(query=request.query, top_k=request.top_k)
        return schemas.QueryResponse(
            answer=result["answer"],
            sources=result["sources"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
