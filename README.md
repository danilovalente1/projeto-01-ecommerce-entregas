# Atraso de entrega × satisfação do cliente — E-commerce (Olist)

Análise para a diretoria de operações de um marketplace: **onde o atraso de entrega está custando avaliações, e o que fazer primeiro?**
Cenário fictício construído sobre dados públicos reais (~100 mil pedidos, 2016–2018).

**Status:** em andamento — análise das hipóteses concluída; modelo preditivo, painel e memo em construção.

## Resultados até agora

| # | Hipótese | Resultado | Número-chave |
|---|---|---|---|
| H1 | Pedido atrasado tem nota menor | ✅ Confirmada | Nota 4,29 no prazo × 2,27 atrasado |
| H2 | Atraso se concentra em rotas interestaduais longas | ✅ Confirmada com ressalva | Interestadual 8,1% × 4,5% no mesmo estado; SP → RJ (rota curta) com 14,2% |
| H3 | Categorias pesadas/volumosas atrasam mais | ⚠️ Refutada em parte | Categorias variam de 2,5% a 11,8%, mas sem relação com peso (correlação −0,02) |
| H4 | O prazo prometido é irrealista em algumas rotas | 🔄 Em andamento | — |

Detalhes, margens de erro e regras: [reports/hipoteses.md](reports/hipoteses.md)

## Como o projeto foi construído

```mermaid
flowchart LR
    A[CSVs Olist] --> B[Python: validação]
    B --> C[Power Query]
    C --> D[Modelo estrela + DAX]
    B --> E[Notebook: modelo preditivo]
    D --> F[Painel Power BI + memo]
    E --> F
```

- **Validação automática** em Python antes de qualquer análise: 11 checagens com critério definido antes de rodar → base APTA com ressalvas ([log](docs/log-validacao.md))
- **Modelo estrela** no Power BI: 2 fatos, dimensões de cliente, vendedor, produto, calendário e CEP agregado
- **Decisões de arquitetura** registradas em ADRs ([arquitetura](docs/arquitetura.md))
- **Uso de IA documentado:** o que foi gerado, o que foi corrigido e o tempo poupado ([diário de IA](docs/diario-ia.md))

## Destaques de senso crítico
- Detectei que a carga no Power BI multiplicava preços por até 100× (localidade pt-BR lendo o ponto decimal); corrigido e registrado.
- Separei problemas de dados em *aprovado / ressalva / reprovado*, com decisão registrada para cada ressalva.
- Margem de erro calculada por rota antes de concluir: rotas pequenas não são comparadas entre si.

## Estrutura

```
├── data/raw/          CSVs originais (não versionados — ver fonte abaixo)
├── src/               validar_dados.py
├── notebooks/         análise e modelo preditivo (em construção)
├── powerbi/           .pbix e prints (em construção)
├── docs/              arquitetura, canvas, log de validação, diário de IA
└── reports/           hipóteses e memo para a diretoria
```

## Ferramentas
Python (pandas) · Power BI (Power Query, DAX, modelagem) · Claude + MCP do Power BI · Git

## Fonte dos dados e licença
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Projeto sem fins comerciais; contexto de negócio fictício.

## Autor
Danilo Martini Valente — [LinkedIn](https://linkedin.com/in/danilomartinivalente)