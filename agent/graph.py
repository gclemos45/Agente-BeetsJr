"""Orquestração completa do StateGraph do Agente Memória da EJ (Beets Jr)."""

from __future__ import annotations

from typing import Any, Literal

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agent.nodes import (
    avaliar_documentos,
    buscar_template_node,
    classificar_intencao,
    gerar_resposta,
    recuperar_documentos,
    reformular_pergunta,
    registrar_conhecimento,
    solicitar_ajuda_humana,
)
from agent.state import EstadoEJ

MAX_TENTATIVAS_REFORMULACAO = 2


def rotear_pos_classificar(
    state: EstadoEJ,
) -> Literal["buscar_template", "responder", "recuperar"]:
    """Aresta condicional 1: direciona conforme a intenção classificada."""
    intencao = (state.get("intencao") or "").strip()
    if intencao == "template":
        return "buscar_template"
    if intencao == "fora_de_escopo":
        return "responder"
    return "recuperar"


def rotear_pos_avaliar(
    state: EstadoEJ,
) -> Literal["responder", "reformular", "humano"]:
    """Aresta condicional 2: decide entre responder, reformular (até 2x) ou pedir ajuda humana."""
    suficiente = bool(state.get("suficiente"))
    tentativas = int(state.get("tentativas") or 0)

    if suficiente:
        return "responder"
    if tentativas < MAX_TENTATIVAS_REFORMULACAO:
        return "reformular"
    return "humano"


def build_graph(
    checkpointer: BaseCheckpointSaver[Any] | None = None,
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """Constrói e compila o grafo de estados do Agente Memória da EJ com MemorySaver."""
    workflow = StateGraph(EstadoEJ)

    # Registro dos 8 nós do grafo
    workflow.add_node("classificar", classificar_intencao)
    workflow.add_node("recuperar", recuperar_documentos)
    workflow.add_node("avaliar", avaliar_documentos)
    workflow.add_node("reformular", reformular_pergunta)
    workflow.add_node("buscar_template", buscar_template_node)
    workflow.add_node("responder", gerar_resposta)
    workflow.add_node("humano", solicitar_ajuda_humana)
    workflow.add_node("registrar", registrar_conhecimento)

    # Entrada
    workflow.add_edge(START, "classificar")

    # Aresta condicional 1 (pós-classificar)
    workflow.add_conditional_edges(
        "classificar",
        rotear_pos_classificar,
        ["buscar_template", "responder", "recuperar"],
    )

    # Fluxo de templates
    workflow.add_edge("buscar_template", "responder")

    # Fluxo de RAG e avaliação
    workflow.add_edge("recuperar", "avaliar")

    # Aresta condicional 2 (pós-avaliar)
    workflow.add_conditional_edges(
        "avaliar",
        rotear_pos_avaliar,
        ["responder", "reformular", "humano"],
    )

    # Loop de autocorreção (reformulação volta para recuperar)
    workflow.add_edge("reformular", "recuperar")

    # Fluxo Human-in-the-Loop e encerramento
    workflow.add_edge("humano", "registrar")
    workflow.add_edge("registrar", "responder")
    workflow.add_edge("responder", END)

    saver = checkpointer if checkpointer is not None else MemorySaver()
    return workflow.compile(checkpointer=saver)


memory = MemorySaver()
graph = build_graph(checkpointer=memory)
app = graph
