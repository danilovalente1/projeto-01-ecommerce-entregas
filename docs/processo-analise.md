# Processo de análise de dados

Guia curto para este projeto e os próximos. Cada etapa responde a uma pergunta e termina com um registro.

## As 8 etapas

| # | Etapa | Pergunta que responde | Ferramenta | O que registrar |
|---|---|---|---|---|
| 1 | Pergunta | Que decisão a diretoria precisa tomar? | Papel | `canvas-produto.md` |
| 2 | Qualidade | Posso confiar nos dados? | Skill, SQL e script Python | `log-validacao.md` |
| 3 | EDA | O que os dados mostram? | SQL resume, Python desenha | Notebook |
| 4 | Congelar a base | Quais linhas e regras valem para todos? | SQL (uma view) | Premissas no log |
| 5 | Hipóteses | O que eu acho que explica o problema? | Markdown | `hipoteses.md` |
| 6 | Testes | A hipótese se sustenta? | SQL | `hipoteses.md` |
| 7 | Modelo | Dá para prever? (só se a decisão pedir) | Python | Notebook |
| 8 | Comunicação | E daí? O que fazer? | Power BI e memo | `memo-decisao.md` |

## Por que nesta ordem

- **Pergunta primeiro:** sem ela, não dá para saber quando parar.
- **Qualidade antes da EDA:** um erro nos dados pode parecer um padrão.
- **EDA antes das hipóteses:** as ideias nascem do que os dados mostram.
- **Congelar antes de testar:** se a base muda no meio, os resultados não se comparam.
- **Testar antes de comunicar:** só vai para a diretoria o que resistiu ao teste.

## Etapa 2: quem faz o quê

| Ferramenta | Papel | Quando usar |
|---|---|---|
| Skill de EDA | Acha o que está estranho | Uma vez, no começo |
| SQL | Investiga o que a skill achou | Quando algo chama a atenção |
| `validar_dados.py` | Vigia as regras fixas | Sempre que os dados mudam |

## SQL ou Python?

- **SQL:** buscar, filtrar, juntar tabelas e resumir.
- **Python:** gráficos, estatística e modelo.
- **Juntos:** o SQL resume, o `.df()` entrega ao pandas e o Python desenha.

## Três regras

1. **Voltar é permitido.** Se a EDA achar um problema, ele volta para a etapa 2 e vira regra.
2. **Toda hipótese tem origem:** "definida antes" ou "achada nos dados". A segunda é pista, não prova.
3. **Todo número tem denominador:** "6.531 de 96.184 pedidos (6,79%)", não só "6,79%".

## O que aconteceu no Projeto 1

A etapa 3 foi pulada: os testes começaram antes da EDA. Os meses vazios e o pico só apareceram depois, e parte do código precisou ser refeita. A EDA será feita agora, antes do modelo.
