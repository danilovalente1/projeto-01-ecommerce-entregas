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

**Total estimado até 16/12:** ~12 h poupadas

## Prompts que funcionaram (reutilizáveis)

- "Faça o papel de um supervisor cético e questione minhas decisões da etapa X, uma pergunta por vez."
- "Antes de me dar a resposta, critique esta minha versão: [rascunho]."

## Lições

- Para validar dados uso 3 resultados: aprovado, aprovado com ressalva e reprovado, a partir de 6 famílias de checagem (completude, unicidade, integridade entre tabelas, nulos com regra, lógica de datas e faixas de valores). Os critérios são definidos antes de rodar, e validar não é ter zero problemas: é ter decisão registrada para cada um.
- Vamos usar 2 modelos para prever o risco de o pedido atrasar: primeiro a regressão logística, para entender com clareza os motivos do risco, e depois o gradient boosting, para ver se há muita diferença. A escolha final pondera acerto e facilidade de explicar para a diretoria.