"""Nó de registro de conhecimento validado por veterano no ChromaDB."""

from __future__ import annotations

from typing import Any

from langchain_core.documents import Document

from agent.nodes.responder import _resolve_pergunta_original
from agent.state import EstadoEJ
from rag.vectorstore import get_vectorstore

FONTE_VETERANO = "validado_por_veterano"


def registrar_conhecimento(state: EstadoEJ) -> dict[str, Any]:
    """Indexa no ChromaDB o par pergunta original + resposta_humana validada por veterano."""
    pergunta_original = _resolve_pergunta_original(state)
    resposta_humana = (state.get("resposta_humana") or "").strip()

    if not resposta_humana:
        return {}

    conteudo = (
        f"Pergunta: {pergunta_original}\n"
        f"Resposta: {resposta_humana}"
    )

    novo_documento = Document(
        page_content=conteudo,
        metadata={
            "source": FONTE_VETERANO,
            "validado_por": "veterano",
            "pergunta_original": pergunta_original,
        },
    )

    vectorstore = get_vectorstore()
    vectorstore.add_documents([novo_documento])

    return {
        "documentos": [
            {
                "conteudo": conteudo,
                "fonte": FONTE_VETERANO,
            }
        ]
    }


registrar = registrar_conhecimento
