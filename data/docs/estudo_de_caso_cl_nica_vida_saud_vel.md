# Estudo de Caso: Site Institucional e Sistema de Agendamento — Clínica Vida Saudável

**Categoria:** Sistema Web + Site Institucional  
**Cliente:** Clínica médica multidisciplinar localizada em Sorocaba/SP (nome anonimizado)  
**Duração:** 10 semanas (5 sprints de 2 semanas)  
**Equipe:** 1 Gerente de Projetos, 3 Desenvolvedores Full-Stack, 1 Designer UI/UX  

## 1. Objetivo do Projeto
A clínica realizava todos os agendamentos manualmente via telefone e WhatsApp, o que gerava sobrecarga na recepção, conflitos de horários e perda de pacientes fora do horário comercial. O objetivo foi criar um site institucional moderno para apresentar as especialidades e um sistema web de agendamento online integrado à agenda dos médicos.

## 2. Escopo Entregue
- **Site Institucional:** Páginas *Home*, *Sobre*, *Especialidades*, *Corpo Clínico* e *Contato* com mapa integrado e SEO básico.
- **Portal do Paciente:** Cadastro simples, busca de horários disponíveis por especialidade ou médico, confirmação de agendamento e histórico de consultas.
- **Painel Administrativo (Recepção e Médicos):** Gestão de grades de horários, bloqueio de datas/feriados, confirmação de presença e visualização de agenda diária/semanal.
- **Notificações:** Envio automático de e-mail de confirmação e lembrete 24h antes da consulta.

## 3. Stack Tecnológica Utilizada
- **Front-end:** React.js com TypeScript, Vite e Tailwind CSS.
- **Back-end:** Node.js com Express e Prisma ORM.
- **Banco de Dados:** PostgreSQL.
- **Infraestrutura e Serviços:** Front-end na Vercel, Back-end e Banco no Railway, envio de e-mails via Resend.

## 4. Desafios Técnicos Enfrentados
- **Concorrência de Horários (Race Condition):** Dois pacientes tentando agendar o mesmo horário com o mesmo médico simultaneamente. Resolvemos utilizando transações no PostgreSQL com trava otimista e constraint única composta (`medico_id`, `data_hora`).
- **Fusos Horários:** Problemas iniciais com horários salvos em UTC sendo exibidos com diferença de 3 horas no front-end. Padronizamos o uso da biblioteca `date-fns-tz` mantendo tudo em UTC no banco e convertendo para `America/Sao_Paulo` apenas na interface.

## 5. Lições Aprendidas
- Validar o fluxo de cancelamento e remarcação logo no diagnóstico evitou retrabalho no meio do projeto.
- Criar um ambiente de *seed* (dados falsos realistas) no banco de dados acelerou muito os testes durante as reuniões de review com a cliente.
- A cliente deu nota **10 no NPS** e reduziu em cerca de 40% o volume de ligações repetitivas na recepção no primeiro mês.