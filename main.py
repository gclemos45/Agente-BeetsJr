"""Interface de chat em terminal (CLI) para o Agente Memória da EJ — Beets Jr."""

from __future__ import annotations

import uuid
from collections import Counter
from collections.abc import Callable
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from agent.graph import MAX_TENTATIVAS_REFORMULACAO
from agent.graph import graph as default_graph
from rag.vectorstore import DEFAULT_PERSIST_DIRECTORY

COMANDOS_SAIDA = {"sair", "exit", "quit", "/sair", "/exit", "/quit"}
COMANDOS_TROCAR_SESSAO = {"/trocar", "/novo", "/sessao"}
COMANDOS_DEBUG = {"/debug", "/logs"}
SEPARADOR = "─" * 68


def obter_thread_id(input_fn: Callable[[str], str] | None = None) -> str:
    """Solicita um identificador de sessão/membro ou gera um thread_id único."""
    leitor = input_fn if input_fn is not None else input
    informado = leitor(
        "Identifique-se (nome/e-mail ou pressione Enter para gerar um ID automático): "
    ).strip()
    if informado:
        return informado
    return f"sessao-{uuid.uuid4().hex[:8]}"


def _extrair_dados_interrupcao(interrupcoes: Any) -> tuple[str, str]:
    """Extrai a mensagem de aviso e a pergunta original do payload de interrupt()."""
    mensagem_padrao = (
        "Não encontrei informações suficientes na base da Beets Jr após reformular "
        "a busca. A dúvida foi encaminhada para validação de um veterano."
    )
    if not interrupcoes:
        return mensagem_padrao, ""

    primeiro = interrupcoes[0]
    valor = getattr(primeiro, "value", primeiro)
    if isinstance(valor, dict):
        mensagem = str(valor.get("mensagem") or mensagem_padrao).strip()
        pergunta = str(valor.get("pergunta") or "").strip()
        return mensagem, pergunta

    return str(valor).strip() or mensagem_padrao, ""


def _solicitar_resposta_veterano(
    interrupcoes: Any,
    input_fn: Callable[[str], str] | None = None,
) -> str:
    """Exibe o aviso de escalonamento humano no terminal e lê a resposta do veterano."""
    leitor = input_fn if input_fn is not None else input
    mensagem, pergunta = _extrair_dados_interrupcao(interrupcoes)

    print(f"\n{SEPARADOR}")
    print("[Auxílio Humano — Dúvida encaminhada a um veterano]")
    print(mensagem)
    if pergunta:
        print(f"Pergunta do membro: {pergunta}")
    print(SEPARADOR)

    while True:
        resposta_veterano = leitor("Resposta do veterano: ").strip()
        if resposta_veterano:
            return resposta_veterano
        print("Por favor, digite uma orientação válida para registrar e responder ao membro.")


def _exibir_log_evento(
    nome_no: str,
    atualizacao: dict[str, Any],
    consulta_atual: str,
) -> None:
    """Imprime informações detalhadas de diagnóstico sobre a execução de cada nó."""
    if nome_no == "classificar":
        intencao = atualizacao.get("intencao", "?")
        tentativas = atualizacao.get("tentativas", 0)
        print(
            f"  [Nó: classificar] Intenção: '{intencao}' | Tentativas resetadas: {tentativas}"
        )

    elif nome_no == "buscar_template":
        docs = atualizacao.get("documentos") or []
        fonte = docs[0].get("fonte", "data/templates") if docs else "data/templates"
        conteudo = docs[0].get("conteudo", "") if docs else ""
        encontrou = not conteudo.startswith("Nenhum template")
        print(
            f"  [Tool Call: @tool buscar_template] Termo enviado: \"{consulta_atual}\""
        )
        if encontrou:
            print(f"    ↳ Arquivo localizado: {fonte} ({len(conteudo)} caracteres)")
        else:
            print(f"    ↳ Resultado: {conteudo}")

    elif nome_no == "recuperar":
        docs = atualizacao.get("documentos") or []
        contagem = Counter(str(d.get("fonte", "desconhecida")) for d in docs)
        resumo_fontes = (
            ", ".join(f"{fonte} ({qtd}x)" for fonte, qtd in contagem.items())
            if contagem
            else "nenhuma"
        )
        print(
            f"  [Nó: recuperar | ChromaDB] Consulta: \"{consulta_atual}\" "
            f"-> {len(docs)} chunk(s) | Fontes: {resumo_fontes}"
        )

    elif nome_no == "avaliar":
        suficiente = bool(atualizacao.get("suficiente"))
        status = "Suficiente (True)" if suficiente else "Insuficiente (False)"
        print(f"  [Nó: avaliar] Julgamento dos documentos: {status}")

    elif nome_no == "reformular":
        nova_pergunta = atualizacao.get("pergunta", "")
        tentativas = atualizacao.get("tentativas", 0)
        print(
            f"  [Nó: reformular] Tentativa {tentativas}/{MAX_TENTATIVAS_REFORMULACAO} "
            f"| Nova consulta: \"{nova_pergunta}\""
        )

    elif nome_no == "humano":
        print("  [Nó: humano] Resposta validada recebida do veterano via Command(resume=...).")

    elif nome_no == "registrar":
        docs = atualizacao.get("documentos") or []
        if docs:
            fonte = docs[0].get("fonte", "validado_por_veterano")
            print(
                f"  [Nó: registrar | ChromaDB] Novo documento salvo no banco vetorial "
                f"(metadata.source='{fonte}')."
            )

    elif nome_no == "responder":
        print("  [Nó: responder] Resposta final gerada e adicionada ao histórico (messages).")


def processar_turno(
    pergunta_usuario: str,
    thread_id: str,
    grafo: CompiledStateGraph[Any, Any, Any, Any] | None = None,
    input_fn: Callable[[str], str] | None = None,
    mostrar_logs: bool = True,
) -> str:
    """Executa um turno no grafo em modo streaming, exibindo logs e tratando interrupt()."""
    grafo_ativo = grafo if grafo is not None else default_graph
    config: RunnableConfig = {"configurable": {"thread_id": thread_id}}

    entrada_atual: dict[str, Any] | Command = {
        "messages": [HumanMessage(content=pergunta_usuario)],
        "pergunta": pergunta_usuario,
        "documentos": [],
        "suficiente": False,
        "resposta": "",
        "resposta_humana": "",
    }

    consulta_atual = pergunta_usuario
    resposta_final = ""
    caminho_percorrido: list[str] = ["START"]

    if mostrar_logs:
        print("\n[Rastreamento de Execução do Grafo]")

    while True:
        interrupcao_pendente: Any = None

        for evento in grafo_ativo.stream(
            entrada_atual,
            config=config,
            stream_mode="updates",
        ):
            if "__interrupt__" in evento:
                interrupcao_pendente = evento["__interrupt__"]
                caminho_percorrido.append("humano(interrupt)")
                if mostrar_logs:
                    print(
                        "  [Interrupt: humano] Grafo pausado aguardando orientação de veterano..."
                    )
                continue

            for nome_no, atualizacao in evento.items():
                caminho_percorrido.append(nome_no)
                dados_no = atualizacao if isinstance(atualizacao, dict) else {}

                if mostrar_logs:
                    _exibir_log_evento(nome_no, dados_no, consulta_atual)

                if "pergunta" in dados_no and dados_no["pergunta"]:
                    consulta_atual = str(dados_no["pergunta"])
                if "resposta" in dados_no and dados_no["resposta"]:
                    resposta_final = str(dados_no["resposta"]).strip()

        if interrupcao_pendente:
            resposta_veterano = _solicitar_resposta_veterano(
                interrupcao_pendente,
                input_fn=input_fn,
            )
            if mostrar_logs:
                print("\n[Retomando Execução do Grafo]")
            entrada_atual = Command(resume=resposta_veterano)
            continue

        break

    caminho_percorrido.append("END")

    if mostrar_logs:
        snapshot = grafo_ativo.get_state(config)
        total_msgs = len(snapshot.values.get("messages") or [])
        print(f"  [Rota] {' -> '.join(caminho_percorrido)}")
        print(
            f"  [Memória] thread_id='{thread_id}' | Total acumulado em messages: {total_msgs}"
        )

    if not resposta_final:
        snapshot = grafo_ativo.get_state(config)
        resposta_final = str(snapshot.values.get("resposta") or "").strip()

    return resposta_final


def exibir_cabecalho(thread_id: str, mostrar_logs: bool = True) -> None:
    """Imprime o cabeçalho inicial e instruções rápidas da CLI."""
    status_logs = "ATIVADOS" if mostrar_logs else "DESATIVADOS"
    print(SEPARADOR)
    print("Agente Memória da EJ — Beets Jr")
    print(f"Sessão ativa (thread_id): {thread_id} | Logs do grafo: {status_logs}")
    print(
        "Comandos: 'sair' para encerrar | '/trocar' para nova sessão | "
        "'/debug' para alternar logs."
    )
    if not DEFAULT_PERSIST_DIRECTORY.exists():
        print(
            "Aviso: banco vetorial não encontrado em data/chroma_db. "
            "Execute 'uv run python -m rag.ingest' para indexar os documentos."
        )
    print(SEPARADOR)


def main() -> None:
    """Inicia o loop contínuo de chat em terminal do Agente Memória da EJ."""
    print("\nBem-vindo(a) ao Assistente Memória da EJ (Beets Jr)!\n")

    mostrar_logs = True

    try:
        thread_id = obter_thread_id()
    except (KeyboardInterrupt, EOFError):
        print("\nEncerrando assistente. Até mais!")
        return

    print()
    exibir_cabecalho(thread_id, mostrar_logs=mostrar_logs)

    while True:
        try:
            entrada = input("\nVocê: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nEncerrando assistente. Até mais!")
            break

        if not entrada:
            continue

        comando = entrada.lower()
        if comando in COMANDOS_SAIDA:
            print("\nEncerrando assistente. Até mais!")
            break

        if comando in COMANDOS_DEBUG:
            mostrar_logs = not mostrar_logs
            estado = "ATIVADOS" if mostrar_logs else "DESATIVADOS"
            print(f"\n[Configuração] Logs de rastreamento do grafo: {estado}.")
            continue

        if comando in COMANDOS_TROCAR_SESSAO:
            try:
                print()
                thread_id = obter_thread_id()
                print()
                exibir_cabecalho(thread_id, mostrar_logs=mostrar_logs)
            except (KeyboardInterrupt, EOFError):
                print("\nEncerrando assistente. Até mais!")
                break
            continue

        try:
            resposta = processar_turno(
                pergunta_usuario=entrada,
                thread_id=thread_id,
                mostrar_logs=mostrar_logs,
            )
        except (KeyboardInterrupt, EOFError):
            print("\n\nOperação cancelada. Encerrando assistente. Até mais!")
            break
        except Exception as exc:
            print(f"\n[Erro ao processar a mensagem]: {exc}")
            continue

        print(f"\nMemória da EJ:\n{resposta}\n")
        print(SEPARADOR)


if __name__ == "__main__":
    main()
