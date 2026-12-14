"""Camada de RAG (ingestão e consulta vetorial no ChromaDB)."""

from rag.vectorstore import (
    DEFAULT_COLLECTION_NAME,
    DEFAULT_PERSIST_DIRECTORY,
    add_documents,
    get_embeddings,
    get_vectorstore,
    search_documents,
)

__all__ = [
    "DEFAULT_COLLECTION_NAME",
    "DEFAULT_PERSIST_DIRECTORY",
    "add_documents",
    "get_embeddings",
    "get_vectorstore",
    "search_documents",
]
