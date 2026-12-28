# Diário de IA — Projeto 1 (E-commerce)

Regra: a IA propõe, eu verifico. Toda decisão importante é escrita primeiro por mim,
depois comparada com a IA.

## Registro

| Data | Etapa | Tarefa | Ferramenta | O que a IA gerou | O que eu corrigi / decidi | Tempo poupado (estimado) |
|---|---|---|---|---|---|---|
| 15/12 | Planejamento | Método das 5 habilidades e plano dos 3 projetos | Claude | Método, ordem dos projetos, cronograma | Mudei a ordem: e-commerce primeiro para pegar ritmo; incluí automação em Python e modelo preditivo no Projeto 1 após o feedback do currículo | ~4 h |
| 15/12 | Etapa 0 | Download da base | Claude | Tentou baixar do Kaggle e falhou (sem acesso) | Fiz o download manual | 0 h |
| 16/12 | Etapa 2 | Fluxo de dados e ADRs | Claude | Diagrama Mermaid, ADR-001 e ADR-002 | Reordenei o arquivo; corrigi "único usuário de demonstração", que contradizia o Canvas | ~1,5 h |
| 16/12 | Etapa 2 | Simulação de supervisor cético | Claude | 3 perguntas sobre as decisões | Respondi com minhas palavras; a resposta 2 estava incompleta (faltava "mesma base validada nos dois ramos") | — (aprendizado) |
| 16/12 | Etapa 3 | Critérios de validação e templates do log e do diário | Claude | 6 famílias de checagem, regra APTA / NÃO APTA, estrutura dos 2 documentos | Mantive os critérios propostos, definidos antes de rodar a validação | ~1,5 h |
| 16/12 | Etapa 3 | Script validar_dados.py (nulos, duplicados, datas impossíveis, status, log automático) | Claude Code | Script completo com as checagens e a geração automática do reports/log_validacao.md | Nenhum erro de execução; validei os resultados de cada checagem antes de aceitar o log. [preencher: exemplo concreto do que conferi] | ~5 h (≈1 dia sozinho; ~3 h com IA, incluindo a validação) |
| 16/12 | Etapa 3 | Conferência dos nomes reais das colunas e da licença | Manual | — | Comparei as colunas citadas pela IA com o head() dos CSVs: todas batiam; licença CC BY-NC-SA 4.0 confirmada no Kaggle | — |
| 16/12 | Etapa 4a | Modelo estrela: dCalendario, DIM_cep (1 milhão → 19.010 linhas), relações muitos:1 em sentido único | Claude (MCP Power BI) | Calendário via DAX, código M da DIM_cep, diagnóstico das relações | Desliguei a data/hora automática; criei data_compra no Power Query (a data com hora não casava com o calendário); apliquei o M da DIM_cep | ~5 h |
| 16/12 | Etapa 4a | Colunas de negócio e 11 medidas DAX | Claude (MCP Power BI) | valido_para_prazo, dias_atraso, nota_pedido e medidas em pastas | Conferi a base de prazo: 96.478 − 8 − 23 = 96.447, bate exatamente | ~3 h |
| 16/12 | Etapa 4a | Erro de localidade na carga (preço ×100) | Claude (MCP Power BI) | Detectou preço mínimo 85 e nenhum valor com centavos | Corrigi a localidade de importação do arquivo para en-US; receita foi de R$ 1,58 bi para R$ 15,84 mi | ~1,5 h |
| 16/12 | Etapa 4b | H1: atraso × nota | Claude | Conferência do gráfico | Meu gráfico usava valido_para_prazo (4,16 × 1,76) e respondia outra pergunta; criei status_prazo (4,29 no prazo × 2,27 atrasado) | ~0,5 h |
| 16/12 | Etapa 4b | H2: rotas | Claude | Colunas de rota, margem de erro por rota | Interpretei: confirmada com ressalva — SP → RJ (rota curta) com 14,2% de atraso | ~2 h |
| 16/12 | Etapa 4b | H3: filtro de categoria não funcionava | Claude (MCP Power BI) | Diagnóstico da direção do filtro e medidas com CROSSFILTER | Propus analisar por peso médio e por volume; ajustamos para faixas no nível do pedido + dispersão por categoria | ~2 h |
| 28/12 | Etapa 4b | H4: prazo prometido por rota, em SQL (DuckDB) | Claude Code | Queries com lacunas para eu completar, JOIN da rota, rascunho da conclusão | A IA se adiantou e fez a análise em pandas; redirecionei para SQL. Também me passou uma célula que dava erro (tabela `orders` inexistente) e refazia o que o notebook já tinha. Interpretei: SP → AL é apertada o ano todo; em SP → RJ o atraso se concentra de nov/2017 a mar/2018 | [preencher] |
| 28/12 | Etapa 4b | H2: revisão pico × fora do pico, em SQL | Claude Code | Apontou que o pico afetava a H2, query com lacuna para eu completar, crítica da minha frase | Interpretei: a diferença só é grande no pico, então mudei a conclusão da H2. A IA completou que o pico pesa nas rotas interestaduais, não em todas | [preencher] |
| 28/12 | Etapa 4b | H3: revisão peso × rota × período, em SQL | Claude Code | Query com lacuna para eu completar, comparação dos limites de 5 e 10 kg, texto da revisão | Testei 5 kg como limite de pedido leve e li que o peso tem efeito leve; a conclusão se manteve com 10 kg, que ficou no registro por ser o limite da H3 original | [preencher] |
| 28/12 | Etapa 4b | H1: teste com a última avaliação, em SQL | Claude Code | Query com lacuna para eu completar | A H1 não muda: 4,29 × 2,27 nas duas formas | [preencher] |
| 28/12 | Etapa 4b | H5: categorias × vendedores, em SQL | Claude Code | Redação da hipótese e dos critérios, queries com lacunas, conta da rota, rascunho da conclusão | Propus investigar as categorias e defini "poucos" como 5 vendedores. Li que a queda sem eles é pequena e refutei a hipótese; achei os vendedores 06a2c3 e beadbe. A IA corrigiu duas leituras minhas: em audio, os 5 só vendem mais; e o critério fora do pico é comparar com as outras categorias no mesmo período | [preencher] |

**Total estimado até 16/12:** ~26 h poupadas (≈ 7 h de trabalho com IA × ≈ 33 h estimadas sem IA; ~4,5× mais rápido)

## Prompts que funcionaram (reutilizáveis)

- "Faça o papel de um supervisor cético e questione minhas decisões da etapa X, uma pergunta por vez."
- "Antes de me dar a resposta, critique esta minha versão: [rascunho]."

## Lições

- Para validar dados uso 3 resultados: aprovado, aprovado com ressalva e reprovado, a partir de 6 famílias de checagem (completude, unicidade, integridade entre tabelas, nulos com regra, lógica de datas e faixas de valores). Os critérios são definidos antes de rodar, e validar não é ter zero problemas: é ter decisão registrada para cada um.
- Vamos usar 2 modelos para prever o risco de o pedido atrasar: primeiro a regressão logística, para entender com clareza os motivos do risco, e depois o gradient boosting, para ver se há muita diferença. A escolha final pondera acerto e facilidade de explicar para a diretoria.
- Localidade: o script Python valida os dados e as tabelas para seguir no Power BI ou no notebook, mas o Power BI estava configurado para a localidade do Brasil e leu o formato dos Estados Unidos de forma incorreta, distorcendo os valores numéricos (ex.: 19.90 → 1990). Lição: validar a origem não garante o dado depois da carga; confiro faixas de valores em cada etapa.
- Pergunta × gráfico: a coluna do eixo precisa separar exatamente os grupos que a hipótese compara. Usei valido_para_prazo (válido × inválido) quando a H1 pedia no prazo × atrasado; criei status_prazo e o resultado mudou de 4,16 × 1,76 para 4,29 × 2,27. Percebi o erro porque o número não bateu com o esperado.
- Direção do filtro: como os relacionamentos e sentidos do modelo estrela já estão definidos, não altero a relação; uso a função CROSSFILTER dentro da medida para filtrar os pedidos pelos seus itens, já que as categorias dos produtos filtram só os itens. Deixar a relação bidirecional valeria para o modelo inteiro e criaria ambiguidade e lentidão.