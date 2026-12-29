//+------------------------------------------------------------------+
//| Analytics.mqh - estatisticas; a CESTA e a unidade operacional    |
//+------------------------------------------------------------------+
#ifndef SSG_ANALYTICS_MQH
#define SSG_ANALYTICS_MQH
#include "Execution.mqh"

struct SBucket
  {
   int               count;
   int               wins;
   double            net;
   double            r;
  };

class CAnalytics
  {
private:
   int               m_total,m_wins,m_losses;
   double            m_grossWin,m_grossLoss,m_sumR,m_sumR2,m_best,m_worst;
   int               m_curWin,m_curLoss,m_maxWin,m_maxLoss;
   double            m_minutes;
   SBucket           m_strat[SSG_STRATEGIES+1];
   SBucket           m_reg[SSG_REGIMES+1];
   SBucket           m_ses[SSG_SESSIONS];
   double            m_r[];              // serie de R para o OnTester

   void              ClearBucket(SBucket &b) { b.count=0; b.wins=0; b.net=0.0; b.r=0.0; }
   void              AddBucket(SBucket &b,const SBasketResult &x)
     { b.count++; if(x.net>0.0) b.wins++; b.net+=x.net; b.r+=x.r; }
   void              SaveBucket(CStateStore &st,const string k,const SBucket &b) const
     { st.PutL(k+".n",b.count); st.PutL(k+".w",b.wins); st.PutD(k+".net",b.net); st.PutD(k+".r",b.r); }
   void              LoadBucket(const CStateStore &st,const string k,SBucket &b)
     { b.count=st.GetI(k+".n",0); b.wins=st.GetI(k+".w",0); b.net=st.GetD(k+".net",0.0); b.r=st.GetD(k+".r",0.0); }

public:
   double            pDay,pWeek,pMonth,pTotal;   // lucro realizado do EA neste simbolo
   bool              dirty;

                     CAnalytics():m_total(0),m_wins(0),m_losses(0),m_grossWin(0),m_grossLoss(0),m_sumR(0),m_sumR2(0),m_best(0),m_worst(0),m_curWin(0),m_curLoss(0),
                     m_maxWin(0),m_maxLoss(0),m_minutes(0),pDay(0),pWeek(0),pMonth(0),pTotal(0),dirty(true)
     {
      for(int i=0;i<=SSG_STRATEGIES;i++) ClearBucket(m_strat[i]);
      for(int i=0;i<=SSG_REGIMES;i++)    ClearBucket(m_reg[i]);
      for(int i=0;i<SSG_SESSIONS;i++)    ClearBucket(m_ses[i]);
     }
   void              Add(const SBasketResult &x)
     {
      m_total++;
      if(x.net>0.0)
        {
         m_wins++; m_grossWin+=x.net; m_curWin++; m_curLoss=0;
         m_maxWin=MathMax(m_maxWin,m_curWin);
        }
      else
        {
         m_losses++; m_grossLoss+=-x.net; m_curLoss++; m_curWin=0;
         m_maxLoss=MathMax(m_maxLoss,m_curLoss);
        }
      m_best=MathMax(m_best,x.net); m_worst=MathMin(m_worst,x.net);
      m_sumR+=x.r; m_sumR2+=x.r*x.r;
      m_minutes+=(double)((long)x.closeTime-(long)x.openTime)/60.0;
      if(x.strategy>=0 && x.strategy<=SSG_STRATEGIES) AddBucket(m_strat[x.strategy],x);
      if(x.regime>=0 && x.regime<=SSG_REGIMES)        AddBucket(m_reg[x.regime],x);
      if(x.session>=0 && x.session<SSG_SESSIONS)      AddBucket(m_ses[x.session],x);
      int n=ArraySize(m_r);
      ArrayResize(m_r,n+1,500);
      m_r[n]=x.r;
      dirty=true;
     }
   int               Total() const        { return m_total; }
   int               Wins() const         { return m_wins; }
   int               Losses() const       { return m_losses; }
   double            WinRate() const      { return m_total>0 ? 100.0*m_wins/m_total : 0.0; }
   double            ProfitFactor() const { return m_grossLoss>0.0 ? m_grossWin/m_grossLoss : 0.0; }
   double            Net() const          { return m_grossWin-m_grossLoss; }
   double            Expectancy() const   { return m_total>0 ? Net()/m_total : 0.0; }
   double            ExpectancyR() const  { return m_total>0 ? m_sumR/m_total : 0.0; }
   double            SumR() const         { return m_sumR; }
   double            AvgWin() const       { return m_wins>0 ? m_grossWin/m_wins : 0.0; }
   double            AvgLoss() const      { return m_losses>0 ? m_grossLoss/m_losses : 0.0; }
   int               MaxWinSeq() const    { return m_maxWin; }
   int               MaxLossSeq() const   { return m_maxLoss; }
   double            AvgMinutes() const   { return m_total>0 ? m_minutes/m_total : 0.0; }

   //--- lucro realizado por periodo, a partir do historico da corretora
   void              RefreshHistory()
     {
      if(!dirty) return;
      datetime now=TimeCurrent();
      if(!HistorySelect(0,now+86400)) return;
      dirty=false;
      pDay=0.0; pWeek=0.0; pMonth=0.0; pTotal=0.0;
      datetime d=g_time.DayStart(now),w=g_time.WeekStart(now),m=g_time.MonthStart(now);
      int n=HistoryDealsTotal();
      for(int i=0;i<n;i++)
        {
         ulong t=HistoryDealGetTicket(i);
         if(t==0) { dirty=true; continue; }        // refaz na proxima leitura
         if(HistoryDealGetString(t,DEAL_SYMBOL)!=g_sym.Name()) continue;
         long mg=HistoryDealGetInteger(t,DEAL_MAGIC);
         if(mg<InpMagicNumber || mg>=InpMagicNumber+SSG_MAGIC_SPAN) continue;
         double v=HistoryDealGetDouble(t,DEAL_PROFIT)+HistoryDealGetDouble(t,DEAL_SWAP)+HistoryDealGetDouble(t,DEAL_COMMISSION)+HistoryDealGetDouble(t,DEAL_FEE);
         datetime tm=(datetime)HistoryDealGetInteger(t,DEAL_TIME);
         pTotal+=v;
         if(tm>=m) pMonth+=v;
         if(tm>=w) pWeek+=v;
         if(tm>=d) pDay+=v;
        }
     }
   void              SaveTo(CStateStore &st) const
     {
      st.PutL("st.total",m_total); st.PutL("st.wins",m_wins); st.PutL("st.losses",m_losses);
      st.PutD("st.gw",m_grossWin); st.PutD("st.gl",m_grossLoss); st.PutD("st.r",m_sumR); st.PutD("st.r2",m_sumR2);
      st.PutD("st.best",m_best);   st.PutD("st.worst",m_worst);
      st.PutL("st.cw",m_curWin);   st.PutL("st.cl",m_curLoss); st.PutL("st.mw",m_maxWin); st.PutL("st.ml",m_maxLoss);
      st.PutD("st.min",m_minutes);
      for(int i=0;i<=SSG_STRATEGIES;i++) SaveBucket(st,"st.s"+IntegerToString(i),m_strat[i]);
      for(int i=0;i<=SSG_REGIMES;i++)    SaveBucket(st,"st.g"+IntegerToString(i),m_reg[i]);
      for(int i=0;i<SSG_SESSIONS;i++)    SaveBucket(st,"st.x"+IntegerToString(i),m_ses[i]);
     }
   void              LoadFrom(const CStateStore &st)
     {
      m_total=st.GetI("st.total",0); m_wins=st.GetI("st.wins",0); m_losses=st.GetI("st.losses",0);
      m_grossWin=st.GetD("st.gw",0.0); m_grossLoss=st.GetD("st.gl",0.0); m_sumR=st.GetD("st.r",0.0); m_sumR2=st.GetD("st.r2",0.0);
      m_best=st.GetD("st.best",0.0); m_worst=st.GetD("st.worst",0.0);
      m_curWin=st.GetI("st.cw",0); m_curLoss=st.GetI("st.cl",0); m_maxWin=st.GetI("st.mw",0); m_maxLoss=st.GetI("st.ml",0);
      m_minutes=st.GetD("st.min",0.0);
      for(int i=0;i<=SSG_STRATEGIES;i++) LoadBucket(st,"st.s"+IntegerToString(i),m_strat[i]);
      for(int i=0;i<=SSG_REGIMES;i++)    LoadBucket(st,"st.g"+IntegerToString(i),m_reg[i]);
      for(int i=0;i<SSG_SESSIONS;i++)    LoadBucket(st,"st.x"+IntegerToString(i),m_ses[i]);
      dirty=true;
     }
   //--- criterio de otimizacao: t-estatistica do R medio por cesta,
   //--- penalizada por drawdown e por dependencia das 3 melhores cestas
   double            Criterion(const double ddPercent) const
     {
      int n=ArraySize(m_r);
      if(n<30) return 0.0;
      double sum=0.0,sq=0.0;
      double top[3];
      top[0]=0.0; top[1]=0.0; top[2]=0.0;
      for(int i=0;i<n;i++)
        {
         sum+=m_r[i]; sq+=m_r[i]*m_r[i];
         if(m_r[i]>top[0])      { top[2]=top[1]; top[1]=top[0]; top[0]=m_r[i]; }
         else if(m_r[i]>top[1]) { top[2]=top[1]; top[1]=m_r[i]; }
         else if(m_r[i]>top[2]) top[2]=m_r[i];
        }
      double mean=(sum-top[0]-top[1]-top[2])/n;
      double var=sq/n-(sum/n)*(sum/n);
      if(var<=0.0) return 0.0;
      double t=mean/MathSqrt(var)*MathSqrt((double)n);
      return t>0.0 ? t/(1.0+ddPercent/10.0) : t;
     }
   void              Report() const
     {
      string s=StringFormat("cestas %d | acerto %.1f%% | PF %.2f | líquido %.2f | expectativa %.3fR | seq. perdas %d | duração média %.0f min",
                            m_total,WinRate(),ProfitFactor(),Net(),ExpectancyR(),m_maxLoss,AvgMinutes());
      g_log.Event(LOG_BASIC,"RESUMO",s);
      for(int i=1;i<=SSG_STRATEGIES;i++)
         if(m_strat[i].count>0)
            g_log.Event(LOG_BASIC,"RESUMO_ESTRATEGIA",StringFormat("%s: %d cestas, %d ganhos, líquido %.2f, %.2fR",StrategyToString(i),m_strat[i].count,m_strat[i].wins,m_strat[i].net,m_strat[i].r));
      for(int i=1;i<=SSG_REGIMES;i++)
         if(m_reg[i].count>0)
            g_log.Event(LOG_BASIC,"RESUMO_REGIME",StringFormat("%s: %d cestas, %d ganhos, líquido %.2f, %.2fR",RegimeToString(i),m_reg[i].count,m_reg[i].wins,m_reg[i].net,m_reg[i].r));
      for(int i=0;i<SSG_SESSIONS;i++)
         if(m_ses[i].count>0)
           {
            string nm=(i==0 ? "Fora de sessão" : (i==1 ? "Ásia" : (i==2 ? "Londres" : "Nova York")));
            g_log.Event(LOG_BASIC,"RESUMO_SESSAO",StringFormat("%s: %d cestas, %d ganhos, líquido %.2f, %.2fR",nm,m_ses[i].count,m_ses[i].wins,m_ses[i].net,m_ses[i].r));
           }
     }
  };

CAnalytics g_stats;

#endif
//+------------------------------------------------------------------+
