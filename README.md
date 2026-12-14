# Agente Memória da EJ — Beets Jr

Assistente institucional de chat em terminal desenvolvido para preservar, centralizar e evoluir o conhecimento interno da **Beets Jr** (Empresa Júnior de Ciência da Computação da UFSCar Sorocaba). O agente responde dúvidas de trainees, membros efetivos e diretoria consultando os documentos oficiais da EJ (sempre citando as fontes) e aprende continuamente com a orientação de veteranos (*Human-in-the-Loop*) quando encontra uma lacuna na base de conhecimento.

> **Governança e Escopo:** Solicitações fora do contexto institucional da EJ, bem como pedidos de dados pessoais sensíveis (LGPD), finanças confidenciais ou deliberações sigilosas da diretoria, são recusados de forma educada orientando o membro aos canais oficiais (DAF ou Presidência).

---

## Arquitetura do Grafo (LangGraph)

O agente é orquestrado como um `StateGraph` tipado (`EstadoEJ`) composto por **8 nós**, **2 arestas condicionais**, **1 loop de autocorreção** (até 2 reformulações), **Human-in-the-Loop** via `interrupt()` e **memória conversacional** por sessão (`MemorySaver` com `thread_id`).

```mermaid
flowchart TD
    START(["START"]) --> classificar["1. classificar<br/>(Classifica intenção e zera tentativas)"]

    classificar -->|"intencao == 'template'"| buscar_template["2. buscar_template<br/>(@tool em data/templates)"]
    classificar -->|"intencao == 'fora_de_escopo'"| responder["6. responder<br/>(Gera resposta / recusa e cita fontes)"]
    classificar -->|"processo | projeto_antigo | onboarding"| recuperar["3. recuperar<br/>(Busca semântica no ChromaDB)"]

    buscar_template --> responder
    recuperar --> avaliar["4. avaliar<br/>(Julga se os trechos são suficientes)"]

    avaliar -->|"suficiente == True"| responder
    avaliar -->|"suficiente == False<br/>e tentativas < 2"| reformular["5. reformular<br/>(Reescreve pergunta e tentativas + 1)"]
    reformular --> recuperar

    avaliar -->|"suficiente == False<br/>e tentativas >= 2"| humano["7. humano<br/>(interrupt: solicita resposta a veterano)"]
    humano -->|"Command(resume=...)"| registrar["8. registrar<br/>(Indexa novo conhecimento no ChromaDB)"]
    registrar --> responder
    responder --> END(["END"])
```

### Resumo dos Nós e Fluxo de Estado (`EstadoEJ`)

| Nó | Arquivo | Responsabilidade |
| :--- | :--- | :--- |
| `classificar` | `agent/nodes/classificar.py` | Usa *structured output* (Pydantic) considerando `messages` para classificar em `processo`, `projeto_antigo`, `template`, `onboarding` ou `fora_de_escopo`, zerando `tentativas = 0`. |
| `buscar_template` | `agent/nodes/buscar_template.py` | Aciona a `@tool` `buscar_template` para localizar modelos oficiais em `data/templates/` e armazena o resultado em `documentos`. |
| `recuperar` | `agent/nodes/recuperar.py` | Executa busca vetorial por similaridade no ChromaDB (`data/chroma_db`) salvando `[{"conteudo": ..., "fonte": ...}]` em `documentos`. |
| `avaliar` | `agent/nodes/avaliar.py` | Usa *structured output* para julgar se os documentos recuperados bastam para responder com precisão (`suficiente: bool`). |
| `reformular` | `agent/nodes/reformular.py` | Reescreve `pergunta` com sinônimos e vocabulário institucional alternativo, incrementando `tentativas` em `+ 1`. |
| `humano` | `agent/nodes/humano.py` | Pausa o grafo com `interrupt()` quando 2 reformulações não bastam, solicitando a resposta de um veterano e salvando em `resposta_humana`. |
| `registrar` | `agent/nodes/registrar.py` | Persiste o par pergunta original + `resposta_humana` no ChromaDB com `metadata={"source": "validado_por_veterano", ...}` para futuras consultas automáticas. |
| `responder` | `agent/nodes/responder.py` | Produz a resposta final fundamentada (ou recusa educada), cita explicitamente as fontes utilizadas e adiciona a `AIMessage` em `messages`. |

---

## Stack Tecnológica

- **Linguagem:** Python 3.13+
- **Gerenciador de pacotes e ambiente virtual:** [`uv`](https://docs.astral.sh/uv/)
- **LLM & Embeddings:** Google Gemini (`langchain-google-genai`)
- **Orquestração de agentes:** LangGraph & LangChain
- **Banco vetorial local:** ChromaDB com persistência em disco (`langchain-chroma`)
- **Validação estruturada:** Pydantic v2
- **Testes automatizados:** `pytest`

---

## Estrutura do Projeto

```text
Agent-Project/
├── .env.example               # Modelo das variáveis de ambiente
├── .env                       # Chaves reais de API (ignorado pelo Git)
├── .gitignore                 # Arquivos ignorados (.venv/, .env, chroma_db/)
├── .python-version            # Versão do Python (3.13) gerenciada pelo uv
├── pyproject.toml             # Metadados e dependências do projeto
├── uv.lock                    # Lockfile determinístico de versões
├── README.md                  # Documentação completa do projeto
├── main.py                    # Interface CLI interativa com streaming de logs e tratamento de interrupt
│
├── agent/                     # Pacote principal do agente (LangGraph)
│   ├── __init__.py
│   ├── llm.py                 # Configuração centralizada do ChatGoogleGenerativeAI
│   ├── state.py               # Definição da TypedDict EstadoEJ (com add_messages)
│   ├── tools.py               # @tool buscar_template para consulta em data/templates/
│   ├── graph.py               # Montagem do StateGraph, arestas condicionais e MemorySaver
│   └── nodes/                 # Implementação modular dos 8 nós do grafo
│       ├── __init__.py
│       ├── classificar.py     # Nó 1: Classificação de intenção (Pydantic)
│       ├── buscar_template.py # Nó 2: Invocação da tool de templates
│       ├── recuperar.py       # Nó 3: Recuperação semântica (RAG)
│       ├── avaliar.py         # Nó 4: Avaliação de suficiência dos documentos (Pydantic)
│       ├── reformular.py      # Nó 5: Reescrita de consulta para nova busca
│       ├── responder.py       # Nó 6: Resposta final com citação de fontes e recusa de escopo
│       ├── humano.py          # Nó 7: Auxílio externo com interrupt()
│       └── registrar.py       # Nó 8: Persistência de resposta de veterano no ChromaDB
│
├── rag/                       # Camada de ingestão e banco vetorial local
│   ├── __init__.py
│   ├── vectorstore.py         # Inicialização dos embeddings e do ChromaDB persistente
│   └── ingest.py              # Script CLI (python -m rag.ingest) de chunking e indexação Markdown
│
├── data/                      # Base de conhecimento institucional
│   ├── docs/                  # Documentos .md (onboarding, processos, governança, FAQ, estudos de caso)
│   ├── templates/             # Modelos oficiais .md (Proposta Comercial, ERD)
│   └── chroma_db/             # Persistência local gerada pelo ChromaDB (ignorada pelo Git)
│
└── tests/                     # Suíte de testes automatizados
    └── test_graph.py          # Testes pytest dos fluxos do grafo, HITL e ingestão RAG
```

---

## Como Rodar o Projeto

### 1. Pré-requisitos

- **Git** (`git --version`)
- **uv** (`uv --version`) — gerencia automaticamente o Python 3.13 e o ambiente virtual `.venv`.
  Caso ainda não tenha o `uv` instalado:
  ```bash
  # Linux / macOS
  curl -LsSf https://astral.sh/uv/install.sh | sh

  # Windows (PowerShell)
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- Uma **chave de API do Google Gemini** ([Google AI Studio](https://aistudio.google.com/)).

---

### 2. Clonar o repositório e instalar dependências

```bash
git clone https://github.com/gclemos45/Agente-BeetsJr.git
cd Agente-BeetsJr
uv sync
```

> O comando `uv sync` cria o ambiente `.venv` com Python 3.13 e instala todas as dependências (incluindo `pytest` para desenvolvimento) exatamente nas versões travadas em `uv.lock`.

---

### 3. Configurar as variáveis de ambiente (`.env`)

Crie o arquivo `.env` na raiz do projeto a partir do modelo `.env.example`:

```bash
cp .env.example .env
```

Edite o `.env` preenchendo sua chave da API Gemini:

```dotenv
# Obrigatória: chave de acesso à API do Google Gemini
GEMINI_API_KEY=sua_chave_aqui

# Opcional: modelo de chat (padrão: gemini-flash-latest)
GEMINI_MODEL=gemini-flash-latest

# Opcionais: modelo de embeddings e temperatura do LLM
# GEMINI_EMBEDDING_MODEL=models/gemini-embedding-001
# GEMINI_TEMPERATURE=0.0
```

---

### 4. Executar a ingestão da base de conhecimento (RAG)

Antes de iniciar o chat pela primeira vez (ou sempre que adicionar/editar arquivos `.md` em `data/docs/`), gere e atualize o banco vetorial local em `data/chroma_db`:

```bash
uv run python -m rag.ingest
```

O script lê todos os arquivos `.md` de `data/docs/`, divide o texto em chunks com `RecursiveCharacterTextSplitter` preservando obrigatoriamente o nome do arquivo em `metadata["source"]` e indexa os vetores de forma idempotente no ChromaDB.

Parâmetros opcionais da CLI de ingestão:
```bash
uv run python -m rag.ingest --docs-dir data/docs --persist-dir data/chroma_db --chunk-size 800 --chunk-overlap 150
```

---

### 5. Executar o assistente no terminal (`main.py`)

Inicie a interface interativa de chat:

```bash
uv run python main.py
```

#### Funcionalidades da CLI:
- **Identificação de sessão (`thread_id`):** ao abrir, informe seu nome/e-mail para manter o histórico da conversa no `MemorySaver` (ou pressione `Enter` para gerar um ID automático `sessao-xxxxxxxx`).
- **Rastreamento em tempo real:** exibe os nós percorridos, chamadas à `@tool buscar_template`, chunks e fontes recuperados do ChromaDB, tentativas de reformulação e rota final.
- **Atalhos durante o chat:**
  - `/trocar` — inicia ou alterna para outro `thread_id` (nova sessão de conversa).
  - `/debug` — oculta ou reexibe os logs detalhados de execução do grafo.
  - `sair` (ou `Ctrl+C` / `Ctrl+D`) — encerra o assistente com segurança.
- **Auxílio Humano (`interrupt`):** quando uma informação não consta na base mesmo após 2 reformulações, o terminal exibe o aviso `[Auxílio Humano — Dúvida encaminhada a um veterano]`, permite digitar a resposta validada ali mesmo e retoma o grafo automaticamente via `Command(resume=...)`, salvando o aprendizado no ChromaDB para consultas futuras.

---

### 6. Executar os testes automatizados (`pytest`)

Para rodar toda a suíte de testes automatizados em `tests/test_graph.py` (que valida RAG direto, recusa fora de escopo, busca de templates, loop de reformulação, pausa/retomada com `Command(resume=...)` + gravação no ChromaDB e idempotência da ingestão, sem consumir cota da API):

```bash
uv run pytest -v
```
