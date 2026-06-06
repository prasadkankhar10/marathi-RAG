import streamlit as st
import os
import uuid
import time

# Set up page config first
st.set_page_config(page_title="MaraRAG Dashboard", page_icon="📚", layout="wide")

# Import our backend logic
from app.db.database import engine, Base, SessionLocal
from app.db import models
from app.services.rag import generate_answer
from app.services.ingestion import extract_text
from app.services.chunking import create_chunks
from app.services.vector_store import get_vector_store, save_vector_store
from langchain_core.documents import Document

# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        return db
    finally:
        db.close()

# Main UI
st.title("📚 MaraRAG Research Engine")
st.markdown("A robust Retrieval-Augmented Generation system for Marathi Government Resolutions and Agriculture documents.")

# Sidebar for Knowledge Base Management
with st.sidebar:
    st.header("Upload & Knowledge Base")
    
    uploaded_file = st.file_uploader("Upload Marathi Document (PDF/TXT)", type=['pdf', 'txt'])
    
    if st.button("Upload Document") and uploaded_file is not None:
        db = get_db()
        file_ext = os.path.splitext(uploaded_file.name)[1]
        temp_filename = f"temp_{uuid.uuid4().hex}{file_ext}"
        
        with open(temp_filename, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        db_doc = models.Document(
            filename=uploaded_file.name,
            file_path=temp_filename,
            status="pending"
        )
        db.add(db_doc)
        db.commit()
        st.success(f"Uploaded: {uploaded_file.name} (Pending Indexing)")
    
    st.divider()
    st.subheader("Document Corpus")
    db = get_db()
    docs = db.query(models.Document).all()
    
    if not docs:
        st.info("No documents found.")
    else:
        pending_count = 0
        for doc in docs:
            if doc.status == "pending":
                pending_count += 1
                st.text(f"📄 {doc.filename} (Pending)")
            elif doc.status == "processing":
                st.text(f"⏳ {doc.filename} (Processing)")
            elif doc.status == "processed":
                st.text(f"✅ {doc.filename} (Indexed)")
            else:
                st.text(f"❌ {doc.filename} (Error)")
                
        if pending_count > 0:
            if st.button("Index Pending Documents", type="primary"):
                with st.spinner("Indexing documents... This may take a while."):
                    vector_store = get_vector_store()
                    pending_docs = db.query(models.Document).filter(models.Document.status == "pending").all()
                    
                    for doc in pending_docs:
                        doc.status = "processing"
                        db.commit()
                        
                        try:
                            # 1. Extract
                            text = extract_text(doc.file_path)
                            # 2. Chunk
                            chunks = create_chunks(text)
                            # 3. Add to FAISS
                            lc_docs = [Document(page_content=chunk, metadata={"source": doc.filename, "doc_id": doc.id}) for chunk in chunks]
                            vector_store.add_documents(lc_docs)
                            
                            doc.status = "processed"
                            db.commit()
                        except Exception as e:
                            st.error(f"Error processing {doc.filename}: {e}")
                            doc.status = "error"
                            db.commit()
                            
                    save_vector_store(vector_store)
                    st.success("Indexing Complete!")
                    time.sleep(1)
                    st.rerun()

# Tabs for Chat and Experiments
tab1, tab2 = st.tabs(["Research Query (Chat)", "Experiments Dashboard"])

with tab1:
    st.subheader("Marathi QA Engine")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "sources" in message and message["sources"]:
                with st.expander("View Sources"):
                    for src in message["sources"]:
                        source_name = src.get('metadata', {}).get('source', 'Unknown Document')
                        st.caption(f"**{source_name}** (Score: {src['score']:.4f})")
                        st.write(src['content'])

    # React to user input
    if prompt := st.chat_input("तुम्हाला काय जाणून घ्यायचे आहे? (What do you want to know?)"):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            with st.spinner("Generating answer..."):
                try:
                    result = generate_answer(query=prompt, top_k=5)
                    st.markdown(result["answer"])
                    
                    if result["sources"]:
                        with st.expander("View Sources"):
                            for src in result["sources"]:
                                source_name = src.get('metadata', {}).get('source', 'Unknown Document')
                                st.caption(f"**{source_name}** (Score: {src['score']:.4f})")
                                st.write(src['content'])
                                
                    # Add assistant response to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": result["answer"],
                        "sources": result["sources"]
                    })
                except Exception as e:
                    st.error(f"Error generating answer: {e}")

with tab2:
    st.subheader("Benchmarking & Evaluation")
    st.info("The RAGAS & TruLens evaluation pipeline is being configured here.")
    st.write("This dashboard will soon allow you to run automated ablation studies comparing pure Llama-3 against the FAISS-backed MaraRAG hybrid system.")
