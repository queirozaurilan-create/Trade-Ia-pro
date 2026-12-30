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
   int               m_mode;            // modo em uso; -1 = ainda nada desenhado
   SSignal           m_sig;             // ultimo sinal escolhido pelo robo: a zona dele e desenhada com os mesmos numeros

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
      while(Mode()!=VISUAL_CUSTOM && k>=(Mode()==VISUAL_FULL ? 30 : 10))       // modos prontos: so as entradas mais recentes
        {
         ObjectDelete(0,m_hist[0]);
         for(int i=1;i<k;i++) m_hist[i-1]=m_hist[i];
         k--;
        }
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
   //--- nome do nivel ao lado do preco, para nao depender de passar o mouse
   void              Tag(const string id,const double price,const color c,const string text)
     {
      string n=VX+"HT_"+id;
      if(price<=0.0) { if(ObjectFind(0,n)>=0) ObjectDelete(0,n); return; }
      datetime at=iTime(g_sym.Name(),InpEntryTimeframe,0)+PeriodSeconds(InpEntryTimeframe)*6;
      if(ObjectFind(0,n)<0)
        {
         if(!ObjectCreate(0,n,OBJ_TEXT,0,at,price)) return;
         Common(n,c,STYLE_SOLID,1);
         ObjectSetString(0,n,OBJPROP_FONT,"Segoe UI");
         ObjectSetInteger(0,n,OBJPROP_FONTSIZE,7);
         ObjectSetInteger(0,n,OBJPROP_ANCHOR,ANCHOR_RIGHT_LOWER);
        }
      ObjectSetInteger(0,n,OBJPROP_TIME,0,at);
      ObjectSetDouble(0,n,OBJPROP_PRICE,price);
      ObjectSetString(0,n,OBJPROP_TEXT,text);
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
   //--- conf: inclui as zonas do timeframe de confirmacao, que os motores tambem usam
   void              DrawCleanZones(const int perType,const int perConf,string &keep[],int &nk)
     {
      SZone sel[];
      int ns=0;
      double px=g_sym.bid;
      bool two=(perConf>0 && InpConfirmTimeframe!=InpEntryTimeframe);
      for(int pass=0;pass<(two ? 4 : 2);pass++)
        {
         int want=(pass%2==0 ? ZONE_FVG : ZONE_OB),got=0;
         bool conf=(pass>=2);
         int used[];
         int total=(conf ? g_sConf.ZoneCount() : g_sEntry.ZoneCount()),limit=(conf ? perConf : perType);
         ArrayResize(used,total);
         for(int i=0;i<total;i++) used[i]=0;
         while(got<limit)
           {
            int best=-1;
            SZone bz; bz.Reset();
            for(int i=0;i<total;i++)
              {
               SZone z; z.Reset();
               if(used[i]!=0 || !(conf ? g_sConf.ZoneAt(i,z) : g_sEntry.ZoneAt(i,z)) || z.type!=want || z.state>=ZSTATE_EXHAUSTED) continue;
               double d=ZoneGap(z,px)-(best>=0 ? ZoneGap(bz,px) : 0.0);
               if(best<0 || d<0.0 || (d==0.0 && z.time>bz.time)) { best=i; bz=z; }
              }
            if(best<0) break;
            used[best]=1;
            bz.conf=conf;
            if(SignalZone() && m_sig.zoneTime==bz.time && m_sig.zoneTop==bz.top && m_sig.zoneBottom==bz.bottom) { got++; continue; }    // ja desenhada como zona do sinal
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
      datetime right=Right();
      for(int i=0;i<ns;i++)
        {
         SZone z=sel[i];
         color c=(z.type==ZONE_FVG ? InpColorFVGLine : InpColorOBLine);
         string id=IntegerToString((long)z.time)+"_"+IntegerToString(z.type)+(z.dir>0 ? "u" : "d")+(z.conf ? "c" : ""),n=VX+"Z_"+id;
         string tip=(z.type==ZONE_FVG ? "FVG " : "Order Block ")+(z.dir>0 ? "comprador" : "vendedor")+(two ? " "+StringSubstr(EnumToString(z.conf ? InpConfirmTimeframe : InpEntryTimeframe),7) : "");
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
         ObjectSetString(0,t,OBJPROP_TEXT,(both ? "FVG + OB" : (z.type==ZONE_FVG ? "FVG" : "OB"))+(z.conf ? " "+StringSubstr(EnumToString(InpConfirmTimeframe),7) : ""));
         ArrayResize(keep,nk+1,48); keep[nk]=t; nk++;
        }
     }
   datetime          Right() const { return iTime(g_sym.Name(),InpEntryTimeframe,0)+PeriodSeconds(InpEntryTimeframe)*6; }
   int               Mode() const { return g_basket.visual>=0 ? g_basket.visual : (int)InpVisualMode; }
   bool              Managed() const { int k=Mode(); return k==VISUAL_SMC || k==VISUAL_FULL; }
   //--- a zona do sinal fica enquanto a operacao dele estiver aberta, ou por 12 candles
   bool              SignalZone() const
     {
      if(!Managed() || !m_sig.valid || m_sig.zoneName=="" || m_sig.zoneTop<=m_sig.zoneBottom) return false;
      return g_basket.Active() || (long)iTime(g_sym.Name(),InpEntryTimeframe,0)-(long)m_sig.barTime<=(long)PeriodSeconds(InpEntryTimeframe)*12;
     }
   void              Keep(string &keep[],int &nk,const string n) { ArrayResize(keep,nk+1,48); keep[nk]=n; nk++; }
   //--- segmento e texto que somem sozinhos quando deixam de valer
   void              Line(string &keep[],int &nk,const string n,const datetime t1,const double p1,const datetime t2,const double p2,const color c,const ENUM_LINE_STYLE st)
     {
      if(ObjectFind(0,n)<0)
        {
         if(!ObjectCreate(0,n,OBJ_TREND,0,t1,p1,t2,p2)) return;
         Common(n,c,st,1);
         ObjectSetInteger(0,n,OBJPROP_RAY_RIGHT,false);
         ObjectSetInteger(0,n,OBJPROP_BACK,true);
        }
      ObjectSetInteger(0,n,OBJPROP_TIME,1,t2);
      Keep(keep,nk,n);
     }
   void              Note(string &keep[],int &nk,const string n,const datetime at,const double p,const string s,const color c,const ENUM_ANCHOR_POINT anchor)
     {
      if(ObjectFind(0,n)<0)
        {
         if(!ObjectCreate(0,n,OBJ_TEXT,0,at,p)) return;
         Common(n,c,STYLE_SOLID,1);
         ObjectSetString(0,n,OBJPROP_FONT,"Segoe UI");
         ObjectSetInteger(0,n,OBJPROP_FONTSIZE,7);
         ObjectSetInteger(0,n,OBJPROP_ANCHOR,anchor);
        }
      ObjectSetInteger(0,n,OBJPROP_TIME,0,at);
      ObjectSetString(0,n,OBJPROP_TEXT,s);
      Keep(keep,nk,n);
     }
   //--- modos SMC essencial e completo: refaz a lista do que vale agora, cria o que falta e apaga o resto.
   //--- Tudo sai das mesmas estruturas que os motores leem (g_sEntry, g_sConf, Leg, sinal escolhido)
   void              DrawManaged(const bool full)
     {
      string keep[];
      int nk=0;
      datetime right=Right();
      //--- rompimentos: so os mais recentes
      int left=(full ? 8 : 3),sweeps=(full ? 4 : 0);
      for(int i=g_sEntry.EventCount()-1;i>=0 && (left>0 || sweeps>0);i--)
        {
         SStructEvent e;
         e.Reset();
         if(!g_sEntry.EventAt(i,e)) break;
         color c=(e.dir>0 ? InpColorBull : InpColorBear);
         string id=IntegerToString((long)e.time)+"_"+IntegerToString(e.type)+(e.external ? "x" : "i")+(e.dir>0 ? "u" : "d");
         if(e.type==EVENT_SWEEP)
           {
            if(sweeps<=0) continue;
            sweeps--;
            Note(keep,nk,VX+"S_"+id,e.time,e.extreme,"× LIQ",c,e.dir<0 ? ANCHOR_LEFT_LOWER : ANCHOR_LEFT_UPPER);
            continue;
           }
         if(left<=0 || (!full && !e.external)) continue;
         left--;
         Line(keep,nk,VX+"B_"+id,e.origin,e.level,e.time,e.level,c,e.external ? STYLE_SOLID : STYLE_DOT);
         Note(keep,nk,VX+"T_"+id,e.origin,e.level,(e.type==EVENT_BOS ? "BOS" : "CHoCH")+(e.external ? "" : " i"),c,e.dir>0 ? ANCHOR_LEFT_LOWER : ANCHOR_LEFT_UPPER);
        }
      //--- FVG e Order Block vivos, dos dois tempos que os motores usam
      DrawCleanZones(full ? 3 : 1,full ? 2 : 1,keep,nk);
      //--- liquidez ainda nao tomada, a mais proxima de cada lado
      for(int side=0;side<2;side++)
        {
         double from=g_sym.bid;
         for(int k=0;k<(full ? 3 : 1);k++)
           {
            SLiquidity b;
            b.price=0.0; b.time=0; b.kind=0; b.active=false; b.isHigh=(side==0);
            for(int i=0;i<g_sEntry.LiqCount();i++)
              {
               SLiquidity q;
               if(!g_sEntry.LiqAt(i,q) || !q.active || q.isHigh!=(side==0)) continue;
               double d=(side==0 ? q.price-from : from-q.price);
               if(d<=0.0) continue;
               if(b.price<=0.0 || d<(side==0 ? b.price-from : from-b.price)) b=q;
              }
            if(b.price<=0.0) break;
            from=b.price;
            string id=IntegerToString((long)b.time)+"_"+IntegerToString(b.kind)+(b.isHigh ? "h" : "l");
            Line(keep,nk,VX+"L_"+id,b.time,b.price,right,b.price,InpColorNeutral,STYLE_DASHDOT);
            Note(keep,nk,VX+"LT_"+id,right,b.price,"LIQ",InpColorNeutral,ANCHOR_RIGHT_LOWER);
           }
        }
      //--- Fibonacci: a mesma pernada que o motor calcula
      if(InpEnableFib || full)
        {
         int d=g_sEntry.Trend(true);
         double a=0.0,b=0.0;
         datetime ta=0,tb=0;
         if(d!=0 && g_sEntry.Leg(d,a,b,ta,tb) && (b-a)*d>=InpFibMinLegATR*g_iEntry.atr)
           {
            double lv=b-InpFibLevel*(b-a);
            string id=IntegerToString((long)ta)+"_"+IntegerToString((long)tb);
            Line(keep,nk,VX+"F_"+id,tb,lv,right,lv,C'167,139,250',STYLE_DASH);
            Note(keep,nk,VX+"FT_"+id,right,lv,"Fib "+CSignalEngine::FibName()+(InpEnableFib ? "" : " (só desenho)"),C'167,139,250',ANCHOR_RIGHT_LOWER);
            if(full) Line(keep,nk,VX+"FL_"+id,ta,a,tb,b,C'167,139,250',STYLE_DOT);
           }
        }
      //--- regra do video: pernada do M5 no lado do M15, com 50%, 61,8% e 76,4%
      if(CSignalEngine::Enabled(STRAT_VIDEO) && g_video.Side15()!=0)
        {
         double a=0.0,b=0.0;
         datetime ta=0,tb=0;
         int st=0;
         if(g_video.Leg(g_video.Side15(),a,b,ta,tb,st))
           {
            double lv[3]={0.5,0.618,0.764};
            string nm[3]={"50%","61,8%","76,4%"};
            string id=IntegerToString((long)ta)+"_"+IntegerToString((long)tb);
            Line(keep,nk,VX+"VL_"+id,ta,a,tb,b,C'167,139,250',STYLE_DOT);
            for(int i=0;i<3;i++)
              {
               double y=b-lv[i]*(b-a);
               Line(keep,nk,VX+"V"+IntegerToString(i)+"_"+id,tb,y,right,y,C'167,139,250',i==0 ? STYLE_SOLID : STYLE_DASH);
               Note(keep,nk,VX+"VT"+IntegerToString(i)+"_"+id,right,y,"Fib "+nm[i],C'167,139,250',ANCHOR_RIGHT_LOWER);
              }
           }
        }
      //--- a zona exata do sinal que o robo escolheu
      if(SignalZone())
        {
         string id=IntegerToString((long)m_sig.barTime)+"_"+IntegerToString(m_sig.strategy),n=VX+"X_"+id;
         color c=(m_sig.dir>0 ? InpColorBull : InpColorBear);
         datetime t1=(m_sig.zoneTime>0 ? m_sig.zoneTime : m_sig.barTime);
         if(ObjectFind(0,n)<0 && ObjectCreate(0,n,OBJ_RECTANGLE,0,t1,m_sig.zoneTop,right,m_sig.zoneBottom))
           {
            Common(n,c,STYLE_SOLID,1);
            ObjectSetInteger(0,n,OBJPROP_FILL,false);
            ObjectSetInteger(0,n,OBJPROP_BACK,true);
            ObjectSetString(0,n,OBJPROP_TOOLTIP,StrategyToString(m_sig.strategy)+": "+m_sig.note);
           }
         ObjectSetInteger(0,n,OBJPROP_TIME,1,right);
         Keep(keep,nk,n);
         Note(keep,nk,VX+"XT_"+id,t1,m_sig.dir>0 ? m_sig.zoneBottom : m_sig.zoneTop,m_sig.zoneName+(m_sig.dir>0 ? " • sinal de compra" : " • sinal de venda"),c,m_sig.dir>0 ? ANCHOR_LEFT_UPPER : ANCHOR_LEFT_LOWER);
        }
      Prune(keep,nk);
     }
   void              Wipe()
     {
      string k[10]={"Z_","ZT_","S_","B_","T_","L","F","X","H_SR","H_PD"};
      for(int i=0;i<10;i++) ObjectsDeleteAll(0,VX+k[i]);
      ArrayResize(m_zone,0);
      m_evDrawn=0;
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
      if(InpCleanZones)
        {
         string kz[];
         int nz=0;
         DrawCleanZones(InpMaxZonesPerType,0,kz,nz);
         Prune(kz,nz);
         return;
        }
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
   void              DrawContext(const bool sr,const bool pd)
     {
      if(sr)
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
      if(pd)
        {
         double h=g_sConf.RangeHigh(),l=g_sConf.RangeLow();
         Level("PD_H",h,InpColorBear,STYLE_DASHDOT,"Premium (topo da faixa)");
         Level("PD_L",l,InpColorBull,STYLE_DASHDOT,"Discount (fundo da faixa)");
         Level("PD_E",h>0.0 && l>0.0 ? (h+l)/2.0 : 0.0,InpColorNeutral,STYLE_DASHDOT,"Equilíbrio 50%");
        }
     }

public:
                     CVisuals():m_on(false),m_evDrawn(0),m_mode(-1) { m_sig.Reset(); }
   void              Init()
     {
      m_on=(MQLInfoInteger(MQL_OPTIMIZATION)==0 && (MQLInfoInteger(MQL_TESTER)==0 || MQLInfoInteger(MQL_VISUAL_MODE)!=0));
      m_evDrawn=0; m_mode=-1;
      m_sig.Reset();
      if(m_on) ObjectsDeleteAll(0,VX);
     }
   void              Deinit() { if(m_on) ObjectsDeleteAll(0,VX); }
   void              OnBar()
     {
      if(!m_on) return;
      int k=Mode();
      if(k!=m_mode) { if(m_mode>=0) Wipe(); m_mode=k; }
      if(k==VISUAL_CLEAN) return;
      if(k==VISUAL_CUSTOM)
        {
         DrawEvents();
         DrawZones();
         DrawContext(InpShowSupportRes,InpShowPremium);
         return;
        }
      DrawManaged(k==VISUAL_FULL);
      if(k==VISUAL_FULL) DrawContext(true,true);
     }
   //--- sinal que venceu a avaliacao deste candle
   void              Chosen(const SSignal &s) { if(m_on) m_sig=s; }
   int               ModeNow() const { return Mode(); }
   //--- niveis da cesta; chamado pelo timer
   void              OnTimer()
     {
      if(!m_on || (Mode()==VISUAL_CUSTOM && !InpShowGridLevels)) return;
      SBasketState b;
      SSnapshot s;
      g_basket.State(b);
      g_basket.Snap(s);
      bool a=(b.active && s.count>0);
      Level("AVG",a ? s.avg : 0.0,C'96,165,250',STYLE_SOLID,"Preço médio");
      Level("SL",a ? b.sl : 0.0,InpColorBear,STYLE_DASH,b.trail ? "Trailing stop" : (b.be ? "Break-even" : "Stop global"));
      Level("TP",a ? b.tp : 0.0,InpColorBull,STYLE_DASH,"Alvo");
      Tag("AVG",a ? s.avg : 0.0,C'96,165,250',s.count>1 ? "PREÇO MÉDIO" : "ENTRADA");
      Tag("SL",a ? b.sl : 0.0,InpColorBear,b.trail ? "STOP MÓVEL" : (b.be ? "EMPATE" : "STOP"));
      Tag("TP",a ? b.tp : 0.0,InpColorBull,"ALVO");
      for(int i=1;i<SSG_MAX_LEVELS;i++)
         Level("G"+IntegerToString(i),a && b.mode==BASKET_GRID && i>=b.used && i<b.maxLevels && !b.be ? b.price[i] : 0.0,C'251,191,36',STYLE_DOT,"Nível L"+IntegerToString(i+1));
     }
   void              Entry(const int dir,const datetime t,const double price,const string tip)
     {
      if(!m_on || (Mode()==VISUAL_CUSTOM && !InpShowArrows)) return;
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
