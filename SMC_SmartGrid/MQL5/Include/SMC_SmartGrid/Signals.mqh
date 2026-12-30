//+------------------------------------------------------------------+
//| Signals.mqh - SMC Signal Engine + Signal Score Engine            |
//|                                                                  |
//| Cada estrategia tem pre-requisitos objetivos (setup). O score    |
//| mede a confluencia. Componentes por estrategia:                  |
//|   REQ   entra no denominador (falta = perde pontos)              |
//|   BONUS soma quando existe, nao penaliza quando falta            |
//|   NA    nao se aplica (ex.: varredura em um rompimento)          |
//| Com InpStrictScore=true todos sao REQ (tabela literal de 100).   |
//+------------------------------------------------------------------+
#ifndef SSG_SIGNALS_MQH
#define SSG_SIGNALS_MQH
#include "Score.mqh"
#include "DayTrade.mqh"
#include "VideoRule.mqh"

#define CK_NA    0
#define CK_REQ   1
#define CK_BONUS 2

struct SBannedZone
  {
   int               dir;
   double            top;
   double            bottom;
   datetime          until;
  };

//--- botao GRID do painel: desligado, nenhuma cesta nova e nenhum nivel novo
bool g_gridOn=true;

//--- um sinal formado e o que aconteceu com ele
struct SCandidate
  {
   SSignal           s;
   int               code;        // BLOCK_NONE = passou pelos filtros do motor
   int               better;      // motor que venceu este candle; 0 = nenhum
  };

class CSignalEngine
  {
private:
   SCandidate        m_cand[];    // sinais formados na ultima avaliacao
   SBannedZone       m_ban[];
   CVwap             m_vwap;
   double            m_brkLevel[2];      // breakout aguardando reteste [0]=venda [1]=compra
   long              m_brkSeq[2];
   double            m_brkStop[2];

   double            Weight(const int c) const
     {
      switch(c)
        {
         case COMP_ALIGN:     return InpWeightAlignment;
         case COMP_STRUCTURE: return InpWeightStructure;
         case COMP_FVG:       return InpWeightFVG;
         case COMP_OB:        return InpWeightOrderBlock;
         case COMP_SWEEP:     return InpWeightSweep;
         case COMP_CANDLE:    return InpWeightCandle;
         case COMP_REGIME:    return InpWeightRegime;
         case COMP_VOLUME:    return InpWeightVolume;
         case COMP_PD:        return InpWeightPremium;
        }
      return 0.0;
     }
   int               Kind(const int strat,const int c) const
     {
      if(InpStrictScore) return CK_REQ;
      bool enabled=true;
      if(c==COMP_FVG)   enabled=InpEnableFVG;
      if(c==COMP_OB)    enabled=InpEnableOrderBlocks;
      if(c==COMP_SWEEP) enabled=InpEnableLiquiditySweep;
      if(c==COMP_PD)    enabled=InpEnablePremiumDiscount;
      if(!enabled) return CK_NA;
      if(c==COMP_FVG || c==COMP_OB) return (strat==STRAT_BREAKOUT && c==COMP_OB) ? CK_NA : CK_BONUS;
      if(c==COMP_SWEEP) return strat==STRAT_REVERSAL ? CK_REQ : (strat==STRAT_BREAKOUT ? CK_NA : CK_BONUS);
      if(c==COMP_PD)    return strat==STRAT_BREAKOUT ? CK_NA : CK_REQ;
      return CK_REQ;
     }

   //--- componentes, todos em 0..1 -----------------------------------
   double            FAlign(const int dir) const
     {
      double h=ClampD((g_regime.trendVotes*dir+5)/10.0,0.0,1.0);
      double c=ClampD((g_regime.confVotes*dir+5)/10.0,0.0,1.0);
      double v=0.6*h+0.4*c;
      if(InpUseMacroFilter && g_regime.macroDir==-dir) v*=0.5;
      return v;
     }
   double            FStructure(const int dir) const
     {
      int ext=g_sEntry.BarsSinceBreak(dir,true),in=g_sEntry.BarsSinceBreak(dir,false);
      double v=0.0;
      if(ext<=InpStructureRecency) v=1.0-0.4*ext/MathMax(1,InpStructureRecency);
      if(in<=InpStructureRecency)  v=MathMax(v,0.7-0.3*in/MathMax(1,InpStructureRecency));
      if(g_sEntry.BarsSinceBreak(-dir,true)<ext && g_sEntry.Trend(true)==-dir) v*=0.6;
      if(v<0.5 && g_sConf.Trend(true)==dir) v=0.5;     // estrutura maior intacta
      return v;
     }
   double            FCandle(const int dir) const
     {
      MqlRates a,b;
      if(!g_sEntry.Bar(0,a) || !g_sEntry.Bar(1,b)) return 0.0;
      double rng=a.high-a.low;
      if(rng<=0.0) return 0.0;
      double body=(a.close-a.open)*dir;
      double closePos=(dir>0 ? a.close-a.low : a.high-a.close)/rng;
      double wick=(dir>0 ? MathMin(a.open,a.close)-a.low : a.high-MathMax(a.open,a.close))/rng;
      if(body>0.0 && (b.close-b.open)*dir<0.0 && (a.close-b.open)*dir>=0.0) return 1.0;   // engolfo
      if(wick>=0.5 && closePos>=0.6)      return 0.9;                                      // rejeicao
      if(body/rng>=0.6 && closePos>=0.7)  return 0.8;                                      // corpo forte
      if(body>0.0 && closePos>=0.5)       return 0.5;
      return 0.0;
     }
   double            FRegime(const int strat,const int dir) const
     {
      int r=g_regime.Current();
      int rd=g_regime.RegimeDir();
      double v=0.5;
      if(rd!=0)
        {
         if(rd!=dir) v=0.0;
         else if(strat==STRAT_TREND || strat==STRAT_BREAKOUT) v=1.0;
         else if(strat==STRAT_SCALP || strat==STRAT_FIB) v=0.9;
         else v=0.7;
        }
      else if(r==REGIME_RANGE)      v=(strat==STRAT_GRID || strat==STRAT_REVERSAL ? 1.0 : (strat==STRAT_SCALP ? 0.6 : 0.3));
      else if(r==REGIME_TRANSITION) v=(strat==STRAT_REVERSAL ? 0.7 : 0.6);
      else if(r==REGIME_HIGH_VOL)   v=(strat==STRAT_REVERSAL ? 0.5 : 0.3);
      else if(r==REGIME_LOW_VOL)    v=(strat==STRAT_BREAKOUT ? 0.8 : 0.2);
      return v;
     }
   double            FVolume(const int strat,const int dir) const
     {
      MqlRates a,b;
      if(!g_sEntry.Bar(0,a)) return 0.0;
      double sum=0.0;
      int n=0;
      for(int i=1;i<=20;i++)
         if(g_sEntry.Bar(i,b)) { sum+=Vol(b); n++; }
      double v=0.0;
      if(n>0 && sum>0.0) v+=0.5*ClampD((Vol(a)/(sum/n)-0.7)/0.6,0.0,1.0);
      double mom=(g_iEntry.rsi-g_iEntry.rsiPrev)*dir;
      if(mom>0.0) v+=0.3;
      double vw=m_vwap.Value();
      if(vw>0.0)
        {
         bool above=((a.close-vw)*dir>0.0);
         //--- continuacao: lado certo da VWAP; retorno a media: do lado esticado
         if(strat==STRAT_GRID || strat==STRAT_REVERSAL) { if(!above) v+=0.2; }
         else if(above) v+=0.2;
        }
      return ClampD(v,0.0,1.0);
     }
   double            Vol(const MqlRates &r) const { return r.real_volume>0 ? (double)r.real_volume : (double)r.tick_volume; }
   double            FPremium(const int strat,const int dir) const
     {
      double p=(strat==STRAT_GRID || strat==STRAT_REVERSAL) ? g_sConf.RangePosition(g_sym.bid) : g_sEntry.RangePosition(g_sym.bid);
      if(dir<0) p=1.0-p;
      if(p<=0.50) return 1.0;
      if(p<=0.62) return 0.5;
      return 0.0;
     }
   double            FSweep(const int dir) const
     {
      SStructEvent e;
      e.Reset();
      double v=0.0;
      if(g_sEntry.BarsSinceSweep(dir)<InpSweepRecency) { g_sEntry.Sweep(dir,e); v=e.quality; }
      if(g_sConf.BarsSinceSweep(dir)<MathMax(2,InpSweepRecency/2)) { g_sConf.Sweep(dir,e); v=MathMax(v,e.quality); }
      return v;
     }

public:
                     CSignalEngine() { for(int i=0;i<2;i++) { m_brkLevel[i]=0.0; m_brkSeq[i]=-1000000; m_brkStop[i]=0.0; } }

   void              OnEntryBar()
     {
      MqlRates r;
      //--- na primeira chamada recompoe a VWAP do dia com a janela disponivel
      if(m_vwap.Value()<=0.0)
         for(int i=g_sEntry.BarsCount()-1;i>0;i--) if(g_sEntry.Bar(i,r)) m_vwap.Add(r);
      if(g_sEntry.Bar(0,r)) m_vwap.Add(r);
     }
   double            Vwap() const { return m_vwap.Value(); }

   //--- pontua uma direcao/estrategia e preenche os componentes
   double            Score(const int strat,const int dir,double &comp[],SZone &zone,bool &hasZone) const
     {
      double f[SSG_COMPONENTS];
      SZone zf,zo;
      zf.Reset(); zo.Reset(); zone.Reset();
      bool hf=false,ho=false;
      double qf=0.0,qo=0.0;
      if(InpEnableFVG)
        {
         hf=g_sEntry.TouchedZone(dir,ZONE_FVG,3,zf);
         if(hf) qf=CStructure::ZoneQuality(zf);
         else { hf=g_sConf.TouchedZone(dir,ZONE_FVG,2,zf); if(hf) { qf=CStructure::ZoneQuality(zf); zf.conf=true; } }
        }
      if(InpEnableOrderBlocks)
        {
         ho=g_sEntry.TouchedZone(dir,ZONE_OB,3,zo);
         if(ho) qo=CStructure::ZoneQuality(zo);
         else { ho=g_sConf.TouchedZone(dir,ZONE_OB,2,zo); if(ho) { qo=CStructure::ZoneQuality(zo); zo.conf=true; } }
        }
      //--- FVG e OB do mesmo deslocamento sao em parte a mesma informacao
      if(hf && ho && zf.confirmed<=zo.confirmed && zf.time>=zo.time) qf*=0.5;
      hasZone=(hf || ho);
      if(ho) zone=zo; else if(hf) zone=zf;
      f[COMP_ALIGN]    =FAlign(dir);
      f[COMP_STRUCTURE]=FStructure(dir);
      f[COMP_FVG]      =qf;
      f[COMP_OB]       =qo;
      f[COMP_SWEEP]    =FSweep(dir);
      f[COMP_CANDLE]   =FCandle(dir);
      f[COMP_REGIME]   =FRegime(strat,dir);
      f[COMP_VOLUME]   =FVolume(strat,dir);
      f[COMP_PD]       =FPremium(strat,dir);
      double req=0.0,all=0.0;
      for(int i=0;i<SSG_COMPONENTS;i++)
        {
         all+=Weight(i);
         if(Kind(strat,i)==CK_REQ) req+=Weight(i);
        }
      if(req<=0.0 || all<=0.0) return 0.0;
      double total=0.0;
      ArrayResize(comp,SSG_COMPONENTS);
      for(int i=0;i<SSG_COMPONENTS;i++)
        {
         int k=Kind(strat,i);
         comp[i]=0.0;
         if(k==CK_REQ)   comp[i]=Weight(i)*f[i]*100.0/req;
         if(k==CK_BONUS) comp[i]=Weight(i)*f[i]*100.0/all;
         total+=comp[i];
        }
      return MathMin(total,100.0);
     }

   //--- compatibilidade estrategia x regime
   int               Allowed(const int strat,const int dir) const
     {
      if(InpTradingDirection==DIRECTION_BUY && dir<0)  return BLOCK_DIRECTION;
      if(InpTradingDirection==DIRECTION_SELL && dir>0) return BLOCK_DIRECTION;
      if(InpUseMacroFilter && g_regime.macroDir==-dir) return BLOCK_NO_TREND;
      int r=g_regime.Current(),rd=g_regime.RegimeDir();
      if(r==REGIME_UNKNOWN) return BLOCK_DATA_UNAVAILABLE;
      if(SelfManaged(strat)) return BLOCK_NONE;                // a propria regra e o filtro
      if(strat==STRAT_GRID && !g_gridOn) return BLOCK_GRID_OFF;
      if(r==REGIME_LOW_VOL && strat!=STRAT_BREAKOUT) return BLOCK_LOW_VOLATILITY;
      if(r==REGIME_HIGH_VOL && strat!=STRAT_SCALP && strat!=STRAT_REVERSAL) return BLOCK_HIGH_VOLATILITY;
      if(rd!=0 && rd!=dir && !(strat==STRAT_SCALP && InpAllowCounterTrend)) return BLOCK_NO_TREND;
      if(strat==STRAT_TREND && g_regime.trendDir!=dir) return BLOCK_NO_TREND;
      if(strat==STRAT_TREND && g_regime.confDir==-dir) return BLOCK_NO_TREND;
      if((strat==STRAT_SCALP || strat==STRAT_BREAKOUT || strat==STRAT_FIB) && g_regime.trendDir==-dir && !InpAllowCounterTrend) return BLOCK_NO_TREND;
      //--- grid contra tendencia H1 plena e o cenario classico de ruina: nunca
      if(strat==STRAT_GRID && g_regime.trendDir==-dir) return BLOCK_NO_TREND;
      return BLOCK_NONE;
     }
   static bool       Enabled(const int strat)
     {
      if(InpStrategyMode!=STRATEGY_AUTO) return ((int)InpStrategyMode==strat && (strat!=STRAT_GRID || InpGridMode!=GRID_OFF));
      switch(strat)
        {
         case STRAT_SCALP:    return InpEnableScalping;
         case STRAT_TREND:    return InpEnableTrendFollowing;
         case STRAT_GRID:     return (InpEnableSmartGrid && InpGridMode!=GRID_OFF);
         case STRAT_BREAKOUT: return InpEnableBreakout;
         case STRAT_REVERSAL: return InpEnableReversal;
         case STRAT_IMPULSE:  return InpEnableImpulse;
         case STRAT_SCORE:    return InpEnableScore;
         case STRAT_DAY:      return InpEnableDay;
         case STRAT_FIB:      return InpEnableFib;
         case STRAT_VIDEO:    return InpEnableVideo;
        }
      return false;
     }

private:
   //--- setups -------------------------------------------------------
   bool              SetupScalp(const int dir,const bool hasZone,const SZone &z,SSignal &s)
     {
      if(!hasZone) return false;
      if(g_sEntry.Trend(true)!=dir && g_sEntry.Trend(false)!=dir) return false;
      if(FCandle(dir)<0.5) return false;
      double sw=(dir>0 ? g_sEntry.LowestLow(3) : g_sEntry.HighestHigh(3));
      s.sl=(dir>0 ? MathMin(z.bottom,sw) : MathMax(z.top,sw));
      UseZone(z,s);
      s.note="retorno a "+(z.type==ZONE_OB ? "Order Block" : "FVG");
      return true;
     }
   bool              SetupTrend(const int dir,const bool hasZone,const SZone &z,SSignal &s)
     {
      MqlRates a;
      if(!g_sEntry.Bar(0,a)) return false;
      //--- pullback: tocou a faixa EMA20-EMA50 (ou uma zona) nos ultimos 4 candles
      double band=(dir>0 ? MathMax(g_iEntry.ema20,g_iEntry.ema50) : MathMin(g_iEntry.ema20,g_iEntry.ema50));
      double ext=(dir>0 ? g_sEntry.LowestLow(4) : g_sEntry.HighestHigh(4));
      bool touched=((band-ext)*dir>=0.0);
      if(!touched && !hasZone) return false;
      //--- continuacao: fecha de volta a favor da EMA9 com candle direcional
      if((a.close-g_iEntry.ema9)*dir<=0.0 || FCandle(dir)<0.5) return false;
      if((g_iEntry.ema20-g_iEntry.ema50)*dir<=0.0) return false;
      //--- nao perseguir preco esticado
      if((a.close-g_iEntry.ema20)*dir>1.5*g_iEntry.atr) return false;
      double sw=(dir>0 ? g_sEntry.LowestLow(8) : g_sEntry.HighestHigh(8));
      s.sl=sw;
      if(hasZone)
        {
         s.sl=(dir>0 ? MathMin(z.bottom,sw) : MathMax(z.top,sw));
         UseZone(z,s);
        }
      else { s.zoneTime=a.time; s.zoneTop=MathMax(ext,band); s.zoneBottom=MathMin(ext,band); s.zoneName="Faixa EMA 20/50"; }
      s.note="pullback na tendência "+(hasZone ? "com zona SMC" : "na faixa EMA20/50");
      return true;
     }
   bool              SetupGrid(const int dir,const bool hasZone,const SZone &z,SSignal &s)
     {
      if(FCandle(dir)<0.5) return false;
      double pos=g_sConf.RangePosition(g_sym.bid);
      if(dir<0) pos=1.0-pos;
      bool edge=(g_regime.Current()==REGIME_RANGE && pos<=InpRangeEdge);
      bool pull=(hasZone && pos<=0.62 && g_regime.Current()!=REGIME_RANGE);
      if(!edge && !pull) return false;
      //--- zona estrutural valida: extremo externo do timeframe de confirmacao
      double base=(dir>0 ? g_sConf.LastSwing(false,true) : g_sConf.LastSwing(true,true));
      double near=(dir>0 ? g_sConf.LowestLow(6) : g_sConf.HighestHigh(6));
      if(base<=0.0) return false;
      s.sl=(dir>0 ? MathMin(base,near) : MathMax(base,near));
      if(g_sConf.Trend(true)==-dir && g_sConf.BarsSinceBreak(-dir,true)<6) return false;   // estrutura acabou de romper contra
      s.zoneTime=(hasZone ? z.time : 0);
      s.zoneTop   =(dir>0 ? g_sym.bid : s.sl);
      s.zoneBottom=(dir>0 ? s.sl : g_sym.bid);
      s.zoneName="Faixa do grid";
      s.note=(edge ? "borda da faixa lateral" : "pullback em zona com espaço para cesta");
      return true;
     }
   bool              SetupBreakout(const int dir,SSignal &s)
     {
      MqlRates a,b;
      if(!g_sEntry.Bar(0,a)) return false;
      int k=(dir>0 ? 1 : 0);
      double atr=g_iEntry.atr;
      //--- reteste pendente de um rompimento anterior
      if(InpBreakoutRetest && m_brkLevel[k]>0.0 && g_sEntry.Seq()-m_brkSeq[k]<=12 && g_sEntry.Seq()>m_brkSeq[k])
        {
         double tip=(dir>0 ? a.low : a.high);
         bool reached=((tip-m_brkLevel[k])*dir<=0.25*atr);
         bool held=((a.close-m_brkLevel[k])*dir>0.0);
         if(!held) { m_brkLevel[k]=0.0; return false; }
         if(reached && FCandle(dir)>=0.5)
           {
            s.sl=m_brkStop[k];
            s.zoneTime=a.time; s.zoneTop=m_brkLevel[k]+0.25*atr; s.zoneBottom=m_brkLevel[k]-0.25*atr; s.zoneName="Rompimento";
            s.note="reteste do rompimento";
            m_brkLevel[k]=0.0;
            return true;
           }
         return false;
        }
      double hi=0.0,lo=0.0;
      for(int i=1;i<=InpBreakoutBars;i++)
        {
         if(!g_sEntry.Bar(i,b)) return false;
         if(hi==0.0 || b.high>hi) hi=b.high;
         if(lo==0.0 || b.low<lo)  lo=b.low;
        }
      if(hi-lo>InpBreakoutMaxRangeATR*atr) return false;                   // sem consolidacao previa
      double level=(dir>0 ? hi : lo);
      double rng=a.high-a.low;
      if((a.close-level)*dir<InpBreakMinATR*atr) return false;             // fechamento confirma
      if(rng<1.1*atr || (a.close-a.open)*dir<InpBreakoutMinBodyPct/100.0*rng) return false;   // expansao real
      if((a.close-level)*dir>2.0*atr) return false;                        // ja esticado
      double stop=(dir>0 ? MathMax(a.low,(hi+lo)/2.0) : MathMin(a.high,(hi+lo)/2.0));
      if(InpBreakoutRetest)
        {
         m_brkLevel[k]=level; m_brkSeq[k]=g_sEntry.Seq(); m_brkStop[k]=stop;
         return false;
        }
      s.sl=stop;
      s.zoneTime=a.time; s.zoneTop=level+0.25*atr; s.zoneBottom=level-0.25*atr; s.zoneName="Rompimento";
      s.note="rompimento de consolidação";
      return true;
     }
   bool              SetupReversal(const int dir,SSignal &s)
     {
      if(!InpEnableLiquiditySweep) return false;
      SStructEvent e;
      e.Reset();
      bool fromEntry=(g_sEntry.BarsSinceSweep(dir)<InpSweepRecency);
      if(fromEntry) g_sEntry.Sweep(dir,e);
      else if(g_sConf.BarsSinceSweep(dir)<MathMax(2,InpSweepRecency/2)) g_sConf.Sweep(dir,e);
      else return false;
      MqlRates a;
      if(!g_sEntry.Bar(0,a)) return false;
      if((a.close-e.level)*dir<=0.0) return false;                         // perdeu o nivel recuperado
      double c=FCandle(dir);
      if(InpReversalNeedStructure)
        {
         SStructEvent b;
         b.Reset();
         g_sEntry.LastBreak(dir,false,b);
         bool structure=(b.dir==dir && b.time>=e.time);
         if(!structure) { g_sEntry.LastBreak(dir,true,b); structure=(b.dir==dir && b.time>=e.time); }
         if(!structure) return false;
         if(c<0.5) return false;
        }
      else if(c<0.8) return false;
      //--- longe demais do extremo varrido: a oportunidade passou
      if((a.close-e.extreme)*dir>3.0*g_iEntry.atr) return false;
      s.sl=e.extreme;
      s.zoneTime=e.origin;
      s.zoneTop   =MathMax(e.level,e.extreme);
      s.zoneBottom=MathMin(e.level,e.extreme);
      s.zoneName="Varredura";
      s.note="varredura de liquidez em "+DoubleToString(e.level,g_sym.Digits());
      return true;
     }
   //--- candle fechado com corpo acima de N ATR; sem score, sem zona e sem alvo
   bool              SetupImpulse(const int dir,SSignal &s) const
     {
      MqlRates a;
      double atr=g_sEntry.Atr();
      if(!g_sEntry.Bar(0,a) || atr<=0.0) return false;
      double body=(a.close-a.open)*dir;
      if(body<=InpImpulseBodyATR*atr) return false;
      if(InpImpulseH4Filter && CTechScore::SideEma50H4(a.time+PeriodSeconds(InpEntryTimeframe))!=dir) { s.note="impulso contra a EMA 50 do H4"; return false; }
      s.sl=a.close-InpImpulseStopATR*atr*dir;
      s.note=StringFormat("deslocamento de %.1f ATR",body/atr);
      return true;
     }
   //--- day trade: impulso no M15, gatilho no M5, H1 a favor e horario
   bool              SetupDay(const int dir,SSignal &s) const
     {
      if(!g_day.Update() || g_day.Atr()<=0.0) { s.note="aguardando histórico de M5, M15 e H1"; return false; }
      s.note=StringFormat("%s, H1 %+d",g_day.Note(),g_day.H1());
      if(g_day.Signal()!=dir) return false;
      if(g_day.H1()!=dir) { s.note+=": H1 não confirma"; return false; }
      int hour=(int)((long)g_time.ToUTC(g_day.Bar())%86400/3600);
      if(hour<InpDayStartHour || hour>=InpDayEndHour) { s.note+=": fora do horário"; return false; }
      s.sl=s.refPrice-InpDayStopATR*g_day.Atr()*dir;
      return true;
     }
   //--- regra do video: a conta toda esta em VideoRule.mqh, tick a tick
   bool              SetupVideo(const int dir,SSignal &s) const
     {
      int d=(g_video.Side15()!=0 ? g_video.Side15() : dir);
      if(!g_video.Signal(dir,s)) { s.note=(g_video.Side15()==0 ? "" : (d>0 ? "M15 de alta, " : "M15 de baixa, "))+g_video.Status(d); return false; }
      s.note=g_video.Note(dir);
      s.zoneTime=s.legTimeA;
      s.zoneTop   =MathMax(s.legB-VR_LEVEL*(s.legB-s.legA),s.legB-VR_DEEP*(s.legB-s.legA));
      s.zoneBottom=MathMin(s.legB-VR_LEVEL*(s.legB-s.legA),s.legB-VR_DEEP*(s.legB-s.legA));
      s.zoneName="Recuo 50% a 76,4%";
      return true;
     }
   //--- pontuacao tecnica: forca minima no candle fechado; reentrada opcional
   bool              SetupScore(const int dir,SSignal &s) const
     {
      double atr=g_sEntry.Atr();
      if(!g_score.Update() || atr<=0.0) { s.note="aguardando histórico da pontuação"; return false; }
      int p=g_score.Now()*dir;
      s.score=100.0*MathMax(0,p)/12.0;
      s.note=StringFormat("nota %+d de 12, mínimo %d",g_score.Now(),InpScoreForce);
      if(InpScoreEntry==SCORE_ENTRY_PULLBACK)
        {
         s.note=StringFormat("recuo %+d, H1 %+d, H4 %+d, nota %+d",g_score.PullbackSignal(),g_score.H1(),g_score.H4(),g_score.Now());
         if(g_score.PullbackSignal()!=dir || g_score.H1()!=dir || g_score.H4()!=dir) return false;
        }
      else if(p<InpScoreForce) return false;
      else if(!InpScoreReentry && g_score.Previous()*dir>=InpScoreForce) { s.note+=", sem transição nova"; return false; }
      //--- refPrice-sl so ordena o sinal; o stop final e recalculado na entrada (FinalStop)
      s.sl=MathMin((g_score.Stop20(dir)-InpScoreStopBufferATR*atr*dir)*dir,(s.refPrice-InpScoreMinStopATR*atr*dir)*dir)*dir;
      s.tpHint=g_score.Level50(dir);
      return true;
     }
   void              UseZone(const SZone &z,SSignal &s)
     {
      s.zoneTime=z.time; s.zoneTop=z.top; s.zoneBottom=z.bottom;
      s.zoneName=(z.type==ZONE_OB ? "OB " : "FVG ")+StringSubstr(EnumToString(z.conf ? InpConfirmTimeframe : InpEntryTimeframe),7);
     }
   //--- retracao de 61,8% da ultima pernada confirmada, com candle a favor. EXPERIMENTAL
   bool              SetupFib(const int dir,SSignal &s) const
     {
      double atr=g_iEntry.atr,a=0.0,b=0.0;
      datetime ta=0,tb=0;
      MqlRates c;
      if(atr<=0.0 || !g_sEntry.Bar(0,c) || !g_sEntry.Leg(dir,a,b,ta,tb)) return false;
      if((b-a)*dir<InpFibMinLegATR*atr) return false;
      double lv=b-InpFibLevel*(b-a),tol=InpFibToleranceATR*atr;
      //--- o recuo tem de vir depois do fim da pernada, tocar a faixa do nivel em um dos 3 ultimos candles fechados e nunca furar a origem
      bool touched=false;
      for(int i=0;true;i++)
        {
         MqlRates r;
         if(!g_sEntry.Bar(i,r) || r.time<=tb) break;
         if(((dir>0 ? r.low : r.high)-a)*dir<0.0) return false;
         if(i<3 && r.low<=lv+tol && r.high>=lv-tol) touched=true;
        }
      if(!touched || (c.close-lv)*dir<=0.0 || FCandle(dir)<0.5) return false;
      s.sl=a;                                                        // origem da pernada: abaixo dela o recuo deixou de existir
      s.legA=a; s.legB=b; s.legTimeA=ta; s.legTimeB=tb;
      s.zoneTime=ta; s.zoneTop=lv+tol; s.zoneBottom=lv-tol;
      s.zoneName="Fibonacci "+FibName();
      s.note="retração de "+FibName()+" em "+DoubleToString(lv,g_sym.Digits());
      return true;
     }

public:
   static string     FibName() { string n=DoubleToString(100.0*InpFibLevel,1); StringReplace(n,".",","); return n+"%"; }
   int               CandidateCount() const { return ArraySize(m_cand); }
   bool              CandidateAt(const int i,SCandidate &out) const
     { if(i<0 || i>=ArraySize(m_cand)) return false; out=m_cand[i]; return true; }
   //--- zonas que ja geraram prejuizo nao sao reutilizadas
   void              BanZone(const int dir,const double top,const double bottom,const datetime until)
     {
      int n=ArraySize(m_ban);
      if(n>=30)
        {
         for(int i=1;i<n;i++) m_ban[i-1]=m_ban[i];
         n--;
        }
      ArrayResize(m_ban,n+1,32);
      m_ban[n].dir=dir; m_ban[n].top=top; m_ban[n].bottom=bottom; m_ban[n].until=until;
     }
   bool              ZoneBanned(const SSignal &s) const
     {
      int n=ArraySize(m_ban);
      datetime now=TimeCurrent();
      for(int i=0;i<n;i++)
        {
         if(m_ban[i].dir!=s.dir || m_ban[i].until<now) continue;
         double ov=MathMin(m_ban[i].top,s.zoneTop)-MathMax(m_ban[i].bottom,s.zoneBottom);
         double sz=MathMin(m_ban[i].top-m_ban[i].bottom,s.zoneTop-s.zoneBottom);
         if(sz>0.0 && ov>0.5*sz) return true;
        }
      return false;
     }

   //--- avalia todas as estrategias e devolve a melhor oportunidade.
   //--- empate (<5 pontos) e resolvido pela prioridade do regime.
   void              Evaluate(SSignal &best)
     {
      best.Reset();
      ArrayResize(m_cand,0,16);
      int bestPrio=99;
      int blockRank=0;
      SSignal blocked;
      blocked.Reset();
      double watch=-1.0;
      for(int st=STRAT_SCALP;st<=SSG_STRATEGIES;st++)
        {
         if(!Enabled(st)) continue;
         for(int dir=1;dir>=-1;dir-=2)
           {
            SSignal s;
            s.Reset();
            s.strategy=st; s.dir=dir;
            MqlRates a;
            if(!g_sEntry.Bar(0,a)) { best.block=BLOCK_DATA_UNAVAILABLE; return; }
            s.barTime=a.time; s.refPrice=a.close;
            int allow=Allowed(st,dir);
            SZone z;
            bool hz=false;
            double c[];
            s.score=Score(st,dir,c,z,hz);
            for(int i=0;i<SSG_COMPONENTS;i++) s.comp[i]=c[i];
            bool setup=false;
            if(allow==BLOCK_NONE) setup=Setup(st,dir,hz,z,s);
            else if(InpSignalLog && !SelfManaged(st) && !(st==STRAT_BREAKOUT && InpBreakoutRetest))
              {
               //--- so diagnostico: o desenho se formou, mas a tendencia ou o mercado nao deixa este motor agir
               SSignal d=s;
               if(Setup(st,dir,hz,z,d)) Candidate(d,allow);
              }
            int code=BLOCK_NONE,rank=0;
            if(allow!=BLOCK_NONE)            { code=allow;            rank=1; }
            else if(!setup)                  { code=BLOCK_NO_SETUP;   rank=2; }
            else if(!SelfManaged(st) && s.score<g_prof.minScore) { code=BLOCK_LOW_SCORE;  rank=4; s.note+=StringFormat(" (score %.0f < %.0f)",s.score,g_prof.minScore); }
            else if((s.refPrice-s.sl)*dir<=0.0) { code=BLOCK_STRUCTURE_INVALID; rank=5; }
            else if(st==STRAT_VIDEO)         { if(g_video.Refused(dir)) { code=BLOCK_VIDEO_RULE; rank=5; } }
            else if(ZoneBanned(s))           { code=BLOCK_ZONE_USED;  rank=5; }
            if(setup) Candidate(s,code);
            if(code!=BLOCK_NONE)
              {
               //--- guarda o quase-sinal mais avancado para explicar o bloqueio
               if(rank>blockRank || (rank==blockRank && s.score>watch))
                 {
                  blockRank=rank; watch=s.score;
                  blocked=s; blocked.block=code; blocked.valid=false;
                 }
               continue;
              }
            int prio=Priority(st);
            bool better=(!best.valid || s.score>best.score+5.0 || (s.score>best.score-5.0 && prio<bestPrio));
            if(better) { best=s; best.valid=true; best.block=BLOCK_NONE; bestPrio=prio; }
           }
        }
      if(!best.valid && blockRank>0) best=blocked;
      //--- quem passou nos filtros e perdeu a vez para outro motor
      int nc=ArraySize(m_cand);
      for(int i=0;i<nc && best.valid;i++)
         if(m_cand[i].code==BLOCK_NONE && (m_cand[i].s.strategy!=best.strategy || m_cand[i].s.dir!=best.dir))
           { m_cand[i].code=BLOCK_OUTRANKED; m_cand[i].better=best.strategy; }
     }
private:
   bool              Setup(const int st,const int dir,const bool hz,const SZone &z,SSignal &s)
     {
      if(st==STRAT_SCALP)    return SetupScalp(dir,hz,z,s);
      if(st==STRAT_TREND)    return SetupTrend(dir,hz,z,s);
      if(st==STRAT_GRID)     return SetupGrid(dir,hz,z,s);
      if(st==STRAT_BREAKOUT) return SetupBreakout(dir,s);
      if(st==STRAT_REVERSAL) return SetupReversal(dir,s);
      if(st==STRAT_IMPULSE)  return SetupImpulse(dir,s);
      if(st==STRAT_SCORE)    return SetupScore(dir,s);
      if(st==STRAT_DAY)      return SetupDay(dir,s);
      if(st==STRAT_FIB)      return SetupFib(dir,s);
      if(st==STRAT_VIDEO)    return SetupVideo(dir,s);
      return false;
     }
   void              Candidate(const SSignal &s,const int code)
     {
      int n=ArraySize(m_cand);
      ArrayResize(m_cand,n+1,16);
      m_cand[n].s=s; m_cand[n].code=code; m_cand[n].better=0;
     }
public:
   int               Priority(const int st) const
     {
      if(SelfManaged(st)) return 0;
      int r=g_regime.Current();
      if(r==REGIME_RANGE)
        {
         if(st==STRAT_GRID) return 0;
         if(st==STRAT_REVERSAL) return 1;
         if(st==STRAT_SCALP) return 2;
         return 3;
        }
      if(r==REGIME_LOW_VOL) return (st==STRAT_BREAKOUT ? 0 : 5);
      if(r==REGIME_HIGH_VOL) return (st==STRAT_REVERSAL ? 0 : 1);
      if(st==STRAT_TREND) return 0;
      if(st==STRAT_BREAKOUT) return 1;
      if(st==STRAT_SCALP || st==STRAT_FIB) return 2;
      if(st==STRAT_GRID) return 3;
      return 4;
     }
   //--- candle de confirmacao no timeframe de refinamento
   static bool       RefineConfirms(const int dir)
     {
      MqlRates r[];
      if(CopyRates(g_sym.Name(),InpRefineTimeframe,1,2,r)!=2) return false;
      double body=(r[1].close-r[1].open)*dir;
      double mid=(r[1].high+r[1].low)/2.0;
      return (body>0.0 && (r[1].close-mid)*dir>=0.0 && (r[1].close-(r[0].open+r[0].close)/2.0)*dir>0.0);
     }
   double            CandleQuality(const int dir) const { return FCandle(dir); }
  };

CSignalEngine g_signals;

#endif
//+------------------------------------------------------------------+
