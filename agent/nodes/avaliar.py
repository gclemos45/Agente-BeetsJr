"""Nó de avaliação de relevância e suficiência dos documentos recuperados."""

from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from agent.llm import llm
from agent.nodes.classificar import _format_history, _resolve_pergunta
from agent.state import EstadoEJ


class AvaliacaoDocumentos(BaseModel):
    """Schema estruturado para julgar se os documentos recuperados bastam para responder."""

    suficiente: bool = Field(
        description=(
            "True se os trechos recuperados contêm informações relevantes e "
            "suficientes para responder à pergunta do usuário com precisão; "
            "False caso não contenham a resposta."
        )
    )


_SYSTEM_PROMPT = """Você é o avaliador de qualidade de RAG do assistente institucional "Memória da EJ" da Beets Jr.

Sua tarefa é julgar de forma objetiva se os trechos de documentos recuperados contêm informações suficientes para responder à pergunta do membro (considerando o histórico recente caso seja uma pergunta de acompanhamento).

Regras:
- Responda `suficiente = True` somente se a resposta puder ser fundamentada diretamente nos trechos fornecidos, sem precisar inventar fatos ou supor regras não escritas.
- Responda `suficiente = False` se os trechos forem irrelevantes, tratarem de outro assunto ou não trouxerem a informação específica solicitada."""


def _format_documentos(documentos: list[dict[str, Any]]) -> str:
    """Formata a lista de documentos recuperados para inspeção pelo LLM."""
    blocos: list[str] = []
    for idx, doc in enumerate(documentos, start=1):
        fonte = doc.get("fonte", "desconhecida")
        conteudo = doc.get("conteudo", "")
        blocos.append(f"--- Trecho {idx} (Fonte: {fonte}) ---\n{conteudo}")
    return "\n\n".join(blocos)


def avaliar_documentos(state: EstadoEJ) -> dict[str, Any]:
    """Avalia se os documentos presentes no estado são suficientes para responder."""
    documentos = state.get("documentos") or []
    if not documentos:
        return {"suficiente": False}

    pergunta = _resolve_pergunta(state)
    historico = _format_history(state.get("messages") or [])
    trechos_formatados = _format_documentos(documentos)

    structured_llm = llm.with_structured_output(AvaliacaoDocumentos)
    user_prompt = (
        f"Histórico recente da conversa:\n{historico}\n\n"
        f"Pergunta atual:\n{pergunta}\n\n"
        f"Documentos recuperados:\n{trechos_formatados}"
    )

    resultado: AvaliacaoDocumentos = structured_llm.invoke(
    resposta_bruta = structured_llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]
    )
    resultado = AvaliacaoDocumentos.model_validate(resposta_bruta)

    return {"suficiente": bool(resultado.suficiente)}


avaliar = avaliar_documentos
