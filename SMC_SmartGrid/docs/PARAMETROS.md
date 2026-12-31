# Parâmetros

Gerado de `Inputs.mqh` por `tools/gerar_presets.py`. As cores não entram nos presets.

> **Perfil manda.** Com `InpTradingProfile` diferente de Personalizado, os parâmetros marcados com † são ignorados e valem os da tabela de perfis:

| Perfil | Score | Risco/operação | Risco/cesta | Risco aberto | Perda dia | Perda semana | Drawdown | Níveis | Op./dia | Op./sessão | Cooldown |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Conservador | 80 | 0,25% | 0,50% | 0,75% | 1,5% | 3% | 5% | 2 | 6 | 3 | 30 min |
| Moderado | 70 | 0,50% | 1,00% | 1,50% | 2% | 4% | 8% | 3 | 12 | 6 | 10 min |
| Agressivo | 60 | 0,75% | 1,50% | 2,00% | 3% | 5% | 10% | 4 | 24 | 12 | 5 min |

"Pontos" é sempre o menor passo do preço da corretora (`_Point`): na Exness, 1 dólar costuma ser 100 pontos no BTCUSD e 1000 no XAUUSD de 3 casas. Prefira os modos em ATR, que dispensam essa conversão.

## 01 - CONFIGURAÇÕES GERAIS

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpPresetId` | Preset carregado (vem do arquivo .set; vazio = não abre operação) | vazio |  |
| `InpEnableTrading` | Permitir novas entradas | true | true / false |
| `InpStartInAnalysis` | Abrir só analisando: ordens só depois de clicar em LIGAR ORDENS | true | true / false |
| `InpAllowRealAccount` | Autorizar conta REAL | false | true / false |
| `InpMagicNumber` | Magic Number base (usa base..base+9) | 260100 |  |
| `InpTradingProfile` | Perfil operacional | 2 | 0 = Personalizado (usa os inputs); 1 = Conservador; 2 = Moderado; 3 = Agressivo |
| `InpTradingDirection` | Direção permitida | 0 | 0 = Compra e venda; 1 = Somente compra; 2 = Somente venda |
| `InpStrategyMode` | Modo de estratégia | 0 | 0 = Automatico (pelo regime); 1 = Somente A - SMC Scalping; 2 = Somente B - Trend Following; 3 = Somente C - Smart Grid; 4 = Somente D - Breakout; 5 = Somente E - Liquidity Reversal; 6 = Somente F - Impulso H4; 7 = Somente G - Pontuacao tecnica (H4 ou recuo em M15); 8 = Somente H - Day trade M15/M5; 9 = Somente I - Fibonacci 61,8% (experimental); 10 = Somente J - Regra do video (experimental) |
| `InpEnableScalping` | A - SMC Scalping | false | true / false |
| `InpEnableTrendFollowing` | B - Trend Following | false | true / false |
| `InpEnableSmartGrid` | C - Smart Grid | false | true / false |
| `InpEnableBreakout` | D - Breakout | false | true / false |
| `InpEnableReversal` | E - Liquidity Reversal | false | true / false |
| `InpAllowCounterTrend` | Permitir A/D contra a tendência H1 | false | true / false |
| `InpAllowOtherSymbols` | Permitir ativos além de BTC, ETH e ouro | false | true / false |

## 02 - TIMEFRAMES

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEntryTimeframe` | Operacional | H4 | timeframe do MT5 |
| `InpRefineTimeframe` | Refinamento da entrada | M15 | timeframe do MT5 |
| `InpConfirmTimeframe` | Confirmação estrutural | H4 | timeframe do MT5 |
| `InpTrendTimeframe` | Tendência predominante | H4 | timeframe do MT5 |
| `InpMacroTimeframe` | Contexto macro | D1 | timeframe do MT5 |
| `InpUseMacroFilter` | Exigir macro não contrário | false | true / false |
| `InpUseRefinement` | Refinar entrada no timeframe menor | true | true / false |
| `InpRefineMaxBars` | Validade do refinamento (candles) | 5 |  |
| `InpRefineMaxRunATR` | Desistir se o preço andar isto sem confirmar (ATR) | 0.80 |  |

## 03 - SMART MONEY CONCEPTS

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableBOS` | BOS | true | true / false |
| `InpEnableCHoCH` | CHoCH | true | true / false |
| `InpEnableFVG` | Fair Value Gap | true | true / false |
| `InpEnableOrderBlocks` | Order Blocks | true | true / false |
| `InpEnableLiquiditySweep` | Varredura de liquidez | true | true / false |
| `InpEnablePremiumDiscount` | Premium / Discount | true | true / false |
| `InpSwingLookback` | Candles de cada lado do swing externo | 5 |  |
| `InpInternalLookback` | Candles de cada lado do swing interno | 2 |  |
| `InpBreakMinATR` | Rompimento mínimo além do nível (ATR) | 0.10 |  |
| `InpStructureRecency` | Validade do BOS/CHoCH no score (candles) | 24 |  |
| `InpMinimumFVGSizeATR` | Tamanho mínimo do FVG (ATR) | 0.20 |  |
| `InpFVGEntry50` | Exigir retorno a 50% do FVG | false | true / false |
| `InpOBImpulseATR` | Deslocamento mínimo do Order Block (ATR) | 1.20 |  |
| `InpOBMaxRetests` | Máximo de retestes por zona | 2 |  |
| `InpZoneExpirationBars` | Validade da zona (candles) | 120 |  |
| `InpEqualLevelATR` | Tolerância de topos/fundos iguais (ATR) | 0.12 |  |
| `InpSweepRecency` | Validade da varredura (candles) | 6 |  |
| `InpUsePsychLevels` | Níveis psicológicos como alvo | false | true / false |

## 04 - PONTUAÇÃO

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpMinimumEntryScore`† | Score mínimo de entrada (perfil personalizado) | 70 |  |
| `InpMinimumGridScore` | Score mínimo para novo nível do grid | 50 |  |
| `InpMinimumPyramidScore` | Score mínimo para pirâmide | 65 |  |
| `InpWeightAlignment` | Peso: alinhamento H1/M15 | 20 |  |
| `InpWeightStructure` | Peso: BOS/CHoCH | 15 |  |
| `InpWeightFVG` | Peso: FVG | 10 |  |
| `InpWeightOrderBlock` | Peso: Order Block | 10 |  |
| `InpWeightSweep` | Peso: varredura | 15 |  |
| `InpWeightCandle` | Peso: candle de confirmação | 10 |  |
| `InpWeightRegime` | Peso: regime e volatilidade | 10 |  |
| `InpWeightVolume` | Peso: volume e momentum | 5 |  |
| `InpWeightPremium` | Peso: Premium/Discount | 5 |  |
| `InpStrictScore` | Score literal: 100 pontos fixos para toda estratégia | false | true / false |

## 04B - ESTRATÉGIAS

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpBreakoutBars` | Breakout: candles de consolidação | 20 |  |
| `InpBreakoutMaxRangeATR` | Breakout: altura máxima da consolidação (ATR) | 5.0 |  |
| `InpBreakoutMinBodyPct` | Breakout: corpo mínimo do candle (%) | 55.0 |  |
| `InpBreakoutRetest` | Breakout: exigir reteste | false | true / false |
| `InpReversalNeedStructure` | Reversão: exigir BOS/CHoCH interno após a varredura | true | true / false |
| `InpRangeEdge` | Grid lateral: fração da borda da faixa | 0.35 |  |

## 04C - IMPULSO (H4; ou H1 com filtro do H4)

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableImpulse` | F - Impulso: candle de deslocamento com trailing longo | true | true / false |
| `InpImpulseBodyATR` | Corpo mínimo do candle (ATR) | 1.20 |  |
| `InpImpulseStopATR` | Stop inicial (ATR) | 2.00 |  |
| `InpImpulseH4Filter` | Só a favor da EMA 50 do H4 (use com H1) | false | true / false |
| `InpImpulseTrailATR` | Trailing a partir do pico (ATR) | 3.00 |  |

## 04D - PONTUAÇÃO TÉCNICA (H4 por nota; M15 por recuo)

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableScore` | G - Pontuação: médias, Bollinger, RSI, VWAP e volume (-12 a +12) | false | true / false |
| `InpScoreEntry` | Forma de entrada | 0 | 0 = Nota minima (H4); 1 = Recuo a SMA 20 com M15, H1 e H4 alinhados |
| `InpScoreMaxSpreadATR` | Spread máximo para entrar, em ATR (0 = desligado; recuo: 0.10) | 0.0 |  |
| `InpScoreForce` | Força mínima para entrar (1 a 12) | 12 |  |
| `InpScoreUseEMA` | Usar EMA no lugar de SMA | false | true / false |
| `InpScoreReentry` | Reentrar enquanto a força continuar (false = só na transição) | true | true / false |
| `InpScoreTargetTP2` | Alvo no TP2 (false = TP1) | true | true / false |
| `InpScoreStopBufferATR` | Folga além do suporte/resistência de 20 candles (ATR) | 0.20 |  |
| `InpScoreMinStopATR` | Stop mínimo (ATR) | 0.50 |  |
| `InpScoreMaxStopATR` | Stop máximo (ATR) | 1.00 |  |

## 04E - DAY TRADE M15/M5 (experimental; use em M5, só BTC)

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableDay` | H - Day trade: impulso no M15 e gatilho no M5 | false | true / false |
| `InpDayBodyM15` | Corpo mínimo do candle M15 (ATR) | 1.20 |  |
| `InpDayBodyM5` | Corpo mínimo do gatilho M5 (ATR) | 1.20 |  |
| `InpDayWaitBars` | Espera máxima pelo gatilho (candles M15) | 3 |  |
| `InpDayStartHour` | Início das entradas (hora UTC) | 7 |  |
| `InpDayEndHour` | Fim das entradas (hora UTC) | 20 |  |
| `InpDayStopATR` | Stop (ATR do M15) | 3.00 |  |
| `InpDayTargetR` | Alvo (vezes o stop) | 5.00 |  |
| `InpDayMaxMinutes` | Tempo máximo da operação (min) | 1440 |  |

## 04F - FIBONACCI 61,8% (experimental)

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableFib` | I - Retração de 61,8% da última pernada | false | true / false |
| `InpFibLevel` | Nível da retração | 0.618 |  |
| `InpFibToleranceATR` | Tolerância ao redor do nível (ATR) | 0.25 |  |
| `InpFibMinLegATR` | Tamanho mínimo da pernada (ATR) | 3.0 |  |

## 04G - REGRA DO VÍDEO (experimental; use em M1)

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableVideo` | J - M15 dá o lado, recuo de 50% no M5, CHoCH com força no M1 | false | true / false |
| `InpVideoRegion` | Exigir desconto/prêmio também no M15 (menos entradas) | false | true / false |
| `InpVideoZone` | Exigir FVG ou order block no recuo (menos entradas) | false | true / false |

## 05 - SMART GRID

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpGridAllEngines` | Dividir em cesta também os sinais A, B, E e I (risco total = risco da cesta) | false | true / false |
| `InpGridMode` | Modo do grid | 5 | 0 = Desativado; 1 = Distancia fixa (pontos); 2 = Dinamico por ATR; 3 = ATR com espacamento progressivo; 4 = Dividido dentro da zona estrutural; 5 = Hibrido ATR + estrutura |
| `InpMaxGridPositions`† | Máximo de posições (perfil personalizado, até 6) | 3 |  |
| `InpGridATRPeriod` | Período do ATR | 14 |  |
| `InpGridATRTimeframe` | Timeframe do ATR | M15 | timeframe do MT5 |
| `InpGridATRMultiplier` | Multiplicador do ATR | 0.75 |  |
| `InpGridFixedDistance` | Distância fixa (pontos) | 3000 |  |
| `InpGridDistanceMultiplier` | Fator do espaçamento progressivo | 1.25 |  |
| `InpGridMinSpreadMult` | Piso do espaçamento (x spread) | 6.0 |  |
| `InpGridMaxStopATR` | Stop global máximo (ATR do grid) | 4.0 |  |
| `InpGridFreezeSpacing` | Congelar espaçamento na abertura | true | true / false |
| `InpGridRequireConfirm` | Exigir confirmação para novo nível | true | true / false |
| `InpGridLotMode` | Lotes da cesta | 0 | 0 = Lotes iguais; 1 = Lotes decrescentes |
| `InpGridLotDecay` | Fator dos lotes decrescentes (<= 1) | 0.80 |  |
| `InpGridTargetMode` | Alvo da cesta | 0 | 0 = Multiplo de risco (R); 1 = Valor financeiro; 2 = Percentual do patrimonio; 3 = Pontos a partir do preco medio; 4 = Multiplo do ATR; 5 = Proxima liquidez |
| `InpGridBasketTargetR` | Alvo em R | 1.20 |  |
| `InpGridTargetMoney` | Alvo financeiro (USD) | 10.0 |  |
| `InpGridTargetPercent` | Alvo em % do patrimônio | 0.50 |  |
| `InpGridTargetPoints` | Alvo em pontos do preço médio | 3000 |  |
| `InpGridTargetATR` | Alvo em ATR | 1.50 |  |
| `InpGridMaximumDuration` | Duração máxima (minutos, 0 = sem limite) | 720 |  |
| `InpGridCooldownMinutes` | Cooldown após cesta (minutos) | 15 |  |
| `InpEnableGridBreakEven` | Break-even da cesta | true | true / false |
| `InpGridBreakEvenPercent` | Ativação do break-even (% do alvo) | 60.0 |  |
| `InpEnableGridTrailing` | Trailing financeiro da cesta | true | true / false |
| `InpGridTrailStartPercent` | Início do trailing (% do alvo) | 75.0 |  |
| `InpGridTrailGiveback` | Devolução máxima do pico (%) | 35.0 |  |
| `InpEnableOverlap` | Overlap inteligente | false | true / false |

## 05B - PIRÂMIDE

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnablePyramid` | Ativar pirâmide a favor da tendência | true | true / false |
| `InpMaxPyramidPositions` | Máximo de posições | 3 |  |
| `InpPyramidDistanceATR` | Distância mínima entre adições (ATR M15) | 1.00 |  |
| `InpPyramidLotFactor` | Fator de lote por adição (<= 1) | 0.70 |  |
| `InpPyramidNeedProtected` | Exigir stop protegido antes de adicionar | true | true / false |
| `InpTrailIndividually` | Trailing individual (senão conjunto) | false | true / false |

## 06 - GERENCIAMENTO DE LOTE

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpLotMode` | Modo de lote | 3 | 0 = Lote fixo; 1 = Proporcional ao saldo; 2 = Proporcional ao patrimonio; 3 = Percentual de risco; 4 = Margem financeira alvo; 5 = Faixas de patrimonio; 6 = Proporcional ao lucro realizado |
| `InpFixedLot` | Lote fixo / lote de referência | 0.01 |  |
| `InpLotReferenceMoney` | Capital por lote de referência (USD) | 1000.0 |  |
| `InpRiskPercent`† | Risco por operação % (perfil personalizado) | 0.50 |  |
| `InpTargetMarginMoney` | Margem alvo (USD, 0 = usa percentual) | 0.0 |  |
| `InpTargetMarginPercent` | Margem alvo (% do patrimônio) | 5.0 |  |
| `InpMaximumLot` | Lote máximo absoluto por ordem | 5.0 |  |
| `InpEnableCapitalGrowth` | Crescer com a banca | true | true / false |
| `InpCapitalGrowthStep` | Faixa de crescimento (USD, modo faixas) | 100.0 |  |

## 07 - RISCO

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpBasketRiskPercent`† | Risco por cesta % (personalizado) | 1.00 |  |
| `InpMaxOpenRiskPercent`† | Risco aberto total % (personalizado) | 1.50 |  |
| `InpMaxDailyLossPercent`† | Perda diária máxima % (personalizado) | 2.00 |  |
| `InpMaxWeeklyLossPercent`† | Perda semanal máxima % (personalizado) | 4.00 |  |
| `InpMaxDrawdownPercent`† | Drawdown máximo % (personalizado) | 8.00 |  |
| `InpMaxPositions` | Máximo de posições do EA na conta | 6 |  |
| `InpMaxTotalLots` | Máximo de lotes do EA na conta | 20.0 |  |
| `InpMaxSymbolExposure` | Exposição máxima do símbolo (x patrimônio) | 10.0 |  |
| `InpMaxAccountExposure` | Exposição máxima da conta (x patrimônio) | 15.0 |  |
| `InpMaxMarginUsagePercent` | Margem máxima utilizada (% do patrimônio) | 30.0 |  |
| `InpMinimumMarginLevel` | Nível mínimo de margem (%) | 300.0 |  |
| `InpMaxConsecutiveLosses` | Perdas seguidas para pausar (0 = off) | 4 |  |
| `InpLossPauseMinutes` | Pausa após perdas seguidas (minutos) | 240 |  |
| `InpMaxTradesPerDay`† | Operações por dia (personalizado, 0 = off) | 12 |  |
| `InpMaxTradesPerSession`† | Operações por sessão (personalizado, 0 = off) | 6 |  |
| `InpCooldownMinutes`† | Cooldown entre operações (personalizado) | 10 |  |
| `InpLossCooldownMinutes` | Cooldown adicional após prejuízo | 20 |  |
| `InpDailyProfitTarget` | Meta diária % (0 = off) | 0.0 |  |
| `InpDailyProfitStart` | Proteger lucro diário a partir de % (0 = off) | 0.0 |  |
| `InpDailyProfitGiveback` | Devolução máxima do lucro diário (%) | 40.0 |  |
| `InpProfitLockScope` | Proteção do lucro: por dia ou por sessão | 0 | 0 = Por dia; 1 = Por sessão (Ásia, Londres, Nova York) |
| `InpDailyTargetMoney` | Meta diária em dinheiro (USD, 0 = off) | 0.0 |  |
| `InpDailyProtectMoney` | Proteger lucro diário a partir de (USD, 0 = off) | 0.0 |  |
| `InpDailyLossMoney` | Perda diária máxima em dinheiro (USD, 0 = só o %) | 0.0 |  |
| `InpCloseOnDailyLock` | Encerrar posições na trava diária/semanal | true | true / false |
| `InpHighVolRiskFactor` | Fator de risco em alta volatilidade | 0.50 |  |
| `InpTesterResetDDWeekly` | Tester: rearmar trava de DD a cada semana | false | true / false |

## 08 - SAÍDAS

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpStopLossMode` | Modo do stop loss | 0 | 0 = Estrutural (zona, swing, varredura); 1 = Multiplo do ATR; 2 = Pontos fixos; 3 = Invalidacao do FVG / Order Block; 4 = Financeiro (valor com o lote fixo) |
| `InpStopLossATRMultiplier` | Stop em ATR | 1.50 |  |
| `InpStopLossPoints` | Stop fixo (pontos) | 5000 |  |
| `InpStopLossMoney` | Stop financeiro (USD, com o lote fixo) | 10.0 |  |
| `InpStopBufferATR` | Folga além da estrutura (ATR) | 0.20 |  |
| `InpMinStopATR` | Stop mínimo (ATR) | 1.00 |  |
| `InpMaxStopATR` | Stop máximo (ATR) | 4.00 |  |
| `InpTakeProfitMode` | Modo do take profit | 0 | 0 = Relacao risco-retorno; 1 = Multiplo do ATR; 2 = Pontos fixos; 3 = Proxima liquidez; 4 = Ultimo extremo estrutural; 5 = Valor financeiro |
| `InpRiskRewardRatio` | Relação risco-retorno | 2.00 |  |
| `InpMinRiskReward` | RR mínimo quando o alvo é estrutural | 1.20 |  |
| `InpTakeProfitATR` | Alvo em ATR | 3.00 |  |
| `InpTakeProfitPoints` | Alvo fixo (pontos) | 10000 |  |
| `InpTakeProfitMoney` | Alvo financeiro (USD) | 20.0 |  |
| `InpEnableBreakEven` | Break-even | true | true / false |
| `InpBreakEvenMode` | Modo do break-even | 0 | 0 = Multiplo de risco; 1 = Multiplo do ATR; 2 = Pontos; 3 = Percentual do alvo |
| `InpBreakEvenTrigger` | Gatilho (R, ATR, pontos ou % do alvo) | 1.00 |  |
| `InpBreakEvenExtraATR` | Proteção adicional (ATR) | 0.05 |  |
| `InpEnableTrailing` | Trailing stop | true | true / false |
| `InpTrailingMode` | Modo do trailing | 0 | 0 = ATR; 1 = Pontos fixos; 2 = Estrutural; 3 = Media movel (EMA20); 4 = Devolucao maxima do lucro de pico |
| `InpTrailingStartR` | Início do trailing (R) | 1.20 |  |
| `InpTrailingATRMultiplier` | Distância em ATR | 2.00 |  |
| `InpTrailingPoints` | Distância fixa (pontos) | 4000 |  |
| `InpTrailingGiveback` | Devolução máxima do pico (%) | 40.0 |  |
| `InpEnablePartialClose` | Fechamento parcial | true | true / false |
| `InpPartialClosePercent` | 1a parcial (% do volume) | 30.0 |  |
| `InpPartialCloseR` | 1a parcial em R | 1.00 |  |
| `InpPartial2Percent` | 2a parcial (% do volume inicial) | 30.0 |  |
| `InpPartial2R` | 2a parcial em R | 1.60 |  |
| `InpRunnerWithoutTP` | Remover TP do restante após a 2a parcial | true | true / false |
| `InpExitOnCHoCH` | Encerrar em CHoCH contrário | true | true / false |
| `InpExitOnRegimeChange` | Encerrar se o regime virar contra | true | true / false |
| `InpExitOnMomentumLoss` | Encerrar por perda de momentum | false | true / false |
| `InpExitVolatilitySpike` | Encerrar se ATR atual/médio exceder (0 = off) | 3.00 |  |
| `InpEnableTimeStop` | Time stop | true | true / false |
| `InpTimeStopScalping` | Tempo máximo: scalping (min) | 180 |  |
| `InpTimeStopIntraday` | Tempo máximo: breakout/reversão (min) | 480 |  |
| `InpTimeStopTrend` | Tempo máximo: tendência (min) | 1440 |  |

## 09 - NOTÍCIAS E SESSÕES

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableNewsFilter` | Filtro de notícias | true | true / false |
| `InpNewsMinutesBefore` | Minutos antes | 30 |  |
| `InpNewsMinutesAfter` | Minutos depois | 30 |  |
| `InpFOMCMinutesAfter` | Minutos depois (FOMC/juros) | 60 |  |
| `InpNewsUnavailablePolicy` | Sem calendário ao vivo | 0 | 0 = Bloquear novas entradas; 1 = Operar com metade do risco; 2 = Permitir (apenas registra) |
| `InpNewsTesterPolicy` | Sem CSV no tester | 2 | 0 = Bloquear novas entradas; 1 = Operar com metade do risco; 2 = Permitir (apenas registra) |
| `InpNewsFile` | CSV de notícias (Files ou Common\Files) | SSG_news.csv |  |
| `InpGMTMode` | Fuso do servidor | 0 | 0 = Automatico (ao vivo); manual no tester; 1 = Manual |
| `InpServerGMTOffset` | Fuso manual, sem DST (horas; Exness = 0) | 0.0 |  |
| `InpServerDST` | Horário de verão do servidor (manual) | 0 | 0 = Servidor sem horario de verao; 1 = Regra dos EUA; 2 = Regra da Europa |
| `InpEnableSessionFilter` | Filtro de sessão | true | true / false |
| `InpSessionAsia` | Ouro: sessão asiática | false | true / false |
| `InpSessionLondon` | Ouro: sessão de Londres | true | true / false |
| `InpSessionNewYork` | Ouro: sessão de Nova York | true | true / false |
| `InpOnlyOverlap` | Ouro: somente Londres/NY | false | true / false |
| `InpBTCActiveSessions` | BTC: somente Londres/NY | false | true / false |
| `InpEnableWeekendTrading` | BTC: operar no fim de semana | true | true / false |
| `InpLowLiquidityVolume` | BTC: volume mínimo vs. média (0 = off) | 0.0 |  |
| `InpEnableRollover` | Proteção de rollover (17h NY) | true | true / false |
| `InpRolloverBefore` | Minutos antes do rollover | 15 |  |
| `InpRolloverAfter` | Minutos depois do rollover | 60 |  |
| `InpCloseBeforeWeekend` | Ouro: encerrar antes do fim de semana | true | true / false |
| `InpWeekendCloseMinutes` | Minutos antes do fechamento de sexta | 45 |  |

## 09B - CUSTOS E EXECUÇÃO

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpMaxSpreadPoints` | Spread máximo em pontos (0 = off) | 0 |  |
| `InpMaxSpreadATR` | Spread máximo (fração do ATR do gráfico) | 0.25 |  |
| `InpMaxSpreadStop` | Spread máximo (fração do stop) | 0.12 |  |
| `InpCommissionPerLot` | Comissão ida e volta por lote (moeda da conta) | 0.0 |  |
| `InpSlippageATR` | Slippage estimado (ATR) | 0.02 |  |
| `InpMaxCostPercent` | Custo total máximo (% do stop) | 15.0 |  |
| `InpMaxDeviationPoints` | Desvio máximo (pontos, 0 = automático) | 0 |  |
| `InpMaxRetries` | Tentativas em requote | 3 |  |
| `InpHighVolRatio` | ATR/ATR médio: alta volatilidade | 1.80 |  |
| `InpLowVolRatio` | ATR/ATR médio: baixa volatilidade | 0.55 |  |
| `InpRegimeConfirmBars` | Candles para confirmar mudança de regime | 2 |  |
| `InpADXRange` | ADX: lateralização abaixo de | 20.0 |  |
| `InpADXTrend` | ADX: tendência acima de | 25.0 |  |
| `InpADXStrong` | ADX: tendência forte acima de | 35.0 |  |

## 10 - INTERFACE E LOGS

| Parâmetro | Descrição | Padrão | Opções |
|---|---|---|---|
| `InpEnableDashboard` | Painel | true | true / false |
| `InpDashboardTheme` | Tema | 0 | 0 = Grafite; 1 = Preto |
| `InpDashboardX` | Posição X | 12 |  |
| `InpDashboardY` | Posição Y | 24 |  |
| `InpDashboardScale` | Escala (0.6 a 2.0) | 1.0 |  |
| `InpVisualMode` | Desenhos no gráfico | 1 | 0 = Limpo (so a operacao); 1 = SMC essencial; 2 = SMC completo; 3 = Personalizado (usa cada opcao abaixo) |
| `InpShowStructure` | Mostrar BOS/CHoCH | true | true / false |
| `InpShowSMCZones` | Mostrar FVG e Order Blocks | true | true / false |
| `InpCleanZones` | Zonas limpas: só contorno, as mais próximas do preço | true | true / false |
| `InpMaxZonesPerType` | Zonas limpas: máximo de FVG e de Order Blocks | 2 |  |
| `InpShowInvalidZones` | Mostrar zonas invalidadas | false | true / false |
| `InpShowSweeps` | Mostrar varreduras | true | true / false |
| `InpShowSupportRes` | Mostrar suportes e resistências | true | true / false |
| `InpShowPremium` | Mostrar Premium/Discount | false | true / false |
| `InpShowGridLevels` | Mostrar níveis, preço médio, SL e TP | true | true / false |
| `InpShowArrows` | Mostrar setas de entrada | true | true / false |
| `InpColorBull` | Cor compradora | C'34,197,94' |  |
| `InpColorBear` | Cor vendedora | C'239,68,68' |  |
| `InpColorFVG` | Cor do FVG | C'30,64,110' |  |
| `InpColorOB` | Cor do Order Block | C'92,64,20' |  |
| `InpColorFVGLine` | Zonas limpas: contorno do FVG | C'59,130,246' |  |
| `InpColorOBLine` | Zonas limpas: contorno do Order Block | C'217,119,6' |  |
| `InpColorNeutral` | Cor neutra | C'100,116,139' |  |
| `InpEnableCSVLogs` | Exportar CSV | true | true / false |
| `InpSignalLog` | Diagnóstico: um registro por sinal de cada motor | true | true / false |
| `InpLogLevel` | Nível de log | 1 | 0 = Basico; 1 = Detalhado; 2 = Debug |
| `InpEnableAlerts` | Alertas do terminal | true | true / false |
| `InpEnablePush` | Notificação no celular | false | true / false |
