"""Nó de auxílio externo (Human-in-the-Loop) utilizando interrupt() do LangGraph."""

from __future__ import annotations

from typing import Any

from langgraph.types import interrupt

from agent.nodes.responder import _resolve_pergunta_original
from agent.state import EstadoEJ


def solicitar_ajuda_humana(state: EstadoEJ) -> dict[str, Any]:
    """Pausa a execução do grafo para solicitar a resposta de um veterano à pergunta."""
    pergunta_original = _resolve_pergunta_original(state)

    retorno_veterano = interrupt(
        {
            "mensagem": (
                "Não encontrei informações suficientes na base da Beets Jr para "
                "responder a esta dúvida. Por favor, informe a resposta validada "
                "de um veterano:"
            ),
            "pergunta": pergunta_original,
        }
    )

    if isinstance(retorno_veterano, dict):
        texto_veterano = str(
            retorno_veterano.get("resposta_humana")
            or retorno_veterano.get("resposta")
            or ""
        ).strip()
    else:
        texto_veterano = str(retorno_veterano or "").strip()

    return {"resposta_humana": texto_veterano}


humano = solicitar_ajuda_humana
