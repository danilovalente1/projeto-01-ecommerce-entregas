"""
validar_dados.py
================
Valida os CSVs da Olist (data/raw) e gera o relatório reports/log_validacao.md.

O que o script faz, em ordem:
  1. Confere se os arquivos e as colunas que a análise usa existem
  2. Conta linhas e colunas de cada arquivo
  3. Conta nulos por coluna
  4. Procura duplicados pela chave de cada tabela
  5. Procura datas impossíveis (ex.: entrega antes da compra)
  6. Conta pedidos com status diferente de "delivered"
  7. Avalia os 11 critérios definidos em docs/log-validacao.md
  8. Escreve tudo em reports/log_validacao.md

Como rodar (a partir da pasta raiz do projeto):
    python src/validar_dados.py
"""

# ---------------------------------------------------------------------------
# 1) IMPORTAÇÕES
# ---------------------------------------------------------------------------
# datetime -> pegar a data/hora atual para carimbar o relatório.
# pathlib  -> lidar com caminhos de pastas e arquivos (funciona em qualquer SO).
# pandas   -> ler e manipular as tabelas.
from datetime import datetime
from pathlib import Path

import pandas as pd


# ---------------------------------------------------------------------------
# 2) CONFIGURAÇÃO
# ---------------------------------------------------------------------------
# Tudo que pode mudar fica aqui no topo, em CONSTANTES (nome em MAIÚSCULAS).
# Assim, se algo mudar nos dados, você ajusta aqui e não caça pelo código.

# __file__ = caminho deste script. Subimos duas pastas: src/ -> raiz do projeto.
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
PASTA_RAW = RAIZ_PROJETO / "data" / "raw"
ARQUIVO_LOG = RAIZ_PROJETO / "reports" / "log_validacao.md"

# Apelido curto -> nome do arquivo. Usamos o apelido no resto do código
# (tabelas["orders"] é mais fácil de ler que o nome completo do arquivo).
ARQUIVOS = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Contagem de linhas da 1ª carga (16/12/2026). Critério 2: se uma nova versão
# dos arquivos vier com outro número de linhas, o script avisa.
LINHAS_REFERENCIA = {
    "orders": 99_441,          # o "_" é só separador visual, igual a 99441
    "customers": 99_441,
    "order_items": 112_650,
    "order_payments": 103_886,
    "order_reviews": 99_224,
    "products": 32_951,
    "sellers": 3_095,
    "geolocation": 1_000_163,
    "category_translation": 71,
}

# Chave = coluna(s) que deveria(m) identificar cada linha de forma única.
# Quando uma linha só não basta, a chave é composta (lista com 2 colunas).
# geolocation não tem chave: o mesmo CEP aparece várias vezes de propósito.
CHAVES = {
    "orders": ["order_id"],
    "customers": ["customer_id"],
    "order_items": ["order_id", "order_item_id"],
    "order_payments": ["order_id", "payment_sequential"],
    "order_reviews": ["review_id", "order_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "geolocation": None,
    "category_translation": ["product_category_name"],
}

# Colunas de que a validação e a análise dependem. Se alguma não existir
# (nome escrito diferente, por exemplo), o script para logo no início,
# em vez de quebrar lá no meio com um erro difícil de entender.
COLUNAS_ESPERADAS = {
    "orders": [
        "order_id", "customer_id", "order_status",
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "customers": ["customer_id", "customer_unique_id", "customer_zip_code_prefix"],
    "order_items": ["order_id", "order_item_id", "price", "freight_value"],
    "order_payments": ["order_id", "payment_sequential", "payment_value"],
    "order_reviews": ["review_id", "order_id", "review_score"],
    "products": [
        "product_id", "product_weight_g",
        "product_length_cm", "product_height_cm", "product_width_cm",
    ],
}

# Colunas de data da tabela de pedidos, na ordem da jornada do pedido.
DATAS_PEDIDO = [
    "order_purchase_timestamp",       # compra
    "order_approved_at",              # aprovação do pagamento
    "order_delivered_carrier_date",   # envio (entregue à transportadora)
    "order_delivered_customer_date",  # entrega ao cliente
]

# CEPs precisam ser lidos como TEXTO, senão "01037" vira o número 1037.
COLUNAS_CEP = [
    "customer_zip_code_prefix",
    "seller_zip_code_prefix",
    "geolocation_zip_code_prefix",
]

# Tolerância do critério 11 (pagamentos x itens), em reais.
TOLERANCIA_PAGAMENTO = 0.05

# Limite do critério 5 e 6: até 1% de registros órfãos é ressalva; acima, bloqueia.
LIMITE_ORFAOS = 0.01

# Os 11 critérios de docs/log-validacao.md: número -> (família, checagem).
CRITERIOS = {
    1: ("Completude", "Arquivos presentes"),
    2: ("Completude", "Linhas por arquivo"),
    3: ("Unicidade", "Chave de pedidos"),
    4: ("Unicidade", "Chave de clientes"),
    5: ("Integridade", "Itens -> pedidos"),
    6: ("Integridade", "Pagamentos e avaliações -> pedidos"),
    7: ("Nulos com regra", "Entregues com data"),
    8: ("Lógica de datas", "Sequência"),
    9: ("Faixas", "Nota"),
    10: ("Faixas", "Valores"),
    11: ("Consistência", "Pagamento x itens"),
}

# Possíveis resultados de cada critério.
APROVADO = "APROVADO"
RESSALVA = "RESSALVA"
REPROVADO = "REPROVADO"


# ---------------------------------------------------------------------------
# 3) CARGA DOS DADOS
# ---------------------------------------------------------------------------
def carregar_tabelas() -> dict[str, pd.DataFrame]:
    """Lê todos os CSVs que existirem e devolve {apelido: DataFrame}."""
    tabelas = {}
    for apelido, nome_arquivo in ARQUIVOS.items():
        caminho = PASTA_RAW / nome_arquivo
        if not caminho.exists():
            continue  # arquivo ausente: o critério 1 vai registrar isso

        # dtype=... força as colunas de CEP a virem como texto (str).
        # Colunas da lista que não existem neste arquivo são simplesmente ignoradas.
        # encoding="utf-8-sig" remove o BOM do início de alguns arquivos.
        df = pd.read_csv(
            caminho,
            encoding="utf-8-sig",
            dtype={coluna: str for coluna in COLUNAS_CEP},
        )
        tabelas[apelido] = df
    return tabelas


def converter_datas(orders: pd.DataFrame) -> None:
    """Converte as colunas de data de texto para o tipo data (datetime)."""
    # Sem isso, "2017-10-02" seria só um texto e não daria para comparar datas.
    # errors="coerce": se algum valor não for uma data válida, vira NaT
    # (o "nulo" das datas) em vez de travar o script.
    for coluna in DATAS_PEDIDO + ["order_estimated_delivery_date"]:
        orders[coluna] = pd.to_datetime(orders[coluna], errors="coerce")


# ---------------------------------------------------------------------------
# 4) CHECAGENS EXPLORATÓRIAS (os seus passos da validação)
# ---------------------------------------------------------------------------
def conferir_colunas(tabelas: dict) -> list[str]:
    """Devolve a lista de colunas esperadas que NÃO existem nos arquivos."""
    faltando = []
    for apelido, colunas in COLUNAS_ESPERADAS.items():
        if apelido not in tabelas:
            continue  # arquivo inteiro ausente já é tratado no critério 1
        # set(...) - set(...) = colunas que estão na 1ª lista e não na 2ª
        ausentes = set(colunas) - set(tabelas[apelido].columns)
        faltando += [f"{apelido}.{coluna}" for coluna in sorted(ausentes)]
    return faltando


def contar_nulos(tabelas: dict) -> list[list]:
    """Para cada coluna com pelo menos 1 nulo: [tabela, coluna, qtd, %]."""
    linhas = []
    for apelido, df in tabelas.items():
        # df.isna() troca cada célula por True (nulo) ou False (preenchido).
        # .sum() soma por coluna: True conta como 1, então dá o total de nulos.
        nulos = df.isna().sum()
        for coluna, qtd in nulos.items():
            if qtd > 0:
                percentual = qtd / len(df)
                linhas.append([apelido, coluna, f"{qtd:,}", f"{percentual:.2%}"])
    return linhas


def contar_duplicados(tabelas: dict) -> list[list]:
    """Para cada tabela: [tabela, chave, duplicados na chave, linhas idênticas]."""
    linhas = []
    for apelido, df in tabelas.items():
        chave = CHAVES[apelido]

        # df.duplicated(subset=chave) marca True a partir da 2ª vez que a
        # mesma chave aparece. Somando, temos quantas linhas "sobram".
        if chave is None:
            dup_chave = "sem chave"
            nome_chave = "-"
        else:
            dup_chave = f"{df.duplicated(subset=chave).sum():,}"
            nome_chave = " + ".join(chave)

        # Sem subset, compara a linha inteira (todas as colunas iguais).
        dup_linha = df.duplicated().sum()
        linhas.append([apelido, nome_chave, dup_chave, f"{dup_linha:,}"])
    return linhas


def mascaras_datas(orders: pd.DataFrame) -> dict[str, pd.Series]:
    """Uma 'máscara' (série de True/False) para cada tipo de data impossível.

    Os tipos têm pesos diferentes para a análise:
      - aprovação registrada depois do envio: problema de REGISTRO da
        aprovação. Não afeta o cálculo de atraso, que usa a data da compra,
        a data de entrega e a data estimada.
      - entrega antes do envio / antes da compra: a DATA DE ENTREGA é
        suspeita, e o pedido contaminaria as métricas de prazo.
    """
    # Comparar com NaT (data nula) sempre dá False, então pedidos sem a
    # data não contam como erro aqui (nulos são tratados em outra checagem).
    return {
        "aprovacao_apos_envio":
            orders["order_delivered_carrier_date"] < orders["order_approved_at"],
        "entrega_antes_envio":
            orders["order_delivered_customer_date"] < orders["order_delivered_carrier_date"],
        "entrega_antes_compra":
            orders["order_delivered_customer_date"] < orders["order_purchase_timestamp"],
    }


def entrega_suspeita(orders: pd.DataFrame) -> pd.Series:
    """True para pedidos cuja data de entrega não é confiável."""
    m = mascaras_datas(orders)
    return m["entrega_antes_envio"] | m["entrega_antes_compra"]


def checar_datas(orders: pd.DataFrame) -> list[list]:
    """Quebra as datas impossíveis por tipo, com o efeito de cada uma."""
    m = mascaras_datas(orders)
    # (máscara, descrição, efeito nas métricas de prazo)
    tipos = [
        (m["aprovacao_apos_envio"], "Envio antes da aprovação",
         "Registro: não afeta o prazo"),
        (m["entrega_antes_envio"], "Entrega antes do envio",
         "Entrega suspeita: afeta o prazo"),
        (m["entrega_antes_compra"], "Entrega antes da compra",
         "Entrega suspeita: afeta o prazo"),
    ]
    linhas = []
    for mascara, descricao, efeito in tipos:
        # orders[mascara] filtra só os pedidos com True na máscara.
        # Mostramos também o status deles, para ver se são pedidos entregues.
        status = orders.loc[mascara, "order_status"].value_counts()
        texto_status = ", ".join(f"{s}: {q:,}" for s, q in status.items()) or "-"
        linhas.append([descricao, efeito, f"{mascara.sum():,}", texto_status])

    # Um pedido pode cair em mais de um tipo; contamos também os que acumulam.
    acumulam = (m["aprovacao_apos_envio"] & entrega_suspeita(orders)).sum()
    linhas.append(["Mais de um tipo ao mesmo tempo", "-", f"{acumulam:,}", "-"])
    return linhas


def contar_status(orders: pd.DataFrame) -> tuple[list[list], int]:
    """Distribuição de order_status e total de pedidos não entregues."""
    # value_counts() conta quantas vezes cada valor aparece (do maior ao menor).
    contagem = orders["order_status"].value_counts()
    total = len(orders)
    linhas = [
        [status, f"{qtd:,}", f"{qtd / total:.2%}"]
        for status, qtd in contagem.items()
    ]
    nao_entregues = (orders["order_status"] != "delivered").sum()
    return linhas, nao_entregues


# ---------------------------------------------------------------------------
# 5) OS 11 CRITÉRIOS (docs/log-validacao.md)
# ---------------------------------------------------------------------------
# Cada função devolve (encontrado, status, decisão). O "encontrado" é um texto
# curto que vai direto para a tabela de resultados do relatório.

def criterio_1(tabelas: dict) -> tuple:
    ausentes = [arq for apelido, arq in ARQUIVOS.items() if apelido not in tabelas]
    if not ausentes:
        return f"{len(ARQUIVOS)} de {len(ARQUIVOS)} arquivos", APROVADO, "-"
    return f"Faltam: {', '.join(ausentes)}", REPROVADO, "Bloqueia"


def criterio_2(tabelas: dict) -> tuple:
    diferencas = []
    for apelido, df in tabelas.items():
        esperado = LINHAS_REFERENCIA[apelido]
        if len(df) != esperado:
            diferencas.append(f"{apelido}: {len(df):,} (ref. {esperado:,})")
    if not diferencas:
        return "Todas iguais à referência", APROVADO, "-"
    return "; ".join(diferencas), REPROVADO, "Bloqueia: base mudou"


def checar_chave_unica(df: pd.DataFrame, coluna: str) -> tuple:
    """Usado nos critérios 3 e 4: a coluna não pode ter valor repetido."""
    duplicados = df[coluna].duplicated().sum()
    if duplicados == 0:
        return f"{coluna} único ({len(df):,})", APROVADO, "-"
    return f"{duplicados:,} {coluna} repetidos", REPROVADO, "Bloqueia"


def percentual_orfaos(filha: pd.DataFrame, orders: pd.DataFrame) -> tuple:
    """Quantas linhas de 'filha' têm order_id que não existe em orders."""
    # .isin(...) devolve True quando o order_id existe na lista de pedidos.
    # O "~" inverte: True passa a ser "NÃO existe" (órfão).
    orfaos = (~filha["order_id"].isin(orders["order_id"])).sum()
    return orfaos, orfaos / len(filha)


def status_orfaos(percentual: float) -> tuple:
    if percentual == 0:
        return APROVADO, "-"
    if percentual <= LIMITE_ORFAOS:
        return RESSALVA, "Exclui e conta"
    return REPROVADO, "Bloqueia: > 1% órfãos"


def criterio_5(t: dict) -> tuple:
    orfaos, pct = percentual_orfaos(t["order_items"], t["orders"])
    return (f"{orfaos:,} itens órfãos ({pct:.2%})", *status_orfaos(pct))


def criterio_6(t: dict) -> tuple:
    # Avalia as duas tabelas e fica com o pior percentual.
    orf_pag, pct_pag = percentual_orfaos(t["order_payments"], t["orders"])
    orf_rev, pct_rev = percentual_orfaos(t["order_reviews"], t["orders"])
    texto = f"Pagamentos: {orf_pag:,} órfãos; avaliações: {orf_rev:,} órfãs"
    return (texto, *status_orfaos(max(pct_pag, pct_rev)))


def criterio_7(orders: pd.DataFrame) -> tuple:
    # Filtro com duas condições: & = "E". Cada condição vai entre parênteses.
    sem_data = (
        (orders["order_status"] == "delivered")
        & (orders["order_delivered_customer_date"].isna())
    ).sum()
    if sem_data == 0:
        return "Todos os entregues têm data", APROVADO, "-"
    return f"{sem_data:,} entregues sem data de entrega", RESSALVA, "Exclui e conta"


def criterio_8(orders: pd.DataFrame) -> tuple:
    # Um pedido é inválido se QUALQUER etapa vier antes da anterior.
    # Começamos com uma série toda False e vamos acumulando com | ("OU").
    invalido = pd.Series(False, index=orders.index)
    for antes, depois in zip(DATAS_PEDIDO, DATAS_PEDIDO[1:]):
        # zip junta cada data com a seguinte: (compra, aprovação),
        # (aprovação, envio), (envio, entrega).
        invalido |= orders[depois] < orders[antes]
    qtd = invalido.sum()
    if qtd == 0:
        return "Sequência respeitada", APROVADO, "-"

    # Quebra por tipo (detalhe na seção 6 do relatório).
    suspeitos = entrega_suspeita(orders).sum()
    so_registro = qtd - suspeitos
    return (
        f"{qtd:,} pedidos ({qtd / len(orders):.2%}) fora de ordem: "
        f"{so_registro:,} só registro da aprovação; "
        f"{suspeitos:,} com entrega suspeita",
        RESSALVA,
        "Excluir das métricas de prazo só os de entrega suspeita (ver seção 6)",
    )


def criterio_9(reviews: pd.DataFrame) -> tuple:
    # .between(1, 5) -> True se 1 <= nota <= 5. Nulos dão False, então contam
    # como fora da faixa (uma avaliação sem nota também é um problema).
    fora = (~reviews["review_score"].between(1, 5)).sum()
    if fora == 0:
        return "Todas as notas entre 1 e 5", APROVADO, "-"
    return f"{fora:,} notas fora de 1-5", REPROVADO, "Bloqueia"


def criterio_10(items: pd.DataFrame) -> tuple:
    preco_invalido = (items["price"] <= 0).sum()
    frete_invalido = (items["freight_value"] < 0).sum()
    texto = f"Preço <= 0: {preco_invalido:,}; frete < 0: {frete_invalido:,}"
    if preco_invalido + frete_invalido == 0:
        return texto, APROVADO, "-"
    return texto, RESSALVA, "Exclui e conta"


def comparar_pagamentos(items: pd.DataFrame, payments: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por pedido: valor dos itens, valor pago, diferença e detalhes."""
    # 1) Valor dos itens por pedido: preço + frete, somado por order_id.
    #    groupby("order_id") agrupa as linhas do mesmo pedido; .sum() soma.
    itens = (
        (items["price"] + items["freight_value"])
        .groupby(items["order_id"])
        .sum()
        .rename("valor_itens")
    )
    # 2) Pagamentos por pedido. .agg(...) calcula várias coisas de uma vez,
    #    no formato nova_coluna=(coluna_original, função):
    pagos = payments.groupby("order_id").agg(
        valor_pago=("payment_value", "sum"),
        parcelas=("payment_installments", "max"),
        # lambda = função pequena, sem nome, escrita na própria linha.
        # Aqui: True se algum pagamento do pedido foi feito com voucher.
        usou_voucher=("payment_type", lambda tipos: (tipos == "voucher").any()),
    )
    # 3) Junta lado a lado. how="inner" mantém só pedidos presentes nas duas
    #    tabelas (pedido sem item ou sem pagamento fica de fora).
    comparacao = pagos.join(itens, how="inner")
    comparacao["diferenca"] = comparacao["valor_pago"] - comparacao["valor_itens"]
    return comparacao


def divergentes(comparacao: pd.DataFrame) -> pd.DataFrame:
    """Só os pedidos em que pago e itens diferem mais que a tolerância."""
    return comparacao[comparacao["diferenca"].abs() > TOLERANCIA_PAGAMENTO]


def criterio_11(comparacao: pd.DataFrame) -> tuple:
    qtd = len(divergentes(comparacao))
    texto = (
        f"{qtd:,} de {len(comparacao):,} pedidos "
        f"divergem > R$ {TOLERANCIA_PAGAMENTO:.2f}"
    )
    if qtd == 0:
        return texto, APROVADO, "-"
    # Decisão registrada: a receita do painel vem de preço + frete (itens),
    # não dos pagamentos. Então a divergência não afeta nenhum KPI.
    return texto, RESSALVA, "Segue: receita usa preço + frete dos itens (ver seção 7)"


def investigar_pagamentos(comparacao: pd.DataFrame) -> list[list]:
    """Testa a hipótese de juros de parcelamento / voucher nos divergentes."""
    div = divergentes(comparacao)
    grupos = [
        ("Pago a MAIS que os itens", div[div["diferenca"] > 0]),
        ("Pago a MENOS que os itens", div[div["diferenca"] < 0]),
        ("Referência: pedidos sem divergência",
         comparacao[comparacao["diferenca"].abs() <= TOLERANCIA_PAGAMENTO]),
    ]
    linhas = []
    for nome, g in grupos:
        if len(g) == 0:
            continue
        # A média de uma coluna True/False é a proporção de True.
        linhas.append([
            nome,
            f"{len(g):,}",
            f"{(g['parcelas'] > 1).mean():.0%}",
            f"{g['usou_voucher'].mean():.0%}",
            f"R$ {g['diferenca'].median():.2f}",
        ])
    return linhas


def avaliar_criterios(t: dict, comparacao: pd.DataFrame) -> list[list]:
    """Roda os 11 critérios e devolve as linhas da tabela de resultados."""
    resultados = {
        1: criterio_1(t),
        2: criterio_2(t),
        3: checar_chave_unica(t["orders"], "order_id"),
        4: checar_chave_unica(t["customers"], "customer_id"),
        5: criterio_5(t),
        6: criterio_6(t),
        7: criterio_7(t["orders"]),
        8: criterio_8(t["orders"]),
        9: criterio_9(t["order_reviews"]),
        10: criterio_10(t["order_items"]),
        11: criterio_11(comparacao),
    }
    linhas = []
    for numero, (encontrado, status, decisao) in resultados.items():
        familia, checagem = CRITERIOS[numero]
        linhas.append([numero, familia, checagem, encontrado, status, decisao])
    return linhas


# ---------------------------------------------------------------------------
# 6) RELATÓRIO EM MARKDOWN
# ---------------------------------------------------------------------------
def tabela_md(cabecalho: list, linhas: list[list]) -> str:
    """Monta uma tabela Markdown: | a | b |, depois |---|---|, depois os dados."""
    texto = "| " + " | ".join(cabecalho) + " |\n"
    texto += "|" + "---|" * len(cabecalho) + "\n"
    for linha in linhas:
        # str(...) garante que números também virem texto antes do join.
        texto += "| " + " | ".join(str(valor) for valor in linha) + " |\n"
    return texto


def montar_relatorio(tabelas, faltando, criterios, nulos, duplicados,
                     datas, pagamentos, status, nao_entregues) -> str:
    """Junta todas as seções em um único texto Markdown."""
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    total_pedidos = len(tabelas["orders"])

    # Resultado geral: APTA se nenhum critério foi REPROVADO.
    reprovados = [linha for linha in criterios if linha[4] == REPROVADO]
    ressalvas = [linha for linha in criterios if linha[4] == RESSALVA]
    geral = "NÃO APTA" if reprovados else "APTA"

    tamanhos = [
        [apelido, ARQUIVOS[apelido], f"{len(df):,}", len(df.columns)]
        for apelido, df in tabelas.items()
    ]

    # Uma lista de "pedaços" de texto; no fim juntamos tudo com "\n".
    partes = [
        "# Log de validação: resultados",
        "",
        f"Gerado automaticamente por `src/validar_dados.py` em {agora}.",
        "Critérios definidos em `docs/log-validacao.md`. Não edite este arquivo",
        "à mão: ele é sobrescrito a cada execução.",
        "",
        f"**Resultado geral: {geral}** ({len(reprovados)} reprovado(s), "
        f"{len(ressalvas)} ressalva(s))",
        "",
        "## 1. Critérios",
        "",
        tabela_md(["#", "Família", "Checagem", "Encontrado", "Status", "Decisão"],
                  criterios),
        "## 2. Colunas conferidas",
        "",
        "Colunas que a análise usa (datas de entrega, peso, review_score etc.):",
        "",
    ]
    if faltando:
        partes.append("**Ausentes:** " + ", ".join(faltando))
    else:
        conferidas = sum(len(c) for c in COLUNAS_ESPERADAS.values())
        partes.append(f"Todas as {conferidas} colunas esperadas existem com esses nomes.")

    partes += [
        "",
        "## 3. Tamanho dos arquivos",
        "",
        tabela_md(["Tabela", "Arquivo", "Linhas", "Colunas"], tamanhos),
        "## 4. Nulos por coluna",
        "",
        "Só aparecem colunas com pelo menos um nulo.",
        "",
        tabela_md(["Tabela", "Coluna", "Nulos", "% da tabela"], nulos),
        "## 5. Duplicados",
        "",
        "*Duplicados na chave* = linhas extras com a mesma chave. "
        "*Linhas idênticas* = todas as colunas iguais.",
        "",
        tabela_md(["Tabela", "Chave", "Duplicados na chave", "Linhas idênticas"],
                  duplicados),
        "## 6. Datas impossíveis por tipo (critério 8)",
        "",
        "O cálculo de atraso usa compra, entrega e data estimada. Por isso só a",
        "entrega suspeita contamina as métricas de prazo; a aprovação registrada",
        "depois do envio é problema de registro.",
        "",
        tabela_md(["Tipo", "Efeito", "Pedidos", "Status dos pedidos"], datas),
        "## 7. Pagamento x itens (critério 11)",
        "",
        "Hipótese: a diferença vem de juros de parcelamento ou voucher.",
        "Decisão: a receita do painel usa preço + frete da tabela de itens,",
        "então a divergência não afeta nenhum KPI.",
        "",
        tabela_md(["Grupo", "Pedidos", "Com parcelas > 1", "Com voucher",
                   "Diferença mediana (pago - itens)"], pagamentos),
        "## 8. Status dos pedidos",
        "",
        f"**{nao_entregues:,} de {total_pedidos:,} pedidos "
        f"({nao_entregues / total_pedidos:.2%}) têm status diferente de "
        f"\"delivered\".**",
        "",
        tabela_md(["Status", "Pedidos", "%"], status),
    ]
    return "\n".join(partes)


# ---------------------------------------------------------------------------
# 7) FUNÇÃO PRINCIPAL
# ---------------------------------------------------------------------------
def main() -> None:
    print(f"Lendo CSVs de: {PASTA_RAW}")
    tabelas = carregar_tabelas()

    # Se faltar a tabela de pedidos (ou outra essencial), não há o que validar.
    essenciais = ["orders", "customers", "order_items",
                  "order_payments", "order_reviews"]
    ausentes = [a for a in essenciais if a not in tabelas]
    if ausentes:
        print(f"ERRO: arquivos essenciais ausentes: {ausentes}")
        return

    # Passo 1: conferir nomes de colunas ANTES de usá-las.
    faltando = conferir_colunas(tabelas)
    if faltando:
        print(f"ERRO: colunas esperadas não encontradas: {faltando}")
        print("Ajuste COLUNAS_ESPERADAS ou confira os arquivos.")
        return

    converter_datas(tabelas["orders"])

    # Passos exploratórios.
    nulos = contar_nulos(tabelas)
    duplicados = contar_duplicados(tabelas)
    datas = checar_datas(tabelas["orders"])
    status, nao_entregues = contar_status(tabelas["orders"])
    comparacao = comparar_pagamentos(tabelas["order_items"],
                                     tabelas["order_payments"])
    pagamentos = investigar_pagamentos(comparacao)

    # Critérios formais.
    criterios = avaliar_criterios(tabelas, comparacao)

    # Gera e grava o relatório.
    relatorio = montar_relatorio(tabelas, faltando, criterios, nulos,
                                 duplicados, datas, pagamentos, status,
                                 nao_entregues)
    # mkdir(exist_ok=True) cria a pasta reports/ se ela ainda não existir.
    ARQUIVO_LOG.parent.mkdir(exist_ok=True)
    ARQUIVO_LOG.write_text(relatorio, encoding="utf-8")

    # Resumo curto no terminal; o detalhe fica no arquivo.
    print("\nCritérios:")
    for numero, _, checagem, encontrado, situacao, _ in criterios:
        print(f"  {numero:>2}. {situacao:<9} {checagem}: {encontrado}")
    print(f"\nRelatório gravado em: {ARQUIVO_LOG}")


# ---------------------------------------------------------------------------
# 8) PONTO DE ENTRADA
# ---------------------------------------------------------------------------
# main() só roda quando o arquivo é executado diretamente, não quando importado.
if __name__ == "__main__":
    main()
