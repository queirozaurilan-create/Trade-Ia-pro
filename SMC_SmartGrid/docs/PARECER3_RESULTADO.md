# Resultado do 3º parecer (10 a 20 operações por dia)

BTC e ETH, preços de 1 minuto da Binance com volume agressor de compra e venda, 2021 a nov/2026. Custo estimado de ida e volta: 0,03% no BTC e 0,05% no ETH; swap não incluído. Não são ticks da Exness. Nada foi implementado no robô.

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

Reproduzir: `pesquisa/10_fluxo_e_modelo.py` e `pesquisa/11_banca100.py` (requer lightgbm).
