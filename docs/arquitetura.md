# Arquitetura — Projeto 1 (E-commerce)

## Fluxo de dados

```mermaid
flowchart TD
    A[CSVs da Olist<br/>data/raw] --> B[Python: validar_dados.py<br/>gera log de qualidade]
    B --> C[Power Query<br/>tipos, filtros, colunas]
    C --> D[Modelo estrela<br/>2 fatos, 4 dimensões]
    D --> E[Medidas DAX<br/>7 KPIs]
    B --> J[SQL no notebook<br/>testes das hipóteses]
    J --> I
    B --> F[Notebook<br/>variáveis da compra]
    F --> G[Modelo preditivo<br/>validação temporal]
    G --> H[score_risco.csv<br/>order_id + score]
    E --> I[Painel Power BI + memo]
    H --> I
```

## Custo e escala
- **Custo hoje:** zero — Power BI Desktop, Python e GitHub gratuitos; roda num notebook pessoal.
- **Se o volume crescer 10x:** o primeiro gargalo é o tempo de atualização do Power Query lendo CSVs. A saída seria carregar os dados num banco (ver ADR-001) e usar atualização incremental.
- **Se os dados passarem a chegar todo dia:** o script de validação vira etapa agendada e o modelo precisa de retreino periódico.

## ADR-001: Power BI local, sem banco de dados nesta fase
- **Contexto:** a base da Olist tem 9 CSVs estáticos (2016–2018) e o painel atende a diretoria de um cenário fictício, sem atualização periódica.
- **Opções consideradas:** A) CSVs → Power Query direto no Power BI | B) carregar os CSVs num banco (PostgreSQL ou DuckDB) e conectar o Power BI ao banco.
- **Decisão e motivo:** A. O volume cabe no Power BI, os dados não mudam e um banco só acrescentaria instalação e manutenção, sem resolver nenhum problema real deste projeto.
- **Consequência / o que fica mais difícil:** não há SQL nem histórico de cargas; se os dados passassem a chegar todo dia ou fossem compartilhados entre vários painéis, um banco viraria necessário (fica como evolução no Projeto 2 e no case).
- Atualização (28/12/2026): a H4 e a revisão da H2 foram feitas em SQL com DuckDB, que lê os CSVs direto no notebook (`notebooks/sql.ipynb`), sem servidor nem carga. A decisão continua valendo: o Power BI segue lendo os CSVs pelo Power Query.

## ADR-002: modelo simples e explicável antes de modelo complexo
- **Contexto:** a diretoria precisa entender por que um pedido é classificado como de alto risco para agir sobre ele.
- **Opções consideradas:** A) regressão logística | B) gradient boosting desde o início.
- **Decisão e motivo:** A como modelo principal; B só entra se melhorar de forma relevante o % de atrasos capturados nos 20% de maior risco. A logística mostra o peso de cada fator (rota, prazo prometido, frete), o que vira argumento no memo.
- **Consequência / o que fica mais difícil:** pode perder um pouco de desempenho; a comparação entre A e B fica registrada no notebook para justificar a escolha.

## ADR-003: dimensão de CEP agregada para o mapa
- **Contexto:** a geolocalização tem ~53 linhas por prefixo de CEP (1 milhão de linhas); relacionar direto duplicaria pedidos.
- **Opções consideradas:** A) mapa só por UF | B) dimensão de CEP agregada (1 linha por CEP).
- **Decisão e motivo:** B, para mostrar a concentração de pedidos num mapa detalhado. Mediana das coordenadas (resiste a pontos errados), filtro de território brasileiro e conversão com cultura en-US.
- **Consequência:** 279 pedidos (0,28%) ficam fora do mapa; a DIM_cep liga só aos clientes (ligar aos vendedores criaria caminho ambíguo até os pedidos).

## ADR-004: testar hipóteses em SQL no notebook, não no Power BI
- **Contexto:** H1 a H3 foram feitas direto no Power BI. Cada pergunta nova pedia medida, visual e filtro, e o raciocínio não ficava registrado.
- **Opções consideradas:** A) seguir no Power BI | B) SQL com DuckDB no notebook | C) só pandas.
- **Decisão e motivo:** B. O DuckDB lê os CSVs sem instalar servidor, e a consulta fica salva junto com o resultado. O pandas entra nos gráficos e no modelo. O Power BI fica para o painel.
- **Consequência / o que fica mais difícil:** as regras da base existem em dois lugares (SQL e Power BI). Se uma mudar, é preciso mudar a outra e conferir os totais.
- **Relação com o ADR-001:** continua valendo. O DuckDB só consulta os arquivos; o painel não depende dele.
