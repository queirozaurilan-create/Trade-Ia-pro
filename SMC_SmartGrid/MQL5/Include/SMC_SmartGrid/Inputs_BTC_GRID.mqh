//+------------------------------------------------------------------+
//| GERADO por tools/gerar_pronto.py: nao editar. BTC_Fogo_GRID embutido
//| Inputs.mqh - parametros de entrada organizados por grupo         |
//+------------------------------------------------------------------+
#ifndef SSG_INPUTS_MQH
#define SSG_INPUTS_MQH
#include "Defines.mqh"

input group "01 - CONFIGURAÇÕES GERAIS"
input string                 InpPresetId             = "BTC_Fogo_GRID";               // Preset carregado (vem do arquivo .set; vazio = não abre operação)
input bool                   InpEnableTrading        = true;             // Permitir novas entradas
input bool                   InpStartInAnalysis      = true;             // Abrir só analisando: ordens só depois de clicar em LIGAR ORDENS
input bool                   InpAllowRealAccount     = false;            // Autorizar conta REAL
input long                   InpMagicNumber          = 260590;           // Magic Number base (usa base..base+9)
input ENUM_SSG_PROFILE       InpTradingProfile       = PROFILE_CUSTOM; // Perfil operacional
input ENUM_SSG_DIRECTION     InpTradingDirection     = DIRECTION_BOTH;   // Direção permitida
input ENUM_SSG_STRATEGY_MODE InpStrategyMode         = STRATEGY_AUTO;    // Modo de estratégia
input bool                   InpEnableScalping       = true;            // A - SMC Scalping
input bool                   InpEnableTrendFollowing = true;            // B - Trend Following
input bool                   InpEnableSmartGrid      = true;            // C - Smart Grid
input bool                   InpEnableBreakout       = true;            // D - Breakout
input bool                   InpEnableReversal       = true;            // E - Liquidity Reversal
input bool                   InpAllowCounterTrend    = false;            // Permitir A/D contra a tendência H1
input bool                   InpAllowOtherSymbols    = false;            // Permitir ativos além de BTC, ETH e ouro

input group "02 - TIMEFRAMES"
input ENUM_TIMEFRAMES        InpEntryTimeframe       = PERIOD_M5;        // Operacional
input ENUM_TIMEFRAMES        InpRefineTimeframe      = PERIOD_M1;       // Refinamento da entrada
input ENUM_TIMEFRAMES        InpConfirmTimeframe     = PERIOD_M15;        // Confirmação estrutural
input ENUM_TIMEFRAMES        InpTrendTimeframe       = PERIOD_H1;        // Tendência predominante
input ENUM_TIMEFRAMES        InpMacroTimeframe       = PERIOD_H1;        // Contexto macro
input bool                   InpUseMacroFilter       = false;            // Exigir macro não contrário
input bool                   InpUseRefinement        = true;             // Refinar entrada no timeframe menor
input int                    InpRefineMaxBars        = 5;                // Validade do refinamento (candles)
input double                 InpRefineMaxRunATR      = 1.2;             // Desistir se o preço andar isto sem confirmar (ATR)

input group "03 - SMART MONEY CONCEPTS"
input bool                   InpEnableBOS            = true;             // BOS
input bool                   InpEnableCHoCH          = true;             // CHoCH
input bool                   InpEnableFVG            = true;             // Fair Value Gap
input bool                   InpEnableOrderBlocks    = true;             // Order Blocks
input bool                   InpEnableLiquiditySweep = true;             // Varredura de liquidez
input bool                   InpEnablePremiumDiscount= true;             // Premium / Discount
input int                    InpSwingLookback        = 5;                // Candles de cada lado do swing externo
input int                    InpInternalLookback     = 2;                // Candles de cada lado do swing interno
input double                 InpBreakMinATR          = 0.10;             // Rompimento mínimo além do nível (ATR)
input int                    InpStructureRecency     = 24;               // Validade do BOS/CHoCH no score (candles)
input double                 InpMinimumFVGSizeATR    = 0.25;             // Tamanho mínimo do FVG (ATR)
input bool                   InpFVGEntry50           = false;            // Exigir retorno a 50% do FVG
input double                 InpOBImpulseATR         = 1.4;             // Deslocamento mínimo do Order Block (ATR)
input int                    InpOBMaxRetests         = 2;                // Máximo de retestes por zona
input int                    InpZoneExpirationBars   = 120;              // Validade da zona (candles)
input double                 InpEqualLevelATR        = 0.15;             // Tolerância de topos/fundos iguais (ATR)
input int                    InpSweepRecency         = 6;                // Validade da varredura (candles)
input bool                   InpUsePsychLevels       = true;            // Níveis psicológicos como alvo

input group "04 - PONTUAÇÃO"
input double                 InpMinimumEntryScore    = 60.0;               // Score mínimo de entrada (perfil personalizado)
input double                 InpMinimumGridScore     = 50;               // Score mínimo para novo nível do grid
input double                 InpMinimumPyramidScore  = 65;               // Score mínimo para pirâmide
input double                 InpWeightAlignment      = 20;               // Peso: alinhamento H1/M15
input double                 InpWeightStructure      = 15;               // Peso: BOS/CHoCH
input double                 InpWeightFVG            = 10;               // Peso: FVG
input double                 InpWeightOrderBlock     = 10;               // Peso: Order Block
input double                 InpWeightSweep          = 15;               // Peso: varredura
input double                 InpWeightCandle         = 10;               // Peso: candle de confirmação
input double                 InpWeightRegime         = 10;               // Peso: regime e volatilidade
input double                 InpWeightVolume         = 5;                // Peso: volume e momentum
input double                 InpWeightPremium        = 5;                // Peso: Premium/Discount

input bool                   InpStrictScore          = false;            // Score literal: 100 pontos fixos para toda estratégia

input group "04B - ESTRATÉGIAS"
input int                    InpBreakoutBars         = 20;               // Breakout: candles de consolidação
input double                 InpBreakoutMaxRangeATR  = 5.0;              // Breakout: altura máxima da consolidação (ATR)
input double                 InpBreakoutMinBodyPct   = 55.0;             // Breakout: corpo mínimo do candle (%)
input bool                   InpBreakoutRetest       = false;            // Breakout: exigir reteste
input bool                   InpReversalNeedStructure= true;             // Reversão: exigir BOS/CHoCH interno após a varredura
input double                 InpRangeEdge            = 0.35;             // Grid lateral: fração da borda da faixa

input group "04C - IMPULSO (H4; ou H1 com filtro do H4)"
input bool                   InpEnableImpulse        = false;             // F - Impulso: candle de deslocamento com trailing longo
input double                 InpImpulseBodyATR       = 1.20;             // Corpo mínimo do candle (ATR)
input double                 InpImpulseStopATR       = 2.00;             // Stop inicial (ATR)
input bool                   InpImpulseH4Filter      = false;            // Só a favor da EMA 50 do H4 (use com H1)
input double                 InpImpulseTrailATR      = 3.00;             // Trailing a partir do pico (ATR)

input group "04D - PONTUAÇÃO TÉCNICA (H4 por nota; M15 por recuo)"
input bool                   InpEnableScore          = false;            // G - Pontuação: médias, Bollinger, RSI, VWAP e volume (-12 a +12)
input ENUM_SSG_SCORE_ENTRY   InpScoreEntry           = SCORE_ENTRY_FORCE; // Forma de entrada
input double                 InpScoreMaxSpreadATR    = 0.0;              // Spread máximo para entrar, em ATR (0 = desligado; recuo: 0.10)
input int                    InpScoreForce           = 12;               // Força mínima para entrar (1 a 12)
input bool                   InpScoreUseEMA          = false;            // Usar EMA no lugar de SMA
input bool                   InpScoreReentry         = true;             // Reentrar enquanto a força continuar (false = só na transição)
input bool                   InpScoreTargetTP2       = true;             // Alvo no TP2 (false = TP1)
input double                 InpScoreStopBufferATR   = 0.20;             // Folga além do suporte/resistência de 20 candles (ATR)
input double                 InpScoreMinStopATR      = 0.50;             // Stop mínimo (ATR)
input double                 InpScoreMaxStopATR      = 1.00;             // Stop máximo (ATR)

input group "04E - DAY TRADE M15/M5 (experimental; use em M5, só BTC)"
input bool                   InpEnableDay            = false;            // H - Day trade: impulso no M15 e gatilho no M5
input double                 InpDayBodyM15           = 1.20;             // Corpo mínimo do candle M15 (ATR)
input double                 InpDayBodyM5            = 1.20;             // Corpo mínimo do gatilho M5 (ATR)
input int                    InpDayWaitBars          = 3;                // Espera máxima pelo gatilho (candles M15)
input int                    InpDayStartHour         = 7;                // Início das entradas (hora UTC)
input int                    InpDayEndHour           = 20;               // Fim das entradas (hora UTC)
input double                 InpDayStopATR           = 3.00;             // Stop (ATR do M15)
input double                 InpDayTargetR           = 5.00;             // Alvo (vezes o stop)
input int                    InpDayMaxMinutes        = 1440;             // Tempo máximo da operação (min)

input group "04F - FIBONACCI 61,8% (experimental)"
input bool                   InpEnableFib            = true;            // I - Retração de 61,8% da última pernada
input double                 InpFibLevel             = 0.618;            // Nível da retração
input double                 InpFibToleranceATR      = 0.25;             // Tolerância ao redor do nível (ATR)
input double                 InpFibMinLegATR         = 3.0;              // Tamanho mínimo da pernada (ATR)

input group "04G - REGRA DO VÍDEO (experimental; use em M1)"
input bool                   InpEnableVideo          = false;            // J - M15 dá o lado, recuo de 50% no M5, CHoCH com força no M1
input bool                   InpVideoRegion          = false;            // Exigir desconto/prêmio também no M15 (menos entradas)
input bool                   InpVideoZone            = false;            // Exigir FVG ou order block no recuo (menos entradas)

input group "05 - SMART GRID"
input bool                   InpGridAllEngines       = true;            // Dividir em cesta também os sinais A, B, E e I (risco total = risco da cesta)
input ENUM_SSG_GRID_MODE     InpGridMode             = GRID_ATR;      // Modo do grid
input int                    InpMaxGridPositions     = 6;                // Máximo de posições (perfil personalizado, até 6)
input int                    InpGridATRPeriod        = 14;               // Período do ATR
input ENUM_TIMEFRAMES        InpGridATRTimeframe     = PERIOD_M15;       // Timeframe do ATR
input double                 InpGridATRMultiplier    = 0.9;             // Multiplicador do ATR
input int                    InpGridFixedDistance    = 30000;             // Distância fixa (pontos)
input double                 InpGridDistanceMultiplier = 1.35;           // Fator do espaçamento progressivo
input double                 InpGridMinSpreadMult    = 8.0;              // Piso do espaçamento (x spread)
input double                 InpGridMaxStopATR       = 4.5;              // Stop global máximo (ATR do grid)
input bool                   InpGridFreezeSpacing    = true;             // Congelar espaçamento na abertura
input bool                   InpGridRequireConfirm   = true;             // Exigir confirmação para novo nível
input ENUM_SSG_GRID_LOT      InpGridLotMode          = GRID_LOT_EQUAL;   // Lotes da cesta
input double                 InpGridLotDecay         = 0.80;             // Fator dos lotes decrescentes (<= 1)
input ENUM_SSG_GRID_TP       InpGridTargetMode       = GRID_TP_R;        // Alvo da cesta
input double                 InpGridBasketTargetR    = 1.20;             // Alvo em R
input double                 InpGridTargetMoney      = 10.0;             // Alvo financeiro (USD)
input double                 InpGridTargetPercent    = 0.50;             // Alvo em % do patrimônio
input int                    InpGridTargetPoints     = 3000;             // Alvo em pontos do preço médio
input double                 InpGridTargetATR        = 1.50;             // Alvo em ATR
input int                    InpGridMaximumDuration  = 720;              // Duração máxima (minutos, 0 = sem limite)
input int                    InpGridCooldownMinutes  = 0;               // Cooldown após cesta (minutos)
input bool                   InpEnableGridBreakEven  = true;             // Break-even da cesta
input double                 InpGridBreakEvenPercent = 60.0;             // Ativação do break-even (% do alvo)
input bool                   InpEnableGridTrailing   = true;             // Trailing financeiro da cesta
input double                 InpGridTrailStartPercent= 75.0;             // Início do trailing (% do alvo)
input double                 InpGridTrailGiveback    = 35.0;             // Devolução máxima do pico (%)
input bool                   InpEnableOverlap        = false;            // Overlap inteligente

input group "05B - PIRÂMIDE"
input bool                   InpEnablePyramid        = false;             // Ativar pirâmide a favor da tendência
input int                    InpMaxPyramidPositions  = 3;                // Máximo de posições
input double                 InpPyramidDistanceATR   = 1.00;             // Distância mínima entre adições (ATR M15)
input double                 InpPyramidLotFactor     = 0.70;             // Fator de lote por adição (<= 1)
input bool                   InpPyramidNeedProtected = true;             // Exigir stop protegido antes de adicionar
input bool                   InpTrailIndividually    = false;            // Trailing individual (senão conjunto)

input group "06 - GERENCIAMENTO DE LOTE"
input ENUM_SSG_LOT_MODE      InpLotMode              = LOT_RISK;         // Modo de lote
input double                 InpFixedLot             = 0.01;             // Lote fixo / lote de referência
input double                 InpLotReferenceMoney    = 1000.0;           // Capital por lote de referência (USD)
input double                 InpRiskPercent          = 3.0;             // Risco por operação % (perfil personalizado)
input double                 InpTargetMarginMoney    = 0.0;              // Margem alvo (USD, 0 = usa percentual)
input double                 InpTargetMarginPercent  = 5.0;              // Margem alvo (% do patrimônio)
input double                 InpMaximumLot           = 5.0;              // Lote máximo absoluto por ordem
input bool                   InpEnableCapitalGrowth  = true;             // Crescer com a banca
input double                 InpCapitalGrowthStep    = 100.0;            // Faixa de crescimento (USD, modo faixas)

input group "07 - RISCO"
input double                 InpBasketRiskPercent    = 3.0;             // Risco por cesta % (personalizado)
input double                 InpMaxOpenRiskPercent   = 6.0;             // Risco aberto total % (personalizado)
input double                 InpMaxDailyLossPercent  = 15.0;             // Perda diária máxima % (personalizado)
input double                 InpMaxWeeklyLossPercent = 25.0;             // Perda semanal máxima % (personalizado)
input double                 InpMaxDrawdownPercent   = 50.0;             // Drawdown máximo % (personalizado)
input int                    InpMaxPositions         = 100;                // Máximo de posições do EA na conta
input double                 InpMaxTotalLots         = 20.0;             // Máximo de lotes do EA na conta
input double                 InpMaxSymbolExposure    = 400.0;             // Exposição máxima do símbolo (x patrimônio)
input double                 InpMaxAccountExposure   = 400.0;             // Exposição máxima da conta (x patrimônio)
input double                 InpMaxMarginUsagePercent= 90.0;             // Margem máxima utilizada (% do patrimônio)
input double                 InpMinimumMarginLevel   = 100.0;            // Nível mínimo de margem (%)
input int                    InpMaxConsecutiveLosses = 4;                // Perdas seguidas para pausar (0 = off)
input int                    InpLossPauseMinutes     = 240;              // Pausa após perdas seguidas (minutos)
input int                    InpMaxTradesPerDay      = 0;               // Operações por dia (personalizado, 0 = off)
input int                    InpMaxTradesPerSession  = 0;                // Operações por sessão (personalizado, 0 = off)
input int                    InpCooldownMinutes      = 0;               // Cooldown entre operações (personalizado)
input int                    InpLossCooldownMinutes  = 5;               // Cooldown adicional após prejuízo
input double                 InpDailyProfitTarget    = 0.0;              // Meta diária % (0 = off)
input double                 InpDailyProfitStart     = 2.0;              // Proteger lucro diário a partir de % (0 = off)
input double                 InpDailyProfitGiveback  = 40.0;             // Devolução máxima do lucro diário (%)
input ENUM_SSG_PROFIT_SCOPE   InpProfitLockScope      = PROFIT_BY_SESSION;    // Proteção do lucro: por dia ou por sessão
input double                 InpDailyTargetMoney     = 0.0;              // Meta diária em dinheiro (USD, 0 = off)
input double                 InpDailyProtectMoney    = 0.0;              // Proteger lucro diário a partir de (USD, 0 = off)
input double                 InpDailyLossMoney       = 0.0;              // Perda diária máxima em dinheiro (USD, 0 = só o %)
input bool                   InpCloseOnDailyLock     = true;             // Encerrar posições na trava diária/semanal
input double                 InpHighVolRiskFactor    = 0.50;             // Fator de risco em alta volatilidade
input bool                   InpTesterResetDDWeekly  = false;            // Tester: rearmar trava de DD a cada semana

input group "08 - SAÍDAS"
input ENUM_SSG_SL_MODE       InpStopLossMode         = SL_STRUCTURE;     // Modo do stop loss
input double                 InpStopLossATRMultiplier= 1.50;             // Stop em ATR
input int                    InpStopLossPoints       = 5000;             // Stop fixo (pontos)
input double                 InpStopLossMoney        = 10.0;             // Stop financeiro (USD, com o lote fixo)
input double                 InpStopBufferATR        = 0.25;             // Folga além da estrutura (ATR)
input double                 InpMinStopATR           = 1.2;             // Stop mínimo (ATR)
input double                 InpMaxStopATR           = 4.5;             // Stop máximo (ATR)
input ENUM_SSG_TP_MODE       InpTakeProfitMode       = TP_RR;            // Modo do take profit
input double                 InpRiskRewardRatio      = 2.00;             // Relação risco-retorno
input double                 InpMinRiskReward        = 1.20;             // RR mínimo quando o alvo é estrutural
input double                 InpTakeProfitATR        = 3.00;             // Alvo em ATR
input int                    InpTakeProfitPoints     = 10000;            // Alvo fixo (pontos)
input double                 InpTakeProfitMoney      = 20.0;             // Alvo financeiro (USD)
input bool                   InpEnableBreakEven      = true;             // Break-even
input ENUM_SSG_BE_MODE       InpBreakEvenMode        = BE_R;             // Modo do break-even
input double                 InpBreakEvenTrigger     = 1.00;             // Gatilho (R, ATR, pontos ou % do alvo)
input double                 InpBreakEvenExtraATR    = 0.1;             // Proteção adicional (ATR)
input bool                   InpEnableTrailing       = true;             // Trailing stop
input ENUM_SSG_TRAIL_MODE    InpTrailingMode         = TRAIL_ATR;        // Modo do trailing
input double                 InpTrailingStartR       = 1.20;             // Início do trailing (R)
input double                 InpTrailingATRMultiplier= 2.2;             // Distância em ATR
input int                    InpTrailingPoints       = 4000;             // Distância fixa (pontos)
input double                 InpTrailingGiveback     = 40.0;             // Devolução máxima do pico (%)
input bool                   InpEnablePartialClose   = true;             // Fechamento parcial
input double                 InpPartialClosePercent  = 30.0;             // 1a parcial (% do volume)
input double                 InpPartialCloseR        = 1.00;             // 1a parcial em R
input double                 InpPartial2Percent      = 30.0;             // 2a parcial (% do volume inicial)
input double                 InpPartial2R            = 1.60;             // 2a parcial em R
input bool                   InpRunnerWithoutTP      = true;             // Remover TP do restante após a 2a parcial
input bool                   InpExitOnCHoCH          = true;             // Encerrar em CHoCH contrário
input bool                   InpExitOnRegimeChange   = true;             // Encerrar se o regime virar contra
input bool                   InpExitOnMomentumLoss   = false;            // Encerrar por perda de momentum
input double                 InpExitVolatilitySpike  = 3.00;             // Encerrar se ATR atual/médio exceder (0 = off)
input bool                   InpEnableTimeStop       = true;             // Time stop
input int                    InpTimeStopScalping     = 180;              // Tempo máximo: scalping (min)
input int                    InpTimeStopIntraday     = 480;              // Tempo máximo: breakout/reversão (min)
input int                    InpTimeStopTrend        = 720;             // Tempo máximo: tendência (min)

input group "09 - NOTÍCIAS E SESSÕES"
input bool                   InpEnableNewsFilter     = true;             // Filtro de notícias
input int                    InpNewsMinutesBefore    = 30;               // Minutos antes
input int                    InpNewsMinutesAfter     = 30;               // Minutos depois
input int                    InpFOMCMinutesAfter     = 60;               // Minutos depois (FOMC/juros)
input ENUM_SSG_NEWS_POLICY   InpNewsUnavailablePolicy= NEWS_POLICY_BLOCK;// Sem calendário ao vivo
input ENUM_SSG_NEWS_POLICY   InpNewsTesterPolicy     = NEWS_POLICY_ALLOW;// Sem CSV no tester
input string                 InpNewsFile             = "SSG_news.csv";   // CSV de notícias (Files ou Common\Files)
input ENUM_SSG_GMT_MODE      InpGMTMode              = GMT_AUTO;         // Fuso do servidor
input double                 InpServerGMTOffset      = 0.0;              // Fuso manual, sem DST (horas; Exness = 0)
input ENUM_SSG_DST_RULE      InpServerDST            = DST_NONE;         // Horário de verão do servidor (manual)
input bool                   InpEnableSessionFilter  = false;             // Filtro de sessão
input bool                   InpSessionAsia          = false;            // Ouro: sessão asiática
input bool                   InpSessionLondon        = true;             // Ouro: sessão de Londres
input bool                   InpSessionNewYork       = true;             // Ouro: sessão de Nova York
input bool                   InpOnlyOverlap          = false;            // Ouro: somente Londres/NY
input bool                   InpBTCActiveSessions    = false;            // BTC: somente Londres/NY
input bool                   InpEnableWeekendTrading = true;             // BTC: operar no fim de semana
input double                 InpLowLiquidityVolume   = 0.0;              // BTC: volume mínimo vs. média (0 = off)
input bool                   InpEnableRollover       = true;             // Proteção de rollover (17h NY)
input int                    InpRolloverBefore       = 15;               // Minutos antes do rollover
input int                    InpRolloverAfter        = 60;               // Minutos depois do rollover
input bool                   InpCloseBeforeWeekend   = false;             // Ouro: encerrar antes do fim de semana
input int                    InpWeekendCloseMinutes  = 45;               // Minutos antes do fechamento de sexta

input group "09B - CUSTOS E EXECUÇÃO"
input int                    InpMaxSpreadPoints      = 0;                // Spread máximo em pontos (0 = off)
input double                 InpMaxSpreadATR         = 0.25;             // Spread máximo (fração do ATR do gráfico)
input double                 InpMaxSpreadStop        = 0.12;             // Spread máximo (fração do stop)
input double                 InpCommissionPerLot     = 0.0;              // Comissão ida e volta por lote (moeda da conta)
input double                 InpSlippageATR          = 0.03;             // Slippage estimado (ATR)
input double                 InpMaxCostPercent       = 15.0;             // Custo total máximo (% do stop)
input int                    InpMaxDeviationPoints   = 0;                // Desvio máximo (pontos, 0 = automático)
input int                    InpMaxRetries           = 3;                // Tentativas em requote
input double                 InpHighVolRatio         = 2.0;             // ATR/ATR médio: alta volatilidade
input double                 InpLowVolRatio          = 0.55;             // ATR/ATR médio: baixa volatilidade
input int                    InpRegimeConfirmBars    = 2;                // Candles para confirmar mudança de regime
input double                 InpADXRange             = 20.0;             // ADX: lateralização abaixo de
input double                 InpADXTrend             = 25.0;             // ADX: tendência acima de
input double                 InpADXStrong            = 35.0;             // ADX: tendência forte acima de

input group "10 - INTERFACE E LOGS"
input bool                   InpEnableDashboard      = true;             // Painel
input ENUM_SSG_THEME         InpDashboardTheme       = THEME_DARK;       // Tema
input int                    InpDashboardX           = 12;               // Posição X
input int                    InpDashboardY           = 24;               // Posição Y
input double                 InpDashboardScale       = 1.0;              // Escala (0.6 a 2.0)
input ENUM_SSG_VISUAL        InpVisualMode           = VISUAL_SMC;       // Desenhos no gráfico
input bool                   InpShowStructure        = true;             // Mostrar BOS/CHoCH
input bool                   InpShowSMCZones         = true;             // Mostrar FVG e Order Blocks
input bool                   InpCleanZones           = true;             // Zonas limpas: só contorno, as mais próximas do preço
input int                    InpMaxZonesPerType      = 2;                // Zonas limpas: máximo de FVG e de Order Blocks
input bool                   InpShowInvalidZones     = false;            // Mostrar zonas invalidadas
input bool                   InpShowSweeps           = true;             // Mostrar varreduras
input bool                   InpShowSupportRes       = true;             // Mostrar suportes e resistências
input bool                   InpShowPremium          = false;            // Mostrar Premium/Discount
input bool                   InpShowGridLevels       = true;             // Mostrar níveis, preço médio, SL e TP
input bool                   InpShowArrows           = true;             // Mostrar setas de entrada
input color                  InpColorBull            = C'34,197,94';     // Cor compradora
input color                  InpColorBear            = C'239,68,68';     // Cor vendedora
input color                  InpColorFVG             = C'30,64,110';     // Cor do FVG
input color                  InpColorOB              = C'92,64,20';      // Cor do Order Block
input color                  InpColorFVGLine         = C'59,130,246';    // Zonas limpas: contorno do FVG
input color                  InpColorOBLine          = C'217,119,6';     // Zonas limpas: contorno do Order Block
input color                  InpColorNeutral         = C'100,116,139';   // Cor neutra
input bool                   InpEnableCSVLogs        = true;             // Exportar CSV
input bool                   InpSignalLog            = true;             // Diagnóstico: um registro por sinal de cada motor
input ENUM_SSG_LOG_LEVEL     InpLogLevel             = LOG_DETAILED;     // Nível de log
input bool                   InpEnableAlerts         = true;             // Alertas do terminal
input bool                   InpEnablePush           = false;            // Notificação no celular

//+------------------------------------------------------------------+
//| Perfil efetivo: os presets do perfil substituem os inputs        |
//+------------------------------------------------------------------+
SProfile g_prof;

void LoadProfile()
  {
   g_prof.minGridScore   =InpMinimumGridScore;
   g_prof.minPyramidScore=InpMinimumPyramidScore;
   if(InpTradingProfile==PROFILE_CONSERVATIVE)
     {
      g_prof.minScore=80; g_prof.riskTrade=0.25; g_prof.riskBasket=0.50; g_prof.riskOpen=0.75;
      g_prof.dayLoss=1.50; g_prof.weekLoss=3.00; g_prof.maxDD=5.00; g_prof.maxLevels=2;
      g_prof.maxTradesDay=6; g_prof.maxTradesSession=3; g_prof.cooldownMin=30;
     }
   else if(InpTradingProfile==PROFILE_MODERATE)
     {
      g_prof.minScore=70; g_prof.riskTrade=0.50; g_prof.riskBasket=1.00; g_prof.riskOpen=1.50;
      g_prof.dayLoss=2.00; g_prof.weekLoss=4.00; g_prof.maxDD=8.00; g_prof.maxLevels=3;
      g_prof.maxTradesDay=12; g_prof.maxTradesSession=6; g_prof.cooldownMin=10;
     }
   else if(InpTradingProfile==PROFILE_AGGRESSIVE)
     {
      g_prof.minScore=60; g_prof.riskTrade=0.75; g_prof.riskBasket=1.50; g_prof.riskOpen=2.00;
      g_prof.dayLoss=3.00; g_prof.weekLoss=5.00; g_prof.maxDD=10.00; g_prof.maxLevels=4;
      g_prof.maxTradesDay=24; g_prof.maxTradesSession=12; g_prof.cooldownMin=5;
     }
   else
     {
      g_prof.minScore=InpMinimumEntryScore;   g_prof.riskTrade=InpRiskPercent;
      g_prof.riskBasket=InpBasketRiskPercent; g_prof.riskOpen=InpMaxOpenRiskPercent;
      g_prof.dayLoss=InpMaxDailyLossPercent;  g_prof.weekLoss=InpMaxWeeklyLossPercent;
      g_prof.maxDD=InpMaxDrawdownPercent;     g_prof.maxLevels=InpMaxGridPositions;
      g_prof.maxTradesDay=InpMaxTradesPerDay; g_prof.maxTradesSession=InpMaxTradesPerSession;
      g_prof.cooldownMin=InpCooldownMinutes;
     }
   if(g_prof.maxLevels>SSG_MAX_LEVELS) g_prof.maxLevels=SSG_MAX_LEVELS;
   if(g_prof.maxLevels<1)              g_prof.maxLevels=1;
   if(g_prof.riskBasket<g_prof.riskTrade) g_prof.riskBasket=g_prof.riskTrade;
  }

//--- recusa configuracoes perigosas ou incoerentes
bool ValidateInputs(string &err)
  {
   err="";
   if(InpMagicNumber<=0)                                   err="MagicNumber deve ser positivo";
   else if(InpTakeProfitMode==TP_MONEY)                    err="TakeProfitMode: alvo por valor financeiro não está implementado; escolha outro";
   else if(InpSwingLookback<2 || InpSwingLookback>20)      err="SwingLookback deve estar entre 2 e 20";
   else if(InpInternalLookback<1 || InpInternalLookback>InpSwingLookback) err="InternalLookback deve estar entre 1 e SwingLookback";
   else if(InpGridLotDecay<=0.0 || InpGridLotDecay>1.0)    err="GridLotDecay deve estar entre 0 e 1 (martingale proibido)";
   else if(InpPyramidLotFactor<=0.0 || InpPyramidLotFactor>1.0) err="PyramidLotFactor deve estar entre 0 e 1";
   else if(InpMaxGridPositions<1 || InpMaxGridPositions>SSG_MAX_LEVELS) err="MaxGridPositions deve estar entre 1 e 6";
   else if(InpMaxPyramidPositions<1 || InpMaxPyramidPositions>SSG_MAX_LEVELS) err="MaxPyramidPositions deve estar entre 1 e 6";
   else if(InpGridDistanceMultiplier<1.0)                  err="GridDistanceMultiplier deve ser >= 1";
   else if(InpRefineMaxRunATR<=0.0 || InpRefineMaxRunATR>3.0) err="RefineMaxRunATR deve estar entre 0 e 3";
   else if(InpRiskPercent<=0.0 || InpRiskPercent>10.0)     err="RiskPercent deve estar entre 0 e 10";
   else if(InpBasketRiskPercent<=0.0 || InpBasketRiskPercent>10.0) err="BasketRiskPercent deve estar entre 0 e 10";
   else if(InpMaxOpenRiskPercent<=0.0 || InpMaxOpenRiskPercent>20.0) err="MaxOpenRiskPercent deve estar entre 0 e 20";
   else if(InpMaxDailyLossPercent<=0.0 || InpMaxWeeklyLossPercent<=0.0 || InpMaxDrawdownPercent<=0.0) err="Limites de perda devem ser positivos";
   else if(InpMinStopATR<=0.0 || InpMaxStopATR<=InpMinStopATR) err="MaxStopATR deve ser maior que MinStopATR";
   else if(InpPartialClosePercent+InpPartial2Percent>=100.0) err="A soma das parciais deve ser menor que 100%";
   else if(InpHighVolRatio<=InpLowVolRatio)                err="HighVolRatio deve ser maior que LowVolRatio";
   else if(PeriodSeconds(InpEntryTimeframe)>PeriodSeconds(InpConfirmTimeframe) ||
           PeriodSeconds(InpConfirmTimeframe)>PeriodSeconds(InpTrendTimeframe)) err="Timeframes devem crescer: entrada <= confirmação <= tendência";
   else if(InpDayBodyM15<=0.0 || InpDayBodyM5<=0.0 || InpDayStopATR<0.5 || InpDayTargetR<0.5) err="Day trade: corpos devem ser positivos; stop e alvo, no mínimo 0.5";
   else if(InpDayWaitBars<1 || InpDayWaitBars>20 || InpDayMaxMinutes<5 || InpDayStartHour<0 || InpDayEndHour>24 || InpDayStartHour>=InpDayEndHour) err="Day trade: espera de 1 a 20 candles, tempo mínimo de 5 min e início antes do fim (0 a 24)";
   else if(InpImpulseBodyATR<=0.0 || InpImpulseStopATR<0.5 || InpImpulseTrailATR<0.5) err="Impulso: corpo deve ser positivo; stop e trailing, no mínimo 0.5 ATR";
   else if(InpScoreForce<1 || InpScoreForce>12)            err="Pontuação: a força mínima deve estar entre 1 e 12";
   else if(InpScoreMaxSpreadATR<0.0)                       err="Pontuação: o spread máximo não pode ser negativo";
   else if(InpScoreStopBufferATR<0.0 || InpScoreMinStopATR<0.1 || InpScoreMaxStopATR<InpScoreMinStopATR) err="Pontuação: stop máximo deve ser maior ou igual ao mínimo (0.1 ATR ou mais)";
   else if(InpFibLevel<=0.2 || InpFibLevel>=0.9 || InpFibToleranceATR<=0.0 || InpFibMinLegATR<1.0) err="Fibonacci: nível entre 0.2 e 0.9, tolerância positiva e pernada mínima de 1 ATR";
   else if((InpStrategyMode==STRATEGY_ONLY_VIDEO || (InpStrategyMode==STRATEGY_AUTO && InpEnableVideo)) && InpEntryTimeframe!=PERIOD_M1) err="Regra do vídeo: o timeframe de entrada tem de ser M1";
   else if(InpDailyTargetMoney<0.0 || InpDailyProtectMoney<0.0 || InpDailyLossMoney<0.0) err="Metas e limites em dinheiro não podem ser negativos";
   else if(InpMaxZonesPerType<1 || InpMaxZonesPerType>10)  err="MaxZonesPerType deve estar entre 1 e 10";
   else if(InpDashboardScale<0.6 || InpDashboardScale>2.0) err="DashboardScale deve estar entre 0.6 e 2.0";
   double w=InpWeightAlignment+InpWeightStructure+InpWeightFVG+InpWeightOrderBlock+InpWeightSweep+InpWeightCandle+InpWeightRegime+InpWeightVolume+InpWeightPremium;
   if(err=="" && w<=0.0) err="A soma dos pesos do score deve ser positiva";
   return (err=="");
  }

#endif
//+------------------------------------------------------------------+
