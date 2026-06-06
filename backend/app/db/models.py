from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    role = Column(String, default="user")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_path = Column(String)
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending") # pending, processing, processed, error
    metadata_json = Column(Text, nullable=True)

    chunks = relationship("Chunk", back_populates="document")

class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    text = Column(Text)
    chunk_index = Column(Integer)
    token_count = Column(Integer, nullable=True)

    document = relationship("Document", back_populates="chunks")

class Experiment(Base):
    __tablename__ = "experiments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    llm_model = Column(String)
    chunk_size = Column(Integer)
    chunk_overlap = Column(Integer)
    top_k = Column(Integer)
    retrieval_strategy = Column(String)

    evaluations = relationship("Evaluation", back_populates="experiment")

class Evaluation(Base):
    __tablename__ = "evaluations"
    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(Integer, ForeignKey("experiments.id"))
    query = Column(Text)
    generated_answer = Column(Text)
    
    # Retrieval Metrics
    precision_k = Column(Float, nullable=True)
    recall_k = Column(Float, nullable=True)
    mrr = Column(Float, nullable=True)
    
    # Generation Metrics
    exact_match = Column(Float, nullable=True)
    f1 = Column(Float, nullable=True)
    bertscore = Column(Float, nullable=True)
    
    # Hallucination Metrics
    faithfulness = Column(Float, nullable=True)
    context_precision = Column(Float, nullable=True)
    context_recall = Column(Float, nullable=True)

    experiment = relationship("Experiment", back_populates="evaluations")
