# Diário de IA — Projeto 1 (E-commerce)

> **Regra:** a IA propõe, eu verifico. Toda decisão importante é escrita primeiro por mim, depois comparada com a IA.

## Resumo do tempo

**Total estimado até 16/12:** ~26 h poupadas (≈ 7 h de trabalho com IA × ≈ 33 h estimadas sem IA; ~4,5× mais rápido)

**Total estimado de 28 e 29/12:** ~10,5 h poupadas (≈ 5 h de trabalho com IA × ≈ 16 h estimadas sem IA). Conta: tarefa curta leva ~15 min com IA e tarefa longa, ~1 h; sem IA, 3 vezes mais. É estimativa minha, não medição.

## Lições

### Validação: três resultados possíveis

Para validar dados uso 3 resultados: aprovado, aprovado com ressalva e reprovado, a partir de 6 famílias de checagem (completude, unicidade, integridade entre tabelas, nulos com regra, lógica de datas e faixas de valores). Os critérios são definidos antes de rodar, e validar não é ter zero problemas: é ter decisão registrada para cada um.

### Dois modelos para prever o risco

Vamos usar 2 modelos para prever o risco de o pedido atrasar: primeiro a regressão logística, para entender com clareza os motivos do risco, e depois o gradient boosting, para ver se há muita diferença. A escolha final pondera acerto e facilidade de explicar para a diretoria.

### Localidade dos números

O script Python valida os dados e as tabelas para seguir no Power BI ou no notebook, mas o Power BI estava configurado para a localidade do Brasil e leu o formato dos Estados Unidos de forma incorreta, distorcendo os valores numéricos (ex.: 19.90 → 1990). Lição: validar a origem não garante o dado depois da carga; confiro faixas de valores em cada etapa.

### Pergunta × gráfico

A coluna do eixo precisa separar exatamente os grupos que a hipótese compara. Usei valido_para_prazo (válido × inválido) quando a H1 pedia no prazo × atrasado; criei status_prazo e o resultado mudou de 4,16 × 1,76 para 4,29 × 2,27. Percebi o erro porque o número não bateu com o esperado.

### Direção do filtro

Como os relacionamentos e sentidos do modelo estrela já estão definidos, não altero a relação; uso a função CROSSFILTER dentro da medida para filtrar os pedidos pelos seus itens, já que as categorias dos produtos filtram só os itens. Deixar a relação bidirecional valeria para o modelo inteiro e criaria ambiguidade e lentidão.

### EDA antes das hipóteses

Fui direto para os testes em SQL e precisei voltar e alterar código quando apareceram os meses vazios e o pico. Uma olhada geral por mês, no começo, teria mostrado os dois. Voltar é normal; o que dá para evitar é voltar pelo que uma varredura rápida mostraria.

## Prompts que funcionaram (reutilizáveis)

- "Faça o papel de um supervisor cético e questione minhas decisões da etapa X, uma pergunta por vez."
- "Antes de me dar a resposta, critique esta minha versão: [rascunho]."

## Registro por dia

### 15/12/2026

#### Planejamento · Método das 5 habilidades e plano dos 3 projetos

- **A IA gerou:** Método, ordem dos projetos, cronograma
- **Eu corrigi ou decidi:** Mudei a ordem: e-commerce primeiro para pegar ritmo; incluí automação em Python e modelo preditivo no Projeto 1 após o feedback do currículo
- **Ferramenta:** Claude · **Tempo poupado:** ~4 h

#### Etapa 0 · Download da base

- **A IA gerou:** Tentou baixar do Kaggle e falhou (sem acesso)
- **Eu corrigi ou decidi:** Fiz o download manual
- **Ferramenta:** Claude · **Tempo poupado:** 0 h

### 16/12/2026

#### Etapa 2 · Fluxo de dados e ADRs

- **A IA gerou:** Diagrama Mermaid, ADR-001 e ADR-002
- **Eu corrigi ou decidi:** Reordenei o arquivo; corrigi "único usuário de demonstração", que contradizia o Canvas
- **Ferramenta:** Claude · **Tempo poupado:** ~1,5 h

#### Etapa 2 · Simulação de supervisor cético

- **A IA gerou:** 3 perguntas sobre as decisões
- **Eu corrigi ou decidi:** Respondi com minhas palavras; a resposta 2 estava incompleta (faltava "mesma base validada nos dois ramos")
- **Ferramenta:** Claude · **Tempo poupado:** — (aprendizado)

#### Etapa 3 · Critérios de validação e templates do log e do diário

- **A IA gerou:** 6 famílias de checagem, regra APTA / NÃO APTA, estrutura dos 2 documentos
- **Eu corrigi ou decidi:** Mantive os critérios propostos, definidos antes de rodar a validação
- **Ferramenta:** Claude · **Tempo poupado:** ~1,5 h

#### Etapa 3 · Script validar_dados.py (nulos, duplicados, datas impossíveis, status, log automático)

- **A IA gerou:** Script completo com as checagens e a geração automática do reports/log_validacao.md
- **Eu corrigi ou decidi:** Nenhum erro de execução; validei os resultados de cada checagem antes de aceitar o log. Exemplo: 96.478 entregues − 8 sem data − 23 com data suspeita = 96.447, igual à base usada no Power BI
- **Ferramenta:** Claude Code · **Tempo poupado:** ~5 h (≈1 dia sozinho; ~3 h com IA, incluindo a validação)

#### Etapa 3 · Conferência dos nomes reais das colunas e da licença

- **A IA gerou:** —
- **Eu corrigi ou decidi:** Comparei as colunas citadas pela IA com o head() dos CSVs: todas batiam; licença CC BY-NC-SA 4.0 confirmada no Kaggle
- **Ferramenta:** Manual · **Tempo poupado:** —

#### Etapa 4a · Modelo estrela: dCalendario, DIM_cep (1 milhão → 19.010 linhas), relações muitos:1 em sentido único

- **A IA gerou:** Calendário via DAX, código M da DIM_cep, diagnóstico das relações
- **Eu corrigi ou decidi:** Desliguei a data/hora automática; criei data_compra no Power Query (a data com hora não casava com o calendário); apliquei o M da DIM_cep
- **Ferramenta:** Claude (MCP Power BI) · **Tempo poupado:** ~5 h

#### Etapa 4a · Colunas de negócio e 11 medidas DAX

- **A IA gerou:** valido_para_prazo, dias_atraso, nota_pedido e medidas em pastas
- **Eu corrigi ou decidi:** Conferi a base de prazo: 96.478 − 8 − 23 = 96.447, bate exatamente
- **Ferramenta:** Claude (MCP Power BI) · **Tempo poupado:** ~3 h

#### Etapa 4a · Erro de localidade na carga (preço ×100)

- **A IA gerou:** Detectou preço mínimo 85 e nenhum valor com centavos
- **Eu corrigi ou decidi:** Corrigi a localidade de importação do arquivo para en-US; receita foi de R$ 1,58 bi para R$ 15,84 mi
- **Ferramenta:** Claude (MCP Power BI) · **Tempo poupado:** ~1,5 h

#### Etapa 4b · H1: atraso × nota

- **A IA gerou:** Conferência do gráfico
- **Eu corrigi ou decidi:** Meu gráfico usava valido_para_prazo (4,16 × 1,76) e respondia outra pergunta; criei status_prazo (4,29 no prazo × 2,27 atrasado)
- **Ferramenta:** Claude · **Tempo poupado:** ~0,5 h

#### Etapa 4b · H2: rotas

- **A IA gerou:** Colunas de rota, margem de erro por rota
- **Eu corrigi ou decidi:** Interpretei: confirmada com ressalva — SP → RJ (rota curta) com 14,2% de atraso
- **Ferramenta:** Claude · **Tempo poupado:** ~2 h

#### Etapa 4b · H3: filtro de categoria não funcionava

- **A IA gerou:** Diagnóstico da direção do filtro e medidas com CROSSFILTER
- **Eu corrigi ou decidi:** Propus analisar por peso médio e por volume; ajustamos para faixas no nível do pedido + dispersão por categoria
- **Ferramenta:** Claude (MCP Power BI) · **Tempo poupado:** ~2 h

### 28/12/2026

#### Etapa 4b · H4: prazo prometido por rota, em SQL (DuckDB)

- **A IA gerou:** Queries com lacunas para eu completar, JOIN da rota, rascunho da conclusão
- **Eu corrigi ou decidi:** A IA se adiantou e fez a análise em pandas; redirecionei para SQL. Também me passou uma célula que dava erro (tabela `orders` inexistente) e refazia o que o notebook já tinha. Interpretei: SP → AL é apertada o ano todo; em SP → RJ o atraso se concentra de nov/2017 a mar/2018
- **Ferramenta:** Claude Code · **Tempo poupado:** ~2 h

#### Etapa 4b · H2: revisão pico × fora do pico, em SQL

- **A IA gerou:** Apontou que o pico afetava a H2, query com lacuna para eu completar, crítica da minha frase
- **Eu corrigi ou decidi:** Interpretei: a diferença só é grande no pico, então mudei a conclusão da H2. A IA completou que o pico pesa nas rotas interestaduais, não em todas
- **Ferramenta:** Claude Code · **Tempo poupado:** ~0,5 h

#### Etapa 4b · H3: revisão peso × rota × período, em SQL

- **A IA gerou:** Query com lacuna para eu completar, comparação dos limites de 5 e 10 kg, texto da revisão
- **Eu corrigi ou decidi:** Testei 5 kg como limite de pedido leve e li que o peso tem efeito leve; a conclusão se manteve com 10 kg, que ficou no registro por ser o limite da H3 original
- **Ferramenta:** Claude Code · **Tempo poupado:** ~0,5 h

#### Etapa 4b · H1: teste com a última avaliação, em SQL

- **A IA gerou:** Query com lacuna para eu completar
- **Eu corrigi ou decidi:** A H1 não muda: 4,29 × 2,27 nas duas formas
- **Ferramenta:** Claude Code · **Tempo poupado:** ~0,5 h

#### Etapa 4b · H5: categorias × vendedores, em SQL

- **A IA gerou:** Redação da hipótese e dos critérios, queries com lacunas, conta da rota, rascunho da conclusão
- **Eu corrigi ou decidi:** Propus investigar as categorias e defini "poucos" como 5 vendedores. Li que a queda sem eles é pequena e refutei a hipótese; achei os vendedores 06a2c3 e beadbe. A IA corrigiu duas leituras minhas: em audio, os 5 só vendem mais; e o critério fora do pico é comparar com as outras categorias no mesmo período
- **Ferramenta:** Claude Code · **Tempo poupado:** ~2 h

#### Etapa 5 · Wireframe do painel no Figma

- **A IA gerou:** Duas versões das 3 páginas
- **Eu corrigi ou decidi:** Achei a v1 crua e com laranja forte demais; pedi referências de grandes empresas. Pedi o % com o total de pedidos por rota e o card de recomendação por impacto
- **Ferramenta:** Claude (MCP Figma) · **Tempo poupado:** ~2 h

#### Etapa 3 · EDA com a skill e relatório inicial em PDF

- **A IA gerou:** Relatório de 6 páginas e skill refeita
- **Eu corrigi ou decidi:** Pedi para comparar a skill com o log: ela não mostrava as avaliações repetidas nem os meses vazios
- **Ferramenta:** Claude · **Tempo poupado:** ~2 h

### 29/12/2026

#### Etapa 4b · H1: dentro e fora do pico, em SQL

- **A IA gerou:** Query com lacunas para eu completar
- **Eu corrigi ou decidi:** Completei as 3 lacunas. Minha aposta, antes de rodar: as notas seriam piores no pico
- **Ferramenta:** Claude · **Tempo poupado:** ~0,5 h

#### Documentação · Processo de análise e revisão dos documentos

- **A IA gerou:** `processo-analise.md`, ADR-004 e correções no log, nas hipóteses e no README
- **Eu corrigi ou decidi:** Questionei a ordem das etapas (a EDA tinha sido pulada) e o papel de SQL e Python
- **Ferramenta:** Claude · **Tempo poupado:** ~0,5 h