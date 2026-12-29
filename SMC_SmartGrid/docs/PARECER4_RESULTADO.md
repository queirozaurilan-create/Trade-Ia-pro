# Resultado do 4º parecer (regimes) e do pedido de Fibonacci/OTE

Ticks públicos da Exness resumidos por minuto, bid e ask reais, 2023 a nov/2026. Nada foi implementado no robô. R = valor arriscado na operação.

# Parte 1: regimes

**1. O que havia nos 30 e 60 dias bons (modelo a ~15 operações por dia).** Foi a melhor janela de 30 dias de todo o período testado (+77R; a média das janelas foi -23R). Sorteando blocos dos próprios resultados, uma janela igual ou melhor aparece em 3% dos sorteios, e em 29% se a média do modelo fosse zero. Condições nos 30 dias: spread baixo (-0,84 desvio), ADX H4 alto (+0,74), mais ticks (+0,58) e queda acumulada de 20 dias (-1,38). Volatilidade e ATR perto do normal.

**2. Períodos bons x ruins.** Foram 17 medidas: ADX, ATR, volatilidade, volume, spread, direção, autocorrelação, fluxo e liquidez. Conhecidas na virada do dia, nenhuma teve relação com o resultado do dia que passasse do ruído nos dois períodos (2024-jun/25 e jul/25-nov/26). A mais forte foi spread mais baixo: -0,021 e -0,120 (ruído: ±0,085).

**3. Classificador de regime** (treinado só com o passado, refeito todo mês, medido de out/2024 a nov/2026):

| Modelo a ~15/dia | Dias operados | Líquido por operação |
|---|---|---|
| Sem filtro | 100% | -0,040R |
| Regressão | 0% (nunca previu ganho) | sem operações |
| Floresta | 6% | -0,047R |
| Só se os últimos 30 dias foram positivos | 24% | -0,009R |

Correlação entre previsto e real: +0,010 e -0,042. **Os períodos bons não puderam ser identificados antes.**

**4. Alternância tendência / lateral / expansão** (M15, 6 regimes de ADX H1 e volatilidade, escolha com os 12 meses anteriores): -0,044R por operação; com exigência estatística, +0,022R (t 0,3) a 0,45 por dia. Das 18 células, só 2 foram positivas.

**5. Deterioração.** O ganho bruto é pequeno em todos os semestres (-0,002R a +0,052R) e o spread foi maior que ele em todos. O problema é vantagem insuficiente, não uma quebra recente.

**6. Saídas e proteção diária.** Oito saídas (stops de 2 a 4 ATR, alvos, trailing, tempo): a ~15 sinais por dia, todas negativas (-0,015R a -0,046R). A ~5 por dia, entre -0,016R e +0,015R, sem significância. Parar o dia em +2%, +3% ou após devolver metade do lucro não tornou nenhuma versão positiva; parar em +2% piorou.

**7. Recalibração mensal**, com 12 ou 24 meses de treino: -0,035R e -0,041R a ~15/dia, contra -0,046R na semestral. Continua negativa.

**8. Outros ativos.** Nasdaq, Dow, S&P, DAX, ouro e petróleo têm custo relativo bem menor que o ETH. SOL, XRP, BNB e LTC são caros demais (spread acima de 50% do stop de M15). Modelo a ~10 operações por dia ou mais: negativo em todas as configurações (-0,025R a -0,066R).

**9. Especificações da Exness.** Lote mínimo, contrato e margem **não foram confirmados**: o site não mostrou as tabelas. As páginas da Exness citam margem fixa de 0,25% (1:400) para US30, US500 e USTEC. Confirmar no MT5: botão direito no símbolo, Especificação.

**10. Janelas múltiplas**, 2024 a nov/2026, risco 1%, início a cada 7 dias (% de janelas positivas / mediana / pior):

| Estratégia | 30 dias | 60 dias | 90 dias | 180 dias | 365 dias |
|---|---|---|---|---|---|
| Modelo ~15/dia | 16% / -22% / -66% | 9% / -44% / -82% | 10% / -58% / -85% | 0% / -80% / -95% | 0% / -95% / -99% |
| Modelo ~5/dia | 40% / -4% / -35% | 33% / -7% / -45% | 29% / -12% / -60% | 20% / -26% / -60% | 6% / -42% / -72% |
| Modelo ~2/dia | 56% / +2% / -18% | 57% / +3% / -27% | 64% / +4% / -31% | 62% / +11% / -29% | 62% / +20% / -30% |
| Impulso H1 + EMA, BTC+ETH | 57% / +2% / -12% | 71% / +5% / -19% | 79% / +7% / -12% | 92% / +18% / -7% | 100% / +36% / +3% |
| Impulso H4 BTC (robô atual) | 46% / 0% / -8% | 60% / +2% / -11% | 59% / +1% / -9% | 63% / +3% / -15% | 69% / +5% / -14% |

As janelas se sobrepõem e não são independentes.

**Impulso H1 + EMA, BTC+ETH**, 2024 a nov/2026: ~1 operação por dia; com 0,5% de risco, +27%, +11% e +26% por ano, queda máxima de 11%; com 1%, +57%, +20% e +53%, queda de 22%. Média de 0,10% ao dia com risco de 1%. **Ressalva importante:** a mesma regra, sem ajuste, nos 6 ativos novos juntos deu -0,008R (t -0,3): ouro, Dow e Nasdaq positivos; S&P, DAX e petróleo negativos. A vantagem não se generaliza e pode ser só do período ou das criptos.

# Parte 2: Fibonacci e OTE

**Situação do código:** o robô já tem swings confirmados, BOS, CHoCH, FVG, Order Block, varredura e Premium/Discount. **Não tem** retração, extensão nem OTE de Fibonacci.

**Teste:** perna entre topo e fundo confirmados (5 velas de cada lado, mínimo 2 ATR); entrada quando a vela toca o nível e fecha de volta; stop além da origem da perna; 8 ativos. Verificação de repaint: 0 sinais mudaram ao esconder o futuro (BTC M1 e M15).

**1. Níveis de Fibonacci x níveis comuns** (média líquida):

| | M1 | M5 | M15 | M30 | H1 | H4 |
|---|---|---|---|---|---|---|
| Fibonacci (38,2 / 50 / 61,8 / 70,5 / 78,6) | -0,414 | -0,191 | -0,119 | -0,094 | -0,093 | -0,099 |
| Comuns (25 / 44 / 56 / 66 / 74,5 / 85) | -0,415 | -0,194 | -0,120 | -0,092 | -0,091 | -0,104 |

Não há diferença. De M5 a H4 o resultado já é negativo antes dos custos.

**2. Extensões como alvo** (100%, 127,2%, 161,8%, 200%, 261,8%) e trailing: todas negativas em todos os tempos; o trailing foi o menos ruim (-0,051R em H1).

**3. Confluências** (OTE 70,5%, alvo 161,8%): BOS, CHoCH, varredura, FVG, Order Block e tempo maior. BOS e CHoCH melhoraram um pouco de M1 a M30, sem ficar positivos. Os poucos casos positivos, em M30, H1 e H4, têm t de no máximo 1,3 e no máximo 0,03 operação por dia por ativo.

**4. Validação independente:** 6.101 combinações, escolhidas em 2023-jun/25 e medidas em jul/25-nov/26. As 50 melhores passaram de +0,145R para **-0,039R**. Entre as 552 com 10 a 25 operações por dia, **nenhuma** foi positiva nos dois períodos.

**5. Fibonacci como pontuação no modelo:**

| | ~15/dia sem | ~15/dia com | ~10/dia sem | ~10/dia com |
|---|---|---|---|---|
| BTC+ETH M15 | -0,046R | -0,042R | -0,026R | -0,030R |
| BTC+ETH M5 | -0,047R | -0,043R | -0,039R | -0,030R |
| Ouro+petróleo M5 | -0,034R | -0,043R | -0,032R | -0,025R |

Diferenças dentro do ruído.

**6. Esperar a retração da vela de impulso** (em vez de entrar direto): em BTC+ETH H4, a retração de 38,2% subiu de +0,129R para +0,175R por sinal; em H1, a de 50% ficou em +0,087R contra +0,084R. Todos os outros níveis tiveram ganho menor por sinal em H1, e nos outros ativos o resultado seguiu perto de zero ou negativo. Não justifica mudança.

# Limites encontrados
- 10 a 20 operações por dia: nenhuma configuração testada ficou positiva.
- Melhor resultado consistente: ~1 operação por dia, cerca de 0,05% a 0,10% ao dia, não 2%.
- Acerto de 55% a 70% só apareceu com alvo menor que o stop, e perdeu dinheiro.

**Não feito:** simulação tick a tick dentro do minuto, slippage real, margem, Fibonacci com outros tamanhos de swing (só 5 velas), conta demo.

Reproduzir: `pesquisa/12` a `20`.
