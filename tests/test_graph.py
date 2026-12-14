"""Testes automatizados dos fluxos do grafo LangGraph e do pipeline de RAG."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.types import Command

from agent.graph import build_graph
from agent.nodes.avaliar import AvaliacaoDocumentos
from agent.nodes.classificar import ClassificacaoIntencao
from agent.nodes.registrar import FONTE_VETERANO
from agent.tools import buscar_template as buscar_template_tool
from rag.ingest import ingest_documents
from rag.vectorstore import get_vectorstore


@pytest.fixture
def temp_vectorstore(tmp_path: Path) -> Chroma:
    """Cria uma instância isolada do ChromaDB em diretório temporário com embeddings determinísticos."""
    persist_dir = tmp_path / "chroma_test"
    fake_embeddings = DeterministicFakeEmbedding(size=64)
    store = get_vectorstore(
        persist_directory=persist_dir,
        collection_name="test_memoria_beets",
        embeddings=fake_embeddings,
    )
    store.add_documents(
        [
            Document(
                page_content=(
                    "Na primeira semana, ative seu e-mail institucional @beetsjr.com.br, "
                    "entre no Discord oficial e solicite acesso ao Notion e GitHub."
                ),
                metadata={"source": "guia_de_onboarding_para_novos_membros.md"},
            ),
            Document(
                page_content=(
                    "Utilizamos Git Flow simplificado com branches main e develop. "
                    "Todo Pull Request exige ao menos 1 aprovação em Code Review."
                ),
                metadata={"source": "processo_de_gest_o_de_qualidade_e_padr_es_t_cnicos.md"},
            ),
        ]
    )
    return store


def _make_turn_input(pergunta: str) -> dict[str, Any]:
    """Monta o payload padrão de entrada de um turno de chat."""
    return {
        "messages": [HumanMessage(content=pergunta)],
        "pergunta": pergunta,
        "documentos": [],
        "suficiente": False,
        "resposta": "",
        "resposta_humana": "",
    }


def test_fluxo_rag_direto(
    monkeypatch: pytest.MonkeyPatch,
    temp_vectorstore: Chroma,
) -> None:
    """Deve responder diretamente via RAG citando a fonte quando a 1ª busca for suficiente."""
    mock_cls_llm = MagicMock()
    mock_cls_llm.with_structured_output.return_value.invoke.return_value = (
        ClassificacaoIntencao(intencao="onboarding")
    )

    mock_av_llm = MagicMock()
    mock_av_llm.with_structured_output.return_value.invoke.return_value = (
        AvaliacaoDocumentos(suficiente=True)
    )

    mock_resp_llm = MagicMock()
    mock_resp_llm.invoke.return_value = AIMessage(
        content=(
            "Na primeira semana você deve ativar o e-mail institucional e entrar no Discord. "
            "Fonte: guia_de_onboarding_para_novos_membros.md"
        )
    )

    monkeypatch.setattr("agent.nodes.classificar.llm", mock_cls_llm)
    monkeypatch.setattr("agent.nodes.recuperar.get_vectorstore", lambda: temp_vectorstore)
    monkeypatch.setattr("agent.nodes.avaliar.llm", mock_av_llm)
    monkeypatch.setattr("agent.nodes.responder.llm", mock_resp_llm)

    grafo = build_graph()
    config: RunnableConfig = {"configurable": {"thread_id": "teste-rag-direto"}}

    resultado = grafo.invoke(
        _make_turn_input("Quais são os primeiros passos no onboarding?"),
        config=config,
    )

    assert resultado["intencao"] == "onboarding"
    assert resultado["tentativas"] == 0
    assert resultado["suficiente"] is True
    assert len(resultado["documentos"]) > 0
    assert "fonte" in resultado["documentos"][0]
    assert "conteudo" in resultado["documentos"][0]
    assert "guia_de_onboarding_para_novos_membros.md" in resultado["resposta"]
    assert len(resultado["messages"]) == 2
    assert isinstance(resultado["messages"][-1], AIMessage)


def test_fluxo_fora_de_escopo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deve recusar educadamente perguntas fora de escopo sem consultar o ChromaDB."""
    mock_cls_llm = MagicMock()
    mock_cls_llm.with_structured_output.return_value.invoke.return_value = (
        ClassificacaoIntencao(intencao="fora_de_escopo")
    )

    mock_resp_llm = MagicMock()
    mock_resp_llm.invoke.return_value = AIMessage(
        content=(
            "Desculpe, não posso responder sobre finanças sensíveis ou decisões "
            "confidenciais da diretoria. Procure a DAF ou a Presidência."
        )
    )

    mock_get_vs = MagicMock()

    monkeypatch.setattr("agent.nodes.classificar.llm", mock_cls_llm)
    monkeypatch.setattr("agent.nodes.recuperar.get_vectorstore", mock_get_vs)
    monkeypatch.setattr("agent.nodes.responder.llm", mock_resp_llm)

    grafo = build_graph()
    config: RunnableConfig = {"configurable": {"thread_id": "teste-fora-de-escopo"}}

    resultado = grafo.invoke(
        _make_turn_input("Qual é o saldo bancário confidencial da EJ?"),
        config=config,
    )

    assert resultado["intencao"] == "fora_de_escopo"
    assert mock_get_vs.call_count == 0
    assert "finanças sensíveis" in resultado["resposta"]
    assert len(resultado["messages"]) == 2


def test_fluxo_solicitacao_template(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deve acionar a tool buscar_template e retornar o modelo correspondente sem usar o RAG."""
    mock_cls_llm = MagicMock()
    mock_cls_llm.with_structured_output.return_value.invoke.return_value = (
        ClassificacaoIntencao(intencao="template")
    )

    mock_resp_llm = MagicMock()
    mock_resp_llm.invoke.return_value = AIMessage(
        content=(
            "Aqui está o modelo solicitado.\n"
            "Fonte: data/templates/template_de_proposta_comercial.md"
        )
    )

    mock_get_vs = MagicMock()

    monkeypatch.setattr("agent.nodes.classificar.llm", mock_cls_llm)
    monkeypatch.setattr("agent.nodes.recuperar.get_vectorstore", mock_get_vs)
    monkeypatch.setattr("agent.nodes.responder.llm", mock_resp_llm)

    grafo = build_graph()
    config: RunnableConfig = {"configurable": {"thread_id": "teste-template"}}

    resultado = grafo.invoke(
        _make_turn_input("Preciso do template de proposta comercial"),
        config=config,
    )

    assert resultado["intencao"] == "template"
    assert mock_get_vs.call_count == 0
    assert len(resultado["documentos"]) == 1
    assert (
        resultado["documentos"][0]["fonte"]
        == "data/templates/template_de_proposta_comercial.md"
    )
    assert "# Proposta Comercial" in resultado["documentos"][0]["conteudo"]
    assert "template_de_proposta_comercial.md" in resultado["resposta"]


def test_tool_buscar_template_inexistente() -> None:
    """Deve retornar mensagem clara quando o template buscado não existir em data/templates."""
    saida = buscar_template_tool.invoke({"termo_busca": "contrato de estagio"})
    assert "Nenhum template" in saida


def test_loop_reformulacao_quando_primeira_busca_insuficiente(
    monkeypatch: pytest.MonkeyPatch,
    temp_vectorstore: Chroma,
) -> None:
    """Deve reformular a pergunta e buscar novamente quando a 1ª avaliação retornar False."""
    mock_cls_llm = MagicMock()
    mock_cls_llm.with_structured_output.return_value.invoke.return_value = (
        ClassificacaoIntencao(intencao="processo")
    )

    mock_av_llm = MagicMock()
    mock_av_llm.with_structured_output.return_value.invoke.side_effect = [
        AvaliacaoDocumentos(suficiente=False),
        AvaliacaoDocumentos(suficiente=True),
    ]

    mock_ref_llm = MagicMock()
    mock_ref_llm.invoke.return_value = AIMessage(
        content="Git Flow branches main develop Pull Request aprovacao Code Review"
    )

    mock_resp_llm = MagicMock()
    mock_resp_llm.invoke.return_value = AIMessage(
        content=(
            "Todo PR precisa de pelo menos 1 aprovação. "
            "Fonte: processo_de_gest_o_de_qualidade_e_padr_es_t_cnicos.md"
        )
    )

    consultas_realizadas: list[str] = []
    busca_original = temp_vectorstore.similarity_search

    def _spy_similarity_search(query: str, k: int = 4) -> list[Document]:
        consultas_realizadas.append(query)
        return busca_original(query=query, k=k)

    monkeypatch.setattr("agent.nodes.classificar.llm", mock_cls_llm)
    monkeypatch.setattr("agent.nodes.recuperar.get_vectorstore", lambda: temp_vectorstore)
    monkeypatch.setattr(temp_vectorstore, "similarity_search", _spy_similarity_search)
    monkeypatch.setattr("agent.nodes.avaliar.llm", mock_av_llm)
    monkeypatch.setattr("agent.nodes.reformular.llm", mock_ref_llm)
    monkeypatch.setattr("agent.nodes.responder.llm", mock_resp_llm)

    grafo = build_graph()
    config: RunnableConfig = {"configurable": {"thread_id": "teste-reformulacao"}}

    resultado = grafo.invoke(
        _make_turn_input("Quantos colegas precisam revisar meu código antes de subir?"),
        config=config,
    )

    assert "__interrupt__" not in resultado
    assert resultado["tentativas"] == 1
    assert resultado["suficiente"] is True
    assert mock_ref_llm.invoke.call_count == 1
    assert len(consultas_realizadas) == 2
    assert consultas_realizadas[1] == (
        "Git Flow branches main develop Pull Request aprovacao Code Review"
    )
    assert "1 aprovação" in resultado["resposta"]


def test_fluxo_completo_human_in_the_loop_e_registro_na_base(
    monkeypatch: pytest.MonkeyPatch,
    temp_vectorstore: Chroma,
) -> None:
    """Após 2 reformulações sem sucesso, deve pausar via interrupt(), retomar com Command(resume=...) e registrar no ChromaDB."""
    contagem_inicial = temp_vectorstore._collection.count()

    mock_cls_llm = MagicMock()
    mock_cls_llm.with_structured_output.return_value.invoke.return_value = (
        ClassificacaoIntencao(intencao="processo")
    )

    mock_av_llm = MagicMock()
    mock_av_llm.with_structured_output.return_value.invoke.return_value = (
        AvaliacaoDocumentos(suficiente=False)
    )

    mock_ref_llm = MagicMock()
    mock_ref_llm.invoke.side_effect = [
        AIMessage(content="afastamento temporario intercambio DGP Beets Jr"),
        AIMessage(content="trancamento licenca membro ativo regras DGP"),
    ]

    mock_resp_llm = MagicMock()
    mock_resp_llm.invoke.return_value = AIMessage(
        content=(
            "Solicite à DGP com 15 dias de antecedência; prazo máximo de 1 semestre. "
            f"Fonte: {FONTE_VETERANO}"
        )
    )

    monkeypatch.setattr("agent.nodes.classificar.llm", mock_cls_llm)
    monkeypatch.setattr("agent.nodes.recuperar.get_vectorstore", lambda: temp_vectorstore)
    monkeypatch.setattr("agent.nodes.avaliar.llm", mock_av_llm)
    monkeypatch.setattr("agent.nodes.reformular.llm", mock_ref_llm)
    monkeypatch.setattr("agent.nodes.registrar.get_vectorstore", lambda: temp_vectorstore)
    monkeypatch.setattr("agent.nodes.responder.llm", mock_resp_llm)

    grafo = build_graph()
    config: RunnableConfig = {"configurable": {"thread_id": "teste-hitl"}}
    pergunta_membro = "Como funciona o pedido de afastamento temporário para intercâmbio?"

    # 1ª fase: esgota as 2 reformulações e pausa no interrupt() do nó humano
    estado_pausado = grafo.invoke(_make_turn_input(pergunta_membro), config=config)

    assert "__interrupt__" in estado_pausado
    assert estado_pausado["tentativas"] == 2
    assert mock_ref_llm.invoke.call_count == 2
    payload_interrupt = estado_pausado["__interrupt__"][0].value
    assert payload_interrupt["pergunta"] == pergunta_membro

    # 2ª fase: veterano responde e grafo retoma com Command(resume=...)
    orientacao_veterano = (
        "Solicite à DGP com 15 dias de antecedência no Notion, por até 1 semestre letivo."
    )
    resultado_final = grafo.invoke(Command(resume=orientacao_veterano), config=config)

    assert "__interrupt__" not in resultado_final
    assert resultado_final["resposta_humana"] == orientacao_veterano
    assert FONTE_VETERANO in resultado_final["resposta"]
    assert len(resultado_final["messages"]) == 2

    # Verifica se o novo conhecimento foi indexado no ChromaDB com metadados de veterano
    assert temp_vectorstore._collection.count() == contagem_inicial + 1
    registros_veterano = temp_vectorstore.get(where={"source": FONTE_VETERANO})
    metadatas_vet = registros_veterano.get("metadatas") or []
    docs_vet = registros_veterano.get("documents") or []
    assert len(registros_veterano.get("ids") or []) == 1
    assert metadatas_vet[0]["validado_por"] == "veterano"
    assert pergunta_membro in docs_vet[0]
    assert orientacao_veterano in docs_vet[0]


def test_ingestao_markdown_preserva_source_e_idempotencia(tmp_path: Path) -> None:
    """O pipeline de ingestão deve preservar metadata['source'] e não duplicar chunks ao reexecutar."""
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "manual_teste.md").write_text(
        "# Manual de Teste\n\n## Seção 1\nConteúdo institucional de teste da Beets Jr.",
        encoding="utf-8",
    )

    persist_dir = tmp_path / "chroma_ingest"
    vs = get_vectorstore(
        persist_directory=persist_dir,
        collection_name="test_ingest",
        embeddings=DeterministicFakeEmbedding(size=64),
    )

    total_1 = ingest_documents(docs_dir=docs_dir, persist_directory=persist_dir, vectorstore=vs)
    total_2 = ingest_documents(docs_dir=docs_dir, persist_directory=persist_dir, vectorstore=vs)

    assert total_1 >= 1
    assert total_1 == total_2
    assert vs._collection.count() == total_1

    dados = vs.get()
    metadatas_ing = dados.get("metadatas") or []
    assert len(metadatas_ing) == total_1
    assert all(meta["source"] == "manual_teste.md" for meta in metadatas_ing)
