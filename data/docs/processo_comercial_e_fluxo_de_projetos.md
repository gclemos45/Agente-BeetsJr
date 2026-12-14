# Processo Comercial e Fluxo de Projetos — Beets Jr

Este documento descreve o ciclo de vida completo de um projeto na Beets Jr, desde a chegada de um novo lead até o encerramento e coleta de feedback no pós-venda.

## 1. Prospecção e Contato Inicial
Os leads chegam à Beets Jr por dois canais principais:
- **Inbound:** Formulário do site institucional, Instagram, LinkedIn ou indicação de ex-clientes e professores da UFSCar Sorocaba.
- **Outbound (Prospecção Ativa):** Contato direto da Diretoria Comercial com empresas locais da Região Metropolitana de Sorocaba (RMS), clínicas, comércios e startups.

### Qualificação (SDR)
Assim que um contato é registrado no nosso CRM (Notion), um membro da Diretoria Comercial tem até **24 horas úteis** para responder e agendar uma breve ligação de qualificação (15 minutos). O objetivo é entender se a demanda se encaixa na nossa carta de serviços (sites institucionais, sistemas web sob medida, e-commerces e landing pages).

## 2. Reunião de Diagnóstico
Se o lead for qualificado, agendamos a **Reunião de Diagnóstico** (45 a 60 minutos), que conta com a presença de um consultor comercial e um membro técnico (geralmente da Diretoria de Projetos).

### O que levantamos no diagnóstico:
- Dores atuais do cliente e objetivos de negócio;
- Funcionalidades essenciais (MVP) vs. desejáveis;
- Público-alvo do sistema ou site;
- Expectativa de prazo e orçamento aproximado;
- Necessidade de integrações com ferramentas que o cliente já utiliza (ex: gateways de pagamento, planilhas, ERPs).

## 3. Elaboração e Apresentação da Proposta Comercial
Com as informações do diagnóstico, o time técnico faz uma estimativa de esforço em horas/sprints e define a arquitetura preliminar. Em paralelo, o comercial monta a proposta usando o template oficial (`template_proposta_comercial.md`).

- **Prazo interno:** Até 5 dias úteis após o diagnóstico.
- **Apresentação:** Sempre que possível, a proposta é apresentada em uma reunião síncrona (online ou presencial na sala da EJ) para tirar dúvidas e negociar escopo ou condições de pagamento.

## 4. Assinatura de Contrato e Kick-off
Após o aceite da proposta:
1. A Diretoria Administrativo-Financeira (DAF) gera o contrato com base no modelo jurídico validado pela federação (FEJESP).
2. O contrato é assinado digitalmente (via ZapSign ou Gov.br) pelo cliente e pelo Presidente da Beets Jr.
3. Após o pagamento da entrada (geralmente 30% a 40% do valor total), o projeto é oficialmente repassado do Comercial para Projetos (Passagem de Bastão).
4. Realizamos a **Reunião de Kick-off** com o cliente para apresentar a equipe alocada, alinhar canais de comunicação (grupo no WhatsApp/e-mail) e validar o cronograma das sprints.

## 5. Execução (Sprints Ágeis)
Os projetos são conduzidos utilizando uma adaptação do **Scrum**:
- **Duração das Sprints:** 1 a 2 semanas, dependendo do porte do projeto.
- **Planejamento (Planning):** Definição das tarefas da sprint no quadro do projeto.
- **Desenvolvimento e Validação:** Ao final de cada sprint, realizamos uma **Review** com o cliente para demonstrar as telas e funcionalidades desenvolvidas em ambiente de homologação. Isso evita surpresas na entrega final.

## 6. Homologação e Deploy
Quando todas as funcionalidades do escopo são concluídas:
- O sistema fica disponível em ambiente de homologação por **7 dias corridos** para que o cliente realize testes de aceitação.
- Ajustes de bugs ou pequenas adequações previstas em escopo são corrigidos nessa fase.
- Com o "de acordo" formal do cliente, realizamos o **Deploy em produção**, configuramos o domínio/SSL e entregamos a documentação de uso e credenciais de acesso.

## 7. Pós-Venda, Garantia e Pesquisa de NPS
A entrega do código não encerra o relacionamento com o cliente:
- **Período de Garantia:** Oferecemos **90 dias de garantia** para correção de bugs estruturais referentes ao escopo entregue (novas funcionalidades são orçadas à parte).
- **Pesquisa de NPS (Net Promoter Score):** Em até 7 dias após o deploy, a Diretoria de Qualidade envia um formulário curto avaliando a satisfação do cliente (nota de 0 a 10) e coletando depoimentos.
- **Follow-up:** Após 30 dias em produção, o Gerente de Projetos faz um contato rápido para verificar se a equipe do cliente está utilizando bem o sistema e se há novas demandas (upsell).