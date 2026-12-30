//+------------------------------------------------------------------+
//| VideoRule.mqh - J: regra do video                                 |
//| M15 da o lado, recuo de 50% ou mais na pernada do M5, CHoCH com   |
//| forca no M1. Stop alem do fundo do recuo, alvo na ponta.          |
//| Regra escrita: colaboracao/tarefas/T040_regra_do_video.md         |
//| EXPERIMENTAL: nunca medida em preco real.                         |
//+------------------------------------------------------------------+
#ifndef SSG_VIDEORULE_MQH
#define SSG_VIDEORULE_MQH

#include "SymbolSpec.mqh"
#include "TimeEngine.mqh"
#include "Inputs.mqh"

//--- numeros da regra. Nao sao parametros de proposito: mudar um deles cria outra regra
#define VR_EPS        0.000000001
#define VR_LEVEL      0.5          // recuo minimo
#define VR_DEEP       0.764        // borda funda da faixa, so para a confluencia
#define VR_LEG_ATR    3.0          // tamanho minimo da pernada do M5
#define VR_BODY_ATR   1.0          // corpo minimo do CHoCH no M1
#define VR_WAIT_MS    1500000      // 25 minutos entre o toque e o gatilho
#define VR_LEG_BARS   60
#define VR_MIN_RR     1.5
#define VR_MAX_COST   0.15         // spread maximo, em partes do stop
#define VR_WARM       4320         // candles de M1 relidos ao ligar (3 dias)
#define VR_KEEP       1200
#define VR_HOLD_MS    3000         // o MT5 pode atrasar os indicadores na virada do minuto: o sinal espera ate 3 s
#define VR_NOTHING    (-1.0e300)

//--- candle no preco do lado: na venda o preco entra com o sinal trocado, e a regra e a mesma
struct SVBar
  {
   double            o,h,l,c;
   long              t1;           // primeiro tick
   long              tHigh;        // primeiro tick da maxima
   double            lowAfter;     // menor preco depois dela
   long              tLow;         // ultimo tick da minima
   double            top;          // maior preco depois da minima
   long              tTop;
   double            topLow;       // menor preco depois desse
  };
struct SVZone
  {
   double            lo;           // borda de baixo da zona inteira
   double            x0,x1;        // parte dentro da faixa
   bool              seen;
  };
enum ENUM_SSG_VIDEO_STATE
  {
   VR_STATE_WAIT=0,          // esperando 50%
   VR_STATE_EARLY=1,         // 50% tocado antes da hora
   VR_STATE_TOUCHED=2,       // tocou, esperando o CHoCH
   VR_STATE_DONE=3           // usada ou perdida
  };

class CVideoSide
  {
private:
   int               m_d;
   SVBar             m_b1[];
   SVBar             m_b5[];
   SVBar             m_b15[];
   long              m_k1,m_k5,m_k15;             // candle aberto de cada tempo; -1 = nenhum
   int               m_n1,m_n5,m_n15;             // candles fechados
   //--- M15
   int               m_side;
   double            m_o15,m_e15;
   int               m_top15,m_bot15,m_usedTop15,m_usedBot15;
   //--- M5
   int               m_piv[];
   bool              m_alive,m_elig,m_susp,m_old;
   double            m_o,m_e,m_low;
   long              m_to,m_te,m_day,m_from,m_last;
   int               m_io,m_ie,m_ne;
   SVZone            m_z[];
   int               m_state;
   long              m_touch;
   double            m_deep;
   bool              m_hadZone;
   //--- M1
   int               m_top1,m_used1;

   static void       NewBar(SVBar &b,const long t,const double c)
     {
      b.o=c; b.h=c; b.l=c; b.c=c; b.t1=t; b.tHigh=t; b.lowAfter=c; b.tLow=t; b.top=VR_NOTHING; b.tTop=0; b.topLow=0.0;
     }
   static void       Add(SVBar &b,const long t,const double c)
     {
      if(c>b.h) { b.h=c; b.tHigh=t; b.lowAfter=c; }
      else b.lowAfter=MathMin(b.lowAfter,c);
      if(c<=b.l) { b.l=c; b.tLow=t; b.top=VR_NOTHING; }
      else if(c>b.top) { b.top=c; b.tTop=t; b.topLow=c; }
      else b.topLow=MathMin(b.topLow,c);
      b.c=c;
     }
   //--- o ultimo elemento do vetor e o candle aberto; n conta so os fechados
   static void       Feed(SVBar &b[],const int n,long &k,const long bar,const long t,const double c)
     {
      if(k>=0) { Add(b[n],t,c); return; }
      k=bar;
      ArrayResize(b,n+1,256);
      NewBar(b[n],t,c);
     }
   static bool       Top(const SVBar &b[],const int n,const int i)
     { return i>=2 && i+2<n && b[i].h>=b[i-1].h && b[i].h>=b[i-2].h && b[i].h>b[i+1].h && b[i].h>b[i+2].h; }
   static bool       Bottom(const SVBar &b[],const int n,const int i)
     { return i>=2 && i+2<n && b[i].l<=b[i-1].l && b[i].l<=b[i-2].l && b[i].l<b[i+1].l && b[i].l<b[i+2].l; }
   //--- media do True Range dos 14 candles que terminam em "last"; -1 sem historico
   static double     Atr(const SVBar &b[],const int last)
     {
      if(last<13) return -1.0;
      double s=0.0;
      for(int i=last-13;i<=last;i++)
         s+=(i>0 ? MathMax(b[i].h,b[i-1].c)-MathMin(b[i].l,b[i-1].c) : b[i].h-b[i].l);
      return s/14.0;
     }
   //--- joga fora os candles velhos; devolve quantos sairam
   static int        Trim(SVBar &b[],int &n)
     {
      if(n<2*VR_KEEP) return 0;
      int cut=n-VR_KEEP;
      for(int i=0;i+cut<n;i++) b[i]=b[i+cut];
      n-=cut;
      ArrayResize(b,n,256);
      return cut;
     }
   void              TrimAll()                    // chamado so com os tres candles fechados e nenhum aberto
     {
      int c=Trim(m_b1,m_n1);
      if(c>0) { m_top1-=c; m_used1-=c; }
      c=Trim(m_b5,m_n5);
      if(c>0)
        {
         m_io-=c; m_ie-=c; m_ne-=c;
         int k=0;
         for(int i=0;i<ArraySize(m_piv);i++) if(m_piv[i]>=c) { m_piv[k]=m_piv[i]-c; k++; }
         ArrayResize(m_piv,k);
        }
      c=Trim(m_b15,m_n15);
      if(c>0) { m_top15-=c; m_bot15-=c; m_usedTop15-=c; m_usedBot15-=c; }
     }
   double            Level(const double r) const { return m_e-r*(m_e-m_o); }
   void              End(const string why)
     {
      if(m_elig && m_state!=VR_STATE_DONE) note=(m_state==VR_STATE_TOUCHED ? "recuo perdido: "+why : "pernada acabou: "+why);
      m_alive=false; m_elig=false;
     }
   void              Lose(const string why) { m_state=VR_STATE_DONE; note="recuo perdido: "+why; }
   bool              InRegion(const double p) const    // desconto da pernada do M15
     { return m_side>0 ? p<=m_e15-0.5*(m_e15-m_o15)+VR_EPS : p<=m_o15-0.5*(m_o15-m_e15)+VR_EPS; }

   void              Close15()
     {
      m_n15++;
      m_k15=-1;
      int n=m_n15-1;
      if(m_side>0) m_e15=MathMax(m_e15,m_b15[n].h);
      if(m_side<0) m_e15=MathMin(m_e15,m_b15[n].l);
      bool up=false,dn=false;
      if(n>0 && m_top15>=0 && m_top15!=m_usedTop15 && m_b15[n].c>m_b15[m_top15].h && m_b15[n-1].c<=m_b15[m_top15].h) { up=true; m_usedTop15=m_top15; }
      if(n>0 && m_bot15>=0 && m_bot15!=m_usedBot15 && m_b15[n].c<m_b15[m_bot15].l && m_b15[n-1].c>=m_b15[m_bot15].l) { dn=true; m_usedBot15=m_bot15; }
      if(up && dn) m_side=0;
      else if(up)
        {
         int o=m_top15+1;
         for(int i=o;i<=n;i++) if(m_b15[i].l<=m_b15[o].l) o=i;
         m_side=1; m_o15=m_b15[o].l; m_e15=m_b15[o].h;
         for(int i=o;i<=n;i++) m_e15=MathMax(m_e15,m_b15[i].h);
        }
      else if(dn)
        {
         int o=m_bot15+1;
         for(int i=o;i<=n;i++) if(m_b15[i].h>=m_b15[o].h) o=i;
         m_side=-1; m_o15=m_b15[o].h; m_e15=m_b15[o].l;
         for(int i=o;i<=n;i++) m_e15=MathMin(m_e15,m_b15[i].l);
        }
      //--- so agora conhecidos: valem do proximo fechamento em diante
      if(Top(m_b15,m_n15,n-2))    m_top15=n-2;
      if(Bottom(m_b15,m_n15,n-2)) m_bot15=n-2;
     }

   //--- ponta: maior preco depois do tick da origem; e o menor preco depois da ponta
   void              Tip(const SVBar &b,const int i)
     {
      if(b.h>m_e) { m_e=b.h; m_te=b.tHigh; m_low=b.lowAfter; m_ie=i; }
      else m_low=MathMin(m_low,b.l);
     }
   void              Close5()
     {
      m_n5++;
      m_k5=-1;
      int n=m_n5-1;
      if(Bottom(m_b5,m_n5,n-2))
        {
         int k=ArraySize(m_piv);
         ArrayResize(m_piv,k+1,64);
         m_piv[k]=n-2;
        }
      bool changed=false;
      if(m_alive)
        {
         if(m_b5[n].h>m_e) { Tip(m_b5[n],n); changed=true; }
         m_susp=false;
         if(m_state==VR_STATE_TOUCHED)             // zona perdida: um M5 fechou abaixo dela
           {
            int k=0,z=ArraySize(m_z);
            for(int i=0;i<z;i++) if(m_b5[n].c>=m_z[i].lo) { m_z[k]=m_z[i]; k++; }
            ArrayResize(m_z,k);
           }
        }
      else
        {
         int o=-1;
         for(int i=0;i<ArraySize(m_piv);i++)
            if(m_b5[m_piv[i]].t1>m_from && (o<0 || m_b5[m_piv[i]].l<=m_b5[o].l)) o=m_piv[i];
         if(o>=0)
           {
            m_alive=true; m_elig=false; m_susp=false; m_state=VR_STATE_WAIT; m_touch=0; m_deep=0.0; m_hadZone=false;
            ArrayResize(m_z,0);
            m_io=o; m_ne=0; m_o=m_b5[o].l; m_to=m_b5[o].tLow; m_day=Day(m_last);
            m_e=m_b5[o].top; m_te=m_b5[o].tTop; m_low=m_b5[o].topLow; m_ie=o;
            for(int i=o+1;i<=n;i++) Tip(m_b5[i],i);
           }
        }
      if(!m_alive) return;
      if(!m_elig)
        {
         double a=Atr(m_b5,n);
         if(a>=0.0 && m_e-m_o>=VR_LEG_ATR*a-VR_EPS) { m_elig=true; m_ne=n; changed=true; note="pernada nova"; }
        }
      if(m_elig && changed && (m_state==VR_STATE_WAIT || m_state==VR_STATE_EARLY))
         m_state=(m_low<=Level(VR_LEVEL)+VR_EPS ? VR_STATE_EARLY : VR_STATE_WAIT);
      m_old=(n-(m_elig ? m_ne : m_io)>=VR_LEG_BARS);
     }
   //--- FVG e order block da pernada que cruzam a faixa de 50% a 76,4%
   void              PutZone(const double lo,const double hi,const int known)
     {
      double x0=MathMax(lo,Level(VR_DEEP)),x1=MathMin(hi,Level(VR_LEVEL));
      if(x1-x0<g_sym.Point()-VR_EPS) return;
      for(int i=known+1;i<m_n5;i++) if(m_b5[i].c<lo) return;
      int k=ArraySize(m_z);
      ArrayResize(m_z,k+1,16);
      m_z[k].lo=lo; m_z[k].x0=x0; m_z[k].x1=x1; m_z[k].seen=false;
     }
   void              Zones()
     {
      ArrayResize(m_z,0);
      for(int i=m_io+1;i+1<m_n5;i++) if(m_b5[i+1].l>m_b5[i-1].h) PutZone(m_b5[i-1].h,m_b5[i+1].l,i+1);
      for(int i=m_io;i<=m_ie && i+1<m_n5;i++) if(m_b5[i].c<m_b5[i].o && m_b5[i+1].c>m_b5[i].h) PutZone(m_b5[i].l,m_b5[i].h,i+1);
     }

   //--- CHoCH com forca: fecha acima do topo mais recente, com corpo de 1 ATR
   void              Close1(const double c,const double spread,const bool warm)
     {
      long end=(m_k1+1)*60000;
      m_n1++;
      m_k1=-1;
      int n=m_n1-1,p=m_top1;
      bool broke=(p>=0 && p!=m_used1 && n>0 && m_b1[n].c>m_b1[p].h && m_b1[n-1].c<=m_b1[p].h);
      if(broke) m_used1=p;
      double a=Atr(m_b1,n-1);
      if(broke && a>=0.0 && m_alive && m_elig && m_state==VR_STATE_TOUCHED && end<=m_touch+VR_WAIT_MS &&
         m_b1[n].c-m_b1[n].o>=VR_BODY_ATR*a-VR_EPS && m_b1[p].t1>m_te)
        {
         bool ok=!InpVideoZone;
         for(int i=0;i<ArraySize(m_z);i++) if(m_z[i].seen) ok=true;
         if(ok) Fire(c,spread,warm);
        }
      if(Top(m_b1,m_n1,n-2)) m_top1=n-2;
     }
   void              Fire(const double c,const double sp,const bool warm)
     {
      double off=(m_d>0 ? 0.0 : -sp),e=(m_d>0 ? c+sp : c),lo=MathMin(m_deep,c);
      double st=lo-sp+off,tg=m_e+off,risk=e-st;
      string w="";
      if(m_side<=0)                        w+=", M15 não está a favor";
      if(InpVideoRegion && !InRegion(e))   w+=", fora da região do M15";
      if(e>Level(VR_LEVEL)+VR_EPS)         w+=", preço já passou de 50%";
      if(sp>VR_MAX_COST*risk+VR_EPS)       w+=", spread alto para o stop";
      if(tg-e<VR_MIN_RR*risk-VR_EPS)       w+=", alvo curto";
      if(Closed(m_last2,990))              w+=", fora do horário";
      seen++;
      refused=(w!="");
      sigTime=m_last2; sigSl=m_d*st; sigTp=m_d*tg; sigA=m_d*m_o; sigB=m_d*m_e; sigTa=m_to; sigTb=m_te;
      fresh=!warm;
      if(refused) { note="CHoCH recusado: "+StringSubstr(w,2); return; }
      note="CHoCH com força depois do recuo";
      m_state=VR_STATE_DONE;
     }
   long              m_last2;                     // tick atual

   void              Follow(const double c)
     {
      if(!m_alive) return;
      if(!m_susp && c<=m_e)
        {
         m_low=MathMin(m_low,c);
         if(m_elig && m_state==VR_STATE_WAIT && c<=Level(VR_LEVEL)+VR_EPS)
           {
            if(m_side<=0) Lose("M15 não está a favor");
            else if(InpVideoRegion && !InRegion(c)) Lose("fora da região do M15");
            else
              {
               m_state=VR_STATE_TOUCHED; m_touch=m_last2; m_deep=c; m_hadZone=false;
               note="tocou 50%";
               if(InpVideoZone) Zones();
              }
           }
         if(m_state==VR_STATE_TOUCHED)
           {
            m_deep=MathMin(m_deep,c);
            for(int i=0;i<ArraySize(m_z);i++) if(m_z[i].x0-VR_EPS<=c && c<=m_z[i].x1+VR_EPS) { m_z[i].seen=true; m_hadZone=true; }
           }
        }
      if(c<m_o) { End("furou a origem"); m_from=m_last2; return; }
      if(m_state==VR_STATE_TOUCHED && c>=m_e) Lose("voltou à ponta");
      if(!m_susp && c>m_e)
        {
         if(m_low<=Level(0.5)+VR_EPS) { End("fez ponta nova"); m_from=m_te; return; }
         m_susp=true;                             // espera o M5 fechar para saber a ponta
        }
      if(Day(m_last2)!=m_day) { End("fim do dia"); m_from=m_last2-1; return; }
      if(m_old) { End("60 candles"); m_from=m_last2-1; return; }
      if(m_state==VR_STATE_TOUCHED && m_last2>m_touch+VR_WAIT_MS) Lose(InpVideoZone && !m_hadZone ? "sem FVG nem order block" : "25 minutos sem CHoCH");
     }

public:
   bool              fresh;                       // sinal formado neste tick
   bool              refused;
   long              sigTime;
   double            sigSl,sigTp,sigA,sigB;
   long              sigTa,sigTb;
   int               seen;
   string            note;

                     CVideoSide() { Reset(1); }
   void              Reset(const int d)
     {
      m_d=d;
      ArrayResize(m_b1,0); ArrayResize(m_b5,0); ArrayResize(m_b15,0); ArrayResize(m_piv,0); ArrayResize(m_z,0);
      m_k1=-1; m_k5=-1; m_k15=-1; m_n1=0; m_n5=0; m_n15=0;
      m_side=0; m_o15=0.0; m_e15=0.0; m_top15=-1; m_bot15=-1; m_usedTop15=-1; m_usedBot15=-1;
      m_alive=false; m_elig=false; m_susp=false; m_old=false; m_o=0.0; m_e=0.0; m_low=0.0;
      m_to=0; m_te=0; m_day=0; m_from=-1; m_last=0; m_last2=0; m_io=0; m_ie=0; m_ne=0;
      m_state=VR_STATE_WAIT; m_touch=0; m_deep=0.0; m_hadZone=false; m_top1=-1; m_used1=-1;
      fresh=false; refused=false; sigTime=0; sigSl=0.0; sigTp=0.0; sigA=0.0; sigB=0.0; sigTa=0; sigTb=0; seen=0; note="sem pernada";
     }
   //--- horas de Nova York. O dia vira as 17:00
   static long       NewYorkMs(const long ms) { datetime s=(datetime)(ms/1000); return (long)g_time.NewYork(g_time.ToUTC(s))*1000+ms%1000; }
   static long       Day(const long ms)       { return (NewYorkMs(ms)+7*3600000)/86400000; }
   //--- do minuto "from" ate 18:00, e no fim de semana
   static bool       Closed(const long ms,const int from)
     {
      long t=NewYorkMs(ms);
      int m=(int)(t%86400000/60000),w=(int)((t/86400000+4)%7);
      return (w==6 || (w==5 && m>=from) || (w==0 && m<1080) || (m>=from && m<1080));
     }
   void              Tick(const long t,const double bid,const double ask,const bool warm)
     {
      double c=m_d*bid,sp=ask-bid;
      m_last2=t; fresh=false;
      if(m_k15>=0 && t/900000!=m_k15) Close15();
      bool five=(m_k5>=0 && t/300000!=m_k5);
      if(five) Close5();
      if(m_k1>=0 && t/60000!=m_k1) Close1(c,sp,warm);
      if(m_k1<0 && m_k5<0 && m_k15<0) TrimAll();
      Follow(c);
      if((m_side>0 && c<m_o15) || (m_side<0 && c>m_o15)) m_side=0;
      int k=0,z=ArraySize(m_piv);
      for(int i=0;i<z;i++) if(c>=m_b5[m_piv[i]].l) { m_piv[k]=m_piv[i]; k++; }
      if(k<z) ArrayResize(m_piv,k);
      Feed(m_b1,m_n1,m_k1,t/60000,t,c);
      Feed(m_b5,m_n5,m_k5,t/300000,t,c);
      Feed(m_b15,m_n15,m_k15,t/900000,t,c);
      m_last=t;
     }
   int               Side15() const { return m_side*m_d; }
   bool              Alive() const { return m_alive && m_to==sigTa; }      // a pernada do sinal ainda existe
   bool              Leg(double &a,double &b,datetime &ta,datetime &tb,int &state) const
     {
      if(!m_alive || !m_elig) return false;
      a=m_d*m_o; b=m_d*m_e; ta=(datetime)(m_to/1000); tb=(datetime)(m_te/1000); state=m_state;
      return true;
     }
   //--- o que esta faltando, em uma frase
   string            Status(const double bid) const
     {
      if(m_side<=0) return (m_side==0 ? "M15 sem lado definido" : "M15 contra este lado");
      if(!m_alive || !m_elig) return "sem pernada no M5";
      double back=(m_e>m_o ? 100.0*(m_e-m_d*bid)/(m_e-m_o) : 0.0);
      if(m_state==VR_STATE_WAIT)    return StringFormat("recuo de %.0f%%, espero 50%%",MathMax(0.0,back));
      if(m_state==VR_STATE_TOUCHED) return StringFormat("recuo de %.0f%%, espero o CHoCH no M1",MathMax(0.0,back));
      return (m_state==VR_STATE_EARLY ? "recuo rápido demais, espero outra pernada" : note);
     }
  };

class CVideoRule
  {
private:
   CVideoSide        m_buy,m_sell;
   bool              m_ready;
   long              m_last;
   datetime          m_retry,m_since;
   long              m_sig;                       // sinal ao vivo ainda nao avaliado: hora em que se formou
   int               m_sigDir;
   string            m_lost;                      // por que o sinal que esperava caiu

   void              Both(const long t,const double b,const double a,const bool warm) { m_buy.Tick(t,b,a,warm); m_sell.Tick(t,b,a,warm); }
   //--- refaz a leitura pelos candles de M1. Sinal do passado nunca vira ordem; so marca a pernada como usada
   bool              Warm(const long now)
     {
      datetime t=TimeCurrent();
      if(m_retry==t) return false;
      m_retry=t;
      if(m_since==0) m_since=t;
      MqlRates r[];
      int n=CopyRates(g_sym.Name(),PERIOD_M1,0,VR_WARM,r);
      if(n<300 || (n<VR_WARM/2 && t-m_since<60)) return false;       // o historico ainda pode estar chegando
      m_buy.Reset(1); m_sell.Reset(-1);
      double sp=g_sym.Spread();
      for(int i=0;i<n;i++)
        {
         long s=(long)r[i].time*1000,step=(i<n-1 ? 19000 : 1);
         bool up=(r[i].close>=r[i].open);
         Both(s,r[i].open,r[i].open+sp,true);
         Both(MathMin(s+step,now),up ? r[i].low : r[i].high,(up ? r[i].low : r[i].high)+sp,true);
         Both(MathMin(s+2*step,now),up ? r[i].high : r[i].low,(up ? r[i].high : r[i].low)+sp,true);
         Both(MathMin(s+3*step,now),r[i].close,r[i].close+sp,true);
        }
      m_since=0;
      return true;
     }
   //--- faltou algum minuto (queda de conexao)? candles que existem no MT5 e nao passaram por aqui
   bool              Missed(const long t) const
     {
      if(t-m_last<120000) return false;
      MqlRates r[];
      if(CopyRates(g_sym.Name(),PERIOD_M1,0,2,r)!=2) return false;
      for(int i=0;i<2;i++) if((long)r[i].time*1000/60000>m_last/60000 && (long)r[i].time*1000/60000<t/60000) return true;
      return false;
     }
public:
                     CVideoRule():m_ready(false),m_last(0),m_retry(0),m_since(0),m_sig(0),m_sigDir(0),m_lost("") {}
   void              Reset() { m_lost=""; m_sig=0; m_sigDir=0; m_ready=false; m_last=0; m_retry=0; m_since=0; m_buy.Reset(1); m_sell.Reset(-1); }
   bool              Ready() const { return m_ready; }
   //--- direto, sem historico: usado nos testes
   void              Start(const long t) { m_ready=true; m_last=t; }
   void              Tick(const long t,const double bid,const double ask)
     {
      if(m_ready && t<m_last) return;
      if(!m_ready || Missed(t)) { m_ready=Warm(t); if(!m_ready) return; }
      Both(t,bid,ask,false);
      m_last=t;
      if(m_buy.fresh || m_sell.fresh) { m_lost=""; m_sig=t; m_sigDir=(m_buy.fresh && !m_buy.refused ? 1 : (m_sell.fresh ? -1 : 1)); }
      else if(m_sig>0)                               // ordem ainda nao enviada: a estrutura tem de continuar valendo a cada preco
        {
         const bool buy=(m_sigDir>0);
         double sl=(buy ? m_buy.sigSl : m_sell.sigSl),tp=(buy ? m_buy.sigTp : m_sell.sigTp),px=(buy ? bid : ask);
         const bool good=!(buy ? m_buy.refused : m_sell.refused);      // o recusado so espera para ser registrado
         if(t>m_sig+VR_HOLD_MS)                 m_lost="o MT5 demorou mais de 3 segundos para liberar os indicadores";
         else if(good && (px-sl)*m_sigDir<=0.0) m_lost="o preço passou do stop antes da entrada";
         else if(good && (px-tp)*m_sigDir>=0.0) m_lost="o preço chegou ao alvo antes da entrada";
         else if(good && !(buy ? m_buy.Alive() : m_sell.Alive())) m_lost="a pernada acabou antes da entrada";
         else if(good && Side15()!=m_sigDir)    m_lost="o M15 mudou de lado antes da entrada";
         if(m_lost!="") m_sig=0;
        }
     }
   //--- formado neste tick
   bool              Formed(const int dir) const { return dir>0 ? m_buy.fresh : m_sell.fresh; }
   //--- o robo ja decidiu sobre o sinal: nao vale de novo
   void              Taken() { m_sig=0; }
   //--- sinal que caiu sem ser avaliado; avisa uma vez
   bool              Lost(string &why)
     {
      why=m_lost;
      m_lost="";
      return (why!="");
     }
   //--- sinal ainda sem decisao. O preco de agora e conferido de novo no plano da ordem
   bool              Signal(const int dir,SSignal &s) const
     {
      const bool buy=(dir>0);
      if(m_sig==0 || dir!=m_sigDir || m_last>m_sig+VR_HOLD_MS) return false;
      s.sl=(buy ? m_buy.sigSl : m_sell.sigSl);
      s.tpHint=(buy ? m_buy.sigTp : m_sell.sigTp);
      s.legA=(buy ? m_buy.sigA : m_sell.sigA);
      s.legB=(buy ? m_buy.sigB : m_sell.sigB);
      s.legTimeA=(datetime)((buy ? m_buy.sigTa : m_sell.sigTa)/1000);
      s.legTimeB=(datetime)((buy ? m_buy.sigTb : m_sell.sigTb)/1000);
      return true;
     }
   bool              Refused(const int dir) const { return dir>0 ? m_buy.refused : m_sell.refused; }
   int               Seen(const int dir) const    { return dir>0 ? m_buy.seen : m_sell.seen; }
   string            Note(const int dir) const    { return dir>0 ? m_buy.note : m_sell.note; }
   string            Status(const int dir) const  { return !m_ready ? "carregando o histórico de M1" : (dir>0 ? m_buy.Status(g_sym.bid) : m_sell.Status(g_sym.bid)); }
   int               Side15() const { return m_buy.Side15(); }
   bool              Leg(const int dir,double &a,double &b,datetime &ta,datetime &tb,int &state) const
     { return dir>0 ? m_buy.Leg(a,b,ta,tb,state) : m_sell.Leg(a,b,ta,tb,state); }
   //--- day trade: fecha as 16:45 de Nova York e nunca passa das 17:00
   static bool       DayOver(const datetime now,const datetime opened)
     { return CVideoSide::Closed((long)now*1000,1005) || CVideoSide::Day((long)now*1000)!=CVideoSide::Day((long)opened*1000); }
  };

CVideoRule g_video;

#endif
//+------------------------------------------------------------------+
