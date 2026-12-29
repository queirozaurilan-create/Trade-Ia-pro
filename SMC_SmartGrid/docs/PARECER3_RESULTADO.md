# Resultado do 3º parecer (10 a 20 operações por dia)

BTC e ETH, preços de 1 minuto da Binance com volume agressor de compra e venda, 2021 a nov/2026. Custo estimado de ida e volta: 0,03% no BTC e 0,05% no ETH; swap não incluído. As seções 1 a 3 usam esses custos estimados; **a seção 5 refaz tudo com os ticks reais da Exness e é a que vale para a decisão**. Nada foi implementado no robô.

## 1. Ideias novas, isoladas
Fluxo de ordens, absorção, reversão após choque, choque com volume, pullback rápido, reversão à VWAP e ETH seguindo o BTC, em M1, M5 e M15 (78 testes).
- Em M1, o ganho bruto por operação ficou entre -0,009% e +0,028%, em qualquer período: sempre abaixo do custo.
- Só 2 dos 78 passaram do custo nos três períodos, ambos no ETH M15 com saída em 4 horas: choque com volume (0,8 operação por dia) e ETH seguindo BTC (0,1 a 0,2 por dia). Nenhum teve significância estatística em período algum (t até 1,6), e com 78 testes esse número é compatível com acaso.

## 2. Modelo probabilístico
LightGBM com fluxo, tendência, volatilidade, volume, horário e BTC como referência. A cada semestre foi treinado só com o passado e medido no semestre seguinte (2023 a nov/2026).

| Configuração | Op./dia | Acerto | Bruto | Líquido | PF |
|---|---|---|---|---|---|
| M15, alvo = stop | 14,8 | 51% | +0,033R | -0,026R | 0,95 |
| M15, alvo = stop | 5,0 | 52% | +0,061R | +0,008R | 1,02 |
| M15, alvo = stop | 2,0 | 53% | +0,082R | +0,032R (t 1,8) | 1,07 |
| M5, alvo = stop | 15,0 | 51% | +0,037R | -0,027R | 0,94 |
| M5, alvo = 2x stop | 14,9 | 38% | +0,036R | -0,046R | 0,93 |

Existe um sinal, mas pequeno. A 15 operações por dia, só empataria se o custo fosse cerca de 56% do suposto. Em 2026, as versões com alvo = stop perderam em todas as frequências.

## 3. Banca de US$ 100, risco de 1%, modelo M15 a ~15 por dia

| Janela até nov/2026 | Lote livre (teórico) | Lote mínimo suposto | Recusadas |
|---|---|---|---|
| 30 dias | US$ 138,1 | US$ 100,9 | 99% |
| 60 dias | US$ 143,5 | US$ 100,7 | 98% |
| 90 dias | US$ 103,5 | US$ 100,7 | 98% |
| 180 dias | US$ 35,2 | US$ 85,0 | 96% |
| 365 dias | US$ 11,5 | US$ 79,9 | 98% |

Em 365 dias com lote livre: 43% de dias positivos, 56% negativos, 27% acima de 2%, pior dia -13,9%, queda máxima de 93%.

## 4. A meta de 2% ao dia
Com 15 operações por dia e 1% de risco, exige +0,133R líquido por operação. O melhor resultado bruto nessa frequência foi +0,037R, antes dos custos. Composta por um ano, a meta transformaria US$ 100 em cerca de US$ 137 mil.

## 5. Reteste com ticks reais da Exness (BTCUSDm e ETHUSDm, 2023 a nov/2026)

Ticks públicos resumidos por minuto (compra e venda máxima e mínima, spread médio). Compra entra no ask e sai no bid; venda, o inverso. Se stop e alvo cabem no mesmo minuto, conta o stop.

**Spread médio:** BTC caiu de 0,089% (início de 2023) para 0,009% (out-nov/2026, cerca de US$ 6,7). ETH caiu de 0,134% para 0,047%.

| Modelo probabilístico (só dados que o MT5 tem), 2024 a nov/2026 | Op./dia | Acerto | Líquido | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| M15, alvo = stop | 15,6 | 48% | -0,043R | -0,079 | -0,023 | -0,028 |
| M15, alvo = stop | 11,0 | 49% | -0,024R | -0,061 | -0,004 | -0,007 |
| M15, alvo = stop | 5,9 | 49% | -0,012R | -0,047 | +0,010 | +0,007 |
| M15, alvo = stop | 2,5 | 52% | +0,025R (t 1,3) | -0,011 | +0,055 | +0,037 |
| M5, alvo = stop | 17,2 | 48% | -0,050R | -0,084 | -0,027 | -0,041 |

Nas seis configurações testadas, todas as frequências de 10 ou mais operações por dia perderam. Com fluxo da Binance no sinal, o resultado não melhorou.

| Regra | Ativo | Op./dia | Acerto | Líquido | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Impulso H4 (robô atual) | BTC | 0,20 | 36% | +0,108R (t 1,1) | +0,201 | +0,304 | -0,004 | -0,044 |
| Impulso H4 | ETH | 0,20 | 34% | +0,150R (t 1,5) | +0,060 | +0,228 | +0,235 | +0,070 |
| Impulso H1 + EMA 50 do H4 | BTC | 0,51 | 35% | +0,096R (t 1,6) | +0,040 | +0,135 | +0,023 | +0,206 |
| Impulso H1 + EMA 50 do H4 | ETH | 0,52 | 33% | +0,072R (t 1,2) | -0,058 | +0,133 | +0,116 | +0,106 |
| Impulso M15, alvo 2R (2º parecer) | BTC | 2,03 | 32% | -0,038R | -0,158 | +0,005 | -0,061 | +0,062 |
| Continuação M5 (2º parecer) | BTC | 0,66 | 30% | -0,088R | -0,040 | -0,076 | -0,002 | -0,233 |

Nenhuma das regras positivas atinge sozinha o limite usual de significância (t de 1,96). Swap estimado em 0,02% ao dia.

**Banca de US$ 100, risco de 1%, modelo M15 a ~15 por dia:**

| Janela até nov/2026 | Lote livre (teórico) | Queda máx. | Lote mínimo suposto | Recusadas |
|---|---|---|---|---|
| 30 dias | US$ 245,2 | 13% | US$ 108,2 | 95% |
| 60 dias | US$ 272,7 | 24% | US$ 108,6 | 96% |
| 90 dias | US$ 198,0 | 40% | US$ 94,3 | 96% |
| 180 dias | US$ 43,3 | 87% | US$ 81,2 | 96% |
| 365 dias | US$ 13,6 | 96% | US$ 81,6 | 97% |

O mesmo robô mais que dobra a banca em 30 dias e perde 86% em 365. Backtest curto não serve para decidir.

**Não feito:** simulação tick a tick dentro do minuto, margem e lote mínimo confirmados na corretora, Monte Carlo, M1 e XAUUSD com ticks da Exness.

Reproduzir: `pesquisa/10` a `14` (requer lightgbm).
