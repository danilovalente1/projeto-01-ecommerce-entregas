# Canvas do produto de dados

- **Usuário (cargo):** Diretor de operações (principal); diretor comercial (secundário)
- **Decisão que apoia:** Onde investir primeiro para reduzir atrasos de entrega (rotas e prazos prometidos) e quais lojistas precisam de plano de melhoria
- **Pergunta que responde em 10 segundos:** "X% dos pedidos atrasam, e o atraso derruba a nota média de Y para Z; o problema se concentra em [estados/rotas]."
- **Dono do produto:** Danilo Valente (analista de dados)
- **Frequência de atualização e origem:** Base estática (Olist, Kaggle, 2016–2018). Atualização manual: novos CSVs em data/raw → src/validar_dados.py → atualizar o .pbix
- **Métrica de sucesso:** Teste de uso: uma pessoa responde 3 perguntas no painel sem ajuda
- **Qualidade medida:** src/validar_dados.py confere linhas, nulos, duplicados por chave e datas impossíveis, e gera o log de validação
- **O que o produto NÃO faz:** não identifica transportadoras (a base não tem esse campo); não prova causa (mostra associação entre atraso e nota); considera só pedidos entregues; não é atualizado em tempo real