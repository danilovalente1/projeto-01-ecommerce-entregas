# Dicionário de dados: Olist (data/raw)

Base pública de e-commerce da Olist, um marketplace brasileiro que conecta pequenos vendedores às grandes lojas online. Os pedidos vão de 2016 a 2018. Cada CSV é uma tabela, e as tabelas se ligam pelas colunas `*_id`.

## Como as tabelas se relacionam

```
customers ──(customer_id)── orders ──(order_id)──┬── order_items ──(product_id)── products ──(product_category_name)── category_translation
                                                 │        └──────(seller_id)──── sellers
                                                 ├── order_payments
                                                 └── order_reviews

geolocation ──(zip_code_prefix)── customers / sellers
```

- **Grão** (o que uma linha representa) de cada tabela, que é a informação mais importante para não errar as contas:

| Tabela | Uma linha é... | Chave |
|---|---|---|
| orders | um pedido | `order_id` |
| customers | um cliente *naquele pedido* | `customer_id` |
| order_items | um item dentro de um pedido | `order_id` + `order_item_id` |
| order_payments | um pagamento de um pedido | `order_id` + `payment_sequential` |
| order_reviews | uma avaliação de um pedido | `review_id` (+ `order_id`) |
| products | um produto | `product_id` |
| sellers | um vendedor | `seller_id` |
| geolocation | um ponto (lat/lng) de um CEP | nenhuma (CEP se repete) |
| category_translation | uma categoria | `product_category_name` |

---

## olist_orders_dataset.csv: pedidos (tabela central)

| Coluna | Significado |
|---|---|
| `order_id` | Identificador único do pedido. |
| `customer_id` | Cliente que fez o pedido. Liga com `customers`. |
| `order_status` | Situação do pedido: `delivered`, `shipped`, `canceled`, `invoiced`, `processing`, `unavailable`, `approved`, `created`. |
| `order_purchase_timestamp` | Data e hora da compra. |
| `order_approved_at` | Data e hora em que o pagamento foi aprovado. |
| `order_delivered_carrier_date` | Quando o vendedor entregou o pacote à transportadora. |
| `order_delivered_customer_date` | Quando o cliente recebeu o pedido (entrega real). |
| `order_estimated_delivery_date` | Data prometida ao cliente no momento da compra (só a data, sem hora). |

> As colunas de data em sequência contam a jornada do pedido: compra → aprovação → transportadora → cliente. Comparar a entrega real com a estimada mostra se houve **atraso**. As colunas de entrega ficam vazias em pedidos não entregues.

## olist_customers_dataset.csv: clientes

| Coluna | Significado |
|---|---|
| `customer_id` | ID do cliente **para um pedido**. Cada pedido gera um `customer_id` novo. Por isso esta tabela tem o mesmo número de linhas que `orders` (99.441). |
| `customer_unique_id` | ID real da pessoa. O mesmo cliente que compra duas vezes tem dois `customer_id` e um só `customer_unique_id`. **Use esta coluna para contar clientes e medir recompra.** |
| `customer_zip_code_prefix` | Os 5 primeiros dígitos do CEP do cliente. |
| `customer_city` | Cidade do cliente (minúsculas, sem acento). |
| `customer_state` | UF do cliente (SP, RJ, MG...). |

## olist_order_items_dataset.csv: itens de cada pedido

| Coluna | Significado |
|---|---|
| `order_id` | Pedido ao qual o item pertence. |
| `order_item_id` | Número sequencial do item dentro do pedido (1, 2, 3...). Um pedido com 3 unidades tem 3 linhas. |
| `product_id` | Produto vendido. Liga com `products`. |
| `seller_id` | Vendedor que vendeu o item. Liga com `sellers`. Um pedido pode ter mais de um vendedor. |
| `shipping_limit_date` | Prazo para o vendedor entregar o item à transportadora. |
| `price` | Preço do item em R$. |
| `freight_value` | Frete do item em R$. Quando o pedido tem vários itens, o frete é rateado entre eles. |

> Faturamento de um pedido = soma de `price` + `freight_value` de todos os seus itens.

## olist_order_payments_dataset.csv: pagamentos

| Coluna | Significado |
|---|---|
| `order_id` | Pedido pago. |
| `payment_sequential` | Ordem do pagamento. Um pedido pode ser pago com mais de um meio (ex.: voucher + cartão), e cada meio vira uma linha. |
| `payment_type` | Meio de pagamento: `credit_card`, `boleto`, `voucher`, `debit_card` (e `not_defined`). |
| `payment_installments` | Número de parcelas. |
| `payment_value` | Valor pago nessa linha, em R$. |

> A soma de `payment_value` por pedido deve bater (aproximadamente) com `price + freight_value` de `order_items`. Essa é uma boa validação a fazer.

## olist_order_reviews_dataset.csv: avaliações

| Coluna | Significado |
|---|---|
| `review_id` | ID da avaliação. |
| `order_id` | Pedido avaliado. |
| `review_score` | Nota de 1 a 5 dada pelo cliente. |
| `review_comment_title` | Título do comentário (opcional, quase sempre vazio). |
| `review_comment_message` | Texto do comentário (opcional, em português). |
| `review_creation_date` | Data em que a pesquisa de satisfação foi enviada ao cliente. |
| `review_answer_timestamp` | Data e hora em que o cliente respondeu. |

## olist_products_dataset.csv: produtos

| Coluna | Significado |
|---|---|
| `product_id` | ID do produto. |
| `product_category_name` | Categoria em português (ex.: `perfumaria`, `esporte_lazer`). |
| `product_name_lenght` | Quantidade de **caracteres** do nome do produto. O nome em si não vem na base. O erro de grafia "lenght" está no original. |
| `product_description_lenght` | Quantidade de caracteres da descrição. |
| `product_photos_qty` | Número de fotos do anúncio. |
| `product_weight_g` | Peso em gramas. |
| `product_length_cm` | Comprimento em cm. |
| `product_height_cm` | Altura em cm. |
| `product_width_cm` | Largura em cm. |

> Peso e dimensões ajudam a explicar o valor do frete.

## olist_sellers_dataset.csv: vendedores

| Coluna | Significado |
|---|---|
| `seller_id` | ID do vendedor. |
| `seller_zip_code_prefix` | 5 primeiros dígitos do CEP do vendedor. |
| `seller_city` | Cidade do vendedor. |
| `seller_state` | UF do vendedor. |

## olist_geolocation_dataset.csv: coordenadas por CEP

| Coluna | Significado |
|---|---|
| `geolocation_zip_code_prefix` | 5 primeiros dígitos do CEP. **Se repete**: o mesmo CEP tem vários pontos, por isso a tabela tem mais de 1 milhão de linhas. |
| `geolocation_lat` | Latitude. |
| `geolocation_lng` | Longitude. |
| `geolocation_city` | Cidade (aparece com e sem acento, ex.: `sao paulo` / `são paulo`). |
| `geolocation_state` | UF. |

> Para cruzar com clientes ou vendedores é preciso primeiro agrupar por CEP (ex.: média de lat/lng). Sem isso, o join multiplica as linhas.

## product_category_name_translation.csv: tradução das categorias

| Coluna | Significado |
|---|---|
| `product_category_name` | Categoria em português (igual a `products`). |
| `product_category_name_english` | Mesma categoria em inglês. |

---

## Pontos de atenção para a validação

1. **CEP perde o zero à esquerda.** O pandas lê `"01037"` como número `1037`. Ao carregar, use `dtype={"..._zip_code_prefix": str}`.
2. **Datas vêm como texto.** Converta com `pd.to_datetime` antes de calcular prazos.
3. **`customer_id` ≠ cliente.** São 99.441 `customer_id`, mas só 96.096 pessoas (`customer_unique_id`).
4. **Tabelas com várias linhas por pedido** (items, payments, reviews): agregue antes de juntar com `orders`, senão os valores são somados em dobro.
5. **2 categorias sem tradução:** `pc_gamer` e `portateis_cozinha_e_preparadores_de_alimentos` não existem no arquivo de tradução (71 categorias traduzidas, 73 em `products`).
6. **Produtos com dados faltando:** 610 produtos sem categoria, sem tamanho de nome e descrição e sem quantidade de fotos; 2 sem peso e dimensões.
7. **Cidades escritas de jeitos diferentes** em `geolocation`: `sao paulo`, `são paulo`, `sãopaulo`, `sa£o paulo`... Use a UF ou o CEP, não o nome da cidade, para agrupar.
8. **Status raros:** a maioria dos pedidos é `delivered` (96.478); `created` (5) e `approved` (2) são quase inexistentes. Em `payment_type` há 3 linhas `not_defined`.
