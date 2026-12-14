"""Nó de reformulação de consulta para melhorar a busca vetorial no ChromaDB."""

from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from agent.llm import llm
from agent.nodes.classificar import _extract_text, _format_history, _resolve_pergunta
from agent.state import EstadoEJ

_SYSTEM_PROMPT = """Você é um especialista em otimização de busca semântica (RAG) da base institucional da Beets Jr (Empresa Júnior de Ciência da Computação da UFSCar Sorocaba).

A busca vetorial anterior não encontrou trechos suficientes para responder à dúvida do membro.
Reescreva a consulta em português utilizando sinônimos, expansão de siglas e termos alternativos mais próximos de documentações internas (processos comerciais, Git Flow, PRs, code review, onboarding trainee, diretoria/DAF/DGP, estudos de caso de projetos, ferramentas e FAQ).

Regras:
- Caso a pergunta dependa do histórico recente (ex.: pronomes como "nele", "isso", "essa etapa"), incorpore o sujeito explícito na nova consulta.
- Preserve o significado original da dúvida.
- Retorne APENAS o texto da nova pergunta/consulta reformulada, sem aspas, sem explicações e sem prefixos."""


def reformular_pergunta(state: EstadoEJ) -> dict[str, Any]:
    """Reescreve a pergunta atual com termos alternativos e incrementa tentativas em +1."""
    pergunta_atual = _resolve_pergunta(state)
    tentativas_atuais = int(state.get("tentativas") or 0)
    historico = _format_history(state.get("messages") or [])

    user_prompt = (
        f"Histórico recente da conversa:\n{historico}\n\n"
        f"Consulta atual que falhou na busca:\n{pergunta_atual}\n\n"
        "Reescreva a consulta com sinônimos e palavras-chave alternativas:"
    )

    resposta_llm = llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]
    )

    nova_pergunta = _extract_text(resposta_llm.content).strip().strip("\"'")
    if not nova_pergunta:
        nova_pergunta = pergunta_atual

    return {
        "pergunta": nova_pergunta,
        "tentativas": tentativas_atuais + 1,
    }


reformular = reformular_pergunta
