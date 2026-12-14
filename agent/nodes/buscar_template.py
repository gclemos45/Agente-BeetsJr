"""Nó que aciona a tool de busca de templates institucionais em data/templates."""

from __future__ import annotations

from typing import Any

from agent.nodes.classificar import _resolve_pergunta
from agent.state import EstadoEJ
from agent.tools import buscar_template as buscar_template_tool


def _extract_template_source(resultado_tool: str) -> str:
    """Extrai o caminho do arquivo retornado pela tool, ou usa data/templates como padrão."""
    for line in resultado_tool.splitlines():
        if line.startswith("Caminho:"):
            caminho = line.removeprefix("Caminho:").strip()
            if caminho:
                return caminho
    return "data/templates"


def buscar_template_node(state: EstadoEJ) -> dict[str, Any]:
    """Invoca a tool buscar_template com a pergunta do usuário e salva em documentos."""
    pergunta = _resolve_pergunta(state)
    resultado_bruto = buscar_template_tool.invoke({"termo_busca": pergunta})
    resultado_texto = str(resultado_bruto).strip()
    fonte = _extract_template_source(resultado_texto)

    return {
        "documentos": [
            {
                "conteudo": resultado_texto,
                "fonte": fonte,
            }
        ]
    }


buscar_template = buscar_template_node
