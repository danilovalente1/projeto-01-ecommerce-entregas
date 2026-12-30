# Hipóteses — Projeto 1 (E-commerce)

Base: 96.447 pedidos válidos para prazo (de 99.441), conforme `docs/log-validacao.md`.
Taxa geral de atraso: 6,8% · Nota média geral: 4,09.
H1 a H3: análises feitas em 16/12/2026 no Power BI (medidas na tabela Medidas).
H4, H5 e revisões da H1, H2 e H3: análises feitas em 28 e 29/12/2026 em SQL (DuckDB, `notebooks/sql.ipynb`), só com compras de jan/2017 a ago/2018: 96.184 pedidos (critério 15 do log).

Origem das hipóteses: H1, H2 e H4 vêm das perguntas do plano (15/12). A H3 também foi definida antes da análise. A H5 nasceu do resultado da H3. O "pico" foi achado nos dados (P-08): é pista, não prova.

## Resumo

| # | Hipótese | Resultado | Número-chave |
|---|---|---|---|
| H1 | Pedido atrasado tem nota média menor | **Confirmada** | Nota 4,29 no prazo × 2,27 atrasado |
| H2 | O atraso se concentra em rotas interestaduais longas | **Confirmada com ressalva** | No pico (nov/2017 a mar/2018): interestadual 15,3% × mesmo estado 5,7%; fora do pico: 4,2% × 3,9% |
| H3 | Algumas categorias atrasam mais (peso e volume) | **Refutada em parte** | Categorias variam de 2,5% a 11,8%, sem relação com peso (correlação −0,02) |
| H4 | O prazo prometido é folgado demais em algumas rotas e apertado em outras | **Confirmada com ressalva** | SP → AL: 23,9% de atraso, folga de 9 dias; RS → SP: 1,2%, folga de 19 dias |
| H5 | A diferença de atraso entre categorias vem de poucos vendedores que atrasam muito, e não da categoria em si | **Refutada em parte** | Sem os 5 vendedores com mais atrasos, as 4 categorias críticas caem 0,6 a 1,0 p.p.; as normais, 0,5 a 0,7 p.p. |

## H1 — Atraso × nota

**Resultado:** confirmada.

| Status do pedido | Nota média |
|---|---|
| Entregue no prazo | 4,29 |
| Entregue atrasado | 2,27 |
| Fora da base de prazo (cancelado, não entregue ou data inconsistente; 2.994 pedidos) | 1,76 |

- Pedidos atrasados têm nota cerca de 2 pontos menor. É uma associação: a análise não prova que o atraso é a única causa.
- Achado extra: pedido que não chega tem nota ainda menor (1,76) que o atrasado.
- Visual: colunas com `status_prazo` no eixo e `Nota média` no valor.
- Cuidado registrado: o primeiro gráfico usou `valido_para_prazo` no eixo e respondia outra pergunta (4,16 × 1,76).
- Teste de sensibilidade (28/12/2026, em SQL, premissa P-06): com a última avaliação de cada pedido em vez da média, o resultado não muda (4,29 × 2,27 nas duas formas). Base: 95.541 pedidos com avaliação, de jan/2017 a ago/2018; 189 têm nota média diferente da última.
- **Revisão de 29/12/2026, em SQL: a diferença aparece dentro e fora do pico** (compras de nov/2017 a mar/2018). Então o pico sozinho não a explica.

| Período | No prazo | Atrasado | Diferença | Pedidos (no prazo / atrasado) |
|---|---|---|---|---|
| Fora do pico | 4,32 | 2,60 | 1,72 | 59.889 / 2.486 |
| Pico | 4,23 | 2,06 | 2,17 | 29.274 / 3.892 |

**Leitura:** no pico, a nota caiu nos dois grupos, mas muito mais entre os atrasados (0,54 ponto) do que entre os que receberam no prazo (0,10).

- **Quem recebeu atrasado:** a nota cai mesmo entre atrasos do mesmo tamanho. Os atrasos um pouco mais longos do pico explicam cerca de 0,15 dos 0,54 ponto.

| Dias de atraso | Fora do pico | Pico | Queda |
|---|---|---|---|
| 1 a 3 | 3,50 | 3,11 | 0,39 |
| 4 a 7 | 2,31 | 1,95 | 0,36 |
| 8 a 14 | 1,92 | 1,54 | 0,38 |
| 15 ou mais | 2,04 | 1,60 | 0,44 |

- **Quem recebeu no prazo:** a queda é pequena, mas não é acaso. Cerca de metade acompanha a entrega mais lenta (12,7 dias em média no pico, contra 10,0).
- **Hipótese em aberto:** clientes do pico (Black Friday, Natal) têm expectativa mais alta e perdoam menos o atraso. Os dados combinam com isso, mas não provam: a base não mede expectativa, e outras causas são possíveis, como atendimento sobrecarregado.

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

- O efeito do peso (+~3 p.p.) atinge só ~5% dos pedidos; a rota interestadual soma ~3,5 p.p. em todas as faixas, com todos os meses juntos.
- **Revisão de 28/12/2026, em SQL: a rota explica mais que o peso só no pico** (compras de nov/2017 a mar/2018): cerca de 10 p.p. da rota, contra 3 a 5 p.p. do peso acima de 10 kg. Fora do pico, os dois efeitos são pequenos: até ~2 p.p. do peso e quase nada da rota.

| Período | Rota | Até 10 kg | Acima de 10 kg | Pedidos (até / acima de 10 kg) |
|---|---|---|---|---|
| Fora do pico | Interestadual | 4,16% | 4,99% | 37.533 / 2.044 |
| Fora do pico | Mesmo estado | 3,80% | 5,98% | 21.502 / 1.320 |
| Pico | Interestadual | 15,03% | 19,59% | 20.446 / 1.169 |
| Pico | Mesmo estado | 5,54% | 8,60% | 11.002 / 651 |

- Teste de sensibilidade: com limite de 5 kg, a leitura é a mesma, com efeito do peso menor (0,7 a 0,8 p.p. fora do pico; 1,7 a 2,2 p.p. no pico).
- Limites da revisão: só 5.184 dos 95.667 pedidos passam de 10 kg, então o tamanho do efeito do peso é incerto; fora do pico, nas interestaduais, ele pode ser zero (+0,8 ± 1,0 p.p.). O pico foi escolhido depois de ver os dados.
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

## H5 — Categorias e vendedores

**Resultado:** refutada em parte. Hipótese e critérios definidos em 28/12/2026, antes da análise, feita no mesmo dia em SQL.

**Critérios:**

- **"Poucos vendedores"** = os 5 com mais pedidos atrasados em cada categoria (mesma lógica da P-05).
- **Confirma:** os 5 concentram os atrasos e, sem eles, a categoria volta para perto da média geral (6,79%, considerando a margem de erro).
- **Refuta:** o atraso está espalhado, e a categoria continua acima da média sem eles.
- **Comparação obrigatória:** tirar os 5 piores baixa a taxa de qualquer categoria; repetir em categorias normais. Conferir também o efeito do pico e da rota.

**1. Quais categorias atrasam acima da média (6,79%), já descontada a margem de erro?** Só 4 das 51 com 100+ pedidos: audio (11,9% ± 3,4), bebes (8,2% ± 1,0), beleza_saude (7,5% ± 0,6) e cama_mesa_banho (7,5% ± 0,5). casa_conforto (9,5% ± 2,9; 388 pedidos) pode ser acaso.

**2. São os 5 vendedores?** Em geral, não: sem eles, as categorias críticas caem quase tanto quanto as normais.

| Grupo | Categoria | Com todos | Sem os 5 | Pedidos dos 5 | Atrasos dos 5 |
|---|---|---|---|---|---|
| Crítica | audio | 11,88% | 11,24% | 74,2% | 75,6% |
| Crítica | bebes | 8,13% | 7,34% | 25,4% | 32,7% |
| Crítica | beleza_saude | 7,54% | 6,78% | 24,3% | 32,0% |
| Crítica | cama_mesa_banho | 7,41% | 6,37% | 39,1% | 47,6% |
| Normal | brinquedos | 6,44% | 5,96% | 28,9% | 34,2% |
| Normal | esporte_lazer | 6,62% | 6,10% | 17,0% | 23,4% |
| Normal | informatica_acessorios | 6,41% | 5,75% | 20,2% | 28,4% |
| Normal | perfumaria | 6,62% | 6,10% | 48,4% | 52,5% |

**3. É o pico?** Em boa parte. cama_mesa_banho só atrasa mais que as outras no pico; em audio e bebes, a diferença só é clara no pico; beleza_saude atrasa mais também fora dele.

| Categoria | Fora do pico | No pico |
|---|---|---|
| audio | 6,76% ± 3,30 | 21,14% ± 7,22 |
| bebes | 4,57% ± 0,94 | 15,75% ± 2,39 |
| beleza_saude | 5,52% ± 0,58 | 11,98% ± 1,23 |
| cama_mesa_banho | 3,51% ± 0,47 | 14,99% ± 1,24 |
| Outras categorias | 3,97% ± 0,17 | 11,37% ± 0,39 |

**4. É a rota?** Só em parte. Esperado = taxa das outras categorias nas mesmas rotas e nos mesmos períodos.

| Audio (334 pedidos) | % de atraso |
|---|---|
| Outras categorias, no geral | 6,80% |
| Outras, nas rotas e períodos do audio (esperado) | 7,87% |
| Audio (real) | 11,68% ± 3,4 |

- A rota e o período explicam cerca de 1,1 p.p. da diferença; 3,8 p.p. seguem sem explicação.
- **É pista, não prova:** o limite de baixo do audio (8,2%) fica só 0,4 p.p. acima do esperado, e o audio foi escolhido por ser o pior das 51 categorias. Exigindo 271 pedidos por rota, em vez de 100, a diferença cabe na margem de erro (10,26% × 7,55%).
- **Ainda não sabemos** se produtos de audio tendem mesmo a atrasar mais.
- bebes também continua acima (8,14% × 6,35%).

**Exceção: beleza_saude.** O vendedor 06a2c3 (MA) tem 327 pedidos fora do pico e 16,8% de atraso. Sem ele, a categoria cai de 5,5% para 4,8% nesse período: quase metade do excesso sobre as outras categorias (4,0%). Também atrasam muito, com menos pedidos: beadbe (SP, 55 pedidos, 23,6%) e f7ba60 (SP, 108 pedidos, 12,0%).

- **Recomendação:** acompanhar de perto esses três vendedores, em vez de agir por categoria.
- Limites: a causa do atraso em audio e bebes segue sem explicação; audio tem só 345 pedidos. Os três vendedores e o pico foram achados depois de olhar os dados: são pistas, não prova. O 06a2c3 é o único vendedor do MA na base, então não dá para separar o efeito dele do efeito da distância.
- Regras usadas: base da H4 com categoria informada (94.353 pedidos). Pedido com itens de categorias ou vendedores diferentes conta em cada um, o que muda alguns percentuais em centésimos entre as tabelas. No item 4, o audio usa só rotas com 100+ pedidos de outras categorias no período (margem de ±5 p.p.); 11 dos 345 pedidos ficaram fora. A conta de bebes usa 30+ e foi feita com apoio da IA, fora do notebook.

## Implicações para o memo (rascunho)

- **Quick Win:** plano de pico para as rotas interestaduais (51% dos atrasos em 23% dos pedidos, H2), começando por SP → RJ, a de maior volume — ~1.150 pedidos atrasados, 80% deles em compras de nov/2017 a mar/2018 (H4); avisar prazo maior e reforçar a operação nesses períodos, sem mexer no prazo o ano todo. Investigar a causa no destino RJ.
- **Médio prazo:** revisar prazos e operação das rotas SP → Nordeste, com prazo maior o ano todo em SP → AL (H4).
- **Mitigação de risco:** pedidos acima de 10 kg merecem prazo prometido maior ou acompanhamento, mas o impacto é menor que o da rota no pico; fora dele, os dois efeitos são pequenos (H3).
- **Vendedores:** acompanhar de perto 06a2c3 (MA), beadbe e f7ba60 (SP), de beleza_saude, em vez de agir por categoria (H5).
- **A investigar:** por que audio e bebes atrasam mais no pico, se não é peso (H3) nem poucos vendedores (H5), e a rota explica só parte.
