# Fórmulas de risco

**Base de cálculo** = menor valor entre saldo e patrimônio. Lucro aberto não aumenta lote; perda aberta reduz. Em conta cent, os valores em dólar são convertidos pelo fator 100.

## Perda por lote
`perda = |resultado(entrada → stop, 1 lote)| + comissão + slippage estimado + swap próximo à virada`

O resultado vem de `OrderCalcProfit`, e o spread já está embutido (entra pelo ask, sai pelo bid).

## Entrada única
`lote = base × risco% ÷ perda por lote`, arredondado **para baixo** no passo da corretora.

Se ficar abaixo do lote mínimo, o robô não opera e registra `BLOCK_MIN_LOT_RISK` com o patrimônio necessário. Ele nunca sobe para o lote mínimo.

## Cesta de grid
Antes da primeira ordem, todos os níveis (preço, lote) e o stop comum são definidos. Com pesos `w` (iguais ou decrescentes):

`lote base = min( orçamento da cesta ÷ Σ(wᵢ × perdaᵢ) ; risco por operação ÷ (wᵢ × perdaᵢ) )`

A soma das perdas de **todos** os níveis no stop global fica dentro do risco da cesta. Se não couber, o número de níveis diminui.

**Exemplo:** patrimônio de US$ 10.000, perfil moderado, risco da cesta de 1% = US$ 100. Três níveis de ouro com o stop a US$ 12, US$ 9 e US$ 6 de distância (US$ 1.200, 900 e 600 por lote): pela cesta, 100 ÷ 2.700 = 0,037; pelo limite por operação, 50 ÷ 1.200 = 0,041. Usa 0,03 por nível e perde no máximo US$ 81.

## Outros tetos, aplicados ao mesmo tempo
Risco aberto somado de todos os gráficos; exposição de 10× no ativo e 15× na conta; margem de até 30% do patrimônio e nível mínimo de 300%; 6 posições; lote máximo por ordem e total; limite da corretora.

Os outros modos de lote (fixo, saldo, margem, faixas...) servem como **teto**: nunca passam do lote por risco.

## Pirâmide
Só adiciona com lucro e stop já protegido. Cada adição é menor (fator 0,70) e o risco somado respeita o risco da cesta.

## Travas
| Trava | Referência | Liberação |
|---|---|---|
| Perda diária | Patrimônio na virada do dia do servidor | Novo dia |
| Perda semanal | Patrimônio na virada da semana | Nova semana |
| Drawdown | Maior patrimônio já visto | RESET LOCK |
| Emergência | Botão | RESET LOCK |
| Perdas seguidas | 4 cestas | 240 minutos |

As travas valem para todos os gráficos, sobrevivem a reinício e encerram as posições do robô. Depósitos e saques ajustam as referências na mesma proporção.

## O que o stop não garante
Stop é ordem a mercado. Em salto de preço, a execução pode sair pior que o planejado. No simulador, com preços aos saltos, a pior cesta perdeu 1,59R; com preços contínuos, 1,03R. Fim de semana e notícia no Bitcoin são os casos típicos.

## Patrimônio mínimo
`patrimônio mínimo = lote mínimo × perda por lote ÷ risco%`

Quanto maior o timeframe, mais longe fica o stop e maior é o patrimônio necessário. Estimativa com preços reais de agosto a novembro de 2026, lote mínimo de 0,01 e 1 lote = 1 BTC ou 100 onças:

| Preset | BTCUSD: metade dos sinais cabe com | XAUUSD: metade dos sinais cabe com |
|---|---|---|
| **Impulso_H4** | US$ 3.500 | não recomendado |
| Scalping_M5 | US$ 650 | US$ 1.750 |
| Scalping_M1 | US$ 1.250 | US$ 1.750 |
| Aggressive | US$ 700 | US$ 2.400 |
| Moderate | US$ 1.500 | US$ 5.300 |
| TrendFollowing | US$ 2.000 | US$ 7.400 |
| SmartGrid (1 nível) | US$ 3.100 | US$ 12.200 |
| Conservative | US$ 4.700 | US$ 17.000 |

Para o **grid completo**, conte com 2 a 3 vezes o valor do preset SmartGrid.

Em **conta cent** (1 lote vale 1/100, se a corretora oferecer o ativo), divida por 100: o SmartGrid no ouro cai de US$ 12.200 para cerca de US$ 122.

### Bancas pedidas na especificação, conta padrão
| Banca | Comportamento esperado |
|---|---|
| US$ 10, 25, 50, 100 e 200 | Não opera: bloqueia com `BLOCK_MIN_LOT_RISK` e mostra o valor necessário |
| US$ 500 | Alguns sinais de scalping no BTC; ouro quase sempre bloqueado |
| US$ 1.000 | BTC em Scalping_M5 e Aggressive; ouro parcial |
| US$ 5.000 | BTC em quase todos os presets; ouro até Moderate |
| US$ 10.000 | Quase tudo; SmartGrid e Conservative no ouro ainda bloqueiam parte dos sinais |

Nos testes com essas nove bancas não houve nenhum stop-out: o robô prefere não operar. Os valores mudam com o preço e a volatilidade; o número exato aparece em `*_decisoes.csv`.
