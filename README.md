# MaraRAG: Marathi Retrieval-Augmented Generation System

![MaraRAG Banner](https://img.shields.io/badge/Language-Marathi-orange.svg)
![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![Groq](https://img.shields.io/badge/LLM-Groq%20Llama%203-green)

MaraRAG is a state-of-the-art **Retrieval-Augmented Generation (RAG)** system specifically designed for processing, indexing, and querying **Marathi documents** (such as Government Resolutions, Agricultural texts, and official reports).

Built with a blazing-fast **Streamlit** dashboard, it utilizes HuggingFace's specialized Marathi Sentence-BERT for semantic understanding and Groq's ultra-fast Llama 3 inference for generating accurate, context-aware answers in Marathi.

---

## ✨ Features

- **Native Marathi Support**: Uses `l3cube-pune/marathi-sentence-bert-nli` for precise Marathi text chunking and semantic embeddings.
- **Zero-Latency Inference**: Integrates with Groq's `llama-3.1-8b-instant` for near-instantaneous text generation.
- **Unified Streamlit Interface**: A single, robust Python application handling UI, document uploading, indexing, and chat.
- **Persistent Vector Storage**: Uses FAISS CPU for ultra-fast local similarity search.
- **Source Citations**: Every answer provided by the LLM includes expandable citations tracing back to the exact chunk of your uploaded PDF/TXT.

---

## 🛠️ Architecture

The system has been streamlined to bypass complex networking bugs (like CORS and browser caching) by running entirely in Python.

1. **Ingestion**: Uploaded documents are parsed and cleaned (using `indic-nlp-library`).
2. **Chunking**: Text is split using `langchain_text_splitters`.
3. **Embedding**: `HuggingFaceEmbeddings` converts Marathi text to math vectors.
4. **Vector Store**: `FAISS` stores and indexes these vectors locally.
5. **Retrieval & Generation**: When a user asks a query, the closest chunks are retrieved and injected into a specialized prompt sent to Groq Llama 3.

---

## 🚀 Quickstart

### Prerequisites
- Windows OS (Tested)
- Python 3.9+
- A [Groq API Key](https://console.groq.com/)

### 1. Clone the Repository
```bash
git clone https://github.com/prasadkankhar10/marathi-RAG.git
cd marathi-RAG
```

### 2. Configure Environment
Create a `.env` file in the `backend/app/core/` directory (or wherever your `config.py` looks for it) and add your Groq API Key:
```env
GROQ_API_KEY=gsk_your_api_key_here
```

### 3. Install Dependencies
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the Application
Simply double-click the included run script from the project root:
```bash
run_streamlit.bat
```
*(Or run `streamlit run backend/streamlit_app.py` manually).*

A browser window will automatically open at `http://localhost:8501`.

---

## 💡 Usage

1. **Upload**: Use the sidebar to upload your Marathi `.pdf` or `.txt` files.
2. **Index**: Click the **"Index Pending Documents"** button. The system will download the embedding model (only required once) and process your files.
3. **Chat**: Ask a question in Marathi (e.g., *"या परिपत्रकाचा मुख्य उद्देश काय आहे?"*). The system will respond accurately based *only* on your documents.

---

## 📄 License
This project is licensed under the MIT License.
