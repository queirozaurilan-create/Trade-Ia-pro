# Resultado do 2º parecer (robô intradiário)

Simulação em candles de 1 minuto da Binance (ouro: PAXG), com custos e swap estimados; não são ticks da Exness.
R = valor arriscado na operação. Nada aqui foi implementado no robô.

## 1. Regras propostas, como foram escritas (média em R, custo normal)

| Regra | Ativo | 2017-20 | 2021-jun/25 | jul/25-nov/26 | Acerto |
|---|---|---|---|---|---|
| Impulso M15, alvo 2R | BTC | -0,007 | -0,031 | -0,046 | 35-36% |
| Impulso M15, alvo 2R | ETH | -0,047 | -0,050 | -0,053 | 34-35% |
| Impulso M15, trailing 3 ATR | BTC | +0,038 | -0,003 | -0,032 | 30-31% |
| Impulso M15, trailing 3 ATR | ETH | -0,041 | -0,031 | -0,104 | 29-31% |
| Continuação M5, alvo 2R | BTC | -0,162 | -0,096 | -0,296 | 31-35% |
| Continuação M5, alvo 2R | ETH | -0,047 | -0,186 | -0,190 | 33-36% |
| Rompimento M15, alvo 2,5R | BTC | -0,103 | -0,095 | -0,063 | 27-30% |
| Rompimento M15, alvo 2,5R | ETH | -0,003 | -0,125 | -0,065 | 28-31% |
| Rompimento M15, alvo 2,5R | XAU | sem dados | -0,249 | -0,028 | 24-30% |

Contando saídas alternativas e ablações (retirada de um filtro por vez) foram 36 variantes. Nenhuma foi positiva em todos os períodos testados.
No ouro, o volume não foi usado como filtro.

## 2. Pontuação de qualidade

Sete componentes com pesos iguais, sobre o impulso M15: correlação com o resultado de 0,015 a 0,043. O terço de melhor nota foi melhor que o de pior nota em todos os períodos, mas ficou entre -0,03R e +0,05R. Estrutura de mercado e risco-retorno não entraram na nota.

## 3. Alternativa encontrada: Impulso em H1 com EMA 50 do H4, BTC + ETH

Mesma regra do H4 (corpo > 1,2 ATR, stop 2 ATR, trailing 3 ATR), só a favor da EMA 50 do H4.
Carteira de mar/2021 a nov/2026: 2.163 operações, cerca de 1 por dia, acerto 35,1%, Profit Factor 1,13, +0,067R (t = 1,95).

| Risco | Retorno total | Por ano | Queda máx. | Dias acima de 2% | Pior dia |
|---|---|---|---|---|---|
| 0,25% | +39,7% | +6,0% | 6,9% | 1,0% | -1,3% |
| 0,5% | +86,2% | +11,4% | 13,8% | 4,0% | -2,5% |
| 1,0% | +178,0% | +19,4% | 26,6% | 8,6% | -4,0% |

**Ressalvas.** A regra foi escolhida depois de ver estes mesmos dados. Em XRP e BNB, nunca usados antes, deu +0,050R (t = 1,83), abaixo do limite usual de 1,96, e com custo dobrado ficou perto de zero em quatro dos seis recortes. É hipótese para demo, não vantagem comprovada. A queda é medida só no fechamento das operações.

## 4. Bancas pequenas (H1 + EMA, BTC + ETH; lote mínimo suposto de 0,01 BTC e 0,1 ETH)

| Banca | Recusadas com risco 0,5% | Recusadas com risco 1% |
|---|---|---|
| US$ 50 | 100% | 100% |
| US$ 100 | 100% | 99% |
| US$ 200 | 99% | 89% |
| US$ 500 | 86% | 36% |
| US$ 1.000 | 49% | 7% |
| US$ 2.342 | 6% | 0% |

## 5. Não feito

Ticks reais da Exness, especificações reais de margem e lote do ETH, Monte Carlo e probabilidade de ruína, walk-forward, break-even, parciais e saídas por estrutura. As três regras propostas já perdem na forma básica.

Reproduzir: `pesquisa/7_intradiario.py`, `8_tempos_e_score.py`, `9_prova_e_carteira.py`.
