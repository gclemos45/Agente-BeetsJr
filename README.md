# Agente Memória da EJ — Beets Jr

Assistente de chat em terminal desenvolvido para preservar e centralizar o conhecimento institucional da Beets Jr. O agente responde dúvidas de membros novos, veteranos e diretoria consultando os documentos internos da EJ (sempre citando a fonte) e aprende continuamente com a ajuda de veteranos quando não encontra uma resposta na base.

> Fora de escopo: Questinamentos que não forem adequados para o agente responder, são recusados educadamente pelo mesmo.

---

## Funcionamento Básico

O agente foi estruturado como um grafo de estados em LangGraph com 8 nós, 2 arestas condicionais e 1 loop de autocorreção:

1. **Classificação de intenção:** o LLM analisa a pergunta do membro e classifica em `processo`, `projeto_antigo`, `template`, `onboarding` ou `fora_de_escopo`.
2. **Roteamento inicial:**
   - Se for **`template`**, aciona uma *tool* que localiza e retorna o arquivo na pasta de modelos.
   - Se for **`fora_de_escopo`**, segue direto para uma recusa educada.
   - Para os demais casos, inicia a busca semântica (**RAG**) na base vetorial local (Chroma).
3. **Avaliação e Loop de reformulação:** o LLM julga se os trechos recuperados são suficientes para responder. Caso não sejam, reformula a consulta e tenta buscar novamente (até **2 tentativas**).
4. **Human-in-the-loop (Auxílio externo):** se mesmo após 2 tentativas a informação não for encontrada, o grafo pausa (`interrupt`) e solicita a resposta de um veterano. A resposta validada é entregue ao membro e salva automaticamente no Chroma para consultas futuras.
5. **Memória de conversa:** o agente mantém o histórico por usuário (`checkpointer` com `thread_id`), permitindo perguntas de acompanhamento sobre o mesmo assunto.

---

## Stack Tecnológica

- **Linguagem:** Python 3.13
- **Gerenciador de pacotes/ambiente:** `uv`
- **Orquestração do agente:** LangGraph & LangChain
- **Banco vetorial local:** ChromaDB (`langchain-chroma`)
- **Interface:** Terminal (CLI)

---

## Estrutura do Projeto

O projeto utiliza flat layout com separação modular dos nós para facilitar o trabalho paralelo em equipe e evitar conflitos de merge.

```text
memoria-ej/
├── .env.example               # Modelo das variáveis de ambiente (commitado)
├── .env                       # Chaves de API reais (ignorado pelo Git)
├── .gitignore                 # Arquivos ignorados (.venv/, .env, chroma_db/)
├── .python-version            # Versão fixa do Python (3.13) gerenciada pelo uv
├── pyproject.toml             # Metadados e dependências do projeto
├── uv.lock                    # Trava exata das versões das bibliotecas
├── README.md                  # Documentação do projeto
├── main.py                    # Ponto de entrada: interface CLI, loop do chat e tratamento de interrupt
│
├── agent/                     # Pacote principal do agente (LangGraph)
│   ├── __init__.py
│   ├── state.py               # Definição do TypedDict EstadoEJ
│   ├── llm.py                 # Configuração centralizada do LLM e Embeddings
│   ├── tools.py               # Tool de busca de arquivos na pasta de templates
│   ├── graph.py               # Montagem do StateGraph, nós, arestas condicionais e checkpointer
│   └── nodes/                 # Implementação isolada dos nós do grafo
│       ├── __init__.py
│       ├── classificar.py     # Nó: Classificar intenção
│       ├── recuperar.py       # Nó: Recuperar documentos (RAG)
│       ├── avaliar.py         # Nós: Avaliar relevância e Reformular consulta
│       ├── responder.py       # Nó: Gerar resposta final com citação de fonte
│       └── humano.py          # Nós: Auxílio externo (interrupt) e Registrar conhecimento
│
├── rag/                       # Camada de ingestão e consulta vetorial (Chroma)
│   ├── __init__.py
│   ├── ingest.py              # Script para ler data/docs/ e gerar o banco local em chroma_db/
│   └── vectorstore.py         # Funções de conexão, busca por similaridade e adição de documentos
│
├── data/                      # Base de conhecimento controlada
│   ├── docs/                  # Documentos em Markdown (processos, projetos, onboarding)
│   └── templates/             # Arquivos de modelos retornados pela tool de templates
│
└── tests/                     # Testes automatizados
    └── test_graph.py          # Testes dos fluxos do grafo e do RAG
```

## Como Rodar o Projeto

Este guia cobre todo o passo a passo para colocar o **Agente Memória da EJ** para funcionar localmente, do zero até a primeira conversa no terminal.

### 1. Pré-requisitos

Antes de começar, certifique-se de ter instalado:
- **Git** (`git --version`)
- **uv** (`uv --version`) — gerenciador de pacotes e ambientes Python.
  - *Não precisa instalar o Python 3.13 manualmente:* o `uv` baixa e configura a versão exata automaticamente.
  - Caso ainda não tenha o `uv`, instale com:
    ```bash
    # Linux / macOS
    curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh

    # Windows (PowerShell)
    powershell -ExecutionPolicy ByPass -c "irm [https://astral.sh/uv/install.ps1](https://astral.sh/uv/install.ps1) | iex"
    ```

---

### 2. Clonar o repositório e instalar as dependências

```bash
git clone <url-do-repositorio>
cd memoria-ej
uv sync
```