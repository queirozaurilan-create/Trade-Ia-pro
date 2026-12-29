//+------------------------------------------------------------------+
//| Score.mqh - pontuacao tecnica de -12 a +12 (indicador Pine v6)   |
//|                                                                  |
//| Somente candles fechados do timeframe operacional. Volume e o de |
//| ticks (o MT5 nao tem volume real em CFD); VWAP reinicia no dia   |
//| do servidor; volume forte = acima da media de 20 candles.        |
//+------------------------------------------------------------------+
#ifndef SSG_SCORE_MQH
#define SSG_SCORE_MQH
#include "News.mqh"

#define SSG_SCORE_BARS 900     // EMA 200 e RSI estabilizados

class CTechScore
  {
private:
   datetime          m_bar;
   bool              m_ok;
   int               m_now,m_prev;          // pontos do ultimo candle fechado e do anterior
   double            m_h20,m_l20,m_h50,m_l50;
   int               m_pull;                // recuo novo: 1 compra, -1 venda
   int               m_h1,m_h4;             // alinhamento das medias em H1 e H4

   static int        Sg(const double a,const double b) { return a>b ? 1 : (a<b ? -1 : 0); }
   //--- media do candle i; ma[] traz a EMA acumulada quando em uso
   static double     Sma(const MqlRates &r[],const int i,const int n)
     {
      double s=0.0;
      for(int k=i-n+1;k<=i;k++) s+=r[k].close;
      return s/n;
     }
   static double     Ema(const MqlRates &r[],const int i,const int n)
     {
      double a=2.0/(n+1.0),e=r[0].close;
      for(int k=1;k<=i;k++) e+=a*(r[k].close-e);
      return e;
     }
   static double     Ma(const MqlRates &r[],const int i,const int n) { return InpScoreUseEMA ? Ema(r,i,n) : Sma(r,i,n); }
   int               Points(const MqlRates &r[],const double &rsi[],const int i) const
     {
      double c=r[i].close;
      double m9=Ma(r,i,9),m20=Ma(r,i,20),m100=Ma(r,i,100),m200=Ma(r,i,200),bb=Sma(r,i,20);
      double pv=0.0,v=0.0,va=0.0;
      datetime d=g_time.DayStart(r[i].time);
      for(int k=i;k>=0 && r[k].time>=d;k--)
        {
         pv+=(r[k].high+r[k].low+r[k].close)/3.0*(double)r[k].tick_volume;
         v+=(double)r[k].tick_volume;
        }
      for(int k=i-19;k<=i;k++) va+=(double)r[k].tick_volume/20.0;
      int cd=Sg(c,r[i].open);
      int p=2*Sg(c,m200);
      if(m9>m20 && m20>m100 && m100>m200) p+=2;
      if(m9<m20 && m20<m100 && m100<m200) p-=2;
      p+=Sg(m9,m20)+Sg(c,m20);
      if(rsi[i]>=55.0) p++;
      if(rsi[i]<=45.0) p--;
      p+=Sg(rsi[i],rsi[i-1])+Sg(c,bb);
      if(v>0.0) p+=Sg(c,pv/v);
      if(cd!=0 && cd==Sg(c,m9)) p+=cd;
      if((double)r[i].tick_volume>va) p+=cd;
      return p;
     }

   //--- SMA 9 > 20 > 100 > 200 = 1; ordem inversa = -1; misturadas = 0
   static int        Aligned(const MqlRates &r[],const int i)
     {
      double a=Ma(r,i,9),b=Ma(r,i,20),c=Ma(r,i,100),d=Ma(r,i,200);
      if(a>b && b>c && c>d) return 1;
      if(a<b && b<c && c<d) return -1;
      return 0;
     }
   //--- alinhamento do ultimo candle do timeframe maior ja FECHADO no instante t
   static bool       HigherAligned(const ENUM_TIMEFRAMES tf,const datetime t,int &dir)
     {
      MqlRates r[];
      int n=CopyRates(g_sym.Name(),tf,0,SSG_SCORE_BARS,r);
      while(n>0 && r[n-1].time+PeriodSeconds(tf)>t) n--;
      if(n<260) return false;
      dir=Aligned(r,n-1);
      return true;
     }
   //--- medias alinhadas, toque na SMA 20 nos ultimos 5 candles e fechamento de volta a favor
   static int        Pullback(const MqlRates &r[],const int i)
     {
      int d=Aligned(r,i);
      if(d==0 || (r[i].close-r[i].open)*d<=0.0 || (r[i].close-Ma(r,i,20))*d<=0.0) return 0;
      for(int k=i-4;k<=i;k++)
         if(((d>0 ? r[k].low : r[k].high)-Ma(r,k,20))*d<=0.0) return d;
      return 0;
     }

public:
                     CTechScore():m_bar(0),m_ok(false),m_now(0),m_prev(0),m_h20(0),m_l20(0),m_h50(0),m_l50(0),m_pull(0),m_h1(0),m_h4(0) {}
   void              Reset() { m_bar=0; m_ok=false; }
   bool              Update()
     {
      datetime t=iTime(g_sym.Name(),InpEntryTimeframe,0);
      if(t==0) return false;
      if(t==m_bar && m_ok) return true;
      MqlRates r[];
      int n=CopyRates(g_sym.Name(),InpEntryTimeframe,1,SSG_SCORE_BARS,r);
      m_ok=false;
      if(n<260) return false;
      double rsi[];
      ArrayResize(rsi,n);
      double up=0.0,dn=0.0;
      rsi[0]=50.0;
      for(int i=1;i<n;i++)                                       // RSI de Wilder, 14 periodos
        {
         double ch=r[i].close-r[i-1].close;
         up+=(MathMax(ch,0.0)-up)/14.0;
         dn+=(MathMax(-ch,0.0)-dn)/14.0;
         rsi[i]=(up+dn>0.0 ? 100.0*up/(up+dn) : 50.0);
        }
      m_now=Points(r,rsi,n-1);
      m_prev=Points(r,rsi,n-2);
      m_pull=0;
      if(InpScoreEntry==SCORE_ENTRY_PULLBACK)
        {
         if(!HigherAligned(PERIOD_H1,t,m_h1) || !HigherAligned(PERIOD_H4,t,m_h4)) return false;
         int now=Pullback(r,n-1);
         if(now!=Pullback(r,n-2)) m_pull=now;                    // so quando o recuo termina, sem repetir
        }
      //--- suporte e resistencia dos candles ANTERIORES ao do sinal
      m_h50=r[n-2].high; m_l50=r[n-2].low; m_h20=m_h50; m_l20=m_l50;
      for(int k=2;k<=50;k++)
        {
         m_h50=MathMax(m_h50,r[n-1-k].high); m_l50=MathMin(m_l50,r[n-1-k].low);
         if(k<=20) { m_h20=m_h50; m_l20=m_l50; }
        }
      m_bar=t; m_ok=true;
      return true;
     }
   //--- lado da EMA 50 do ultimo candle H4 ja fechado; 0 = sem historico
   static int        SideEma50H4(const datetime t)
     {
      MqlRates r[];
      int n=CopyRates(g_sym.Name(),PERIOD_H4,0,SSG_SCORE_BARS,r);
      while(n>0 && r[n-1].time+PeriodSeconds(PERIOD_H4)>t) n--;
      if(n<150) return 0;
      return Sg(r[n-1].close,Ema(r,n-1,50));
     }
   int               Now() const                { return m_now; }
   int               Previous() const           { return m_prev; }
   int               PullbackSignal() const     { return m_pull; }
   int               H1() const                 { return m_h1; }
   int               H4() const                 { return m_h4; }
   double            Stop20(const int dir) const   { return dir>0 ? m_l20 : m_h20; }
   double            Level50(const int dir) const  { return dir>0 ? m_h50 : m_l50; }
  };

CTechScore g_score;

#endif
//+------------------------------------------------------------------+
