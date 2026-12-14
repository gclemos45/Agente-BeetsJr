# Estudo de Caso: Loja Virtual — Associação de Artesãos Locais

**Categoria:** E-commerce  
**Cliente:** Associação de artesãos da região de Sorocaba (nome anonimizado)  
**Duração:** 8 semanas (4 sprints de 2 semanas)  
**Equipe:** 1 Gerente de Projetos, 2 Desenvolvedores, 1 Designer  

## 1. Objetivo do Projeto
Os artesãos vendiam apenas em feiras presenciais aos finais de semana e queriam expandir as vendas para todo o Brasil. Eles precisavam de uma loja virtual leve, com painel administrativo extremamente intuitivo (pois muitos membros tinham pouca familiaridade com tecnologia) e pagamento online seguro.

## 2. Escopo Entregue
- **Catálogo de Produtos:** Listagem com filtros por categoria (cerâmica, macramê, madeira, tecidos), busca por texto e página de detalhes com galeria de fotos.
- **Carrinho e Checkout:** Cálculo de frete integrado, aplicação de cupons de desconto e pagamento via Pix e Cartão de Crédito.
- **Painel de Gestão:** Cadastro de produtos com upload de imagens, controle simples de estoque (peças únicas ou em pequena escala) e atualização de status do pedido (Pago, Em Produção, Enviado).
- **Área do Cliente:** Acompanhamento de pedidos e código de rastreio.

## 3. Stack Tecnológica Utilizada
- **Framework Full-Stack:** Next.js (App Router) com TypeScript e Tailwind CSS.
- **Banco de Dados, Auth e Storage:** Supabase (PostgreSQL + Supabase Auth + Supabase Storage para fotos dos produtos).
- **Pagamentos:** Stripe Checkout (com suporte a Cartão e Pix) + Webhooks para atualização automática de status.
- **Cálculo de Frete:** API do Melhor Envio.
- **Hospedagem:** Vercel.

## 4. Observações de Arquitetura
- **Performance e SEO:** Utilizamos *Server Components* e geração estática incremental (ISR) nas páginas de produtos para garantir carregamento rápido e boa indexação no Google.
- **Segurança no Checkout:** O valor final do carrinho é sempre recalculado no servidor (Route Handler do Next.js) consultando os preços reais no Supabase antes de criar a sessão do Stripe, evitando manipulação de preços no lado do cliente.
- **Webhooks Idempotentes:** Implementamos verificação de assinatura do Stripe e controle de idempotência para garantir que um mesmo evento de pagamento não dê baixa duplicada no estoque.

## 5. Resultados e Lições Aprendidas
- O uso do Supabase economizou cerca de 2 semanas de desenvolvimento que seriam gastas construindo autenticação e upload de arquivos do zero.
- Gravamos vídeos curtos (3 minutos cada) no Loom ensinando a diretoria da associação a cadastrar produtos, o que reduziu drasticamente as dúvidas no pós-venda.