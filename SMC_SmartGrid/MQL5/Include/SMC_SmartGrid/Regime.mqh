//+------------------------------------------------------------------+
//| Regime.mqh - Trend Detection Engine + Market Regime Engine       |
//+------------------------------------------------------------------+
#ifndef SSG_REGIME_MQH
#define SSG_REGIME_MQH
#include "MarketStructure.mqh"

class CRegimeEngine
  {
private:
   int               m_regime;
   int               m_pending;
   int               m_pendingBars;
   datetime          m_since;

public:
   int               trendDir;       // tendencia H1: -1, 0, +1
   int               trendVotes;     // -5..+5
   int               confDir;        // M15
   int               confVotes;
   int               macroDir;       // H4 (0 quando desligado)

                     CRegimeEngine():m_regime(REGIME_UNKNOWN),m_pending(REGIME_UNKNOWN),m_pendingBars(0),m_since(0),trendDir(0),trendVotes(0),confDir(0),confVotes(0),macroDir(0) {}

   //--- cinco votos independentes: preco x EMA200, EMA20 x EMA50,
   //--- inclinacao da EMA50, DI+ x DI- e estrutura externa
   static int        Votes(const CTfIndicators &ind,const int structTrend)
     {
      int v=0;
      v+=(ind.close>ind.ema200 ? 1 : -1);
      v+=(ind.ema20>ind.ema50 ? 1 : -1);
      double s=ind.Slope();
      if(s>0.015)  v+=1;
      if(s<-0.015) v-=1;
      if(ind.plusDI>ind.minusDI)      v+=1;
      else if(ind.plusDI<ind.minusDI) v-=1;
      v+=structTrend;
      return v;
     }
   static int        DirFromVotes(const int v) { return v>=3 ? 1 : (v<=-3 ? -1 : 0); }

   int               Classify()
     {
      double ratio=g_iConf.AtrRatio();
      if(ratio>=InpHighVolRatio) return REGIME_HIGH_VOL;
      if(ratio<=InpLowVolRatio)  return REGIME_LOW_VOL;
      double adx=g_iConf.adx;
      if(adx>=InpADXTrend && confDir!=0) return confDir>0 ? REGIME_TREND_UP : REGIME_TREND_DOWN;
      if(adx<InpADXRange)
        {
         //--- ADX baixo com medias e estrutura totalmente alinhadas ainda e transicao
         if(MathAbs(confVotes)>=5 && confDir==trendDir) return REGIME_TRANSITION;
         return REGIME_RANGE;
        }
      return REGIME_TRANSITION;
     }
   //--- chamado em candle novo da confirmacao/tendencia
   void              Update(const bool newConfBar)
     {
      trendVotes=Votes(g_iTrend,g_sTrend.Trend(true));
      trendDir  =DirFromVotes(trendVotes);
      confVotes =Votes(g_iConf,g_sConf.Trend(true));
      confDir   =DirFromVotes(confVotes);
      macroDir  =0;
      if(InpUseMacroFilter && g_iMacro.ready)
         macroDir=(g_iMacro.close>g_iMacro.ema50 && g_iMacro.ema20>g_iMacro.ema50 ? 1 : (g_iMacro.close<g_iMacro.ema50 && g_iMacro.ema20<g_iMacro.ema50 ? -1 : 0));
      int raw=Classify();
      if(m_regime==REGIME_UNKNOWN) { Switch(raw); return; }
      if(raw==m_regime) { m_pendingBars=0; m_pending=raw; return; }
      if(raw==REGIME_HIGH_VOL)  { Switch(raw); return; }     // protecao imediata
      if(!newConfBar) return;
      if(raw==m_pending) m_pendingBars++;
      else { m_pending=raw; m_pendingBars=1; }
      if(m_pendingBars>=InpRegimeConfirmBars) Switch(raw);
     }
   void              Switch(const int r)
     {
      if(m_regime!=REGIME_UNKNOWN && m_regime!=r)
         g_log.Event(LOG_DETAILED,"REGIME",RegimeToString(m_regime)+" -> "+RegimeToString(r)+StringFormat(" (ADX %.1f, ATR/média %.2f, votos H1 %d, M15 %d)",g_iConf.adx,g_iConf.AtrRatio(),trendVotes,confVotes));
      m_regime=r; m_pending=r; m_pendingBars=0; m_since=TimeCurrent();
     }
   int               Current() const { return m_regime; }
   datetime          Since() const   { return m_since; }
   bool              Strong() const  { return g_iConf.adx>=InpADXStrong; }
   int               RegimeDir() const { return m_regime==REGIME_TREND_UP ? 1 : (m_regime==REGIME_TREND_DOWN ? -1 : 0); }
  };

CRegimeEngine g_regime;

#endif
//+------------------------------------------------------------------+
