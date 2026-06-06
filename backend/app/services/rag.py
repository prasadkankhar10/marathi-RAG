from langchain_core.prompts import PromptTemplate
from .retrieval import retrieve_chunks
from .llm import get_llm

prompt_template = """तुम्ही एक उपयुक्त आणि अचूक सहाय्यक आहात (You are a helpful and accurate assistant).
दिलेल्या संदर्भाच्या (context) आधारे विचारलेल्या प्रश्नाचे (question) उत्तर द्या.
जर तुम्हाला उत्तर माहित नसेल, तर तसे सांगा. स्वतःहून माहिती बनवू नका.

संदर्भ (Context):
{context}

प्रश्न (Question):
{question}

उत्तर (Answer):"""

PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)

def generate_answer(query: str, top_k: int = 5, model_name: str = "llama-3.1-8b-instant"):
    try:
        retrieved_docs_with_scores = retrieve_chunks(query, top_k=top_k)
    except Exception as e:
        print(f"Retrieval error: {e}")
        return {"answer": "वेक्टर इंडेक्स अद्याप तयार केलेला नाही. (Vector index is not initialized yet.)", "sources": []}
        
    if not retrieved_docs_with_scores:
        return {"answer": "क्षमस्व, मला या प्रश्नाचे उत्तर देण्यासाठी कोणताही संदर्भ सापडला नाही. (Sorry, I couldn't find any context to answer this question.)", "sources": []}

    context = "\n\n".join([doc.page_content for doc, score in retrieved_docs_with_scores])
    sources = [{"content": doc.page_content, "metadata": doc.metadata, "score": float(score)} for doc, score in retrieved_docs_with_scores]
    
    llm = get_llm(model_name)
    
    chain = PROMPT | llm
    
    response = chain.invoke({"context": context, "question": query})
    
    return {
        "answer": response.content,
        "sources": sources
    }
