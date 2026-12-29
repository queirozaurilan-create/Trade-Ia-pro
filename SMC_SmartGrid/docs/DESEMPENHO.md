# Relatório de desempenho (V1.48)

Carteira dos cinco presets `Risco_025`, saldo inicial de US$ 2.342. **Simulador próprio com preços de minuto da Exness. Não é o Testador do MT5 nem conta demo.** Lucro passado não garante lucro futuro.

"Spread da época" usa o spread publicado em cada minuto. "Spread de hoje" aplica o atual ao passado: é o cenário otimista. Valores em dólar. O intervalo de 95% sorteia semanas inteiras. Estes dados já foram usados para escolher os presets, então **não** são confirmação fora da amostra.

**Leitura curta:** com o spread da época, o intervalo da carteira inclui prejuízo nos dois períodos, e os 10 melhores negócios respondem por todo o lucro líquido. Em oito moedas nunca usadas na escolha, os presets do ETH ficaram em +0,037R e +0,026R, sem se distinguir de zero (`colaboracao/revisoes/T018_claude_resultado.md`).

## 2023–nov/26, spread da época

`RESULT saldo=2701.20 ano=3.9% DDpatrimonio=6.9% violacoes=0 travaDD=nunca diasTravado=0/1362 riscoMax=0.90% posicoesPorGrafico=1`

| | **Carteira** | BTC Impulso H1 | BTC Pontuação H4 | ETH Impulso H1 | ETH Pontuação H4 | XAU Pontuação H4 |
|---|---:|---:|---:|---:|---:|---:|
| Operações | 895 | 180 | 68 | 450 | 192 | 5 |
| Por dia útil | 0.92 | 0.19 | 0.07 | 0.46 | 0.20 | 0.01 |
| Mediana por dia útil | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias sem entrada % | 57.92 | 88.37 | 95.47 | 68.83 | 86.11 | 99.49 |
| Dias 5+ % | 1.13 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias 10+ % | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Acerto % | 37.54 | 33.89 | 45.59 | 34.00 | 45.31 | 80.00 |
| Lucro bruto | 2513 | 554.19 | 197.66 | 1154 | 581.82 | 24.60 |
| Prejuízo bruto | -2153 | -422.03 | -157.11 | -1083 | -485.64 | -5.71 |
| Líquido | 359.20 | 132.16 | 40.55 | 71.42 | 96.18 | 18.89 |
| 95% do líquido | -161 a 950 | -86 a 376 | -62 a 159 | -239 a 394 | -92 a 300 | -11 a 62 |
| PF | 1.17 | 1.31 | 1.26 | 1.07 | 1.20 | 4.31 |
| Ganho médio | 7.48 | 9.09 | 6.38 | 7.54 | 6.69 | 6.15 |
| Perda média | -3.85 | -3.55 | -4.25 | -3.65 | -4.63 | -5.71 |
| Perdas seguidas | 19 | 9 | 7 | 14 | 8 | 1 |
| Horas em média | 14.46 | 11.95 | 14.04 | 14.86 | 16.09 | 11.57 |
| Dias com lucro / prejuízo | 188 / 338 | 55 / 106 | 19 / 29 | 143 / 257 | 56 / 92 | 4 / 1 |
| Custos | -295.40 | -60.81 | -22.30 | -148.88 | -59.80 | -3.61 |

Sharpe anual 0.66, Sortino 1.59 (resultado diário fechado). Fator de recuperação 2.57. Maior queda do saldo fechado 140; do patrimônio 6.9%.

Expectativa em R: BTC_Pontuacao_H4 +0.141; BTC_Impulso_H1 +0.165; ETH_Pontuacao_H4 +0.093; ETH_Impulso_H1 +0.017; XAU_Pontuacao_H4 +0.699.

Por ano: 2023 -61 · 2024 +130 · 2025 +142 · 2026 +148

Meses: 25 positivos, 18 negativos; melhor +77, pior -60. Os 10 melhores negócios somam 361 de 359 líquidos.

Calmar 0.57 (3.9% ao ano sobre 6.9% de queda). Expected Shortfall semanal de 5%: -1.32% (média das 9 piores semanas). **Sem os 5 melhores negócios: +145, PF 1.07**; os 5 somam 214. Maior perda única -7.

Monte Carlo de 12 meses, 20 mil sorteios de blocos de 4 semanas, saldo fechado: ano no prejuízo 23%; ano mediano +3.8%; 5% piores -4.4%; queda mediana 3.9%; queda de 10% ou mais 0.9%; de 20% ou mais 0.00%; de 30% ou mais 0.000%.

## 2023–nov/26, spread de hoje

`RESULT saldo=3164.97 ano=8.4% DDpatrimonio=7.3% violacoes=0 travaDD=nunca diasTravado=0/1362 riscoMax=0.98% posicoesPorGrafico=1`

| | **Carteira** | BTC Impulso H1 | BTC Pontuação H4 | ETH Impulso H1 | ETH Pontuação H4 | XAU Pontuação H4 |
|---|---:|---:|---:|---:|---:|---:|
| Operações | 1099 | 235 | 83 | 549 | 228 | 4 |
| Por dia útil | 1.13 | 0.24 | 0.09 | 0.56 | 0.23 | 0.00 |
| Mediana por dia útil | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias sem entrada % | 51.54 | 85.39 | 94.14 | 62.86 | 84.26 | 99.59 |
| Dias 5+ % | 1.95 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias 10+ % | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Acerto % | 39.95 | 35.32 | 46.99 | 36.07 | 50.88 | 75.00 |
| Lucro bruto | 3647 | 809.25 | 274.26 | 1722 | 826.70 | 14.38 |
| Prejuízo bruto | -2824 | -567.18 | -211.77 | -1466 | -573.67 | -5.71 |
| Líquido | 822.97 | 242.07 | 62.49 | 256.71 | 253.03 | 8.67 |
| 95% do líquido | 122 a 1570 | -23 a 525 | -68 a 204 | -140 a 672 | 17 a 516 | -11 a 31 |
| PF | 1.29 | 1.43 | 1.30 | 1.18 | 1.44 | 2.52 |
| Ganho médio | 8.31 | 9.75 | 7.03 | 8.70 | 7.13 | 4.79 |
| Perda média | -4.28 | -3.73 | -4.81 | -4.18 | -5.12 | -5.71 |
| Perdas seguidas | 20 | 11 | 6 | 13 | 7 | 1 |
| Horas em média | 14.54 | 12.46 | 14.13 | 15.19 | 15.39 | 7.28 |
| Dias com lucro / prejuízo | 233 / 377 | 74 / 133 | 25 / 36 | 186 / 302 | 72 / 96 | 3 / 1 |
| Custos | -235.60 | -42.11 | -10.88 | -133.51 | -47.70 | -1.40 |

Sharpe anual 1.19, Sortino 2.93 (resultado diário fechado). Fator de recuperação 4.09. Maior queda do saldo fechado 201; do patrimônio 7.3%.

Expectativa em R: BTC_Pontuacao_H4 +0.186; BTC_Impulso_H1 +0.195; ETH_Pontuacao_H4 +0.219; ETH_Impulso_H1 +0.098; XAU_Pontuacao_H4 +0.417.

Por ano: 2023 +57 · 2024 +241 · 2025 +295 · 2026 +230

Meses: 30 positivos, 15 negativos; melhor +148, pior -87. Os 10 melhores negócios somam 417 de 823 líquidos.

Calmar 1.15 (8.4% ao ano sobre 7.3% de queda). Expected Shortfall semanal de 5%: -1.44% (média das 9 piores semanas). **Sem os 5 melhores negócios: +569, PF 1.20**; os 5 somam 254. Maior perda única -8.

Monte Carlo de 12 meses, 20 mil sorteios de blocos de 4 semanas, saldo fechado: ano no prejuízo 11%; ano mediano +8.2%; 5% piores -2.5%; queda mediana 4.0%; queda de 10% ou mais 1.2%; de 20% ou mais 0.00%; de 30% ou mais 0.000%.

## 2018–22, spread da época

`RESULT saldo=2367.75 ano=0.2% DDpatrimonio=7.8% violacoes=0 travaDD=nunca diasTravado=0/1758 riscoMax=0.87% posicoesPorGrafico=1`

| | **Carteira** | BTC Impulso H1 | BTC Pontuação H4 | ETH Impulso H1 | ETH Pontuação H4 | XAU Pontuação H4 |
|---|---:|---:|---:|---:|---:|---:|
| Operações | 977 | 375 | 202 | 175 | 101 | 124 |
| Por dia útil | 0.78 | 0.30 | 0.16 | 0.14 | 0.08 | 0.10 |
| Mediana por dia útil | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias sem entrada % | 61.91 | 78.33 | 89.56 | 90.36 | 95.14 | 91.95 |
| Dias 5+ % | 1.12 | 0.00 | 0.08 | 0.00 | 0.00 | 0.00 |
| Dias 10+ % | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Acerto % | 37.67 | 32.00 | 42.08 | 38.29 | 39.60 | 45.16 |
| Lucro bruto | 2654 | 966.48 | 589.71 | 523.31 | 256.42 | 317.89 |
| Prejuízo bruto | -2628 | -1006 | -560.04 | -442.81 | -301.75 | -317.88 |
| Líquido | 25.75 | -39.10 | 29.67 | 80.50 | -45.33 | 0.01 |
| 95% do líquido | -456 a 517 | -305 a 230 | -158 a 218 | -118 a 293 | -167 a 82 | -122 a 131 |
| PF | 1.01 | 0.96 | 1.05 | 1.18 | 0.85 | 1.00 |
| Ganho médio | 7.21 | 8.05 | 6.94 | 7.81 | 6.41 | 5.68 |
| Perda média | -4.32 | -3.94 | -4.79 | -4.10 | -4.95 | -4.67 |
| Perdas seguidas | 21 | 16 | 9 | 7 | 6 | 10 |
| Horas em média | 17.96 | 17.86 | 17.49 | 18.84 | 15.00 | 20.21 |
| Dias com lucro / prejuízo | 214 / 379 | 114 / 231 | 58 / 98 | 63 / 97 | 26 / 48 | 42 / 54 |
| Custos | -473.06 | -181.90 | -97.67 | -78.01 | -43.05 | -72.43 |

Sharpe anual 0.07, Sortino 0.14 (resultado diário fechado). Fator de recuperação 0.15. Maior queda do saldo fechado 172; do patrimônio 7.8%.

Expectativa em R: BTC_Pontuacao_H4 +0.061; BTC_Impulso_H1 -0.013; ETH_Pontuacao_H4 -0.104; ETH_Impulso_H1 +0.109; XAU_Pontuacao_H4 +0.008.

Por ano: 2018 -5 · 2019 +41 · 2020 +10 · 2021 +116 · 2022 -136

Meses: 24 positivos, 29 negativos; melhor +95, pior -53. Os 10 melhores negócios somam 308 de 26 líquidos.

Calmar 0.03 (0.2% ao ano sobre 7.8% de queda). Expected Shortfall semanal de 5%: -1.16% (média das 12 piores semanas). **Sem os 5 melhores negócios: -145, PF 0.94**; os 5 somam 171. Maior perda única -7.

Monte Carlo de 12 meses, 20 mil sorteios de blocos de 4 semanas, saldo fechado: ano no prejuízo 49%; ano mediano +0.1%; 5% piores -6.5%; queda mediana 4.0%; queda de 10% ou mais 1.4%; de 20% ou mais 0.00%; de 30% ou mais 0.000%.

## 2018–22, spread de hoje

`RESULT saldo=4648.55 ano=15.3% DDpatrimonio=9.0% violacoes=0 travaDD=nunca diasTravado=0/1758 riscoMax=1.21% posicoesPorGrafico=1`

| | **Carteira** | BTC Impulso H1 | BTC Pontuação H4 | ETH Impulso H1 | ETH Pontuação H4 | XAU Pontuação H4 |
|---|---:|---:|---:|---:|---:|---:|
| Operações | 2710 | 754 | 395 | 788 | 485 | 288 |
| Por dia útil | 2.16 | 0.60 | 0.31 | 0.63 | 0.39 | 0.23 |
| Mediana por dia útil | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Dias sem entrada % | 25.66 | 58.09 | 80.80 | 56.65 | 78.73 | 82.31 |
| Dias 5+ % | 5.98 | 0.00 | 0.08 | 0.00 | 0.00 | 0.08 |
| Dias 10+ % | 0.32 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Acerto % | 40.81 | 36.21 | 46.08 | 37.56 | 45.98 | 45.83 |
| Lucro bruto | 13942 | 4145 | 2112 | 4100 | 2318 | 1266 |
| Prejuízo bruto | -11635 | -3198 | -1721 | -3322 | -2210 | -1183 |
| Líquido | 2307 | 946.34 | 390.51 | 778.13 | 108.11 | 83.46 |
| 95% do líquido | 541 a 4013 | 180 a 1722 | -76 a 850 | 19 a 1510 | -377 a 616 | -249 a 425 |
| PF | 1.20 | 1.30 | 1.23 | 1.23 | 1.05 | 1.07 |
| Ganho médio | 12.61 | 15.18 | 11.60 | 13.85 | 10.40 | 9.59 |
| Perda média | -7.25 | -6.65 | -8.08 | -6.75 | -8.44 | -7.58 |
| Perdas seguidas | 22 | 12 | 8 | 12 | 8 | 11 |
| Horas em média | 18.03 | 18.29 | 17.02 | 18.64 | 14.92 | 22.33 |
| Dias com lucro / prejuízo | 444 / 744 | 255 / 439 | 118 / 171 | 282 / 439 | 132 / 211 | 92 / 131 |
| Custos | -668.32 | -138.74 | -60.02 | -201.44 | -99.48 | -168.64 |

Sharpe anual 1.43, Sortino 3.55 (resultado diário fechado). Fator de recuperação 6.73. Maior queda do saldo fechado 343; do patrimônio 9.0%.

Expectativa em R: BTC_Pontuacao_H4 +0.136; BTC_Impulso_H1 +0.169; ETH_Pontuacao_H4 +0.047; ETH_Impulso_H1 +0.130; XAU_Pontuacao_H4 +0.041.

Por ano: 2018 +708 · 2019 +732 · 2020 +756 · 2021 +250 · 2022 -139

Meses: 37 positivos, 21 negativos; melhor +233, pior -166. Os 10 melhores negócios somam 751 de 2307 líquidos.

Calmar 1.70 (15.3% ao ano sobre 9.0% de queda). Expected Shortfall semanal de 5%: -1.92% (média das 12 piores semanas). **Sem os 5 melhores negócios: +1869, PF 1.16**; os 5 somam 437. Maior perda única -12.

Monte Carlo de 12 meses, 20 mil sorteios de blocos de 4 semanas, saldo fechado: ano no prejuízo 6%; ano mediano +15.1%; 5% piores -0.7%; queda mediana 4.8%; queda de 10% ou mais 4.1%; de 20% ou mais 0.00%; de 30% ou mais 0.000%.
