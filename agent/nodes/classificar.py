"""Nó de classificação de intenção da pergunta do membro da Beets Jr."""

from __future__ import annotations

from typing import Any, Literal

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from agent.llm import llm
from agent.state import EstadoEJ

IntencaoTipo = Literal[
    "processo",
    "projeto_antigo",
    "template",
    "onboarding",
    "fora_de_escopo",
]


class ClassificacaoIntencao(BaseModel):
    """Schema estruturado para a classificação de intenção da pergunta."""

    intencao: IntencaoTipo = Field(
        description=(
            "Intenção principal da pergunta: 'processo', 'projeto_antigo', "
            "'template', 'onboarding' ou 'fora_de_escopo'."
        )
    )


_SYSTEM_PROMPT = """Você é o classificador de intenções do assistente institucional "Memória da EJ" da Beets Jr (Empresa Júnior de Ciência da Computação da UFSCar Sorocaba).

Analise a pergunta atual do usuário (levando em conta o histórico recente da conversa, caso seja uma pergunta de acompanhamento) e classifique-a em EXATAMENTE UMA das categorias abaixo:

- "processo": Dúvidas sobre processos operacionais, comerciais, vendas, diagnóstico, contratos, execução de sprints, qualidade, padrões técnicos (Git Flow, branches, commits, Pull Requests, Code Review, Definition of Done), ferramentas internas (Bitwarden, Google Drive, Notion, Discord, servidor de homologação/Vercel/VPS), políticas de governança, reembolso de despesas ou regras de uso da sala/espaço físico.
- "projeto_antigo": Perguntas sobre projetos passados, portfólio, estudos de caso anteriores (ex.: Clínica Vida Saudável, e-commerce de artesãos, sistema de gestão de estoque industrial), stacks usadas em projetos antigos, desafios técnicos enfrentados ou lições aprendidas.
- "template": Pedidos explícitos por um modelo/template institucional (ex.: template de proposta comercial, template de documento de requisitos e arquitetura / ERD, modelos de documentos).
- "onboarding": Dúvidas de boas-vindas, integração de novos membros ou trainees, primeiros passos na primeira semana, ativação de e-mail/acessos iniciais, configuração inicial do ambiente de desenvolvimento, pilares de cultura da Beets Jr, trilha de capacitação trainee ou mapa de diretorias (a quem recorrer).
- "fora_de_escopo": Assuntos sem relação com a Beets Jr ou com o Movimento Empresa Júnior (ex.: receitas, esportes, piadas, tarefas acadêmicas genéricas, curiosidades gerais) OU pedidos diretos de dados sigilosos proibidos pela governança (ex.: saldo bancário/fluxo de caixa confidencial, CPF/RG/dados pessoais de membros ou clientes, senhas reais em texto puro, atas confidenciais da diretoria)."""


def _extract_text(content: Any) -> str:
    """Extrai texto plano de conteúdos de mensagens (string ou lista de blocos)."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
        return "\n".join(parts).strip()
    return str(content).strip()


def _resolve_pergunta(state: EstadoEJ) -> str:
    """Obtém a pergunta atual do estado ou da última mensagem humana."""
    pergunta = (state.get("pergunta") or "").strip()
    if pergunta:
        return pergunta

    messages = state.get("messages") or []
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            return _extract_text(msg.content)
        if isinstance(msg, dict) and msg.get("role") in ("user", "human"):
            return _extract_text(msg.get("content", ""))

    if messages:
        last = messages[-1]
        if isinstance(last, BaseMessage):
            return _extract_text(last.content)
        if isinstance(last, dict):
            return _extract_text(last.get("content", ""))

    return ""


def _format_history(messages: list[Any], max_messages: int = 6) -> str:
    """Formata as últimas mensagens da conversa para contextualizar a classificação."""
    if not messages:
        return "Sem histórico anterior."

    recent = messages[-max_messages:]
    lines: list[str] = []
    for msg in recent:
        if isinstance(msg, HumanMessage):
            role = "Usuário"
            text = _extract_text(msg.content)
        elif isinstance(msg, BaseMessage):
            role = "Assistente"
            text = _extract_text(msg.content)
        elif isinstance(msg, dict):
            raw_role = msg.get("role", "user")
            role = "Usuário" if raw_role in ("user", "human") else "Assistente"
            text = _extract_text(msg.get("content", ""))
        else:
            continue

        if text:
            lines.append(f"{role}: {text}")

    return "\n".join(lines) if lines else "Sem histórico anterior."


def classificar_intencao(state: EstadoEJ) -> dict[str, Any]:
    """Classifica a intenção da pergunta atual e reinicia o contador de tentativas."""
    pergunta_atual = _resolve_pergunta(state)
    historico = _format_history(state.get("messages") or [])

    structured_llm = llm.with_structured_output(ClassificacaoIntencao)
    user_prompt = (
        f"Histórico recente da conversa:\n{historico}\n\n"
        f"Pergunta atual para classificar:\n{pergunta_atual}"
    )

    resultado: ClassificacaoIntencao = structured_llm.invoke(
    resposta_bruta = structured_llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]
    )
    resultado = ClassificacaoIntencao.model_validate(resposta_bruta)

    return {
        "pergunta": pergunta_atual,
        "intencao": resultado.intencao,
        "tentativas": 0,
    }


classificar = classificar_intencao
