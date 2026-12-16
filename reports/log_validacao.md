# Log de validação: resultados

Gerado automaticamente por `src/validar_dados.py` em 16/12/2026 11:31.
Critérios definidos em `docs/log-validacao.md`. Não edite este arquivo
à mão: ele é sobrescrito a cada execução.

**Resultado geral: APTA** (0 reprovado(s), 3 ressalva(s))

## 1. Critérios

| # | Família | Checagem | Encontrado | Status | Decisão |
|---|---|---|---|---|---|
| 1 | Completude | Arquivos presentes | 9 de 9 arquivos | APROVADO | - |
| 2 | Completude | Linhas por arquivo | Todas iguais à referência | APROVADO | - |
| 3 | Unicidade | Chave de pedidos | order_id único (99,441) | APROVADO | - |
| 4 | Unicidade | Chave de clientes | customer_id único (99,441) | APROVADO | - |
| 5 | Integridade | Itens -> pedidos | 0 itens órfãos (0.00%) | APROVADO | - |
| 6 | Integridade | Pagamentos e avaliações -> pedidos | Pagamentos: 0 órfãos; avaliações: 0 órfãs | APROVADO | - |
| 7 | Nulos com regra | Entregues com data | 8 entregues sem data de entrega | RESSALVA | Exclui e conta |
| 8 | Lógica de datas | Sequência | 1,382 pedidos (1.39%) fora de ordem: 1,359 só registro da aprovação; 23 com entrega suspeita | RESSALVA | Excluir das métricas de prazo só os de entrega suspeita (ver seção 6) |
| 9 | Faixas | Nota | Todas as notas entre 1 e 5 | APROVADO | - |
| 10 | Faixas | Valores | Preço <= 0: 0; frete < 0: 0 | APROVADO | - |
| 11 | Consistência | Pagamento x itens | 260 de 98,665 pedidos divergem > R$ 0.05 | RESSALVA | Segue: receita usa preço + frete dos itens (ver seção 7) |

## 2. Colunas conferidas

Colunas que a análise usa (datas de entrega, peso, review_score etc.):

Todas as 26 colunas esperadas existem com esses nomes.

## 3. Tamanho dos arquivos

| Tabela | Arquivo | Linhas | Colunas |
|---|---|---|---|
| orders | olist_orders_dataset.csv | 99,441 | 8 |
| customers | olist_customers_dataset.csv | 99,441 | 5 |
| order_items | olist_order_items_dataset.csv | 112,650 | 7 |
| order_payments | olist_order_payments_dataset.csv | 103,886 | 5 |
| order_reviews | olist_order_reviews_dataset.csv | 99,224 | 7 |
| products | olist_products_dataset.csv | 32,951 | 9 |
| sellers | olist_sellers_dataset.csv | 3,095 | 4 |
| geolocation | olist_geolocation_dataset.csv | 1,000,163 | 5 |
| category_translation | product_category_name_translation.csv | 71 | 2 |

## 4. Nulos por coluna

Só aparecem colunas com pelo menos um nulo.

| Tabela | Coluna | Nulos | % da tabela |
|---|---|---|---|
| orders | order_approved_at | 160 | 0.16% |
| orders | order_delivered_carrier_date | 1,783 | 1.79% |
| orders | order_delivered_customer_date | 2,965 | 2.98% |
| order_reviews | review_comment_title | 87,656 | 88.34% |
| order_reviews | review_comment_message | 58,247 | 58.70% |
| products | product_category_name | 610 | 1.85% |
| products | product_name_lenght | 610 | 1.85% |
| products | product_description_lenght | 610 | 1.85% |
| products | product_photos_qty | 610 | 1.85% |
| products | product_weight_g | 2 | 0.01% |
| products | product_length_cm | 2 | 0.01% |
| products | product_height_cm | 2 | 0.01% |
| products | product_width_cm | 2 | 0.01% |

## 5. Duplicados

*Duplicados na chave* = linhas extras com a mesma chave. *Linhas idênticas* = todas as colunas iguais.

| Tabela | Chave | Duplicados na chave | Linhas idênticas |
|---|---|---|---|
| orders | order_id | 0 | 0 |
| customers | customer_id | 0 | 0 |
| order_items | order_id + order_item_id | 0 | 0 |
| order_payments | order_id + payment_sequential | 0 | 0 |
| order_reviews | review_id + order_id | 0 | 0 |
| products | product_id | 0 | 0 |
| sellers | seller_id | 0 | 0 |
| geolocation | - | sem chave | 261,831 |
| category_translation | product_category_name | 0 | 0 |

## 6. Datas impossíveis por tipo (critério 8)

O cálculo de atraso usa compra, entrega e data estimada. Por isso só a
entrega suspeita contamina as métricas de prazo; a aprovação registrada
depois do envio é problema de registro.

| Tipo | Efeito | Pedidos | Status dos pedidos |
|---|---|---|---|
| Envio antes da aprovação | Registro: não afeta o prazo | 1,359 | delivered: 1,350, shipped: 9 |
| Entrega antes do envio | Entrega suspeita: afeta o prazo | 23 | delivered: 23 |
| Entrega antes da compra | Entrega suspeita: afeta o prazo | 0 | - |
| Mais de um tipo ao mesmo tempo | - | 0 | - |

## 7. Pagamento x itens (critério 11)

Hipótese: a diferença vem de juros de parcelamento ou voucher.
Decisão: a receita do painel usa preço + frete da tabela de itens,
então a divergência não afeta nenhum KPI.

| Grupo | Pedidos | Com parcelas > 1 | Com voucher | Diferença mediana (pago - itens) |
|---|---|---|---|---|
| Pago a MAIS que os itens | 241 | 98% | 3% | R$ 7.41 |
| Pago a MENOS que os itens | 19 | 42% | 0% | R$ -8.99 |
| Referência: pedidos sem divergência | 98,405 | 51% | 4% | R$ 0.00 |

## 8. Status dos pedidos

**2,963 de 99,441 pedidos (2.98%) têm status diferente de "delivered".**

| Status | Pedidos | % |
|---|---|---|
| delivered | 96,478 | 97.02% |
| shipped | 1,107 | 1.11% |
| canceled | 625 | 0.63% |
| unavailable | 609 | 0.61% |
| invoiced | 314 | 0.32% |
| processing | 301 | 0.30% |
| created | 5 | 0.01% |
| approved | 2 | 0.00% |
