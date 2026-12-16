# Hipóteses — Projeto 1 (E-commerce)

Base: 96.447 pedidos válidos para prazo (de 99.441), conforme `docs/log-validacao.md`.
Taxa geral de atraso: 6,8% · Nota média geral: 4,09.
Análises feitas em 16/12/2026 no Power BI (medidas na tabela Medidas).

## Resumo

| # | Hipótese | Resultado | Número-chave |
|---|---|---|---|
| H1 | Pedido atrasado tem nota média menor | **Confirmada** | Nota 4,29 no prazo × 2,27 atrasado |
| H2 | O atraso se concentra em rotas interestaduais longas | **Confirmada com ressalva** | Interestadual 8,1% × mesmo estado 4,5%; SP → RJ (curta) 14,2% |
| H3 | Algumas categorias atrasam mais (peso e volume) | **Refutada em parte** | Categorias variam de 2,5% a 11,8%, sem relação com peso (correlação −0,02) |
| H4 | O prazo prometido é folgado demais em algumas rotas e apertado em outras | Pendente | — |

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

**Resultado:** confirmada com ressalva.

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

## Implicações para o memo (rascunho)

- **Quick Win:** atacar SP → RJ — maior volume com atraso alto (~1.150 pedidos atrasados), em rota curta; investigar a operação no destino RJ.
- **Médio prazo:** revisar prazos e operação das rotas SP → Nordeste.
- **Mitigação de risco:** pedidos acima de 10 kg merecem prazo prometido maior ou acompanhamento, mas o impacto é menor que o da rota.
- **A investigar:** por que algumas categorias (audio, casa_conforto) atrasam mais, se não é peso — hipótese: vendedor.
