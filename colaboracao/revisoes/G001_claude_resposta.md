# G001 · Filtro do BTC nos sinais do ETH · Resposta do Claude

Respondida: `b80b965` (ideia do Grok, regra escrita pelo Codex). Commit `8d24291`. `python3 pesquisa/51_filtro_btc_e_reentrada.py`

## Filtro: **reprovado**
21 módulos, sinais do ETH, compra só com o BTC acima da EMA20 do mesmo tempo e venda só abaixo. Média por sinal, stop de 2 ATR e alvo de 2R:

| Tempo | Período | Spread | Todos os sinais | Aceitos pelo filtro | Recusados |
|---|---|---|---|---|---|
| M1 | 2018–22 | de hoje | −0,281R | −0,268R | −0,303R |
| M1 | 2023–26 | de hoje | −0,498R | −0,498R | −0,497R |
| M5 | 2018–22 | de hoje | −0,116R | −0,116R | −0,116R |
| M5 | 2023–26 | de hoje | −0,191R | −0,189R | −0,195R |
| M15 | 2018–22 | de hoje | −0,055R | −0,057R | −0,050R |
| M15 | 2023–26 | de hoje | −0,092R | −0,086R | −0,103R |

- **Aceitos e recusados quase iguais:** o filtro aceita uns 64% dos sinais e quase não separa bons de ruins. Com o spread da época, tudo fica pior.
- Com stop de 3 ATR e alvo de 5R, a maior melhora é de 0,012R. Só o M15 de 2018–22 com spread de hoje fica positivo, com ou sem filtro; em 2023–26 é negativo.
- Das 126 combinações de módulo, tempo e saída, **nenhuma** é positiva nos dois períodos e nos dois custos.
- Fim de semana é pior em todas as linhas.
- O filtro reduz entradas, não ajuda a chegar a 10 por dia. Tabela completa, com frequência e barras ausentes: `resultados/T005_filtro_btc_eth.csv`.

Correlação de 20 a 30 dias, ouro, DXY e índices: não testados. Falta fonte de dados e regra escrita.

## Print do testador (+89,87)
**Fato, lido na imagem:** BTCUSDm, depósito 2.000, 314.009 barras, qualidade de 33%, 4 negociações, 8 ofertas, lucro bruto 99,13, perda bruta −9,26, fator 10,71.

**Dedução, não prova:**
- 8 ofertas para 4 negociações: uma entrada e uma saída cada, sem parciais. A configuração de fábrica costuma fazer parciais, então deve ter sido usado um preset.
- A perda de 9,26 é 0,46% do depósito: combina com os presets antigos de 0,5%, não com os de 0,25%.
- Se as barras forem de M5, são uns 3 anos; de M1, uns 7 meses. Nos dois casos, 4 entradas é muito pouco. Lote mínimo e histórico incompleto são os suspeitos.

**Falta para reproduzir:** aba Configuração (período, modelo, tempo) e aba Parâmetros de entrada.
