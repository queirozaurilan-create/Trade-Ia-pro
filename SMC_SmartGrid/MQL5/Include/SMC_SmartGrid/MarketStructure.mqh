//+------------------------------------------------------------------+
//| MarketStructure.mqh - Market Structure Engine / SMC              |
//|                                                                  |
//| Processa um candle FECHADO por vez, em ordem cronologica. Nenhum |
//| evento confirmado e alterado depois (sem repintura):             |
//|  - swing: extremo com N candles de cada lado; so existe N        |
//|    candles depois do extremo.                                    |
//|  - BOS/CHoCH: FECHAMENTO alem do swing + BreakMinATR.            |
//|  - pavio alem do nivel com fechamento de volta = varredura.      |
//+------------------------------------------------------------------+
#ifndef SSG_STRUCTURE_MQH
#define SSG_STRUCTURE_MQH
#include "Indicators.mqh"

#define SSG_WARMUP     1200
#define SSG_WINDOW     120
#define SSG_MAX_ZONES  60
#define SSG_MAX_LIQ    60
#define SSG_MAX_SWINGS 60
#define SSG_MAX_EVENTS 80

struct SRefLevel
  {
   double            price;
   datetime          time;
   bool              valid;
  };

class CStructure
  {
private:
   string            m_sym;
   ENUM_TIMEFRAMES   m_tf;
   int               m_ext,m_int;
   MqlRates          m_r[];
   int               m_n;
   datetime          m_curBar;
   datetime          m_lastTime;
   long              m_seq;
   double            m_atr;
   int               m_atrCount;
   bool              m_ready;

   SSwing            m_sw[];
   SZone             m_z[];
   SLiquidity        m_liq[];
   SStructEvent      m_ev[];
   long              m_evTotal;          // total de eventos ja criados (para o visual)

   SRefLevel         m_refHigh[2];       // [0] interno, [1] externo
   SRefLevel         m_refLow[2];
   int               m_trend[2];
   SStructEvent      m_lastUp[2];        // ultimo rompimento comprador
   SStructEvent      m_lastDown[2];
   SStructEvent      m_sweepBull;
   SStructEvent      m_sweepBear;
   double            m_rangeHigh,m_rangeLow;

   double            m_dayHigh,m_dayLow;
   datetime          m_day;
   double            m_sesHigh[3],m_sesLow[3];
   bool              m_sesOn[3];
   datetime          m_sesTime[3];

   double            m_sr[];
   int               m_srTouches[];
   bool              m_srDirty;

   void              ClearEvent(SStructEvent &e) { e.Reset(); }
   void              ResetState()
     {
      m_lastTime=0; m_seq=0; m_atr=0.0; m_atrCount=0; m_ready=false; m_evTotal=0;
      ArrayResize(m_sw,0,SSG_MAX_SWINGS+4);
      ArrayResize(m_z,0,SSG_MAX_ZONES+4);
      ArrayResize(m_liq,0,SSG_MAX_LIQ+4);
      ArrayResize(m_ev,0,SSG_MAX_EVENTS+4);
      ArrayResize(m_sr,0); ArrayResize(m_srTouches,0);
      for(int k=0;k<2;k++)
        {
         m_refHigh[k].valid=false; m_refHigh[k].price=0.0; m_refHigh[k].time=0;
         m_refLow[k].valid=false;  m_refLow[k].price=0.0;  m_refLow[k].time=0;
         m_trend[k]=0;
         ClearEvent(m_lastUp[k]);
         ClearEvent(m_lastDown[k]);
        }
      ClearEvent(m_sweepBull); ClearEvent(m_sweepBear);
      m_rangeHigh=0.0; m_rangeLow=0.0;
      m_dayHigh=0.0; m_dayLow=0.0; m_day=0;
      for(int s=0;s<3;s++) { m_sesHigh[s]=0.0; m_sesLow[s]=0.0; m_sesOn[s]=false; m_sesTime[s]=0; }
      m_srDirty=true;
     }

   //--- armazenamento com limite: descarta o mais antigo -------------
   void              PushSwing(const SSwing &s)
     {
      int n=ArraySize(m_sw);
      if(n>=SSG_MAX_SWINGS)
        {
         for(int i=1;i<n;i++) m_sw[i-1]=m_sw[i];
         n--;
        }
      ArrayResize(m_sw,n+1,SSG_MAX_SWINGS+4);
      m_sw[n]=s;
      m_srDirty=true;
     }
   void              PushEvent(const SStructEvent &e)
     {
      int n=ArraySize(m_ev);
      if(n>=SSG_MAX_EVENTS)
        {
         for(int i=1;i<n;i++) m_ev[i-1]=m_ev[i];
         n--;
        }
      ArrayResize(m_ev,n+1,SSG_MAX_EVENTS+4);
      m_ev[n]=e;
      m_evTotal++;
     }
   void              PushZone(const SZone &z)
     {
      int n=ArraySize(m_z);
      for(int i=0;i<n;i++)
         if(m_z[i].type==z.type && m_z[i].dir==z.dir && m_z[i].time==z.time) return;
      if(n>=SSG_MAX_ZONES)
        {
         //--- remove primeiro uma zona encerrada; senao, a mais antiga
         int k=0;
         for(int i=0;i<n;i++) if(m_z[i].state>=ZSTATE_EXHAUSTED) { k=i; break; }
         for(int i=k+1;i<n;i++) m_z[i-1]=m_z[i];
         n--;
        }
      ArrayResize(m_z,n+1,SSG_MAX_ZONES+4);
      m_z[n]=z;
     }
   void              PushLiquidity(const double price,const bool isHigh,const int kind,const datetime t)
     {
      if(price<=0.0) return;
      int n=ArraySize(m_liq);
      if(n>=SSG_MAX_LIQ)
        {
         int k=0;
         for(int i=0;i<n;i++) if(!m_liq[i].active) { k=i; break; }
         for(int i=k+1;i<n;i++) m_liq[i-1]=m_liq[i];
         n--;
        }
      ArrayResize(m_liq,n+1,SSG_MAX_LIQ+4);
      m_liq[n].price=price; m_liq[n].isHigh=isHigh; m_liq[n].kind=kind; m_liq[n].time=t; m_liq[n].active=true;
     }

   //--- liquidez de dia e sessao -------------------------------------
   void              UpdateDayAndSessions(const int i)
     {
      if(PeriodSeconds(m_tf)>3600) return;
      datetime t=m_r[i].time;
      datetime d=g_time.DayStart(t);
      if(d!=m_day)
        {
         if(m_day!=0)
           {
            PushLiquidity(m_dayHigh,true,LIQ_DAY,m_day);
            PushLiquidity(m_dayLow,false,LIQ_DAY,m_day);
           }
         m_day=d; m_dayHigh=m_r[i].high; m_dayLow=m_r[i].low;
        }
      else
        {
         m_dayHigh=MathMax(m_dayHigh,m_r[i].high);
         m_dayLow =MathMin(m_dayLow,m_r[i].low);
        }
      int mask=g_time.SessionMask(t);
      for(int s=0;s<3;s++)
        {
         bool on=((mask & (1<<s))!=0);
         if(on && !m_sesOn[s])      { m_sesHigh[s]=m_r[i].high; m_sesLow[s]=m_r[i].low; m_sesTime[s]=t; }
         else if(on)                { m_sesHigh[s]=MathMax(m_sesHigh[s],m_r[i].high); m_sesLow[s]=MathMin(m_sesLow[s],m_r[i].low); }
         else if(m_sesOn[s])
           {
            PushLiquidity(m_sesHigh[s],true,LIQ_SESSION,m_sesTime[s]);
            PushLiquidity(m_sesLow[s],false,LIQ_SESSION,m_sesTime[s]);
           }
         m_sesOn[s]=on;
        }
     }

   void              UpdateZones(const int i)
     {
      int n=ArraySize(m_z);
      for(int k=0;k<n;k++)
        {
         if(m_z[k].state>=ZSTATE_EXHAUSTED) continue;
         m_z[k].age++;
         double size=m_z[k].top-m_z[k].bottom;
         bool in=(m_z[k].dir>0 ? m_r[i].low<=m_z[k].top : m_r[i].high>=m_z[k].bottom);
         if(in)
           {
            if(!m_z[k].inside) m_z[k].touches++;
            m_z[k].lastTouch=m_seq;
            double depth=(m_z[k].dir>0 ? m_z[k].top-m_r[i].low : m_r[i].high-m_z[k].bottom);
            if(size>0.0) m_z[k].fill=MathMax(m_z[k].fill,ClampD(depth/size,0.0,1.0));
           }
         m_z[k].inside=in;
         bool broken=(m_z[k].dir>0 ? m_r[i].close<m_z[k].bottom : m_r[i].close>m_z[k].top);
         if(broken)                                 m_z[k].state=ZSTATE_INVALID;
         else if(m_z[k].touches>InpOBMaxRetests)    m_z[k].state=ZSTATE_EXHAUSTED;
         else if(m_z[k].age>InpZoneExpirationBars)  m_z[k].state=ZSTATE_EXPIRED;
         else if(m_z[k].fill>=1.0)                  m_z[k].state=ZSTATE_MITIGATED;
         if(m_z[k].state>=ZSTATE_EXHAUSTED) m_z[k].ended=m_r[i].time;
        }
     }

   void              DetectSweeps(const int i)
     {
      if(!InpEnableLiquiditySweep || m_atr<=0.0) return;
      SStructEvent bull,bear;
      ClearEvent(bull); ClearEvent(bear);
      int n=ArraySize(m_liq);
      for(int k=0;k<n;k++)
        {
         if(!m_liq[k].active) continue;
         double lv=m_liq[k].price;
         double q=(m_liq[k].kind==LIQ_SWING ? 0.7 : (m_liq[k].kind==LIQ_SESSION ? 0.85 : 1.0));
         if(m_liq[k].isHigh)
           {
            if(m_r[i].high<=lv) continue;
            if(m_r[i].close<lv)
              {
               m_liq[k].active=false;
               if(q>bear.quality)
                 { bear.type=EVENT_SWEEP; bear.dir=-1; bear.external=true; bear.level=lv; bear.origin=m_liq[k].time; bear.quality=q; }
              }
            else if(m_r[i].close>lv+InpBreakMinATR*m_atr) m_liq[k].active=false;   // rompido de fato
           }
         else
           {
            if(m_r[i].low>=lv) continue;
            if(m_r[i].close>lv)
              {
               m_liq[k].active=false;
               if(q>bull.quality)
                 { bull.type=EVENT_SWEEP; bull.dir=1; bull.external=true; bull.level=lv; bull.origin=m_liq[k].time; bull.quality=q; }
              }
            else if(m_r[i].close<lv-InpBreakMinATR*m_atr) m_liq[k].active=false;
           }
        }
      if(bull.quality>0.0)
        {
         bull.extreme=m_r[i].low; bull.time=m_r[i].time; bull.seq=m_seq;
         m_sweepBull=bull;
         PushEvent(bull);
        }
      if(bear.quality>0.0)
        {
         bear.extreme=m_r[i].high; bear.time=m_r[i].time; bear.seq=m_seq;
         m_sweepBear=bear;
         PushEvent(bear);
        }
     }

   //--- Order Block: ultimo candle contrario antes do deslocamento
   void              CreateOrderBlock(const int i,const int dir,const bool external)
     {
      if(!InpEnableOrderBlocks || m_atr<=0.0) return;
      int from=MathMax(0,i-25);
      int k=i;
      for(int j=i-1;j>=from;j--)
        {
         if(dir>0 && m_r[j].low<m_r[k].low)   k=j;
         if(dir<0 && m_r[j].high>m_r[k].high) k=j;
        }
      int ob=-1;
      for(int j=k;j>=MathMax(from,k-3);j--)
        {
         if(dir>0 && m_r[j].close<m_r[j].open) { ob=j; break; }
         if(dir<0 && m_r[j].close>m_r[j].open) { ob=j; break; }
        }
      if(ob<0 || ob==i) return;
      SZone z;
      z.Reset();
      z.type=ZONE_OB; z.dir=dir;
      z.top   =MathMax(m_r[ob].high,m_r[k].high);
      z.bottom=MathMin(m_r[ob].low,m_r[k].low);
      if(dir>0) z.top=m_r[ob].high; else z.bottom=m_r[ob].low;
      double impulse=(dir>0 ? m_r[i].close-z.top : z.bottom-m_r[i].close);
      if(impulse<InpOBImpulseATR*m_atr || z.top<=z.bottom) return;
      z.time=m_r[ob].time; z.confirmed=m_r[i].time; z.external=external;
      PushZone(z);
     }

   //--- BOS / CHoCH (k: 0 interno, 1 externo)
   void              DetectBreaks(const int i,const int k)
     {
      if(m_atr<=0.0) return;
      double buf=InpBreakMinATR*m_atr;
      if(m_refHigh[k].valid && m_r[i].close>m_refHigh[k].price+buf) RegisterBreak(i,k,1);
      if(m_refLow[k].valid  && m_r[i].close<m_refLow[k].price-buf)  RegisterBreak(i,k,-1);
     }
   void              RegisterBreak(const int i,const int k,const int dir)
     {
      SStructEvent e;
      ClearEvent(e);
      e.type=(m_trend[k]==-dir ? EVENT_CHOCH : EVENT_BOS);
      e.dir=dir; e.external=(k==1); e.quality=(k==1 ? 1.0 : 0.6);
      e.level =(dir>0 ? m_refHigh[k].price : m_refLow[k].price);
      e.origin=(dir>0 ? m_refHigh[k].time  : m_refLow[k].time);
      e.extreme=m_r[i].close; e.time=m_r[i].time; e.seq=m_seq;
      m_trend[k]=dir;
      if(dir>0) m_refHigh[k].valid=false; else m_refLow[k].valid=false;
      bool enabled=(e.type==EVENT_BOS ? InpEnableBOS : InpEnableCHoCH);
      if(enabled)
        {
         if(dir>0) m_lastUp[k]=e; else m_lastDown[k]=e;
         PushEvent(e);
        }
      CreateOrderBlock(i,dir,k==1);
     }

   void              DetectFVG(const int i)
     {
      if(!InpEnableFVG || m_atr<=0.0 || i<2) return;
      SZone z;
      z.Reset();
      if(m_r[i].low>m_r[i-2].high && m_r[i-1].close>m_r[i-1].open)
        { z.dir=1;  z.top=m_r[i].low;    z.bottom=m_r[i-2].high; }
      else if(m_r[i].high<m_r[i-2].low && m_r[i-1].close<m_r[i-1].open)
        { z.dir=-1; z.top=m_r[i-2].low;  z.bottom=m_r[i].high; }
      if(z.dir==0 || z.top-z.bottom<InpMinimumFVGSizeATR*m_atr) return;
      z.time=m_r[i-1].time; z.confirmed=m_r[i].time;
      PushZone(z);
     }

   //--- swing confirmado no candle i para o candidato i-L
   void              DetectSwing(const int i,const int k)
     {
      int L=(k==1 ? m_ext : m_int);
      int c=i-L;
      if(c-L<0) return;
      bool hi=true,lo=true;
      for(int j=1;j<=L && (hi || lo);j++)
        {
         if(m_r[c-j].high>=m_r[c].high || m_r[c+j].high>m_r[c].high) hi=false;
         if(m_r[c-j].low<=m_r[c].low   || m_r[c+j].low<m_r[c].low)   lo=false;
        }
      if(hi)
        {
         m_refHigh[k].price=m_r[c].high; m_refHigh[k].time=m_r[c].time; m_refHigh[k].valid=true;
         if(k==1) NewExternal(m_r[c].high,m_r[c].time,true);
        }
      if(lo)
        {
         m_refLow[k].price=m_r[c].low; m_refLow[k].time=m_r[c].time; m_refLow[k].valid=true;
         if(k==1) NewExternal(m_r[c].low,m_r[c].time,false);
        }
     }
   void              NewExternal(const double price,const datetime t,const bool isHigh)
     {
      int kind=LIQ_SWING;
      int n=ArraySize(m_liq);
      for(int i=0;i<n;i++)
         if(m_liq[i].active && m_liq[i].isHigh==isHigh && (m_liq[i].kind==LIQ_SWING || m_liq[i].kind==LIQ_EQUAL) &&
            MathAbs(m_liq[i].price-price)<=InpEqualLevelATR*m_atr)
           { kind=LIQ_EQUAL; m_liq[i].kind=LIQ_EQUAL; }
      PushLiquidity(price,isHigh,kind,t);
      SSwing s;
      s.price=price; s.time=t; s.isHigh=isHigh;
      PushSwing(s);
      if(isHigh) m_rangeHigh=price; else m_rangeLow=price;
     }

   void              Process(const int i)
     {
      m_seq++;
      double tr=m_r[i].high-m_r[i].low;
      if(i>0)
        {
         tr=MathMax(tr,MathAbs(m_r[i].high-m_r[i-1].close));
         tr=MathMax(tr,MathAbs(m_r[i].low-m_r[i-1].close));
        }
      m_atrCount++;
      if(m_atrCount<=14) m_atr+=(tr-m_atr)/m_atrCount;
      else               m_atr+=(tr-m_atr)/14.0;
      UpdateZones(i);
      DetectSweeps(i);
      UpdateDayAndSessions(i);
      DetectBreaks(i,0);
      DetectBreaks(i,1);
      DetectFVG(i);
      DetectSwing(i,0);
      DetectSwing(i,1);
      //--- a faixa de negociacao acompanha o preco quando ele a ultrapassa
      if(m_rangeHigh>0.0) m_rangeHigh=MathMax(m_rangeHigh,m_r[i].high);
      if(m_rangeLow>0.0)  m_rangeLow =MathMin(m_rangeLow,m_r[i].low);
      m_lastTime=m_r[i].time;
     }
   bool              Rebuild()
     {
      ResetState();
      ArrayResize(m_r,0);
      int n=CopyRates(m_sym,m_tf,1,SSG_WARMUP,m_r);
      if(n<200) return false;
      m_n=n;
      for(int i=0;i<n;i++) Process(i);
      m_ready=true;
      return true;
     }

public:
                     CStructure():m_sym(""),m_tf(PERIOD_CURRENT),m_ext(5),m_int(2),m_n(0),m_curBar(0),m_lastTime(0),m_seq(0),m_atr(0),m_atrCount(0),m_ready(false),
                     m_evTotal(0),m_rangeHigh(0),m_rangeLow(0),m_dayHigh(0),m_dayLow(0),m_day(0),m_srDirty(true) {}

   void              Init(const string sym,const ENUM_TIMEFRAMES tf,const int ext,const int internal)
     {
      m_sym=sym; m_tf=tf; m_ext=ext; m_int=internal; m_curBar=0; m_n=0;
      ResetState();
     }
   //--- retorna true quando pelo menos um candle novo foi processado
   bool              Update()
     {
      datetime t0=iTime(m_sym,m_tf,0);
      if(t0==0 || (t0==m_curBar && m_ready)) return false;
      if(!m_ready)
        {
         if(!Rebuild()) return false;
         m_curBar=t0;
         return true;
        }
      int n=CopyRates(m_sym,m_tf,1,SSG_WINDOW,m_r);
      if(n<SSG_WINDOW) return false;
      m_n=n;
      if(m_r[n-1].time<=m_lastTime) { m_curBar=t0; return false; }   // historico ainda nao sincronizado
      if(m_r[0].time>=m_lastTime)                                    // lacuna maior que a janela
        {
         if(!Rebuild()) return false;
         m_curBar=t0;
         return true;
        }
      for(int i=0;i<n;i++)
         if(m_r[i].time>m_lastTime) Process(i);
      m_curBar=t0;
      return true;
     }

   //--- consultas ----------------------------------------------------
   bool              Ready() const           { return m_ready; }
   long              Seq() const             { return m_seq; }
   double            Atr() const             { return m_atr; }
   int               Trend(const bool external) const { return m_trend[external ? 1 : 0]; }
   datetime          LastTime() const        { return m_lastTime; }
   int               BarsCount() const       { return m_n; }
   //--- shift 0 = ultimo candle fechado
   bool              Bar(const int shift,MqlRates &out) const
     {
      int i=m_n-1-shift;
      if(i<0 || i>=m_n) return false;
      out=m_r[i];
      return true;
     }
   void              LastBreak(const int dir,const bool external,SStructEvent &out) const
     { if(dir>0) out=m_lastUp[external ? 1 : 0]; else out=m_lastDown[external ? 1 : 0]; }
   int               BarsSinceBreak(const int dir,const bool external) const
     {
      long s=(dir>0 ? m_lastUp[external ? 1 : 0].seq : m_lastDown[external ? 1 : 0].seq);
      return (int)MathMin(m_seq-s,(long)1000000);
     }
   void              Sweep(const int dir,SStructEvent &out) const { if(dir>0) out=m_sweepBull; else out=m_sweepBear; }
   int               BarsSinceSweep(const int dir) const
     { return (int)MathMin(m_seq-(dir>0 ? m_sweepBull.seq : m_sweepBear.seq),(long)1000000); }
   int               ZoneCount() const       { return ArraySize(m_z); }
   bool              ZoneAt(const int i,SZone &out) const
     { if(i<0 || i>=ArraySize(m_z)) return false; out=m_z[i]; return true; }
   int               EventCount() const      { return ArraySize(m_ev); }
   long              EventTotal() const      { return m_evTotal; }
   bool              EventAt(const int i,SStructEvent &out) const
     { if(i<0 || i>=ArraySize(m_ev)) return false; out=m_ev[i]; return true; }
   double            RangeHigh() const       { return m_rangeHigh; }
   double            RangeLow() const        { return m_rangeLow; }

   //--- zona a favor de 'dir', tocada nos ultimos 'recency' candles e ainda valida
   bool              TouchedZone(const int dir,const int type,const int recency,SZone &out) const
     {
      int best=-1;
      double bestQ=-1.0;
      int n=ArraySize(m_z);
      for(int i=0;i<n;i++)
        {
         if(m_z[i].type!=type || m_z[i].dir!=dir || m_z[i].state>=ZSTATE_EXHAUSTED) continue;
         long since=m_seq-m_z[i].lastTouch;
         if(since>=recency) continue;
         if(type==ZONE_FVG && InpFVGEntry50 && m_z[i].fill<0.5) continue;
         double q=ZoneQuality(m_z[i])-0.05*(double)since;
         if(q>bestQ) { bestQ=q; best=i; }
        }
      if(best<0) return false;
      out=m_z[best];
      return true;
     }
   //--- 1.0 no primeiro toque; decai com retestes, mitigacao total e idade
   static double     ZoneQuality(const SZone &z)
     {
      double q=1.0;
      if(z.touches>1) q-=0.25*(z.touches-1);
      if(z.fill>=1.0) q-=0.20;
      if(z.age>InpZoneExpirationBars/2) q-=0.10;
      if(z.type==ZONE_OB && !z.external) q-=0.20;
      return ClampD(q,0.2,1.0);
     }
   //--- posicao do preco na faixa: 0 = fundo (discount), 1 = topo (premium)
   double            RangePosition(const double price) const
     {
      if(m_rangeHigh<=0.0 || m_rangeLow<=0.0 || m_rangeHigh-m_rangeLow<=0.5*m_atr) return 0.5;
      return ClampD((price-m_rangeLow)/(m_rangeHigh-m_rangeLow),0.0,1.0);
     }
   //--- ultimo swing externo/interno de protecao
   double            LastSwing(const bool isHigh,const bool external) const
     {
      int k=(external ? 1 : 0);
      return isHigh ? m_refHigh[k].price : m_refLow[k].price;
     }
   //--- ultima pernada: do ultimo fundo externo confirmado ate a maxima desde entao (venda: espelho).
   //--- E a mesma conta para o motor Fibonacci e para o desenho
   bool              Leg(const int dir,double &a,double &b,datetime &ta,datetime &tb) const
     {
      a=(dir>0 ? m_refLow[1].price : m_refHigh[1].price);
      ta=(dir>0 ? m_refLow[1].time : m_refHigh[1].time);
      b=0.0; tb=0;
      if(a<=0.0 || ta==0 || m_n<3 || m_trend[1]!=dir || m_r[0].time>ta) return false;
      for(int i=0;i<m_n;i++)
        {
         if(m_r[i].time<ta) continue;
         if((m_r[i].close-a)*dir<0.0) return false;                    // perdeu a origem: pernada encerrada
         double x=(dir>0 ? m_r[i].high : m_r[i].low);
         if(b==0.0 || (x-b)*dir>0.0) { b=x; tb=m_r[i].time; }
        }
      return ((b-a)*dir>0.0 && tb>ta);
     }
   int               LiqCount() const { return ArraySize(m_liq); }
   bool              LiqAt(const int i,SLiquidity &out) const
     { if(i<0 || i>=ArraySize(m_liq)) return false; out=m_liq[i]; return true; }
   double            LowestLow(const int bars) const
     {
      double v=0.0;
      for(int i=MathMax(0,m_n-bars);i<m_n;i++) if(v==0.0 || m_r[i].low<v) v=m_r[i].low;
      return v;
     }
   double            HighestHigh(const int bars) const
     {
      double v=0.0;
      for(int i=MathMax(0,m_n-bars);i<m_n;i++) if(m_r[i].high>v) v=m_r[i].high;
      return v;
     }
   //--- suportes e resistencias: agrupamento de swings com >= 2 toques
   void              BuildSR()
     {
      if(!m_srDirty) return;
      m_srDirty=false;
      ArrayResize(m_sr,0,20); ArrayResize(m_srTouches,0,20);
      int n=ArraySize(m_sw);
      double tol=0.5*m_atr;
      bool used[SSG_MAX_SWINGS];
      for(int i=0;i<SSG_MAX_SWINGS;i++) used[i]=false;
      for(int i=n-1;i>=0;i--)
        {
         if(used[i]) continue;
         double sum=m_sw[i].price;
         int c=1;
         for(int j=i-1;j>=0;j--)
            if(!used[j] && MathAbs(m_sw[j].price-m_sw[i].price)<=tol) { sum+=m_sw[j].price; c++; used[j]=true; }
         if(c<2) continue;
         int k=ArraySize(m_sr);
         if(k>=8) break;
         ArrayResize(m_sr,k+1,20); ArrayResize(m_srTouches,k+1,20);
         m_sr[k]=sum/c; m_srTouches[k]=c;
        }
     }
   int               SRCount() const { return ArraySize(m_sr); }
   double            SRLevel(const int i) const   { return m_sr[i]; }
   int               SRTouches(const int i) const { return m_srTouches[i]; }
   //--- alvo: liquidez ativa ou S/R mais proximo alem de 'minDist'
   double            NextLiquidity(const int dir,const double price,const double minDist)
     {
      double best=0.0;
      int n=ArraySize(m_liq);
      for(int i=0;i<n;i++)
        {
         if(!m_liq[i].active || m_liq[i].isHigh!=(dir>0)) continue;
         double d=(m_liq[i].price-price)*dir;
         if(d<minDist) continue;
         if(best==0.0 || d<(best-price)*dir) best=m_liq[i].price;
        }
      BuildSR();
      n=ArraySize(m_sr);
      for(int i=0;i<n;i++)
        {
         double d=(m_sr[i]-price)*dir;
         if(d<minDist) continue;
         if(best==0.0 || d<(best-price)*dir) best=m_sr[i];
        }
      if(InpUsePsychLevels && price>0.0)
        {
         double step=MathPow(10.0,MathFloor(MathLog10(price))-1.0);   // 60.000 -> 1.000; 2.400 -> 100
         double lv=(dir>0 ? MathCeil((price+minDist)/step) : MathFloor((price-minDist)/step))*step;
         if(best==0.0 || (lv-price)*dir<(best-price)*dir) best=lv;
        }
      return best;
     }
  };

CStructure g_sEntry;
CStructure g_sConf;
CStructure g_sTrend;

#endif
//+------------------------------------------------------------------+
