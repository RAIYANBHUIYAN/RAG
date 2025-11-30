from fastapi import FastAPI
import pickle
from langchain_community.vectorstores import InMemoryVectorStore
from groq import Groq
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

# Load vectorstore
try:
    with open("vectorstore/embeddings.pkl", "rb") as f:
        db: InMemoryVectorStore = pickle.load(f)
except Exception as e:
    print("Error loading vectorstore:", e)
    db = None

# Load API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found in .env")

# FastAPI app
app = FastAPI()

# Groq Client
client = Groq(api_key=GROQ_API_KEY)


@app.get("/")
def home():
    return {"message": "RAG API is running. Use /ask?question=YOUR_QUESTION"}


@app.get("/ask")
def ask(question: str):
    if not db:
        return {"error": "Vectorstore not loaded"}

    # Retrieve top 3 chunks
    results = db.similarity_search(question, k=3)

    if len(results) == 0:
        return {"error": "No relevant context found."}

    context = "\n\n".join([r.page_content for r in results if r.page_content])

    if not context.strip():
        return {"error": "Context extracted is empty"}

    prompt = f"""
    Use ONLY the context below to answer the question.

    CONTEXT:
    {context}

    QUESTION:
    {question}

    If the answer is not in the context, reply: "Information not found."
    """

    # LLM call
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )

    # SAFE extraction
    msg = response.choices[0].message
    answer = msg.get("content") if isinstance(msg, dict) else getattr(msg, "content", "")

    return {
        "answer": answer,
        "chunks_used": [r.page_content for r in results]
    }
