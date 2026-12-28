# Hipóteses — Projeto 1 (E-commerce)

Base: 96.447 pedidos válidos para prazo (de 99.441), conforme `docs/log-validacao.md`.
Taxa geral de atraso: 6,8% · Nota média geral: 4,09.
H1 a H3: análises feitas em 16/12/2026 no Power BI (medidas na tabela Medidas).
H4 e revisão da H2: análises feitas em 28/12/2026 em SQL (DuckDB, `notebooks/sql.ipynb`), só com compras de jan/2017 a ago/2018: 96.184 pedidos (critério 15 do log).

## Resumo

| # | Hipótese | Resultado | Número-chave |
|---|---|---|---|
| H1 | Pedido atrasado tem nota média menor | **Confirmada** | Nota 4,29 no prazo × 2,27 atrasado |
| H2 | O atraso se concentra em rotas interestaduais longas | **Confirmada com ressalva** | No pico (nov/2017 a mar/2018): interestadual 15,3% × mesmo estado 5,7%; fora do pico: 4,2% × 3,9% |
| H3 | Algumas categorias atrasam mais (peso e volume) | **Refutada em parte** | Categorias variam de 2,5% a 11,8%, sem relação com peso (correlação −0,02) |
| H4 | O prazo prometido é folgado demais em algumas rotas e apertado em outras | **Confirmada com ressalva** | SP → AL: 23,9% de atraso, folga de 9 dias; RS → SP: 1,2%, folga de 19 dias |

## H1 — Atraso × nota

**Resultado:** confirmada.

| Status do pedido | Nota média |
|---|---|
| Entregue no prazo | 4,29 |
| Entregue atrasado | 2,27 |
| Fora da base de prazo (cancelado, não entregue ou data inconsistente; 2.994 pedidos) | 1,76 |

- O atraso derruba a nota em cerca de 2 pontos.
- Achado extra: pedido que não chega tem nota ainda menor (1,76) que o atrasado.
- Visual: colunas com `status_prazo` no eixo e `Nota média` no valor.
- Cuidado registrado: o primeiro gráfico usou `valido_para_prazo` no eixo e respondia outra pergunta (4,16 × 1,76).

## H2 — Rotas

**Resultado:** confirmada com ressalva (revisada em 28/12/2026, em SQL).

O atraso se concentra nas rotas interestaduais **durante o pico** (compras de nov/2017 a mar/2018). Fora do pico, quase não há diferença, com exceções como SP → AL, que atrasa o ano todo (H4).

| Período | Interestadual | Mesmo estado | Pedidos (interestadual / mesmo estado) |
|---|---|---|---|
| Fora do pico | 4,20% | 3,93% | 39.589 / 22.826 |
| Pico | 15,28% | 5,72% | 21.615 / 11.653 |

- Interestadual no pico: 23% dos pedidos e 51% dos atrasos (3.303 de 6.528).
- Limites da revisão: o pico foi escolhido depois de ver os dados, que não explicam a causa. A tabela usa a base da H4 (95.683 pedidos, jan/2017 a ago/2018).

**Análise original (16/12/2026, todos os meses juntos):**

- Pedidos interestaduais atrasam 1,8× mais: 8,1% × 4,5% dentro do mesmo estado.
- Rotas SP → Nordeste chegam a 2–3,5× a taxa média (ex.: SP → AL 23,9% ± 5,2 p.p., 255 pedidos; SP → MA 19,0%; SP → SE 16,4%).
- **Ressalva:** a distância não explica tudo. SP → RJ, rota curta e de maior volume (8.128 pedidos), tem 14,2% ± 0,8 p.p. de atraso. RJ também aparece como destino crítico em PR → RJ (12,2%) e SC → RJ (9,2%). O destino RJ concentra atraso por outro motivo, a investigar.
- Regras usadas: rota = UF do vendedor → UF do cliente; 510 pedidos (0,5%) com vendedores em UFs diferentes ficaram fora ("Múltiplas origens"); rotas com menos de 100 pedidos excluídas do ranking.
- Margem de erro (95%) = 1,96 × √(p × (1 − p) ÷ n): rotas com ~100–250 pedidos têm faixa de ±5 a 7 p.p.; a ordem entre elas pode ser acaso.

## H3 — Categorias, peso e volume

**Resultado:** refutada em parte.

- As categorias atrasam diferente: de 2,5% (construcao_ferramentas_seguranca) a 11,8% (audio, ± 3,4 p.p.), considerando categorias com 100+ pedidos.
- Mas a diferença não vem de peso ou volume: correlação entre peso médio do item e % atrasado = −0,02; volume = −0,04 (51 categorias). Ex.: moveis_escritorio (11,4 kg) atrasa 8,1%; audio (1,2 kg) atrasa 11,8%.
- No nível do pedido, o peso só aumenta o atraso acima de 10 kg:

| Peso do pedido | Interestadual | Mesmo estado |
|---|---|---|
| Até 1 kg | 7,8% | 4,2% |
| 1 a 5 kg | 8,2% | 4,8% |
| 5 a 10 kg | 8,2% | 4,7% |
| 10 a 20 kg | 10,1% | 6,6% |
| Acima de 20 kg | 10,7% | 7,7% |

- O efeito do peso (+~3 p.p.) atinge só ~5% dos pedidos; a rota interestadual soma ~3,5 p.p. em todas as faixas. **A rota explica mais que o peso.**
- Regras usadas: 786 pedidos (0,8%) com itens de categorias diferentes contam em cada categoria; medidas "(via itens)" com CROSSFILTER para filtrar pedidos pela categoria; 791 pedidos sem peso ("Sem dado") fora da análise de faixa.

## H4 — Prazo prometido por rota

**Resultado:** confirmada com ressalva.

- Folga = data estimada − data da entrega, em dias (positiva = chegou antes; negativa = atrasou).
- No geral o prazo é folgado: o pedido típico chega 12 dias antes do prometido (mediana), e 6,79% atrasam.
- Isso varia por rota: SP → AL é apertada (23,9% de atraso, folga mediana de 9 dias) e RS → SP é folgada demais (1,2%, 19 dias).
- **Ressalva:** atraso alto nem sempre é prazo apertado. Em SP → RJ, 916 dos 1.152 atrasos (80%) são de compras feitas entre nov/2017 e mar/2018 ("pico"). Fora disso, a rota fica perto da média.

| Rota | % de atraso fora do pico | % de atraso no pico | Pedidos fora / no pico |
|---|---|---|---|
| Geral | 4,10% | 11,93% | 62.415 / 33.268 |
| SP → RJ | 4,55% | 31,32% | 5.186 / 2.925 |
| SP → AL | 20,24% | 31,03% | 168 / 87 |
| RS → SP | 1,26% | 1,11% | 476 / 180 |

- **Recomendação:** aumentar o prazo prometido de SP → AL o ano todo; em SP → RJ, agir só no pico (avisar um prazo maior e reforçar a operação).
- Limites: o período de pico foi escolhido depois de ver os dados, que não explicam a causa. SP → AL tem poucos pedidos (255), então a taxa exata é incerta. Prazo maior reduz o atraso medido, mas não acelera a entrega e pode afastar compradores; a base não mede esse efeito.
- Regras usadas: as da H2 (rota = UF do vendedor → UF do cliente; rotas com 100+ pedidos); 501 pedidos com vendedores em UFs diferentes ficaram fora, restando 95.683.

## Implicações para o memo (rascunho)

- **Quick Win:** plano de pico para as rotas interestaduais (51% dos atrasos em 23% dos pedidos, H2), começando por SP → RJ, a de maior volume — ~1.150 pedidos atrasados, 80% deles em compras de nov/2017 a mar/2018 (H4); avisar prazo maior e reforçar a operação nesses períodos, sem mexer no prazo o ano todo. Investigar a causa no destino RJ.
- **Médio prazo:** revisar prazos e operação das rotas SP → Nordeste, com prazo maior o ano todo em SP → AL (H4).
- **Mitigação de risco:** pedidos acima de 10 kg merecem prazo prometido maior ou acompanhamento, mas o impacto é menor que o da rota.
- **A investigar:** por que algumas categorias (audio, casa_conforto) atrasam mais, se não é peso — hipótese: vendedor.
