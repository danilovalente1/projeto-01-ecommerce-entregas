# Log de validação — Projeto 1 (E-commerce)

Regra: os critérios abaixo foram definidos ANTES de rodar a validação.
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

## 2. Resultados (preenchido pelo script validar_dados.py)

Execução de 16/12/2026. Detalhe completo em `reports/log_validacao.md`.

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

**Resultado geral:** APTA (0 reprovados, 3 ressalvas com decisão registrada)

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
  - DIM_cep: 158 CEPs de clientes sem geolocalização → 279 pedidos (0,28%) fora do mapa. Aceito: não afeta a análise de concentração. 5 CEPs removidos por terem todos os pontos fora do Brasil.

## 3. Premissas assumidas (e como podem estar erradas)

- Pedidos com status diferente de "delivered" ficam fora das métricas de prazo.
  Risco: se houver muitos pedidos travados em trânsito, o atraso real fica subestimado.
- A data estimada de entrega é a promessa feita ao cliente na compra.
  Risco: se a data tiver sido alterada depois, a "folga do prazo" perde sentido.
- Envio antes da aprovação (1.359 pedidos) é atraso no registro da aprovação, não erro de data de envio.
  Risco: se for a data de envio que está errada, o tempo de manuseio do vendedor (aprovação → envio) fica distorcido nesses pedidos.
- A diferença entre pagamento e itens vem de juros de parcelamento.
  Risco: se for outra coisa (taxa, estorno parcial), um KPI que use `payment_value` herdaria o erro. Por isso a receita usa só preço + frete.
- [você] mais alguma premissa que surgir ao olhar os dados.

## 4. Informações da IA que estavam erradas ou não verificadas

| Data | O que a IA afirmou | Situação | Como conferi |
|---|---|---|---|
| 15/12 | Nomes de colunas da Olist (review_score, datas de entrega, peso) | Confirmado em 16/12 | O script confere as 26 colunas usadas antes de rodar (COLUNAS_ESPERADAS) |
| 15/12 | Licença CC BY-NC-SA 4.0 | Confirmada | Página do dataset no Kaggle |
| 15/12 | Base com 9 arquivos | Confirmado em 16/12 | Critério 1 do script: 9 de 9 arquivos em data/raw |
| 16/12 | Hipótese de voucher explicando a diferença de pagamento (critério 11) | Não se confirmou | Uso de voucher nos divergentes (3%) igual ao do resto da base (4%) |