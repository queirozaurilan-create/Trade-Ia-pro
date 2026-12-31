//+------------------------------------------------------------------+
//| Defines.mqh - tipos, enums e estruturas compartilhadas           |
//| SMC SMART GRID SNIPER EA                                         |
//+------------------------------------------------------------------+
#ifndef SSG_DEFINES_MQH
#define SSG_DEFINES_MQH

#define SSG_VERSION      "1.77"
#define SSG_CONFIRM_SECONDS 120    // espera minima, com conexao e historico no ar, antes de dar uma ordem como perdida
#define SSG_BLIND_SECONDS 15          // historico ilegivel com parte da posicao ja encerrada: fecha o resto
#define SSG_INCOMPLETE_SECONDS 60     // operacao saiu sem resultado no historico: a partir daqui o painel avisa e aceita DESTRAVAR
#define SSG_NAME         "TRADE IA PRO"
#define SSG_TAG          "SSG"
#define SSG_EXC          4            // diferencas de saldo aceitas e guardadas separadas
#define SSG_MAX_GV       63           // limite do MT5 para nome de variavel global
#define SSG_MAX_LEVELS   6      // limite absoluto de posicoes por cesta
#define SSG_MAX_IDS      16     // historico de position ids por cesta
#define SSG_COMPONENTS   9      // componentes do score
#define SSG_STRATEGIES   10
#define SSG_REGIMES      6
#define SSG_SESSIONS     4
#define SSG_MAGIC_SPAN   10     // magic base .. base+9 pertencem ao EA

//--- perfis e modos -------------------------------------------------
enum ENUM_SSG_PROFILE
  {
   PROFILE_CUSTOM=0,        // Personalizado (usa os inputs)
   PROFILE_CONSERVATIVE=1,  // Conservador
   PROFILE_MODERATE=2,      // Moderado
   PROFILE_AGGRESSIVE=3     // Agressivo
  };

enum ENUM_SSG_DIRECTION
  {
   DIRECTION_BOTH=0,        // Compra e venda
   DIRECTION_BUY=1,         // Somente compra
   DIRECTION_SELL=2         // Somente venda
  };

enum ENUM_SSG_STRATEGY_MODE
  {
   STRATEGY_AUTO=0,         // Automatico (pelo regime)
   STRATEGY_ONLY_SCALP=1,   // Somente A - SMC Scalping
   STRATEGY_ONLY_TREND=2,   // Somente B - Trend Following
   STRATEGY_ONLY_GRID=3,    // Somente C - Smart Grid
   STRATEGY_ONLY_BREAKOUT=4,// Somente D - Breakout
   STRATEGY_ONLY_REVERSAL=5,// Somente E - Liquidity Reversal
   STRATEGY_ONLY_IMPULSE=6, // Somente F - Impulso H4
   STRATEGY_ONLY_SCORE=7,   // Somente G - Pontuacao tecnica (H4 ou recuo em M15)
   STRATEGY_ONLY_DAY=8,     // Somente H - Day trade M15/M5
   STRATEGY_ONLY_FIB=9,     // Somente I - Fibonacci 61,8% (experimental)
   STRATEGY_ONLY_VIDEO=10   // Somente J - Regra do video (experimental)
  };

enum ENUM_SSG_SCORE_ENTRY
  {
   SCORE_ENTRY_FORCE=0,     // Nota minima (H4)
   SCORE_ENTRY_PULLBACK=1   // Recuo a SMA 20 com M15, H1 e H4 alinhados
  };

enum ENUM_SSG_STRATEGY
  {
   STRAT_NONE=0,
   STRAT_SCALP=1,
   STRAT_TREND=2,
   STRAT_GRID=3,
   STRAT_BREAKOUT=4,
   STRAT_REVERSAL=5,
   STRAT_IMPULSE=6,
   STRAT_SCORE=7,
   STRAT_DAY=8,
   STRAT_FIB=9,
   STRAT_VIDEO=10
  };
//--- estrategias com stop, alvo e saida proprios (nao usam score SMC, parciais, break-even nem trailing geral)
bool SelfManaged(const int strat) { return (strat==STRAT_IMPULSE || strat==STRAT_SCORE || strat==STRAT_DAY || strat==STRAT_VIDEO); }
//--- so ha 10 numeros magicos por grafico: a decima estrategia usa o final 0, que estava livre
int MagicOffset(const int strat) { return strat%SSG_MAGIC_SPAN; }
int StrategyOfMagic(const long offset) { return offset==0 ? STRAT_VIDEO : (int)offset; }

enum ENUM_SSG_REGIME
  {
   REGIME_UNKNOWN=0,
   REGIME_TREND_UP=1,
   REGIME_TREND_DOWN=2,
   REGIME_RANGE=3,
   REGIME_HIGH_VOL=4,
   REGIME_LOW_VOL=5,
   REGIME_TRANSITION=6
  };

enum ENUM_SSG_GRID_MODE
  {
   GRID_OFF=0,              // Desativado
   GRID_FIXED=1,            // Distancia fixa (pontos)
   GRID_ATR=2,              // Dinamico por ATR
   GRID_PROGRESSIVE=3,      // ATR com espacamento progressivo
   GRID_STRUCTURAL=4,       // Dividido dentro da zona estrutural
   GRID_HYBRID=5            // Hibrido ATR + estrutura
  };

enum ENUM_SSG_GRID_LOT
  {
   GRID_LOT_EQUAL=0,        // Lotes iguais
   GRID_LOT_DECREASING=1    // Lotes decrescentes
  };

enum ENUM_SSG_GRID_TP
  {
   GRID_TP_R=0,             // Multiplo de risco (R)
   GRID_TP_MONEY=1,         // Valor financeiro
   GRID_TP_PERCENT=2,       // Percentual do patrimonio
   GRID_TP_POINTS=3,        // Pontos a partir do preco medio
   GRID_TP_ATR=4,           // Multiplo do ATR
   GRID_TP_LIQUIDITY=5      // Proxima liquidez
  };

enum ENUM_SSG_LOT_MODE
  {
   LOT_FIXED=0,             // Lote fixo
   LOT_BALANCE=1,           // Proporcional ao saldo
   LOT_EQUITY=2,            // Proporcional ao patrimonio
   LOT_RISK=3,              // Percentual de risco
   LOT_MARGIN=4,            // Margem financeira alvo
   LOT_STEPS=5,             // Faixas de patrimonio
   LOT_PROFIT=6             // Proporcional ao lucro realizado
  };

enum ENUM_SSG_SL_MODE
  {
   SL_STRUCTURE=0,          // Estrutural (zona, swing, varredura)
   SL_ATR=1,                // Multiplo do ATR
   SL_FIXED=2,              // Pontos fixos
   SL_ZONE=3,               // Invalidacao do FVG / Order Block
   SL_MONEY=4               // Financeiro (valor com o lote fixo)
  };

enum ENUM_SSG_TP_MODE
  {
   TP_RR=0,                 // Relacao risco-retorno
   TP_ATR=1,                // Multiplo do ATR
   TP_FIXED=2,              // Pontos fixos
   TP_LIQUIDITY=3,          // Proxima liquidez
   TP_STRUCTURE=4,          // Ultimo extremo estrutural
   TP_MONEY=5               // Valor financeiro
  };

enum ENUM_SSG_BE_MODE
  {
   BE_R=0,                  // Multiplo de risco
   BE_ATR=1,                // Multiplo do ATR
   BE_POINTS=2,             // Pontos
   BE_TARGET_PERCENT=3      // Percentual do alvo
  };

enum ENUM_SSG_TRAIL_MODE
  {
   TRAIL_ATR=0,             // ATR
   TRAIL_FIXED=1,           // Pontos fixos
   TRAIL_STRUCTURE=2,       // Estrutural
   TRAIL_MA=3,              // Media movel (EMA20)
   TRAIL_PEAK=4             // Devolucao maxima do lucro de pico
  };

enum ENUM_SSG_PROFIT_SCOPE
  {
   PROFIT_BY_DAY=0,         // Por dia
   PROFIT_BY_SESSION=1      // Por sessão (Ásia, Londres, Nova York)
  };
enum ENUM_SSG_NEWS_POLICY
  {
   NEWS_POLICY_BLOCK=0,     // Bloquear novas entradas
   NEWS_POLICY_REDUCE=1,    // Operar com metade do risco
   NEWS_POLICY_ALLOW=2      // Permitir (apenas registra)
  };

enum ENUM_SSG_GMT_MODE
  {
   GMT_AUTO=0,              // Automatico (ao vivo); manual no tester
   GMT_MANUAL=1             // Manual
  };

enum ENUM_SSG_DST_RULE
  {
   DST_NONE=0,              // Servidor sem horario de verao
   DST_US=1,                // Regra dos EUA
   DST_EU=2                 // Regra da Europa
  };

enum ENUM_SSG_LOG_LEVEL
  {
   LOG_BASIC=0,             // Basico
   LOG_DETAILED=1,          // Detalhado
   LOG_DEBUG=2              // Debug
  };

enum ENUM_SSG_THEME
  {
   THEME_DARK=0,            // Grafite
   THEME_BLACK=1            // Preto
  };

enum ENUM_SSG_VISUAL
  {
   VISUAL_CLEAN=0,          // Limpo (so a operacao)
   VISUAL_SMC=1,            // SMC essencial
   VISUAL_FULL=2,           // SMC completo
   VISUAL_CUSTOM=3          // Personalizado (usa cada opcao abaixo)
  };

enum ENUM_SSG_ASSET
  {
   ASSET_OTHER=0,
   ASSET_BTC=1,
   ASSET_XAU=2,
   ASSET_ETH=3
  };

enum ENUM_SSG_BASKET_MODE
  {
   BASKET_SINGLE=0,
   BASKET_GRID=1,
   BASKET_PYRAMID=2
  };

//--- codigos de bloqueio --------------------------------------------
enum ENUM_SSG_BLOCK
  {
   BLOCK_NONE=0,
   BLOCK_DISABLED,
   BLOCK_PAUSED,
   BLOCK_REAL_ACCOUNT,
   BLOCK_NOT_CONNECTED,
   BLOCK_TRADE_NOT_ALLOWED,
   BLOCK_DATA_UNAVAILABLE,
   BLOCK_RECOVERY,
   BLOCK_EMERGENCY,
   BLOCK_DAILY_LOSS,
   BLOCK_WEEKLY_LOSS,
   BLOCK_DRAWDOWN,
   BLOCK_DAILY_TARGET,
   BLOCK_CONSECUTIVE_LOSSES,
   BLOCK_MAX_TRADES_DAY,
   BLOCK_MAX_TRADES_SESSION,
   BLOCK_COOLDOWN,
   BLOCK_MARKET_CLOSED,
   BLOCK_SESSION,
   BLOCK_ROLLOVER,
   BLOCK_WEEKEND,
   BLOCK_NEWS,
   BLOCK_NEWS_UNAVAILABLE,
   BLOCK_HIGH_SPREAD,
   BLOCK_COST_TOO_HIGH,
   BLOCK_HIGH_VOLATILITY,
   BLOCK_LOW_VOLATILITY,
   BLOCK_NO_SETUP,
   BLOCK_NO_TREND,
   BLOCK_DIRECTION,
   BLOCK_STRUCTURE_INVALID,
   BLOCK_ZONE_USED,
   BLOCK_LOW_SCORE,
   BLOCK_INVALID_STOP,
   BLOCK_LOW_RR,
   BLOCK_MIN_LOT_RISK,
   BLOCK_OPEN_RISK,
   BLOCK_EXPOSURE,
   BLOCK_LOW_MARGIN,
   BLOCK_MAX_POSITIONS,
   BLOCK_GRID_LIMIT,
   BLOCK_GRID_OFF,
   BLOCK_GRID_WAIT_CONFIRM,
   BLOCK_DUPLICATE_ORDER,
   BLOCK_FOREIGN_POSITION,
   BLOCK_ORDER_REJECTED,
   BLOCK_ORDER_UNCERTAIN,
   BLOCK_REFINE_EXPIRED,
   BLOCK_NO_PRESET,
   BLOCK_HOLD,
   BLOCK_OUTRANKED,
   BLOCK_VIDEO_RULE,
   BLOCK_COUNT
  };

string BlockToString(const int code)
  {
   switch(code)
     {
      case BLOCK_NONE:               return "OK";
      case BLOCK_DISABLED:           return "BLOCK_DISABLED";
      case BLOCK_PAUSED:             return "BLOCK_PAUSED";
      case BLOCK_REAL_ACCOUNT:       return "BLOCK_REAL_ACCOUNT";
      case BLOCK_NOT_CONNECTED:      return "BLOCK_NOT_CONNECTED";
      case BLOCK_TRADE_NOT_ALLOWED:  return "BLOCK_TRADE_NOT_ALLOWED";
      case BLOCK_DATA_UNAVAILABLE:   return "BLOCK_DATA_UNAVAILABLE";
      case BLOCK_RECOVERY:           return "BLOCK_RECOVERY";
      case BLOCK_EMERGENCY:          return "BLOCK_EMERGENCY";
      case BLOCK_DAILY_LOSS:         return "BLOCK_DAILY_LOSS";
      case BLOCK_WEEKLY_LOSS:        return "BLOCK_WEEKLY_LOSS";
      case BLOCK_DRAWDOWN:           return "BLOCK_DRAWDOWN";
      case BLOCK_DAILY_TARGET:       return "BLOCK_DAILY_TARGET";
      case BLOCK_CONSECUTIVE_LOSSES: return "BLOCK_CONSECUTIVE_LOSSES";
      case BLOCK_MAX_TRADES_DAY:     return "BLOCK_MAX_TRADES_DAY";
      case BLOCK_MAX_TRADES_SESSION: return "BLOCK_MAX_TRADES_SESSION";
      case BLOCK_COOLDOWN:           return "BLOCK_COOLDOWN";
      case BLOCK_MARKET_CLOSED:      return "BLOCK_MARKET_CLOSED";
      case BLOCK_SESSION:            return "BLOCK_SESSION";
      case BLOCK_ROLLOVER:           return "BLOCK_ROLLOVER";
      case BLOCK_WEEKEND:            return "BLOCK_WEEKEND";
      case BLOCK_NEWS:               return "BLOCK_NEWS";
      case BLOCK_NEWS_UNAVAILABLE:   return "BLOCK_NEWS_UNAVAILABLE";
      case BLOCK_HIGH_SPREAD:        return "BLOCK_HIGH_SPREAD";
      case BLOCK_COST_TOO_HIGH:      return "BLOCK_COST_TOO_HIGH";
      case BLOCK_HIGH_VOLATILITY:    return "BLOCK_HIGH_VOLATILITY";
      case BLOCK_LOW_VOLATILITY:     return "BLOCK_LOW_VOLATILITY";
      case BLOCK_NO_SETUP:           return "BLOCK_NO_SETUP";
      case BLOCK_NO_TREND:           return "BLOCK_NO_TREND";
      case BLOCK_DIRECTION:          return "BLOCK_DIRECTION";
      case BLOCK_STRUCTURE_INVALID:  return "BLOCK_STRUCTURE_INVALID";
      case BLOCK_ZONE_USED:          return "BLOCK_ZONE_USED";
      case BLOCK_LOW_SCORE:          return "BLOCK_LOW_SCORE";
      case BLOCK_INVALID_STOP:       return "BLOCK_INVALID_STOP";
      case BLOCK_LOW_RR:             return "BLOCK_LOW_RR";
      case BLOCK_VIDEO_RULE:         return "BLOCK_VIDEO_RULE";
      case BLOCK_MIN_LOT_RISK:       return "BLOCK_MIN_LOT_RISK";
      case BLOCK_OPEN_RISK:          return "BLOCK_OPEN_RISK";
      case BLOCK_EXPOSURE:           return "BLOCK_EXPOSURE";
      case BLOCK_LOW_MARGIN:         return "BLOCK_LOW_MARGIN";
      case BLOCK_MAX_POSITIONS:      return "BLOCK_MAX_POSITIONS";
      case BLOCK_GRID_LIMIT:         return "BLOCK_GRID_LIMIT";
      case BLOCK_GRID_OFF:           return "BLOCK_GRID_OFF";
      case BLOCK_GRID_WAIT_CONFIRM:  return "BLOCK_GRID_WAIT_CONFIRM";
      case BLOCK_DUPLICATE_ORDER:    return "BLOCK_DUPLICATE_ORDER";
      case BLOCK_FOREIGN_POSITION:   return "BLOCK_FOREIGN_POSITION";
      case BLOCK_ORDER_REJECTED:     return "BLOCK_ORDER_REJECTED";
      case BLOCK_ORDER_UNCERTAIN:    return "BLOCK_ORDER_UNCERTAIN";
      case BLOCK_REFINE_EXPIRED:     return "BLOCK_REFINE_EXPIRED";
      case BLOCK_NO_PRESET:          return "BLOCK_NO_PRESET";
      case BLOCK_HOLD:               return "BLOCK_HOLD";
      case BLOCK_OUTRANKED:          return "BLOCK_OUTRANKED";
     }
   return "BLOCK_UNKNOWN";
  }

//--- descricao amigavel, usada no painel
string BlockToText(const int code)
  {
   switch(code)
     {
      case BLOCK_NONE:               return "Liberado";
      case BLOCK_DISABLED:           return "Negociação desativada nos inputs";
      case BLOCK_PAUSED:             return "Só análise, ordens desligadas";
      case BLOCK_REAL_ACCOUNT:       return "Conta real não autorizada";
      case BLOCK_NOT_CONNECTED:      return "Sem conexão com a corretora";
      case BLOCK_TRADE_NOT_ALLOWED:  return "Algo Trading desativado";
      case BLOCK_DATA_UNAVAILABLE:   return "Aguardando histórico de dados";
      case BLOCK_RECOVERY:           return "Estado recuperado parcialmente";
      case BLOCK_EMERGENCY:          return "Parada de emergência ativa";
      case BLOCK_DAILY_LOSS:         return "Limite de perda diária";
      case BLOCK_WEEKLY_LOSS:        return "Limite de perda semanal";
      case BLOCK_DRAWDOWN:           return "Drawdown máximo atingido";
      case BLOCK_DAILY_TARGET:       return "Lucro protegido";
      case BLOCK_CONSECUTIVE_LOSSES: return "Pausa por perdas seguidas";
      case BLOCK_MAX_TRADES_DAY:     return "Limite diário de operações";
      case BLOCK_MAX_TRADES_SESSION: return "Limite de operações da sessão";
      case BLOCK_COOLDOWN:           return "Aguardando cooldown";
      case BLOCK_MARKET_CLOSED:      return "Mercado fechado";
      case BLOCK_SESSION:            return "Fora da sessão permitida";
      case BLOCK_ROLLOVER:           return "Proteção de rollover";
      case BLOCK_WEEKEND:            return "Proteção de fim de semana";
      case BLOCK_NEWS:               return "Janela de notícia";
      case BLOCK_NEWS_UNAVAILABLE:   return "Calendário indisponível";
      case BLOCK_HIGH_SPREAD:        return "Spread elevado";
      case BLOCK_COST_TOO_HIGH:      return "Custo alto para o stop";
      case BLOCK_HIGH_VOLATILITY:    return "Volatilidade excessiva";
      case BLOCK_LOW_VOLATILITY:     return "Volatilidade insuficiente";
      case BLOCK_NO_SETUP:           return "Sem setup válido no candle";
      case BLOCK_NO_TREND:           return "Sem tendência alinhada";
      case BLOCK_DIRECTION:          return "Direção não permitida";
      case BLOCK_STRUCTURE_INVALID:  return "Estrutura invalidada";
      case BLOCK_ZONE_USED:          return "Zona já utilizada";
      case BLOCK_LOW_SCORE:          return "Score abaixo do mínimo";
      case BLOCK_INVALID_STOP:       return "Stop inválido";
      case BLOCK_LOW_RR:             return "Risco-retorno insuficiente";
      case BLOCK_VIDEO_RULE:         return "A regra do vídeo recusou o sinal";
      case BLOCK_MIN_LOT_RISK:       return "Lote mínimo excede o risco";
      case BLOCK_OPEN_RISK:          return "Risco aberto no limite";
      case BLOCK_EXPOSURE:           return "Exposição no limite";
      case BLOCK_LOW_MARGIN:         return "Margem insuficiente";
      case BLOCK_MAX_POSITIONS:      return "Limite de posições";
      case BLOCK_GRID_LIMIT:         return "Todos os níveis usados";
      case BLOCK_GRID_OFF:           return "Expansão do grid desligada";
      case BLOCK_GRID_WAIT_CONFIRM:  return "Aguardando confirmação estrutural para próximo nível";
      case BLOCK_DUPLICATE_ORDER:    return "Ordem duplicada evitada";
      case BLOCK_FOREIGN_POSITION:   return "Posição de terceiros (conta netting)";
      case BLOCK_ORDER_REJECTED:     return "Ordem recusada pela corretora";
      case BLOCK_ORDER_UNCERTAIN:    return "Confirmando ordem enviada";
      case BLOCK_REFINE_EXPIRED:     return "Refinamento M1 não confirmou";
      case BLOCK_NO_PRESET:          return "Sem preset deste ativo: carregue o arquivo .set";
      case BLOCK_HOLD:               return "Pausado por você";
      case BLOCK_OUTRANKED:          return "Outro motor foi escolhido neste candle";
     }
   return "Desconhecido";
  }

string StrategyToString(const int s)
  {
   switch(s)
     {
      case STRAT_SCALP:    return "SMC Scalping";
      case STRAT_TREND:    return "SMC Pullback";
      case STRAT_GRID:     return "Smart Grid";
      case STRAT_BREAKOUT: return "Breakout";
      case STRAT_REVERSAL: return "Liquidity Reversal";
      case STRAT_IMPULSE:  return "Impulso";
      case STRAT_SCORE:    return "Pontuação";
      case STRAT_DAY:      return "Day trade M15/M5";
      case STRAT_FIB:      return "Fibonacci 61,8%";
      case STRAT_VIDEO:    return "Regra do vídeo";
     }
   return "-";
  }
//--- nenhum motor intradiario passou no criterio de aprovacao: o painel e o diagnostico dizem isso
bool StrategyApproved(const int s) { return s==STRAT_IMPULSE; }
//--- sinais cuja entrada pode ser dividida em cesta (InpGridAllEngines). Rompimento fica de fora: preco medio contra um rompimento falho so aumenta a perda
bool GridCapable(const int s) { return s==STRAT_SCALP || s==STRAT_TREND || s==STRAT_REVERSAL || s==STRAT_FIB; }

string RegimeToString(const int r)
  {
   switch(r)
     {
      case REGIME_TREND_UP:   return "Tendência de alta";
      case REGIME_TREND_DOWN: return "Tendência de baixa";
      case REGIME_RANGE:      return "Lateral";
      case REGIME_HIGH_VOL:   return "Alta volatilidade";
      case REGIME_LOW_VOL:    return "Baixa volatilidade";
      case REGIME_TRANSITION: return "Transição";
     }
   return "Calculando";
  }

string DirToString(const int d)
  {
   if(d>0) return "BUY";
   if(d<0) return "SELL";
   return "-";
  }

string BasketModeToString(const int m)
  {
   if(m==BASKET_GRID)    return "GRID";
   if(m==BASKET_PYRAMID) return "PIRAMIDE";
   return "UNICA";
  }

//--- componentes do score -------------------------------------------
enum ENUM_SSG_COMPONENT
  {
   COMP_ALIGN=0,
   COMP_STRUCTURE=1,
   COMP_FVG=2,
   COMP_OB=3,
   COMP_SWEEP=4,
   COMP_CANDLE=5,
   COMP_REGIME=6,
   COMP_VOLUME=7,
   COMP_PD=8
  };

//--- estruturas SMC -------------------------------------------------
enum ENUM_SSG_ZONE_TYPE  { ZONE_FVG=0, ZONE_OB=1 };
enum ENUM_SSG_ZONE_STATE { ZSTATE_ACTIVE=0, ZSTATE_MITIGATED=1, ZSTATE_EXHAUSTED=2, ZSTATE_EXPIRED=3, ZSTATE_INVALID=4 };
enum ENUM_SSG_EVENT_TYPE { EVENT_BOS=0, EVENT_CHOCH=1, EVENT_SWEEP=2 };
enum ENUM_SSG_LIQ_KIND   { LIQ_SWING=0, LIQ_EQUAL=1, LIQ_DAY=2, LIQ_SESSION=3 };

struct SSwing
  {
   double            price;
   datetime          time;
   bool              isHigh;
  };

struct SZone
  {
   int               type;        // ENUM_SSG_ZONE_TYPE
   int               dir;         // +1 comprador, -1 vendedor
   int               state;       // ENUM_SSG_ZONE_STATE
   double            top;
   double            bottom;
   datetime          time;        // candle de origem
   datetime          confirmed;   // candle que confirmou a zona
   datetime          ended;       // candle que encerrou a validade (0 = ativa)
   int               age;
   int               touches;
   double            fill;        // 0..1 mitigacao maxima
   bool              inside;
   bool              external;    // OB originado de rompimento externo
   long              lastTouch;   // sequencia do ultimo toque
   bool              conf;        // veio do timeframe de confirmacao

   void              Reset()
     {
      type=ZONE_FVG; dir=0; state=ZSTATE_ACTIVE; top=0.0; bottom=0.0; time=0; confirmed=0; ended=0;
      age=0; touches=0; fill=0.0; inside=false; external=false; lastTouch=-1000000; conf=false;
     }
  };

struct SLiquidity
  {
   double            price;
   bool              isHigh;
   int               kind;
   datetime          time;
   bool              active;
  };

struct SStructEvent
  {
   int               type;        // ENUM_SSG_EVENT_TYPE
   int               dir;
   bool              external;
   double            level;
   double            extreme;
   double            quality;     // 0..1
   datetime          origin;      // tempo do nivel rompido/varrido
   datetime          time;        // candle fechado que confirmou
   long              seq;

   void              Reset()
     {
      type=EVENT_BOS; dir=0; external=false; level=0.0; extreme=0.0; quality=0.0; origin=0; time=0; seq=-1000000;
     }
  };

//--- sinal e plano --------------------------------------------------
struct SSignal
  {
   bool              valid;
   int               strategy;
   int               dir;
   double            score;
   double            comp[SSG_COMPONENTS];
   double            sl;          // stop estrutural bruto
   double            tpHint;      // alvo de liquidez/estrutura (0 = nenhum); Pontuação: máxima/mínima de 50 candles
   datetime          barTime;
   datetime          zoneTime;
   double            zoneTop;
   double            zoneBottom;
   string            zoneName;    // o que a zona e: "OB M5", "FVG M15", "Fibonacci 61,8%"... vazio = sem zona
   double            legA;        // Fibonacci: inicio e fim da pernada usada
   double            legB;
   datetime          legTimeA;
   datetime          legTimeB;
   double            refPrice;    // fechamento do candle do sinal
   int               block;       // motivo quando nao valido
   string            note;

   void              Reset()
     {
      valid=false; strategy=STRAT_NONE; dir=0; score=0.0; sl=0.0; tpHint=0.0;
      barTime=0; zoneTime=0; zoneTop=0.0; zoneBottom=0.0; refPrice=0.0;
      zoneName=""; legA=0.0; legB=0.0; legTimeA=0; legTimeB=0;
      block=BLOCK_NO_SETUP; note="";
      for(int i=0;i<SSG_COMPONENTS;i++) comp[i]=0.0;
     }
  };

struct SPlan
  {
   int               levels;
   double            price[SSG_MAX_LEVELS];
   double            lots[SSG_MAX_LEVELS];
   double            spacing;
   double            atr;
   double            sl;
   double            tp;
   double            risk;        // perda maxima planejada (moeda da conta)
   double            margin;
   double            costPerLot;
   double            room;        // perda maxima da primeira ordem, no preco em que ela sair
   double            minEquity;   // patrimonio minimo estimado para o lote minimo

   void              Reset()
     {
      levels=0; spacing=0.0; atr=0.0; sl=0.0; tp=0.0; risk=0.0; margin=0.0; costPerLot=0.0; room=0.0; minEquity=0.0;
      for(int i=0;i<SSG_MAX_LEVELS;i++) { price[i]=0.0; lots[i]=0.0; }
     }
  };

//--- parametros efetivos do perfil ----------------------------------
struct SProfile
  {
   double            minScore;
   double            minGridScore;
   double            minPyramidScore;
   double            riskTrade;
   double            riskBasket;
   double            riskOpen;
   double            dayLoss;
   double            weekLoss;
   double            maxDD;
   int               maxLevels;
   int               maxTradesDay;
   int               maxTradesSession;
   int               cooldownMin;
  };

//--- resultado de cesta ---------------------------------------------
struct SBasketResult
  {
   long              id;
   int               strategy;
   int               mode;
   int               dir;
   int               regime;
   int               session;
   int               positions;
   double            lots;
   double            net;
   double            gross;
   double            costs;
   double            risk;
   double            r;
   double            score;
   double            maxFloatProfit;
   double            maxFloatLoss;
   datetime          openTime;
   datetime          closeTime;
   string            reason;
  };

//--- espaco desta conta no terminal: numero da conta + servidor. O mesmo numero pode existir em dois servidores
string TextTag(const string s)
  {
   uint h=2166136261;
   int n=StringLen(s);
   for(int i=0;i<n;i++) h=(h^(uint)StringGetCharacter(s,i))*16777619;
   return StringFormat("%06X",(h>>24)^(h&0xFFFFFF));
  }
string OldSpace()     { return SSG_TAG+"_"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))+"_"; }      // ate a V1.61, sem servidor
string AccountSpace() { return OldSpace()+TextTag(AccountInfoString(ACCOUNT_SERVER))+"_"; }

//--- segunda marca do servidor, 48 bits por outra conta: se o prefixo de seis letras coincidir entre dois servidores, denuncia
double ServerMark()
  {
   string s=AccountInfoString(ACCOUNT_SERVER);
   uint a=5381,b=0;
   int n=StringLen(s);
   for(int i=0;i<n;i++) { uint c=(uint)StringGetCharacter(s,i); a=a*33+c; b=(b*131+c)&0xFFFF; }
   return (double)a*65536.0+(double)b+1.0;
  }

double ClampD(const double v,const double lo,const double hi)
  {
   if(v<lo) return lo;
   if(v>hi) return hi;
   return v;
  }

#endif
//+------------------------------------------------------------------+
