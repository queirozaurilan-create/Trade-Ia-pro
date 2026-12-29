# Estratégias e definições SMC

Toda a análise usa **somente candles fechados**. Um swing só existe depois de N candles à direita, e um evento gravado nunca muda.

## Conceitos
| Conceito | Regra usada |
|---|---|
| Swing | Extremo maior que os N candles de cada lado (5 externo, 2 interno) |
| BOS | Fechamento além do último swing, com folga de 0,10 ATR, na direção da estrutura |
| CHoCH | O mesmo rompimento, contra a direção da estrutura |
| FVG | Vazio entre o 1º e o 3º candle, de pelo menos 0,20 ATR; expira, enfraquece a cada toque e morre se atravessado |
| Order Block | Último candle contrário antes de um deslocamento de 1,2 ATR que rompe a estrutura |
| Varredura | Pavio além de topo/fundo, igualdade, extremo do dia ou da sessão, com fechamento de volta |
| Premium/Discount | Posição do preço na faixa estrutural: compra na metade de baixo, venda na de cima |

Os nomes H1 e M15 abaixo valem para a entrada em M5. Nos presets com timeframes maiores, leia "tendência" e "confirmação".

Zona que gerou prejuízo não é reutilizada na mesma direção.

## Tendência e regime
Cinco votos: preço × EMA200, EMA20 × EMA50, inclinação da EMA50, DI+ × DI− e estrutura. Três ou mais votos definem a direção em H1 e M15.

| Regime | Condição (M15) | Estratégias |
|---|---|---|
| Tendência | ADX ≥ 25 e direção definida | A, B, C (a favor), D |
| Lateral | ADX < 20 | C, E, A |
| Alta volatilidade | ATR ≥ 1,8× a média | Só A e E, com metade do risco |
| Baixa volatilidade | ATR ≤ 0,55× a média | Só D |
| Transição | Demais casos | Todas, com nota menor |

A mudança de regime precisa de 2 candles, exceto alta volatilidade, que vale na hora.

## As seis estratégias
**F. Impulso (padrão, BTC em H4)** — candle fechado com corpo acima de 1,2 ATR; entra na direção dele. Stop de 2 ATR e trailing de 3 ATR a partir do pico, sem alvo, parcial ou break-even. Não usa score, zonas nem regime; as travas de risco, o filtro de notícias e o de spread continuam valendo. É a única com vantagem em dados intocados.

**G. Pontuação técnica (experimental, H4, desligada)** — nota de −12 a +12 por médias, Bollinger, RSI, VWAP e volume, no candle fechado. Entra com força mínima 12. Stop de 0,5 a 1 ATR e alvo fixos, sem parcial, break-even ou trailing. Resultados em [PONTUACAO_RESULTADO.md](PONTUACAO_RESULTADO.md).

As cinco abaixo vêm **desligadas**, por não terem mostrado vantagem ([PARECER_RESPOSTA.md](PARECER_RESPOSTA.md)).

**A. SMC Scalping** — retorno a FVG ou Order Block com estrutura a favor e candle de confirmação. Stop além da zona.

**B. Trend Following** — H1 a favor e M15 não contrário; recuo à faixa EMA20/50 ou zona e fechamento de volta. Não persegue preço esticado mais de 1,5 ATR. Aceita pirâmide.

**C. Smart Grid** — borda de faixa lateral ou recuo com zona e espaço. O stop global fica além do extremo estrutural do M15, no máximo 4 ATR. **Nunca abre contra a tendência H1.** Novo nível exige preço, confirmação, score e regime compatível; candle em queda livre bloqueia a expansão.

**D. Breakout** — 20 candles em até 5 ATR de altura e rompimento por fechamento com corpo real. Reteste opcional.

**E. Liquidity Reversal** — varredura, recuperação do nível e rompimento interno a favor.

Quando mais de uma serve, vence a maior nota; diferença menor que 5 pontos é decidida pela prioridade do regime. Com o refinamento ligado, a entrada ainda espera confirmação em M1 por até 5 candles.

## Score
Os pesos da especificação foram mantidos: alinhamento 20, estrutura 15, FVG 10, Order Block 10, varredura 15, candle 10, regime 10, volume 5, premium 5.

**Diferença em relação ao texto original:** cada estratégia tem componentes obrigatórios, que somam 100, e outros que entram como bônus. Exemplo: exigir varredura num pullback de tendência derrubaria a nota de um bom sinal sem motivo. Para a tabela literal, em que tudo soma para todos, use `InpStrictScore=true`; ela reduz bastante a quantidade de entradas.

## Saídas (estratégias A a E)
Parcial de 30% em 1R e 30% em 1,6R, break-even em 1R, trailing por ATR a partir de 1,2R e o restante segue sem alvo. Também encerra por CHoCH contrário, regime contrário, salto de volatilidade, tempo máximo, fim de semana (ouro) e travas de risco. Parcial menor que o lote mínimo é ignorada e registrada.
