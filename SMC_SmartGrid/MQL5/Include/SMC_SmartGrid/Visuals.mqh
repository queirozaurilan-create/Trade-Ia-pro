//+------------------------------------------------------------------+
//| Visuals.mqh - marcacoes SMC e niveis da cesta no grafico         |
//| Eventos confirmados sao desenhados uma vez e nunca movidos.      |
//+------------------------------------------------------------------+
#ifndef SSG_VISUALS_MQH
#define SSG_VISUALS_MQH
#include "Dashboard.mqh"

#define VX "SSG_V_"
#define SSG_MAX_DRAW 240

class CVisuals
  {
private:
   bool              m_on;
   long              m_evDrawn;
   string            m_hist[];          // objetos historicos, para limite de quantidade
   string            m_zone[];          // zonas desenhadas

   void              Common(const string n,const color c,const ENUM_LINE_STYLE style,const int width)
     {
      ObjectSetInteger(0,n,OBJPROP_COLOR,c);
      ObjectSetInteger(0,n,OBJPROP_STYLE,style);
      ObjectSetInteger(0,n,OBJPROP_WIDTH,width);
      ObjectSetInteger(0,n,OBJPROP_SELECTABLE,false);
      ObjectSetInteger(0,n,OBJPROP_HIDDEN,true);
     }
   void              Track(const string n)
     {
      int k=ArraySize(m_hist);
      if(k>=SSG_MAX_DRAW)
        {
         ObjectDelete(0,m_hist[0]);
         for(int i=1;i<k;i++) m_hist[i-1]=m_hist[i];
         k--;
        }
      ArrayResize(m_hist,k+1,SSG_MAX_DRAW+4);
      m_hist[k]=n;
     }
   void              Segment(const string n,const datetime t1,const datetime t2,const double p,const color c,const ENUM_LINE_STYLE st)
     {
      if(!ObjectCreate(0,n,OBJ_TREND,0,t1,p,t2,p)) return;
      Common(n,c,st,1);
      ObjectSetInteger(0,n,OBJPROP_RAY_RIGHT,false);
      ObjectSetInteger(0,n,OBJPROP_BACK,true);
      Track(n);
     }
   void              Text(const string n,const datetime t,const double p,const string s,const color c,const bool above)
     {
      if(!ObjectCreate(0,n,OBJ_TEXT,0,t,p)) return;
      Common(n,c,STYLE_SOLID,1);
      ObjectSetString(0,n,OBJPROP_TEXT,s);
      ObjectSetString(0,n,OBJPROP_FONT,"Segoe UI");
      ObjectSetInteger(0,n,OBJPROP_FONTSIZE,7);
      ObjectSetInteger(0,n,OBJPROP_ANCHOR,above ? ANCHOR_LEFT_LOWER : ANCHOR_LEFT_UPPER);
      Track(n);
     }
   void              Level(const string id,const double price,const color c,const ENUM_LINE_STYLE st,const string tip)
     {
      string n=VX+"H_"+id;
      if(price<=0.0) { if(ObjectFind(0,n)>=0) ObjectDelete(0,n); return; }
      if(ObjectFind(0,n)<0) { ObjectCreate(0,n,OBJ_HLINE,0,0,price); Common(n,c,st,1); ObjectSetInteger(0,n,OBJPROP_BACK,true); }
      if(MathAbs(ObjectGetDouble(0,n,OBJPROP_PRICE)-price)>g_sym.Point()*0.5) ObjectSetDouble(0,n,OBJPROP_PRICE,price);
      ObjectSetString(0,n,OBJPROP_TOOLTIP,tip+" "+DoubleToString(price,g_sym.Digits()));
     }
   void              DrawEvents()
     {
      long total=g_sEntry.EventTotal();
      int n=g_sEntry.EventCount();
      long fresh=total-m_evDrawn;
      if(fresh<0) fresh=n;                       // estrutura reconstruida
      int from=(int)MathMax((long)0,(long)n-fresh);
      for(int i=from;i<n;i++)
        {
         SStructEvent e;
         e.Reset();
         if(!g_sEntry.EventAt(i,e)) continue;
         color c=(e.dir>0 ? InpColorBull : InpColorBear);
         string id=IntegerToString((long)e.time)+"_"+IntegerToString(e.type)+(e.external ? "x" : "i")+(e.dir>0 ? "u" : "d");
         if(e.type==EVENT_SWEEP)
           {
            if(!InpShowSweeps) continue;
            Text(VX+"S_"+id,e.time,e.extreme,"× LIQ",c,e.dir<0);
            continue;
           }
         if(!InpShowStructure) continue;
         Segment(VX+"B_"+id,e.origin,e.time,e.level,c,e.external ? STYLE_SOLID : STYLE_DOT);
         Text(VX+"T_"+id,e.origin,e.level,(e.type==EVENT_BOS ? "BOS" : "CHoCH")+(e.external ? "" : " i"),c,e.dir>0);
        }
      m_evDrawn=total;
     }
   //--- distancia do preco ate a borda mais proxima; zero dentro da zona
   static double     ZoneGap(const SZone &z,const double px) { return MathMax(0.0,MathMax(z.bottom-px,px-z.top)); }
   static bool       Overlaps(const SZone &a,const SZone &b) { return a.top>=b.bottom && b.top>=a.bottom; }
   //--- modo limpo: contorno das zonas vivas mais proximas, sem preencher nem repetir.
   //--- So desenho: a analise continua usando todas as zonas.
   void              DrawCleanZones()
     {
      SZone sel[];
      int ns=0;
      double px=g_sym.bid;
      for(int type=0;type<2;type++)
        {
         int want=(type==0 ? ZONE_FVG : ZONE_OB),got=0;
         int used[];
         int total=g_sEntry.ZoneCount();
         ArrayResize(used,total);
         for(int i=0;i<total;i++) used[i]=0;
         while(got<InpMaxZonesPerType)
           {
            int best=-1;
            SZone bz; bz.Reset();
            for(int i=0;i<total;i++)
              {
               SZone z; z.Reset();
               if(used[i]!=0 || !g_sEntry.ZoneAt(i,z) || z.type!=want || z.state>=ZSTATE_EXHAUSTED) continue;
               double d=ZoneGap(z,px)-(best>=0 ? ZoneGap(bz,px) : 0.0);
               if(best<0 || d<0.0 || (d==0.0 && z.time>bz.time)) { best=i; bz=z; }
              }
            if(best<0) break;
            used[best]=1;
            bool dup=false;
            for(int j=0;j<ns && !dup;j++) dup=(sel[j].type==bz.type && sel[j].dir==bz.dir && Overlaps(sel[j],bz));
            if(dup) continue;
            ArrayResize(sel,ns+1,24);
            sel[ns]=bz;
            ns++; got++;
           }
        }
      //--- grupo = zonas ligadas entre si, mesmo por intermedio de outra: um rotulo com todos os tipos
      int grp[];
      ArrayResize(grp,ns);
      for(int i=0;i<ns;i++) grp[i]=i;
      for(int i=0;i<ns;i++)
         for(int j=i+1;j<ns;j++)
            if(grp[i]!=grp[j] && Overlaps(sel[i],sel[j]))
              {
               int from=MathMax(grp[i],grp[j]),to=MathMin(grp[i],grp[j]);
               for(int k=0;k<ns;k++) if(grp[k]==from) grp[k]=to;
              }
      string keep[];
      int nk=0;
      datetime right=iTime(g_sym.Name(),InpEntryTimeframe,0)+PeriodSeconds(InpEntryTimeframe)*6;
      for(int i=0;i<ns;i++)
        {
         SZone z=sel[i];
         color c=(z.type==ZONE_FVG ? InpColorFVGLine : InpColorOBLine);
         string id=IntegerToString((long)z.time)+"_"+IntegerToString(z.type)+(z.dir>0 ? "u" : "d"),n=VX+"Z_"+id;
         string tip=(z.type==ZONE_FVG ? "FVG " : "Order Block ")+(z.dir>0 ? "comprador" : "vendedor");
         if(ObjectFind(0,n)<0)
           {
            if(!ObjectCreate(0,n,OBJ_RECTANGLE,0,z.time,z.top,right,z.bottom)) continue;
            Common(n,c,STYLE_SOLID,1);
            ObjectSetInteger(0,n,OBJPROP_FILL,false);
            ObjectSetInteger(0,n,OBJPROP_BACK,true);
            ObjectSetString(0,n,OBJPROP_TOOLTIP,tip);
           }
         ObjectSetInteger(0,n,OBJPROP_TIME,1,right);
         ArrayResize(keep,nk+1,48); keep[nk]=n; nk++;
         //--- um rotulo por faixa de preco: FVG e OB no mesmo lugar dividem o texto
         bool first=true,both=false;
         for(int j=0;j<ns;j++)
           {
            if(j==i || grp[j]!=grp[i]) continue;
            if(j<i) first=false;
            if(sel[j].type!=z.type) both=true;
           }
         if(!first) continue;
         string t=VX+"ZT_"+id;
         if(ObjectFind(0,t)<0)
           {
            if(!ObjectCreate(0,t,OBJ_TEXT,0,right,z.top)) continue;
            Common(t,c,STYLE_SOLID,1);
            ObjectSetString(0,t,OBJPROP_FONT,"Segoe UI");
            ObjectSetInteger(0,t,OBJPROP_FONTSIZE,7);
            ObjectSetInteger(0,t,OBJPROP_ANCHOR,ANCHOR_RIGHT_LOWER);
           }
         ObjectSetInteger(0,t,OBJPROP_TIME,0,right);
         ObjectSetString(0,t,OBJPROP_TEXT,both ? "FVG + OB" : (z.type==ZONE_FVG ? "FVG" : "OB"));
         ArrayResize(keep,nk+1,48); keep[nk]=t; nk++;
        }
      Prune(keep,nk);
     }
   //--- apaga so o que este robo desenhou e nao vale mais
   void              Prune(const string &keep[],const int nk)
     {
      int k=ArraySize(m_zone);
      for(int i=0;i<k;i++)
        {
         bool found=false;
         for(int j=0;j<nk && !found;j++) if(keep[j]==m_zone[i]) found=true;
         if(!found) ObjectDelete(0,m_zone[i]);
        }
      ArrayResize(m_zone,nk,48);
      for(int i=0;i<nk;i++) m_zone[i]=keep[i];
     }
   void              DrawZones()
     {
      if(!InpShowSMCZones) return;
      if(InpCleanZones) { DrawCleanZones(); return; }
      string keep[];
      int nk=0;
      datetime right=iTime(g_sym.Name(),InpEntryTimeframe,0)+PeriodSeconds(InpEntryTimeframe)*6;
      for(int i=g_sEntry.ZoneCount()-1;i>=0 && nk<40;i--)
        {
         SZone z;
         z.Reset();
         if(!g_sEntry.ZoneAt(i,z)) continue;
         bool dead=(z.state>=ZSTATE_EXHAUSTED);
         if(dead && !InpShowInvalidZones) continue;
         string n=VX+"Z_"+IntegerToString((long)z.time)+"_"+IntegerToString(z.type)+(z.dir>0 ? "u" : "d");
         datetime end=(dead ? z.ended : right);
         if(ObjectFind(0,n)<0)
           {
            if(!ObjectCreate(0,n,OBJ_RECTANGLE,0,z.time,z.top,end,z.bottom)) continue;
            Common(n,z.type==ZONE_FVG ? InpColorFVG : InpColorOB,STYLE_SOLID,1);
            ObjectSetInteger(0,n,OBJPROP_FILL,true);
            ObjectSetInteger(0,n,OBJPROP_BACK,true);
            ObjectSetString(0,n,OBJPROP_TOOLTIP,(z.type==ZONE_FVG ? "FVG " : "Order Block ")+(z.dir>0 ? "comprador" : "vendedor"));
           }
         ObjectSetInteger(0,n,OBJPROP_TIME,1,end);
         if(dead) { ObjectSetInteger(0,n,OBJPROP_FILL,false); ObjectSetInteger(0,n,OBJPROP_COLOR,InpColorNeutral); ObjectSetInteger(0,n,OBJPROP_STYLE,STYLE_DOT); }
         ArrayResize(keep,nk+1,48);
         keep[nk]=n;
         nk++;
        }
      Prune(keep,nk);
     }
   void              DrawContext()
     {
      if(InpShowSupportRes)
        {
         g_sConf.BuildSR();
         for(int i=0;i<8;i++)
           {
            double p=(i<g_sConf.SRCount() ? g_sConf.SRLevel(i) : 0.0);
            color c=(p>g_sym.bid ? InpColorBear : InpColorBull);
            Level("SR"+IntegerToString(i),p,c,STYLE_DOT,p>g_sym.bid ? "Resistência" : "Suporte");
            if(p>0.0) ObjectSetInteger(0,VX+"H_SR"+IntegerToString(i),OBJPROP_COLOR,c);
           }
        }
      if(InpShowPremium)
        {
         double h=g_sConf.RangeHigh(),l=g_sConf.RangeLow();
         Level("PD_H",h,InpColorBear,STYLE_DASHDOT,"Premium (topo da faixa)");
         Level("PD_L",l,InpColorBull,STYLE_DASHDOT,"Discount (fundo da faixa)");
         Level("PD_E",h>0.0 && l>0.0 ? (h+l)/2.0 : 0.0,InpColorNeutral,STYLE_DASHDOT,"Equilíbrio 50%");
        }
     }

public:
                     CVisuals():m_on(false),m_evDrawn(0) {}
   void              Init()
     {
      m_on=(MQLInfoInteger(MQL_OPTIMIZATION)==0 && (MQLInfoInteger(MQL_TESTER)==0 || MQLInfoInteger(MQL_VISUAL_MODE)!=0));
      m_evDrawn=0;
      if(m_on) ObjectsDeleteAll(0,VX);
     }
   void              Deinit() { if(m_on) ObjectsDeleteAll(0,VX); }
   void              OnBar()
     {
      if(!m_on) return;
      DrawEvents();
      DrawZones();
      DrawContext();
     }
   //--- niveis da cesta; chamado pelo timer
   void              OnTimer()
     {
      if(!m_on || !InpShowGridLevels) return;
      SBasketState b;
      SSnapshot s;
      g_basket.State(b);
      g_basket.Snap(s);
      bool a=(b.active && s.count>0);
      Level("AVG",a ? s.avg : 0.0,C'96,165,250',STYLE_SOLID,"Preço médio");
      Level("SL",a ? b.sl : 0.0,InpColorBear,STYLE_DASH,b.trail ? "Trailing stop" : (b.be ? "Break-even" : "Stop global"));
      Level("TP",a ? b.tp : 0.0,InpColorBull,STYLE_DASH,"Alvo");
      for(int i=1;i<SSG_MAX_LEVELS;i++)
         Level("G"+IntegerToString(i),a && b.mode==BASKET_GRID && i>=b.used && i<b.maxLevels && !b.be ? b.price[i] : 0.0,C'251,191,36',STYLE_DOT,"Nível L"+IntegerToString(i+1));
     }
   void              Entry(const int dir,const datetime t,const double price,const string tip)
     {
      if(!m_on || !InpShowArrows) return;
      string n=VX+"A_"+IntegerToString((long)t);
      if(!ObjectCreate(0,n,dir>0 ? OBJ_ARROW_BUY : OBJ_ARROW_SELL,0,t,price)) return;
      Common(n,dir>0 ? InpColorBull : InpColorBear,STYLE_SOLID,2);
      ObjectSetString(0,n,OBJPROP_TOOLTIP,tip);
      Track(n);
     }
  };

CVisuals g_vis;

#endif
//+------------------------------------------------------------------+
