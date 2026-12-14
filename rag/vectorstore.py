"""Inicialização do modelo de embeddings e da instância local do ChromaDB."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PERSIST_DIRECTORY = PROJECT_ROOT / "data" / "chroma_db"
DEFAULT_COLLECTION_NAME = "memoria_beets_jr"
DEFAULT_EMBEDDING_MODEL = "models/gemini-embedding-001"


def get_embeddings(model: str | None = None) -> GoogleGenerativeAIEmbeddings:
    """Inicializa e retorna o modelo de embeddings do Google Gemini."""
    load_dotenv()
    embedding_model = model or os.getenv(
        "GEMINI_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL
    )
    return GoogleGenerativeAIEmbeddings(model=embedding_model)


def get_vectorstore(
    persist_directory: str | Path = DEFAULT_PERSIST_DIRECTORY,
    collection_name: str = DEFAULT_COLLECTION_NAME,
    embeddings: Embeddings | None = None,
) -> Chroma:
    """Inicializa e retorna a instância persistente do ChromaDB local."""
    persist_path = Path(persist_directory)
    persist_path.mkdir(parents=True, exist_ok=True)

    embedding_function = embeddings or get_embeddings()
    return Chroma(
        collection_name=collection_name,
        embedding_function=embedding_function,
        persist_directory=str(persist_path),
    )


def search_documents(
    query: str,
    k: int = 4,
    vectorstore: Chroma | None = None,
) -> list[Document]:
    """Executa busca por similaridade semântica no ChromaDB."""
    store = vectorstore or get_vectorstore()
    return store.similarity_search(query=query, k=k)


def add_documents(
    documents: list[Document],
    ids: list[str] | None = None,
    vectorstore: Chroma | None = None,
) -> list[str]:
    """Adiciona ou atualiza documentos na coleção do ChromaDB."""
    if not documents:
        return []
    store = vectorstore or get_vectorstore()
    return store.add_documents(documents=documents, ids=ids)
