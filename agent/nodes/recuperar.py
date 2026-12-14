"""Nó de recuperação semântica (RAG) no ChromaDB local."""

from __future__ import annotations

from typing import Any

from agent.nodes.classificar import _resolve_pergunta
from agent.state import EstadoEJ
from rag.vectorstore import get_vectorstore

DEFAULT_TOP_K = 4


def recuperar_documentos(state: EstadoEJ) -> dict[str, Any]:
    """Consulta o ChromaDB com a pergunta atual e retorna trechos com suas fontes."""
    pergunta = _resolve_pergunta(state)
    if not pergunta:
        return {"documentos": []}

    vectorstore = get_vectorstore()
    resultados = vectorstore.similarity_search(query=pergunta, k=DEFAULT_TOP_K)

    documentos = [
        {
            "conteudo": doc.page_content,
            "fonte": str(doc.metadata.get("source", "desconhecida")),
        }
        for doc in resultados
    ]

    return {"documentos": documentos}


recuperar = recuperar_documentos
