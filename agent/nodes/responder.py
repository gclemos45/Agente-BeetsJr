"""Nó de geração da resposta final do assistente com citação explícita de fontes."""

from __future__ import annotations

from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from agent.llm import llm
from agent.nodes.classificar import _extract_text, _format_history, _resolve_pergunta
from agent.state import EstadoEJ

_FORA_DE_ESCOPO_PROMPT = """Você é o assistente institucional "Memória da EJ" da Beets Jr (Empresa Júnior de Ciência da Computação da UFSCar Sorocaba).

A pergunta atual foi classificada como FORA DE ESCOPO.
Recuse responder de maneira educada, clara e prestativa em português:
- Explique que o seu papel é apoiar membros com conhecimentos internos operacionais da Beets Jr (processos, onboarding, templates e histórico de projetos) e que você não responde sobre assuntos externos à EJ, finanças sensíveis (como saldos bancários, fluxo de caixa ou valores confidenciais), dados pessoais protegidos (LGPD) ou decisões/atas confidenciais da diretoria.
- Caso o membro precise tratar de assuntos financeiros restritos ou deliberações estratégicas, oriente-o educadamente a procurar diretamente a Diretoria Administrativo-Financeira (DAF) ou a Presidência pelos canais oficiais."""

_RAG_SYSTEM_PROMPT = """Você é o assistente institucional "Memória da EJ" da Beets Jr (Empresa Júnior de Ciência da Computação da UFSCar Sorocaba).

Responda à dúvida do membro em português de forma clara, organizada e estritamente fundamentada no contexto fornecido (documentos recuperados ou orientação validada por veterano), levando em conta o histórico da conversa para manter a continuidade.

Regras obrigatórias:
1. NÃO invente informações que não estejam no contexto fornecido.
2. Caso a intenção seja um pedido de template e o modelo tenha sido encontrado no contexto, apresente o caminho e o conteúdo/estrutura do template ao usuário. Caso a tool informe que nenhum template foi encontrado, avise isso com clareza.
3. CITE EXPLICITAMENTE ao final da resposta todas as fontes utilizadas (ex.: `Fonte: nome_do_arquivo.md`, `Fonte: data/templates/...` ou `Fonte: validado_por_veterano`)."""

_FALLBACK_RECUSA = (
    "Desculpe, mas essa solicitação está fora do meu escopo de atendimento. "
    "Como assistente da Memória da EJ (Beets Jr), só posso responder dúvidas sobre "
    "processos internos, onboarding, templates e projetos anteriores, não podendo "
    "fornecer informações sobre assuntos externos, finanças sensíveis ou decisões "
    "confidenciais da diretoria. Caso precise de informações restritas, procure "
    "diretamente a Diretoria Administrativo-Financeira (DAF) ou a Presidência."
)


def _resolve_pergunta_original(state: EstadoEJ) -> str:
    """Obtém a pergunta original enviada pelo usuário no histórico de mensagens."""
    messages = state.get("messages") or []
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            texto = _extract_text(msg.content)
            if texto:
                return texto
        elif isinstance(msg, dict) and msg.get("role") in ("user", "human"):
            texto = _extract_text(msg.get("content", ""))
            if texto:
                return texto
        elif isinstance(msg, BaseMessage) and getattr(msg, "type", "") == "human":
            texto = _extract_text(msg.content)
            if texto:
                return texto

    return _resolve_pergunta(state)


def _format_contexto(
    documentos: list[dict[str, Any]],
    resposta_humana: str,
    suficiente: bool,
) -> str:
    """Monta o bloco de contexto priorizando resposta_humana quando acionado auxílio externo."""
    if resposta_humana and (not suficiente or not documentos):
        return (
            "--- Orientação Validada (Fonte: validado_por_veterano) ---\n"
            f"{resposta_humana}"
        )

    if not documentos:
        return "Nenhum documento disponível."

    blocos: list[str] = []
    for idx, doc in enumerate(documentos, start=1):
        fonte = doc.get("fonte", "desconhecida")
        conteudo = doc.get("conteudo", "")
        blocos.append(f"--- Documento {idx} (Fonte: {fonte}) ---\n{conteudo}")
    return "\n\n".join(blocos)


def gerar_resposta(state: EstadoEJ) -> dict[str, Any]:
    """Gera a resposta final ao membro e adiciona a AIMessage ao histórico messages."""
    intencao = (state.get("intencao") or "").strip()
    historico = _format_history(state.get("messages") or [])
    pergunta_usuario = _resolve_pergunta_original(state)

    if intencao == "fora_de_escopo":
        user_prompt = (
            f"Histórico recente da conversa:\n{historico}\n\n"
            f"Mensagem atual do usuário:\n{pergunta_usuario}"
        )
        resposta_llm = llm.invoke(
            [
                SystemMessage(content=_FORA_DE_ESCOPO_PROMPT),
                HumanMessage(content=user_prompt),
            ]
        )
        texto_final = _extract_text(resposta_llm.content) or _FALLBACK_RECUSA
    else:
        documentos: list[dict[str, Any]] = state.get("documentos") or []
        resposta_humana = (state.get("resposta_humana") or "").strip()
        suficiente = bool(state.get("suficiente"))
        contexto = _format_contexto(documentos, resposta_humana, suficiente)

        user_prompt = (
            f"Histórico recente da conversa:\n{historico}\n\n"
            f"Intenção identificada: {intencao or 'geral'}\n"
            f"Pergunta do membro:\n{pergunta_usuario}\n\n"
            f"Contexto de referência:\n{contexto}"
        )
        resposta_llm = llm.invoke(
            [
                SystemMessage(content=_RAG_SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ]
        )
        texto_final = _extract_text(resposta_llm.content)

    return {
        "resposta": texto_final,
        "messages": [AIMessage(content=texto_final)],
    }


responder = gerar_resposta
