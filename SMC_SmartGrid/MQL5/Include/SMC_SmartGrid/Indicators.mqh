//+------------------------------------------------------------------+
//| Indicators.mqh - handles reutilizados, leitura so de candle      |
//| fechado (shift 1) e atualizacao apenas em candle novo.           |
//+------------------------------------------------------------------+
#ifndef SSG_INDICATORS_MQH
#define SSG_INDICATORS_MQH
#include "SymbolSpec.mqh"

#define SSG_ATR_AVG  100
#define SSG_SLOPE    5

class CTfIndicators
  {
private:
   string            m_sym;
   ENUM_TIMEFRAMES   m_tf;
   int               m_h9,m_h20,m_h50,m_h100,m_h200,m_hAdx,m_hAtr,m_hRsi,m_hBands;
   datetime          m_bar;

   bool              Read(const int handle,const int buffer,const int count,double &out[])
     {
      if(handle==INVALID_HANDLE) return false;
      if(CopyBuffer(handle,buffer,1,count,out)!=count) return false;
      for(int i=0;i<count;i++)
         if(out[i]==EMPTY_VALUE || !MathIsValidNumber(out[i])) return false;
      return true;
     }
   bool              Read1(const int handle,const int buffer,double &value)
     {
      double b[];
      if(!Read(handle,buffer,1,b)) return false;
      value=b[0];
      return true;
     }

public:
   bool              ready;
   double            ema9,ema20,ema50,ema50prev,ema100,ema200;
   double            adx,plusDI,minusDI,atr,atrAvg,rsi,rsiPrev;
   double            bbUp,bbMid,bbLow,close;

                     CTfIndicators():m_sym(""),m_tf(PERIOD_CURRENT),m_h9(INVALID_HANDLE),m_h20(INVALID_HANDLE),m_h50(INVALID_HANDLE),m_h100(INVALID_HANDLE),
                     m_h200(INVALID_HANDLE),m_hAdx(INVALID_HANDLE),m_hAtr(INVALID_HANDLE),m_hRsi(INVALID_HANDLE),m_hBands(INVALID_HANDLE),m_bar(0),
                     ready(false),ema9(0),ema20(0),ema50(0),ema50prev(0),ema100(0),ema200(0),adx(0),plusDI(0),minusDI(0),atr(0),atrAvg(0),rsi(50),rsiPrev(50),
                     bbUp(0),bbMid(0),bbLow(0),close(0) {}

   bool              Init(const string sym,const ENUM_TIMEFRAMES tf)
     {
      m_sym=sym; m_tf=tf; m_bar=0; ready=false;
      m_h9    =iMA(sym,tf,9,0,MODE_EMA,PRICE_CLOSE);
      m_h20   =iMA(sym,tf,20,0,MODE_EMA,PRICE_CLOSE);
      m_h50   =iMA(sym,tf,50,0,MODE_EMA,PRICE_CLOSE);
      m_h100  =iMA(sym,tf,100,0,MODE_EMA,PRICE_CLOSE);
      m_h200  =iMA(sym,tf,200,0,MODE_EMA,PRICE_CLOSE);
      m_hAdx  =iADX(sym,tf,14);
      m_hAtr  =iATR(sym,tf,14);
      m_hRsi  =iRSI(sym,tf,14,PRICE_CLOSE);
      m_hBands=iBands(sym,tf,20,0,2.0,PRICE_CLOSE);
      return (m_h9!=INVALID_HANDLE && m_h20!=INVALID_HANDLE && m_h50!=INVALID_HANDLE && m_h100!=INVALID_HANDLE && m_h200!=INVALID_HANDLE &&
              m_hAdx!=INVALID_HANDLE && m_hAtr!=INVALID_HANDLE && m_hRsi!=INVALID_HANDLE && m_hBands!=INVALID_HANDLE);
     }
   void              Release(int &h) { if(h!=INVALID_HANDLE) IndicatorRelease(h); h=INVALID_HANDLE; }
   void              Deinit()
     {
      Release(m_h9); Release(m_h20); Release(m_h50); Release(m_h100); Release(m_h200);
      Release(m_hAdx); Release(m_hAtr); Release(m_hRsi); Release(m_hBands);
      ready=false;
     }
   //--- true quando os dados do candle fechado mais recente estao prontos
   bool              Update()
     {
      datetime t=iTime(m_sym,m_tf,0);
      if(t==0) { ready=false; return false; }
      if(t==m_bar && ready) return true;
      double b[];
      bool ok=true;
      ok=ok && Read1(m_h9,0,ema9);
      ok=ok && Read1(m_h20,0,ema20);
      ok=ok && Read(m_h50,0,SSG_SLOPE+1,b);
      if(ok) { ema50=b[SSG_SLOPE]; ema50prev=b[0]; }
      ok=ok && Read1(m_h100,0,ema100);
      ok=ok && Read1(m_h200,0,ema200);
      ok=ok && Read1(m_hAdx,0,adx);
      ok=ok && Read1(m_hAdx,1,plusDI);
      ok=ok && Read1(m_hAdx,2,minusDI);
      ok=ok && Read(m_hAtr,0,SSG_ATR_AVG,b);
      if(ok)
        {
         double sum=0.0;
         for(int i=0;i<SSG_ATR_AVG;i++) sum+=b[i];
         atrAvg=sum/SSG_ATR_AVG;
         atr=b[SSG_ATR_AVG-1];
        }
      ok=ok && Read(m_hRsi,0,2,b);
      if(ok) { rsiPrev=b[0]; rsi=b[1]; }
      ok=ok && Read1(m_hBands,0,bbMid);
      ok=ok && Read1(m_hBands,1,bbUp);
      ok=ok && Read1(m_hBands,2,bbLow);
      close=iClose(m_sym,m_tf,1);
      ok=ok && close>0.0 && atr>0.0 && atrAvg>0.0 && Bars(m_sym,m_tf)>210;
      ready=ok;
      if(ok) m_bar=t;
      return ok;
     }
   double            AtrRatio() const { return atrAvg>0.0 ? atr/atrAvg : 1.0; }
   double            Slope() const    { return atr>0.0 ? (ema50-ema50prev)/(SSG_SLOPE*atr) : 0.0; }
  };

CTfIndicators g_iEntry;     // timeframe operacional
CTfIndicators g_iConf;      // confirmacao
CTfIndicators g_iTrend;     // tendencia
CTfIndicators g_iMacro;     // macro (opcional)

//+------------------------------------------------------------------+
//| VWAP da sessao (dia do servidor) por volume de ticks/real        |
//+------------------------------------------------------------------+
class CVwap
  {
private:
   datetime          m_day,m_last;
   double            m_pv,m_v;
public:
                     CVwap():m_day(0),m_last(0),m_pv(0),m_v(0) {}
   void              Add(const MqlRates &r)
     {
      if(r.time<=m_last) return;
      datetime d=g_time.DayStart(r.time);
      if(d!=m_day) { m_day=d; m_pv=0.0; m_v=0.0; }
      double v=(r.real_volume>0 ? (double)r.real_volume : (double)r.tick_volume);
      m_pv+=(r.high+r.low+r.close)/3.0*v;
      m_v+=v;
      m_last=r.time;
     }
   void              Reset() { m_day=0; m_last=0; m_pv=0.0; m_v=0.0; }
   double            Value() const { return m_v>0.0 ? m_pv/m_v : 0.0; }
  };

#endif
//+------------------------------------------------------------------+
