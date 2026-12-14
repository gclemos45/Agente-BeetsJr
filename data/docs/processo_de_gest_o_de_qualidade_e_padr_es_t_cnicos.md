# Processo de Gestão de Qualidade e Padrões Técnicos — Beets Jr

Para garantir que nossos códigos sejam sustentáveis, fáceis de manter por futuras gestões e livres de bugs críticos, todos os projetos da Beets Jr seguem os padrões técnicos e rituais descritos abaixo.

## 1. Fluxo de Git e GitHub
Utilizamos o GitHub (organização `beets-jr`) para versionamento de todos os projetos. Adotamos uma versão simplificada do **Git Flow**.

### Branches Principais
- `main`: Código em produção. **Nunca** faça commits diretos na `main`.
- `develop`: Branch de integração das funcionalidades prontas para homologação.

### Branches de Trabalho
Toda nova tarefa deve partir da `develop` seguindo a nomenclatura:
- `feat/nome-da-funcionalidade` (ex: `feat/tela-agendamento`)
- `fix/descricao-do-bug` (ex: `fix/erro-calculo-frete`)
- `chore/tarefa-infra-ou-docs` (ex: `chore/atualizar-readme`)

### Padrão de Commits
Seguimos o **Conventional Commits** em português ou inglês (manter consistência dentro do mesmo repositório):
- `feat: adiciona filtro de busca por data`
- `fix: corrige validação de CPF no cadastro`
- `docs: atualiza instruções de setup local`
- `refactor: simplifica lógica de autenticação`

## 2. Pull Requests (PRs) e Code Review
Nenhuma alteração entra na `develop` ou `main` sem passar por um Pull Request revisado.

### Regras para abrir um PR:
1. O PR deve ser pequeno e focado em uma única tarefa ou história de usuário.
2. Preencha a descrição do PR explicando **o que foi feito**, **como testar** e adicione prints/GIFs caso haja mudanças visuais.
3. Garanta que os testes automatizados e o linter (ESLint/Prettier ou Flake8/Black) estejam passando sem erros.

### Regras para Revisão (Code Review):
- Todo PR precisa de pelo menos **1 aprovação** de outro desenvolvedor do time (preferencialmente o Tech Lead ou um membro mais experiente).
- O foco do review é: legibilidade, aderência aos requisitos, segurança básica (evitar vazamento de chaves ou SQL Injection) e performance.
- Comentários devem ser sempre construtivos e focados no código, nunca na pessoa.

## 3. Ferramentas de Gestão e Comunicação
- **Notion:** Nossa "central de comando". Contém o CRM, documentação dos projetos, atas de reuniões gerais e o roadmap da EJ.
- **Trello ou GitHub Projects:** Usado para o quadro Kanban das sprints (colunas: *Backlog*, *To Do*, *In Progress*, *Code Review*, *Homologação*, *Done*).
- **Discord:** Comunicação diária da equipe, salas de voz para *pair programming* e *dailies*, além de canais específicos por projeto.
- **Google Workspace:** E-mail institucional (`@beetsjr.com.br`), Google Meet para reuniões com clientes e Google Drive para armazenamento de contratos e assets.

## 4. Rituais Ágeis Internos
Como somos estudantes universitários com grades horárias diferentes, adaptamos os rituais para respeitar as aulas e provas:
- **Daily Assíncrona:** De segunda a sexta, até às 12h, cada membro envia no canal do projeto no Discord: (1) O que fez ontem, (2) O que fará hoje, (3) Se há algum impedimento.
- **Weekly do Projeto:** Reunião síncrona semanal (30 a 45 min) para alinhar entregas, destravar impedimentos técnicos e revisar o quadro da sprint.
- **Retrospectiva:** Realizada ao final de cada projeto (ou a cada 2 sprints em projetos longos) para discutir o que deu certo, o que pode melhorar e registrar lições aprendidas.

## 5. Critérios de Entrega (Definition of Done - DoD)
Uma tarefa só pode ser movida para **Done** quando:
- O código foi revisado e aprovado via Pull Request;
- A funcionalidade foi testada em ambiente local e de homologação;
- Não há `console.log` esquecidos ou credenciais hardcoded no código;
- A responsividade (desktop e mobile web) foi verificada;
- A documentação técnica (ex: README ou Swagger da API) foi atualizada, se aplicável.