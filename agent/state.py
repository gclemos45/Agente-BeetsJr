"""Definição do estado compartilhado do grafo LangGraph (EstadoEJ)."""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class EstadoEJ(TypedDict):
    """Estado do grafo do Agente Memória da EJ (Beets Jr)."""

    messages: Annotated[list, add_messages]
    pergunta: str
    intencao: str
    documentos: list[dict]
    suficiente: bool
    tentativas: int
    resposta: str
    resposta_humana: str
