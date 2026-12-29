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

public:
                     CTechScore():m_bar(0),m_ok(false),m_now(0),m_prev(0),m_h20(0),m_l20(0),m_h50(0),m_l50(0) {}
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
   int               Now() const                { return m_now; }
   int               Previous() const           { return m_prev; }
   double            Stop20(const int dir) const   { return dir>0 ? m_l20 : m_h20; }
   double            Level50(const int dir) const  { return dir>0 ? m_h50 : m_l50; }
  };

CTechScore g_score;

#endif
//+------------------------------------------------------------------+
