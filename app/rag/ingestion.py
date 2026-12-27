"""Optional real FAISS ingestion. Demo retrieval remains available without model downloads."""
from pathlib import Path
from app.rag.knowledge_base import DOCS


def build_faiss():
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.vectorstores import FAISS
    from langchain_huggingface import HuggingFaceEmbeddings
    docs = [Document(page_content=text, metadata={"source": name}) for name, text in DOCS.items()]
    chunks = RecursiveCharacterTextSplitter(chunk_size=450, chunk_overlap=60).split_documents(docs)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return FAISS.from_documents(chunks, embeddings)
