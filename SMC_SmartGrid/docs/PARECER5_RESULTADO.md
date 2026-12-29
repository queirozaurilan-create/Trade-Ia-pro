# Quinto parecer: por que a estratégia G perde nos tempos curtos

A versão original e a referência G em H4 não foram alteradas. O robô continua na V1.20.

## Resposta curta

1. **O principal problema é o custo, porque a direção do sinal é fraca.** No M5, o preço avança em média 0,03 ATR a favor em 12 velas, e o spread custa 0,36 ATR. No M1, o sinal nem acerta a direção.
2. **O stop curto piora, mas alargar não salva.** O M5 vai de −0,55R (0,5 ATR) para −0,10R (3 ATR). A perda encolhe porque o spread pesa menos, não porque o sinal melhora.
3. **De 10 a 20 operações por dia: nada passou.** De 2.746 combinações com 10 a 25 por dia de M1 a H1, 3 ficaram levemente positivas no primeiro período e **nenhuma nos dois**.
4. **O melhor achado em tempo curto:** M15, entrada após pullback, com H1 e H4 alinhados e spread abaixo de 10% do ATR. Rendeu **+0,14R** na média de 49 saídas, com **0,7 operação por dia** nos três ativos juntos. É candidata a demo, com ressalvas sérias (seção 4).

## Como foi testado

Preços bid e ask da Exness, por minuto, a partir dos ticks, de janeiro de 2023 a novembro de 2026, com spread e swap. Foram **52.224 combinações** de tempo, sinal, entrada, stop, alvo, confirmação e filtro. A escolha usou só o período 1 (2023 a junho de 2025) e a conferência, o período 2 (julho de 2025 em diante). O período 2 já apareceu em estudos anteriores, então a prova mais limpa são os 5 ativos de fora e os anos antes de 2023. Se o stop e o alvo caem no mesmo minuto, vale o stop. Ordem limite só conta se o preço atravessar o nível.

Resultados em R, o valor arriscado na operação. R menor com stop maior já considera o lote ajustado ao risco.

## 1. A qualidade do sinal, sem stop nem alvo

Avanço médio a favor 12 velas depois, em ATR do próprio tempo, medido no preço médio:

| Tempo | Força 6 (original) | Força 12 | Força 12 com H1 e H4 alinhados | Custo do spread* |
|---|---|---|---|---|
| M1 | −0,014 | +0,009 | +0,116 | 0,89 |
| M5 | +0,028 | +0,038 | +0,175 | 0,36 |
| M15 | +0,026 | +0,153 | +0,212 | 0,19 |
| H1 | +0,064 | +0,283 | +0,428 | 0,09 |
| H4 | +0,140 | +0,554 | +0,599 | 0,04 |

*Média nas entradas da força 6. Nos sinais mais seletivos é um pouco menor (M1 0,56; M5 0,24; M15 0,13).

A direção tem qualidade nos tempos maiores. Nos menores ela existe, mas é menor que o spread. O spread caiu muito desde julho de 2025 (BTC no M5: de 0,38 para 0,14 ATR), e nem assim o original ficou positivo.

## 2. Os 18 pontos

| # | Ponto | Resultado |
|---|---|---|
| 1 | Stop de 0,5 a 3 ATR | Maior perde menos: M5 de −0,55R a −0,10R, M15 de −0,37R a −0,04R. Só isso não torna M1, M5 nem M15 positivos |
| 2 | Estrutural sem teto | O melhor stop: M5 −0,07R, M15 −0,01R, M30 +0,02R (médias dos alvos). Precisa de alvo de 2R ou 3R e faz menos operações |
| 3 | Alvos de 1R a 3R | Pouca diferença. 3R é melhor com stop largo |
| 4 | Alvos em Fibonacci | Iguais aos demais no original |
| 5 | Retração e OTE | OTE a mercado em M15: −0,20R, pior que sem ela (−0,07R) |
| 6 | M1 e M5 com H1 e H4 | Ajuda, mas não basta: M1 de −0,54R para −0,43R, M5 de −0,26R para −0,17R |
| 7 | Reentrada após pullback | Sozinha perde (M15 −0,03R). Com H1, H4 e filtro de spread, é o melhor achado |
| 8 | Notas duplicadas | Confirmado. Ver seção 3 |
| 9 | Nota ponderada | Pesos refeitos a cada trimestre só com o passado. Previsão muito fraca (correlação de 0,00 a 0,02 em M5 e M15). A 3, 6 ou 12 sinais por dia por ativo, nenhuma saída do M5 ficou positiva nos dois períodos |
| 10 | Compra e venda separadas | Modelos separados não melhoraram. De 2023 a jun/25 a venda foi pior, por causa da alta do mercado; depois a diferença diminuiu |
| 11 | Configuração por ativo | As 20 melhores do BTC caíram de +0,047R para +0,006R fora da amostra. No ETH quase nada ficou positivo. Ouro foi o melhor: +0,076R para +0,061R |
| 12 | Filtro de spread | **O filtro que mais ajudou.** Spread até 10% do ATR: M5 de −0,20R para +0,02R, M15 de −0,07R para +0,04R (média de todos os sinais e saídas). Corta a maior parte das entradas |
| 13 | Volatilidade mínima | Ajuda menos: ATR 1,5 vez acima da média leva o M15 de −0,07R para +0,03R |
| 14 | Stops prematuros | Reais, mas não são a causa. No M15, 18% das estopadas depois foram ao alvo antes de perder mais 1 ATR. Entradas sorteadas dão 12% |
| 15 | MFE e MAE | No M15 original, o preço anda em mediana 2,9 ATR a favor e 3,2 contra em 48 velas. No sorteio, 2,8 e 3,1. Quase não há vantagem |
| 16 | Ordens limitadas | Não melhoraram no M15 nem acima; no M1 e no M5 o ganho foi pequeno e seguem negativas. A ordem pega os recuos que continuam contra e perde os sinais que arrancam |
| 17 | Contratos e lote mínimo | Página da Exness: BTCUSD 1 BTC e 0,01 lote; ETHUSD 1 ETH e 0,1 lote; XAUUSD 100 onças e 0,01 lote. É o que os testes usaram. Falta conferir na conta, incluindo stop mínimo e margem |
| 18 | Strategy Tester | **Não executado.** Exige o MT5 conectado à conta. Roteiro na seção 6 |

## 3. A nota conta a mesma coisa várias vezes

- **Preço x SMA 20 e preço x média de Bollinger são o mesmo cálculo** (correlação 1,00). A média da Bollinger de 20 períodos é a SMA 20, então o item vale 2 pontos sem avisar.
- RSI 55/45 repete o preço x SMA 20 (0,77) e a VWAP (0,72). RSI subindo repete o candle com SMA 9 (0,81).
- Os 10 itens equivalem a cerca de **3,5 informações independentes**.
- De M15 para cima, o alinhamento das médias está entre os itens que mais contribuem. No M1 quase todos apontam para o lado errado.

## 4. A candidata do M15

Regra: médias alinhadas no M15, H1 e H4; o preço toca a SMA 20 e fecha de volta a favor; spread abaixo de 10% do ATR.

| Prova | Média de 49 saídas | Saídas positivas |
|---|---|---|
| BTC, ETH e ouro, 2023 a 2026 | **+0,144R** | 47 de 49 |
| 2023 / 2024 / 2025 / 2026 | +0,03 / +0,20 / +0,09 / +0,19 | |
| BTC / ETH / ouro | +0,18 / +0,10 / +0,13 | |
| BTC e ETH de 2017 a 2020 | +0,14 / +0,17 | 46 e 48 de 49 |
| **BTC, ETH e PAXG de 2021 a 2022** | **−0,08 / −0,03 / −0,10** | 4, 18 e 11 de 49 |
| **5 outros ativos** | **−0,07R** | 0 de 49 |

Comparação com a referência, risco de 0,5% por operação, BTC, ETH e ouro juntos:

| | Operações por dia | Média | Fator de lucro | Ao ano | Maior queda |
|---|---|---|---|---|---|
| **G H4 (referência)** | 0,7 | +0,148R | 1,29 | +19% | 12% |
| M15, stop 1 ATR, alvo TP2 | 0,8 | +0,199R | 1,30 | +32% | 12% |
| M15, stop 2 ATR, alvo TP2 | 0,6 | +0,151R | 1,30 | +18% | 8% |
| M15, stop 2 ATR, alvo 3R | 0,4 | +0,206R | 1,29 | +17% | 11% |
| G H4 + M15 (2 ATR, 3R) | 1,1 | +0,171R | 1,29 | +39% | 18% |

**Por que não é prova:** saiu de 52 mil combinações. Perdeu nos 5 ativos de fora e em 2021 e 2022, igual à G H4. As duas ganham quando BTC, ETH e ouro têm tendência forte (correlação semanal de 0,36 a 0,53). Ela pode complementar a H4, não substituir.

## 5. As metas

- **10 a 20 por dia:** a melhor combinação nessa frequência ainda perde 0,009R por operação no total.
- **2% ao dia:** a referência e a candidata somadas, com risco de 1%, dão cerca de 0,17% ao dia em média, com queda de 34%. Chegaram a 2% em 11% dos dias.
- Subir o risco para alcançar a meta aumenta a queda na mesma proporção e foi vetado no pedido.

## 6. Strategy Tester: roteiro

1. MT5 conectado na conta demo, `Ctrl+R`, robô `SMC_SmartGrid_Sniper`.
2. Símbolo ETHUSDm, período H4, datas de 01/01/2025 a hoje.
3. Modelagem: **Cada tick baseado em ticks reais**. Depósito 2342, alavancagem da conta.
4. Aba Parâmetros, botão direito, Carregar, `ETH_Pontuacao_H4.set`. Iniciar.
5. Repetir em BTCUSDm. Salvar a aba Backtest como relatório e enviar.

Nos mesmos anos, meu simulador deu resultado positivo no ETH a partir de fevereiro de 2025. Se o MT5 divergir muito, vale o MT5.

## 7. Conclusão

O sinal é bom em H4, fraco em M15 e inútil em M1. Nenhum ajuste de stop, alvo, entrada ou peso muda isso. O caminho com base estatística é operar **menos e melhor**: manter a G H4 e, se aprovado, testar a candidata M15 em demo ao lado dela.

Scripts: `pesquisa/25` a `30`.
