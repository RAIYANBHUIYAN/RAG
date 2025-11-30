import pickle
import os
from pypdf import PdfReader

from langchain_community.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_core.documents import Document

DATA_DIR = "data"
VECTOR_DIR = "vectorstore"

os.makedirs(VECTOR_DIR, exist_ok=True)

def load_pdfs():
    docs = []
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    for file in os.listdir(DATA_DIR):
        if file.endswith(".pdf"):
            path = os.path.join(DATA_DIR, file)
            reader = PdfReader(path)

            full_text = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text += text

            chunks = splitter.split_text(full_text)
            docs.extend([Document(page_content=c) for c in chunks])

    return docs

docs = load_pdfs()
print("Total chunks:", len(docs))

embedder = SentenceTransformerEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = InMemoryVectorStore(embedding=embedder)
db.add_documents(docs)

with open("vectorstore/embeddings.pkl", "wb") as f:
    pickle.dump(db, f)

with open("vectorstore/documents.pkl", "wb") as f:
    pickle.dump(docs, f)

print("Vectorstore saved successfully!")
