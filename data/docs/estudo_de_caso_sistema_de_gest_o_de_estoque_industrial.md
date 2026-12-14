# Estudo de Caso: Sistema Web de Gestão de Estoque — Pequena Indústria

**Categoria:** Sistema Web Interno (ERP Modular)  
**Cliente:** Pequena indústria de embalagens e peças plásticas (nome anonimizado)  
**Duração:** 12 semanas (6 sprints de 2 semanas)  
**Equipe:** 1 Gerente de Projetos, 3 Desenvolvedores (2 Back-end, 1 Front-end)  

## 1. Objetivo do Projeto
A indústria controlava a entrada de matéria-prima e a saída de produtos acabados em dezenas de planilhas Excel descentralizadas, o que causava divergências de inventário e atrasos na reposição de insumos. O objetivo foi desenvolver um sistema web interno centralizado, com controle de permissões e relatórios gerenciais.

## 2. Funcionalidades Entregues
- **Cadastro de Insumos e Produtos:** Gestão de SKUs, fornecedores, unidade de medida e estoque mínimo de segurança.
- **Movimentações de Estoque:** Registro de entradas (com número da nota fiscal), saídas para produção, ajustes manuais e histórico completo (log de auditoria de quem fez cada movimentação).
- **Alertas Automáticos:** Destaque visual no dashboard e envio de alerta diário quando um insumo atinge o estoque mínimo.
- **Relatórios e Exportação:** Geração de relatórios filtrados por período em formato PDF e CSV/Excel para a contabilidade.
- **Controle de Acesso (RBAC):** Perfis distintos para *Operador de Almoxarifado*, *Gerente de Produção* e *Administrador*.

## 3. Stack Tecnológica Utilizada
- **Back-end:** Python com Django e Django REST Framework (DRF).
- **Front-end:** React.js com TypeScript e Material UI (MUI) para agilizar a criação de tabelas densas e formulários.
- **Banco de Dados:** PostgreSQL.
- **Containerização e Deploy:** Docker e Docker Compose rodando em uma VPS (DigitalOcean) com Nginx como proxy reverso e SSL via Let's Encrypt.

## 4. Integrações e Decisões Técnicas
- **Por que Django?** A maturidade do Django ORM, o sistema de permissões nativo e o Django Admin (usado como painel de emergência para suporte técnico) aceleraram muito a entrega de regras de negócio complexas.
- **Leitor de Código de Barras USB:** O sistema foi preparado para receber inputs de leitores de código de barras comuns (que emulam teclado) no campo de busca de SKU, agilizando o trabalho no chão de fábrica sem exigir hardware caro.
- **Backup Automatizado:** Configuramos um cronjob no servidor para fazer dump diário do PostgreSQL e enviar para um bucket privado (S3 compatível) com retenção de 30 dias.

## 5. Lições Aprendidas
- Fazer uma visita técnica presencial à fábrica antes de desenhar as telas foi essencial: percebemos que os operadores usavam monitores antigos de baixa resolução, o que nos fez ajustar a densidade das tabelas no front-end.
- Documentar a API com `drf-spectacular` (Swagger/OpenAPI) facilitou enormemente a integração entre o time de back-end e front-end.