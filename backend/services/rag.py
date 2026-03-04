"""
RAG service — local embeddings + ChromaDB.

Why local embeddings?
Anthropic/Claude is a text-generation model only — it has NO embeddings API.
Every production RAG system using Claude uses a separate embedding provider.
sentence-transformers/all-MiniLM-L6-v2 is free, 80MB, and cached after first run.
"""
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, RAG_TOP_K
from services.llm import get_llm

# Loaded once at startup — subsequent imports are instant
_embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
_splitter   = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)


def build_vectordb(text: str) -> Chroma:
    """Chunk → embed locally → store in ephemeral in-memory ChromaDB."""
    chunks = _splitter.split_text(text)
    return Chroma.from_texts(texts=chunks, embedding=_embeddings)


def answer_question(vectordb: Chroma, question: str) -> str:
    """Embed question → similarity search → Claude answers from retrieved chunks."""
    docs    = vectordb.similarity_search(question, k=RAG_TOP_K)
    context = "\n\n---\n\n".join(d.page_content for d in docs)
    llm     = get_llm()

    r = llm.invoke([
        SystemMessage(content=(
            "You are a precise legal document assistant. "
            "Answer the question using ONLY the context below. "
            "If the answer is not in the context, say: "
            "'I could not find that information in the document.'"
        )),
        HumanMessage(content=f"Context:\n{context}\n\nQuestion: {question}"),
    ])
    return r.content.strip()
