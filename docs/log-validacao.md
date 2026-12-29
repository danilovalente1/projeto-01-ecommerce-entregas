# Log de validação — Projeto 1 (E-commerce)

Regra: os critérios 1 a 11 foram definidos ANTES de rodar a validação.
Os critérios 12 a 15 vieram depois, com os dados já vistos: são registros de achados, não testes às cegas.
Uma base é considerada APTA quando nenhuma checagem bloqueante está reprovada
e toda ressalva tem decisão registrada.

## 1. Critérios definidos antes da análise (16/12/2026)

| # | Família | Checagem | Critério de aprovação | Se falhar |
|---|---|---|---|---|
| 1 | Completude | Arquivos presentes | Os 9 CSVs existem em data/raw | Bloqueia |
| 2 | Completude | Linhas por arquivo | Contagem registrada na 1ª carga vira referência | Bloqueia se mudar |
| 3 | Unicidade | Chave de pedidos | order_id único na tabela de pedidos | Bloqueia |
| 4 | Unicidade | Chave de clientes | customer_id único na tabela de clientes | Bloqueia |
| 5 | Integridade | Itens → pedidos | Todo order_id de itens existe em pedidos | Bloqueia se > 1% |
| 6 | Integridade | Pagamentos e avaliações → pedidos | Todo order_id existe em pedidos | Bloqueia se > 1% |
| 7 | Nulos com regra | Entregues com data | Pedido "delivered" tem data de entrega ao cliente | Ressalva: exclui e conta |
| 8 | Lógica de datas | Sequência | compra ≤ aprovação ≤ envio ≤ entrega | Ressalva: exclui e conta |
| 9 | Faixas | Nota | review_score entre 1 e 5 | Bloqueia |
| 10 | Faixas | Valores | preço > 0 e frete ≥ 0 | Ressalva: exclui e conta |
| 11 | Consistência | Pagamento × itens | Soma dos pagamentos ≈ preço + frete (tolerância R$ 0,05) | Ressalva: investigar |

**Critérios acrescentados depois:**

| # | Família | Checagem | Regra | Efeito |
|---|---|---|---|---|
| 12 | Integridade | CEP do cliente tem coordenada | Sem coordenada, sai do mapa e é contado | 279 pedidos (0,28%) fora só do mapa |
| 13 | Granularidade | Avaliações por pedido | 1 nota por pedido | Usa a média das avaliações do pedido (P-06) |
| 14 | Completude | Pedidos fora das métricas de prazo | Contar por status | 2.963 pedidos não entregues ficam fora (P-01) |
| 15 | Janela de tempo | Data da compra | Só compras de 01/01/2017 a 31/08/2018 | 263 pedidos fora: a base de prazo vai de 96.447 para 96.184. Vale para a H4, a H5 e as revisões da H1, H2 e H3; as versões originais da H1, H2 e H3 usaram a base sem essa janela |

O 12 é de 16/12 (dimensão de CEP). O 13 e o 14 são de 28/12 (revisão do log). O 15 é de 28/12 (H4 em SQL).

O que os dados mostram nas pontas: set a dez/2016 tem só 329 pedidos (4 em setembro, nenhum em novembro, 1 em dezembro), e set e out/2018 têm 20 pedidos, nenhum entregue. São meses incompletos, que distorceriam a comparação mês a mês.

## 2. Resultados

Critérios 1 a 11: script `validar_dados.py`, em 16/12/2026 (detalhe em `reports/log_validacao.md`). Critérios 12 a 15: checados fora do script.

| Data | # | Encontrado | Status | Decisão |
|---|---|---|---|---|
| 16/12 | 1 | 9 de 9 arquivos | Aprovado | - |
| 16/12 | 2 | Contagens registradas como referência (1ª carga) | Aprovado | - |
| 16/12 | 3 | order_id único (99.441) | Aprovado | - |
| 16/12 | 4 | customer_id único (99.441) | Aprovado | - |
| 16/12 | 5 | 0 itens órfãos | Aprovado | - |
| 16/12 | 6 | 0 pagamentos e 0 avaliações órfãos | Aprovado | - |
| 16/12 | 7 | 8 pedidos "delivered" sem data de entrega | Ressalva | Excluídos das métricas de prazo |
| 16/12 | 8 | 1.382 fora de ordem: 1.359 envio antes da aprovação; 23 entrega antes do envio; 0 entrega antes da compra | Ressalva | Só os 23 saem das métricas de prazo; os 1.359 ficam |
| 16/12 | 9 | Todas as notas entre 1 e 5 | Aprovado | - |
| 16/12 | 10 | 0 preços ≤ 0; 0 fretes < 0 | Aprovado | - |
| 16/12 | 11 | 260 de 98.665 pedidos (0,26%) com pagamento ≠ preço + frete | Ressalva | Segue: receita usa preço + frete dos itens |
| 16/12 | 12 | 158 CEPs de clientes sem coordenada → 279 pedidos (0,28%) | Ressalva | Fora só do mapa |
| 28/12 | 13 | 547 de 98.673 pedidos avaliados (0,55%) têm 2 ou 3 avaliações | Ressalva | Nota do pedido = média das avaliações |
| 28/12 | 14 | 2.963 de 99.441 pedidos (2,98%) não são "delivered" | Registrado | Fora das métricas de prazo |
| 28/12 | 15 | 5 meses com menos de 10% da mediana; nov/2016 sem pedidos | Ressalva | Só compras de jan/2017 a ago/2018 |

**Resultado geral:** APTA (0 reprovados, 6 ressalvas com decisão registrada)

**Ressalvas e decisões:**

> Decisões tomadas em contexto de treino. Numa base real, os casos dos
> critérios 8 e 11 seriam levados a quem conhece o processo (operação e
> financeiro) antes de virar decisão oficial.

- **Critério 7:** 8 pedidos "delivered" sem data de entrega → excluídos das métricas de prazo.
- **Critério 8:** os 1.382 pedidos foram separados por tipo antes de decidir (nenhum pedido cai em dois tipos):
  - 1.359 com envio antes da aprovação (mediana de 0,7 dia): problema no registro da aprovação. O cálculo de atraso usa compra, entrega e data estimada, então **eles ficam na base**.
  - 23 com entrega antes do envio, todos "delivered": a data de entrega é suspeita → **excluídos das métricas de prazo**.
  - 0 com entrega antes da compra.
- **Critério 11:** hipótese de juros de parcelamento ou voucher.
  - Os dados apoiam os juros: 241 dos 260 pagaram a mais, e 98% deles parcelaram (contra 51% nos pedidos sem diferença).
  - Os dados não apoiam o voucher: 3% de uso, igual ao resto da base.
  - 19 pedidos pagaram a menos, sem causa identificada.
  - Decisão: **seguir**. A receita do painel usa preço + frete da tabela de itens, então a divergência não afeta nenhum KPI.
- **Critério 12:** 158 CEPs de clientes sem geolocalização → 279 pedidos (0,28%) fora do mapa. Aceito: não afeta a análise de concentração. 5 CEPs removidos por terem todos os pontos fora do Brasil.
- **Critério 13:** em 202 dos 547 pedidos as notas são diferentes. Além disso, 789 `review_id` aparecem em 2 pedidos cada. 768 pedidos não têm avaliação e ficam fora das métricas de nota.
- **Critério 14:** 1.729 pedidos (1,74%) ainda poderiam virar entrega. É o máximo que a P-01 pode estar deixando de fora.

## 3. Premissas assumidas (e como podem estar erradas)

| # | Data | Premissa | Por quê | Como pode estar errada | Mitigação |
|---|---|---|---|---|---|
| P-01 | 16/12 | Só pedidos "delivered" entram nas métricas de prazo | Os outros não têm data de entrega | Muitos pedidos travados em trânsito subestimam o atraso | Medido no critério 14: no máximo 1,74% dos pedidos |
| P-02 | 16/12 | A data estimada é a promessa feita na compra | Campo gravado com o pedido | Se foi alterada depois, a "folga do prazo" perde sentido | Citar como limite no memo |
| P-03 | 16/12 | Envio antes da aprovação = atraso no registro da aprovação | Mediana de 0,7 dia, padrão de lançamento tardio | Se a data errada for a de envio, o tempo de manuseio fica distorcido | Não usar aprovação → envio como KPI |
| P-04 | 16/12 | Diferença pagamento × itens = juros de parcelamento | 98% dos divergentes parcelaram (51% no resto) | Taxa ou estorno contaminariam um KPI baseado em `payment_value` | Receita usa só preço + frete |
| P-05 | 28/12 | Prioridade de UF/rota = nº de pedidos atrasados | Mede quantos clientes são afetados (25% de 3.000 > 50% de 20) | Volume alto ≠ fácil de resolver | Barra mostra a %; o memo diz "comece por" |
| P-06 | 28/12 | Nota do pedido = média das suas avaliações | O cruzamento nota × atraso precisa de 1 nota por pedido; sem isso, um pedido com 3 avaliações pesaria 3 vezes. A média usa todas as avaliações, sem escolher uma | Se a avaliação mais recente for a "oficial" (cliente revisou a opinião), a média mistura opinião antiga e nova. 202 pedidos têm notas diferentes | Efeito na nota média geral: 0,0004 ponto. Teste de sensibilidade feito em 28/12: com a última avaliação, a H1 não muda (4,29 × 2,27) |
| P-07 | 28/12 | Atraso = dia da entrega > dia estimado | A data estimada não tem hora (100% à meia-noite); a promessa ao cliente é uma data. Comparar hora a hora marcaria como atrasados 1.291 pedidos entregues no próprio dia (8,13% × 6,79%) | (1) Se o sistema real prometer horário ou janela, quem chega no fim do dia pode ser um atraso para o cliente. (2) A definição é sim/não: 1 dia e 15 dias de atraso contam igual | Mostrar as duas taxas no apêndice do memo; usar "atraso médio em dias" como KPI complementar para mostrar o tamanho do atraso |
| P-08 | 28/12 | Pico = compras de 01/11/2017 a 31/03/2018 | Nesses 5 meses, SP → RJ atrasa 31,3% (4,5% fora deles) e a média geral vai de 4,1% para 11,9% | O período foi escolhido depois de ver os dados, a partir de SP → RJ. Jan/2018 foi mais leve nessa rota (12,8%). A base não explica a causa nem garante que se repita | Tratar como achado exploratório; citar no memo e confirmar a causa com a operação |

## 4. Informações da IA que estavam erradas ou não verificadas

| Data | O que a IA afirmou | Situação | Como conferi |
|---|---|---|---|
| 15/12 | Nomes de colunas da Olist (review_score, datas de entrega, peso) | Confirmado em 16/12 | O script confere as 26 colunas usadas antes de rodar (COLUNAS_ESPERADAS) |
| 15/12 | Licença CC BY-NC-SA 4.0 | Confirmada | Página do dataset no Kaggle |
| 15/12 | Base com 9 arquivos | Confirmado em 16/12 | Critério 1 do script: 9 de 9 arquivos em data/raw |
| 16/12 | Hipótese de voucher explicando a diferença de pagamento (critério 11) | Não se confirmou | Uso de voucher nos divergentes (3%) igual ao do resto da base (4%) |
| 28/12 | Célula SQL que lia uma tabela `orders` | Erro da IA | A tabela não existia no notebook (Catalog Error); a célula também refazia o que `pedidos_prazo` já tinha |
| 28/12 | A base da H4 no notebook deveria dar 96.447 pedidos | Erro da IA | O notebook aplica o critério 15; o certo é 96.184 |
| 15/12 | A base não identifica a transportadora | Confirmado em 28/12 | Nenhuma das 52 colunas dos 9 arquivos traz essa informação |
| 28/12 | A skill `csv-data-summarizer` entregava uma "análise completa" | Incompleta | Não mostrou as avaliações repetidas nem os meses vazios; a skill foi refeita |
| 29/12 | A H1 e o README estavam desatualizados | Erro da IA | Ela não tinha aberto as versões novas; os dois já estavam em dia |
