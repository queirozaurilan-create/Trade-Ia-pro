//+------------------------------------------------------------------+
//| DayTrade.mqh - H: impulso no M15, gatilho de impulso no M5 e      |
//| EMA 50 do H1 a favor. Somente candles FECHADOS.                   |
//| Regra e provas: docs/V140_RESULTADO.md                            |
//+------------------------------------------------------------------+
#ifndef SSG_DAYTRADE_MQH
#define SSG_DAYTRADE_MQH

#include "SymbolSpec.mqh"
#include "Inputs.mqh"

#define SSG_DAY_BARS 900

class CDayTrade
  {
private:
   datetime          m_bar;
   bool              m_ok;
   int               m_dir;                 // gatilho valido no ultimo M5 fechado
   int               m_h1;
   double            m_atr;                 // ATR de Wilder do M15
   string            m_note;

   //--- candles do timeframe ja FECHADOS no instante t; do mais antigo ao mais novo
   static int        Closed(const ENUM_TIMEFRAMES tf,const datetime t,MqlRates &r[])
     {
      int n=CopyRates(g_sym.Name(),tf,0,SSG_DAY_BARS,r);
      while(n>0 && r[n-1].time+PeriodSeconds(tf)>t) n--;
      return n;
     }
   //--- ATR de Wilder (14) em cada candle
   static void       Wilder(const MqlRates &r[],const int n,double &a[])
     {
      ArrayResize(a,n);
      a[0]=r[0].high-r[0].low;
      for(int i=1;i<n;i++)
        {
         double tr=MathMax(r[i].high-r[i].low,MathMax(MathAbs(r[i].high-r[i-1].close),MathAbs(r[i].low-r[i-1].close)));
         a[i]=a[i-1]+(tr-a[i-1])/14.0;
        }
     }
   //--- corpo maior que k vezes o ATR do candle anterior
   static int        Impulse(const MqlRates &r[],const double &a[],const int i,const double k)
     {
      double b=r[i].close-r[i].open;
      if(b>k*a[i-1])  return 1;
      if(b<-k*a[i-1]) return -1;
      return 0;
     }
   static int        TrendH1(const MqlRates &r[],const int n)
     {
      double e=r[0].close,old=e;
      for(int i=1;i<n;i++)
        {
         if(i==n-3) old=e;                                       // EMA de 3 candles antes do ultimo
         e+=(r[i].close-e)*2.0/51.0;
        }
      double c=r[n-1].close;
      if(c>e && e>old) return 1;
      if(c<e && e<old) return -1;
      return 0;
     }

public:
                     CDayTrade():m_bar(0),m_ok(false),m_dir(0),m_h1(0),m_atr(0.0),m_note("") {}
   void              Reset() { m_bar=0; m_ok=false; }
   bool              Update()
     {
      datetime t=iTime(g_sym.Name(),PERIOD_M5,0);                // fechamento do ultimo M5
      if(t==0) return false;
      if(t==m_bar && m_ok) return true;
      m_ok=false; m_dir=0;
      MqlRates f[];
      MqlRates q[];
      MqlRates h[];
      int nf=Closed(PERIOD_M5,t,f),nq=Closed(PERIOD_M15,t,q),nh=Closed(PERIOD_H1,t,h);
      if(nf<300 || nq<300 || nh<200) return false;
      double af[];
      double aq[];
      Wilder(f,nf,af); Wilder(q,nq,aq);
      m_atr=aq[nq-1];
      m_h1=TrendH1(h,nh);
      m_bar=t; m_ok=true;
      //--- ultimo impulso do M15 e o tempo desde o fechamento dele
      int k=nq-1,d=0;
      while(k>nq-3-InpDayWaitBars && (d=Impulse(q,aq,k,InpDayBodyM15))==0) k--;
      if(d==0) { m_note="sem impulso no M15"; return true; }
      datetime ts=q[k].time+900;
      if(t<=ts || t-ts>InpDayWaitBars*900) { m_note="aguardando gatilho no M5"; return true; }
      if(f[nf-1].time+300!=t || Impulse(f,af,nf-1,InpDayBodyM5)!=d) { m_note="aguardando gatilho no M5"; return true; }
      for(int i=nf-2;i>0 && f[i].time+300>ts;i--)                // so o primeiro gatilho de cada impulso
         if(Impulse(f,af,i,InpDayBodyM5)==d) { m_note="gatilho deste impulso já usado"; return true; }
      m_note="impulso no M15 e no M5";
      m_dir=d;
      return true;
     }
   int               Signal() const { return m_dir; }
   int               H1() const     { return m_h1; }
   double            Atr() const    { return m_atr; }
   datetime          Bar() const    { return m_bar; }
   string            Note() const   { return m_note; }
  };

CDayTrade g_day;

#endif
//+------------------------------------------------------------------+
