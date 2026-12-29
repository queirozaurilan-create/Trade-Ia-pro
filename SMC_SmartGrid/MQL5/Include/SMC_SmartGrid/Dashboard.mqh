//+------------------------------------------------------------------+
//| Dashboard.mqh - painel do grafico                                |
//| Objetos criados uma unica vez; depois so textos/cores alterados. |
//+------------------------------------------------------------------+
#ifndef SSG_DASHBOARD_MQH
#define SSG_DASHBOARD_MQH
#include "Basket.mqh"

#define PX           "SSG_P_"
#define TAB_ALWAYS   0
#define TAB_MAIN     1
#define TAB_GRID     2
#define TAB_ACCOUNT  3
#define TAB_STATS    4
#define TAB_ROWS     5      // linhas genericas (abas 2, 3 e 4)
#define TAB_BODY     6      // tudo que some ao minimizar
#define SSG_ROWS     21
#define PANEL_W      340
#define PANEL_H      690
#define PANEL_MIN_H  54

enum ENUM_SSG_COMMAND
  {
   CMD_NONE=0, CMD_START, CMD_PAUSE, CMD_GRID, CMD_BE, CMD_CLOSE_ALL, CMD_EMERGENCY, CMD_CLOSE_BUY, CMD_CLOSE_SELL, CMD_CLOSE_PROFIT, CMD_RESET, CMD_REFRESH
  };

//--- dados que o motor entrega ao painel
struct SEngineView
  {
   int               gate;            // bloqueio do ambiente
   int               block;           // ultimo codigo de decisao
   string            detail;
   string            decision;
   double            score;
   int               strategy;
   int               dir;
   bool              ready;
  };
SEngineView g_view;

class CDashboard
  {
private:
   bool              m_on;
   bool              m_min;
   int               m_tab;
   double            m_k;             // escala de pixels
   double            m_f;             // escala de fonte
   int               m_x,m_y;
   string            m_name[];
   string            m_text[];
   color             m_col[];
   int               m_grp[];
   int               m_confirm;       // comando aguardando 2o clique
   datetime          m_confirmUntil;
   color             cBg,cCard,cLine,cText,cMuted,cGreen,cRed,cBlue,cYellow,cBar,cTileOn,cTileOnBd;

   //--- indices dos elementos dinamicos
   int               iBg,iStatusBg,iStatus,iEq,iDay,iFloat,iDD,iAsset,iTrend,iConf,iRegime,iStrat,iScore,iScoreBar,iRisk,iRiskBar;
   int               iTile[SSG_MAX_LEVELS],iTileL[SSG_MAX_LEVELS],iTileS[SSG_MAX_LEVELS];
   int               iPos,iBE,iNews,iDec1,iDec2,iSession;
   int               iRowL[SSG_ROWS],iRowV[SSG_ROWS];
   int               iTab[5];
   int               iBtn[12];

   int               P(const double v) const  { return (int)MathRound(v*m_k); }
   int               FontPx(const double v) const { return (int)MathMax(5.0,MathRound(v*m_f)); }
   int               Reg(const string name,const int grp,const string text,const color c)
     {
      int n=ArraySize(m_name);
      ArrayResize(m_name,n+1,200); ArrayResize(m_text,n+1,200); ArrayResize(m_col,n+1,200); ArrayResize(m_grp,n+1,200);
      m_name[n]=name; m_text[n]=text; m_col[n]=c; m_grp[n]=grp;
      ObjectSetInteger(0,name,OBJPROP_CORNER,CORNER_LEFT_UPPER);
      ObjectSetInteger(0,name,OBJPROP_SELECTABLE,false);
      ObjectSetInteger(0,name,OBJPROP_HIDDEN,true);
      return n;
     }
   int               Rect(const string id,const int grp,const double x,const double y,const double w,const double h,const color bg,const color bd)
     {
      string n=PX+id;
      ObjectCreate(0,n,OBJ_RECTANGLE_LABEL,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_XDISTANCE,m_x+P(x)); ObjectSetInteger(0,n,OBJPROP_YDISTANCE,m_y+P(y));
      ObjectSetInteger(0,n,OBJPROP_XSIZE,P(w));         ObjectSetInteger(0,n,OBJPROP_YSIZE,P(h));
      ObjectSetInteger(0,n,OBJPROP_BGCOLOR,bg);
      ObjectSetInteger(0,n,OBJPROP_BORDER_TYPE,BORDER_FLAT);
      ObjectSetInteger(0,n,OBJPROP_COLOR,bd);
      ObjectSetInteger(0,n,OBJPROP_BACK,false);
      return Reg(n,grp,"",bg);
     }
   int               Label(const string id,const int grp,const double x,const double y,const string text,const double size,const color c,const bool bold=false,const ENUM_ANCHOR_POINT anchor=ANCHOR_LEFT_UPPER)
     {
      string n=PX+id;
      ObjectCreate(0,n,OBJ_LABEL,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_XDISTANCE,m_x+P(x)); ObjectSetInteger(0,n,OBJPROP_YDISTANCE,m_y+P(y));
      ObjectSetInteger(0,n,OBJPROP_ANCHOR,anchor);
      ObjectSetString(0,n,OBJPROP_FONT,bold ? "Segoe UI Semibold" : "Segoe UI");
      ObjectSetInteger(0,n,OBJPROP_FONTSIZE,FontPx(size));
      ObjectSetInteger(0,n,OBJPROP_COLOR,c);
      ObjectSetString(0,n,OBJPROP_TEXT,text=="" ? " " : text);
      return Reg(n,grp,text,c);
     }
   int               Button(const string id,const int grp,const double x,const double y,const double w,const double h,const string text,const color bg,const double size=8)
     {
      string n=PX+id;
      ObjectCreate(0,n,OBJ_BUTTON,0,0,0);
      ObjectSetInteger(0,n,OBJPROP_XDISTANCE,m_x+P(x)); ObjectSetInteger(0,n,OBJPROP_YDISTANCE,m_y+P(y));
      ObjectSetInteger(0,n,OBJPROP_XSIZE,P(w));         ObjectSetInteger(0,n,OBJPROP_YSIZE,P(h));
      ObjectSetInteger(0,n,OBJPROP_BGCOLOR,bg);
      ObjectSetInteger(0,n,OBJPROP_BORDER_COLOR,bg);
      ObjectSetInteger(0,n,OBJPROP_COLOR,clrWhite);
      ObjectSetString(0,n,OBJPROP_FONT,"Segoe UI Semibold");
      ObjectSetInteger(0,n,OBJPROP_FONTSIZE,FontPx(size));
      ObjectSetString(0,n,OBJPROP_TEXT,text);
      ObjectSetInteger(0,n,OBJPROP_STATE,false);
      return Reg(n,grp,text,bg);
     }
   void              Set(const int i,const string text,const color c)
     {
      if(m_text[i]!=text) { m_text[i]=text; ObjectSetString(0,m_name[i],OBJPROP_TEXT,text=="" ? " " : text); }
      if(m_col[i]!=c)     { m_col[i]=c;     ObjectSetInteger(0,m_name[i],OBJPROP_COLOR,c); }
     }
   void              Caption(const int i,const string text,const color bg)
     {
      if(m_text[i]!=text) { m_text[i]=text; ObjectSetString(0,m_name[i],OBJPROP_TEXT,text); }
      if(m_col[i]!=bg)    { m_col[i]=bg; ObjectSetInteger(0,m_name[i],OBJPROP_BGCOLOR,bg); ObjectSetInteger(0,m_name[i],OBJPROP_BORDER_COLOR,bg); }
     }
   void              Paint(const int i,const color bg,const color bd)
     {
      if(m_col[i]!=bg) { m_col[i]=bg; ObjectSetInteger(0,m_name[i],OBJPROP_BGCOLOR,bg); ObjectSetInteger(0,m_name[i],OBJPROP_COLOR,bd); }
     }
   void              Bar(const int i,const double frac,const double full,const color c)
     {
      int w=MathMax(1,P(full*ClampD(frac,0.0,1.0)));
      string t=IntegerToString(w);
      if(m_text[i]!=t) { m_text[i]=t; ObjectSetInteger(0,m_name[i],OBJPROP_XSIZE,w); }
      Paint(i,c,c);
     }
   bool              GroupVisible(const int g) const
     {
      if(g==TAB_ALWAYS) return true;
      if(m_min) return false;
      if(g==TAB_BODY) return true;
      if(g==TAB_ROWS) return m_tab!=TAB_MAIN;
      return g==m_tab;
     }
   void              ApplyVisibility()
     {
      int n=ArraySize(m_name);
      for(int i=0;i<n;i++) ObjectSetInteger(0,m_name[i],OBJPROP_TIMEFRAMES,GroupVisible(m_grp[i]) ? OBJ_ALL_PERIODS : OBJ_NO_PERIODS);
      ObjectSetInteger(0,m_name[iBg],OBJPROP_YSIZE,P(m_min ? PANEL_MIN_H : PANEL_H));
      for(int t=TAB_MAIN;t<=TAB_STATS;t++) Caption(iTab[t],m_text[iTab[t]],t==m_tab ? cBlueBtn() : cCard);
     }
   color             cBlueBtn() const { return C'30,64,175'; }
   color             Pnl(const double v) const { return v>0.004 ? cGreen : (v<-0.004 ? cRed : cText); }

   void              Row(const int i,const string l,const string v,const color c) { if(i<SSG_ROWS) { Set(iRowL[i],l,cMuted); Set(iRowV[i],v,c); } }
   void              ClearRows(const int from) { for(int i=from;i<SSG_ROWS;i++) { Set(iRowL[i],"",cMuted); Set(iRowV[i],"",cText); } }
   //--- quebra em duas linhas no espaco mais proximo do limite
   static void       Wrap(const string s,const int width,string &a,string &b)
     {
      a=s; b="";
      if(StringLen(s)<=width) return;
      int cut=width;
      for(int i=width;i>width/2;i--) if(StringSubstr(s,i,1)==" ") { cut=i; break; }
      a=StringSubstr(s,0,cut);
      b=StringSubstr(s,cut);
      StringTrimLeft(b);
      if(StringLen(b)>width) b=StringSubstr(b,0,width-1)+"…";
     }
   static string     Arrow(const int d) { return d>0 ? "↑ COMPRADORA" : (d<0 ? "↓ VENDEDORA" : "• NEUTRA"); }
   static string     Pct(const double v) { string s=DoubleToString(v,2); StringReplace(s,".",","); return s+"%"; }
   string            Px(const double v) const { return v>0.0 ? DoubleToString(v,g_sym.Digits()) : "-"; }
   static string     Duration(const long sec)
     { long m=sec/60; return m<60 ? IntegerToString(m)+" min" : IntegerToString(m/60)+"h "+IntegerToString(m%60)+"m"; }

   string            Status(color &bg,color &fg) const
     {
      bg=C'10,46,28'; fg=cGreen;
      if(g_risk.CriticalLock())        { bg=C'70,16,16'; fg=cRed;    return "TRAVADO"; }
      if(g_risk.LockBlock()!=BLOCK_NONE) { bg=C'70,44,8'; fg=cYellow; return "LIMITE"; }
      if(g_view.gate==BLOCK_NO_PRESET) { bg=C'70,16,16'; fg=cRed;    return "SEM PRESET"; }
      if(g_basket.paused)              { bg=C'70,44,8'; fg=cYellow;  return "PAUSADO"; }
      if(!g_view.ready)                { bg=C'20,34,60'; fg=cBlue;   return "DADOS"; }
      if(g_view.gate==BLOCK_NOT_CONNECTED || g_view.gate==BLOCK_TRADE_NOT_ALLOWED || g_view.gate==BLOCK_REAL_ACCOUNT || g_view.gate==BLOCK_DISABLED)
                                       { bg=C'70,16,16'; fg=cRed;    return "OFFLINE"; }
      if(g_view.gate!=BLOCK_NONE)      { bg=C'70,44,8'; fg=cYellow;  return "AGUARDA"; }
      return "ONLINE";
     }

public:
                     CDashboard():m_on(false),m_min(false),m_tab(TAB_MAIN),m_k(1.0),m_f(1.0),m_x(0),m_y(0),m_confirm(CMD_NONE),m_confirmUntil(0) {}

   bool              Enabled() const { return m_on; }

   void              Create()
     {
      m_on=InpEnableDashboard;
      if(MQLInfoInteger(MQL_TESTER)!=0 && MQLInfoInteger(MQL_VISUAL_MODE)==0) m_on=false;
      if(MQLInfoInteger(MQL_OPTIMIZATION)!=0) m_on=false;
      if(!m_on) return;
      ObjectsDeleteAll(0,PX);
      ArrayResize(m_name,0); ArrayResize(m_text,0); ArrayResize(m_col,0); ArrayResize(m_grp,0);
      double dpi=(double)TerminalInfoInteger(TERMINAL_SCREEN_DPI);
      if(dpi<=0.0) dpi=96.0;
      m_k=InpDashboardScale*dpi/96.0;       // caixas acompanham o DPI
      m_f=InpDashboardScale;                        // a fonte ja e escalada pelo Windows
      m_x=InpDashboardX; m_y=InpDashboardY;
      bool black=(InpDashboardTheme==THEME_BLACK);
      cBg=(black ? C'0,0,0' : C'10,14,22');   cCard=(black ? C'16,16,18' : C'21,29,41'); cLine=C'38,50,68';
      cText=C'241,245,249'; cMuted=C'148,163,184'; cGreen=C'74,222,128'; cRed=C'248,113,113'; cBlue=C'96,165,250'; cYellow=C'251,191,36';
      cBar=C'36,46,60'; cTileOn=C'18,52,38'; cTileOnBd=C'34,140,80';
      double L=14,Rx=PANEL_W-14,W=PANEL_W-28;
      iBg=Rect("bg",TAB_ALWAYS,0,0,PANEL_W,PANEL_H,cBg,cLine);
      Label("title",TAB_ALWAYS,L,7,SSG_NAME,13,cText,true);
      Label("sub",TAB_ALWAYS,L,31,"SNIPER ENGINE • V"+SSG_VERSION,7.5,cMuted);
      iStatusBg=Rect("stbg",TAB_ALWAYS,PANEL_W-116,14,74,22,C'10,46,28',C'10,46,28');
      iStatus=Label("st",TAB_ALWAYS,PANEL_W-79,25,"DADOS",8,cGreen,true,ANCHOR_CENTER);
      Button("b_min",TAB_ALWAYS,PANEL_W-36,14,22,22,"–",cCard,9);
      string tabs[5];
      tabs[0]=""; tabs[1]="PAINEL"; tabs[2]="GRID"; tabs[3]="CONTA"; tabs[4]="STATS";
      iTab[0]=0;
      for(int t=1;t<=4;t++) iTab[t]=Button("t_"+IntegerToString(t),TAB_BODY,L+(t-1)*78.4,54,76,22,tabs[t],t==1 ? cBlueBtn() : cCard,7.5);
      //--- aba PAINEL
      double y=86;
      Label("l_eq",TAB_MAIN,L,y,"Patrimônio",8,cMuted);            Label("l_day",TAB_MAIN,L+W/2,y,"Lucro diário",8,cMuted);
      iEq=Label("eq",TAB_MAIN,L,y+14,"-",15,cText,true);           iDay=Label("day",TAB_MAIN,L+W/2,y+14,"-",15,cText,true);
      Label("l_fl",TAB_MAIN,L,y+44,"Lucro flutuante",8,cMuted);    Label("l_dd",TAB_MAIN,L+W/2,y+44,"Drawdown atual",8,cMuted);
      iFloat=Label("fl",TAB_MAIN,L,y+58,"-",10,cText,true);        iDD=Label("dd",TAB_MAIN,L+W/2,y+58,"-",10,cYellow,true);
      Rect("ln1",TAB_MAIN,L,y+82,W,1,cLine,cLine);
      y=174;
      string rl[6];
      rl[0]="ATIVO"; rl[1]="TENDÊNCIA H1"; rl[2]="TENDÊNCIA M15"; rl[3]="REGIME"; rl[4]="ESTRATÉGIA"; rl[5]="SESSÃO";
      rl[1]="TENDÊNCIA "+StringSubstr(EnumToString(InpTrendTimeframe),7);
      rl[2]="TENDÊNCIA "+StringSubstr(EnumToString(InpConfirmTimeframe),7);
      int rv[6];
      for(int i=0;i<6;i++)
        {
         Label("rl"+IntegerToString(i),TAB_MAIN,L,y+i*20+1,rl[i],8,cMuted);
         rv[i]=Label("rv"+IntegerToString(i),TAB_MAIN,Rx,y+i*20,"-",9,cText,true,ANCHOR_RIGHT_UPPER);
        }
      iAsset=rv[0]; iTrend=rv[1]; iConf=rv[2]; iRegime=rv[3]; iStrat=rv[4]; iSession=rv[5];
      y=297;
      Label("l_sc",TAB_MAIN,L,y,"Signal Score",8,cMuted);          iScore=Label("sc",TAB_MAIN,Rx,y-1,"-",9,cGreen,true,ANCHOR_RIGHT_UPPER);
      Rect("scb0",TAB_MAIN,L,y+17,W,6,cBar,cBar);                  iScoreBar=Rect("scb",TAB_MAIN,L,y+17,1,6,cGreen,cGreen);
      Label("l_rk",TAB_MAIN,L,y+29,"Risco aberto",8,cMuted);       iRisk=Label("rk",TAB_MAIN,Rx,y+28,"-",9,cYellow,true,ANCHOR_RIGHT_UPPER);
      Rect("rkb0",TAB_MAIN,L,y+46,W,6,cBar,cBar);                  iRiskBar=Rect("rkb",TAB_MAIN,L,y+46,1,6,cYellow,cYellow);
      Rect("ln2",TAB_MAIN,L,y+61,W,1,cLine,cLine);
      y=366;
      Label("l_ge",TAB_MAIN,L,y,"SMART GRID ENGINE",10,cText,true);
      int nt=MathMax(MathMax(g_prof.maxLevels,InpEnablePyramid ? InpMaxPyramidPositions : 1),4);
      nt=MathMin(nt,SSG_MAX_LEVELS);
      double tw=(W-4.0*(nt-1))/nt;
      for(int i=0;i<SSG_MAX_LEVELS;i++) { iTile[i]=-1; iTileL[i]=-1; iTileS[i]=-1; }
      for(int i=0;i<nt;i++)
        {
         double tx=L+i*(tw+4);
         iTile[i]=Rect("tl"+IntegerToString(i),TAB_MAIN,tx,y+22,tw,42,cCard,cLine);
         iTileL[i]=Label("tn"+IntegerToString(i),TAB_MAIN,tx+tw/2,y+34,"L"+IntegerToString(i+1),10,cMuted,true,ANCHOR_CENTER);
         iTileS[i]=Label("ts"+IntegerToString(i),TAB_MAIN,tx+tw/2,y+52,"Espera",7.5,cMuted,false,ANCHOR_CENTER);
        }
      y=439;
      Label("l_ps",TAB_MAIN,L,y,"Posições abertas",8,cMuted);      iPos=Label("ps",TAB_MAIN,Rx,y-1,"-",9,cText,true,ANCHOR_RIGHT_UPPER);
      Label("l_be",TAB_MAIN,L,y+19,"Break-even",8,cMuted);         iBE=Label("be",TAB_MAIN,Rx,y+18,"-",9,cText,true,ANCHOR_RIGHT_UPPER);
      Label("l_nw",TAB_MAIN,L,y+38,"Filtro de notícias",8,cMuted); iNews=Label("nw",TAB_MAIN,Rx,y+37,"-",9,cText,true,ANCHOR_RIGHT_UPPER);
      //--- abas de linhas
      for(int i=0;i<SSG_ROWS;i++)
        {
         iRowL[i]=Label("gl"+IntegerToString(i),TAB_ROWS,L,86+i*19,"",8,cMuted);
         iRowV[i]=Label("gv"+IntegerToString(i),TAB_ROWS,Rx,85+i*19,"",8.5,cText,true,ANCHOR_RIGHT_UPPER);
        }
      //--- ultima decisao
      y=498;
      Rect("decbg",TAB_BODY,L,y,W,56,cCard,cCard);
      Label("l_dec",TAB_BODY,L+8,y+5,"ÚLTIMA DECISÃO",7.5,cMuted);
      iDec1=Label("dec1",TAB_BODY,L+8,y+20,"Iniciando análise",8,cBlue);
      iDec2=Label("dec2",TAB_BODY,L+8,y+36,"",8,cBlue);
      //--- botoes
      y=562;
      double bw=(W-12)/3.0;
      iBtn[CMD_START]     =Button("b_start",TAB_BODY,L,y,bw,26,"START",C'22,101,52');
      iBtn[CMD_PAUSE]     =Button("b_pause",TAB_BODY,L+bw+6,y,bw,26,"PAUSE",C'133,77,14');
      iBtn[CMD_GRID]      =Button("b_grid",TAB_BODY,L+2*(bw+6),y,bw,26,"GRID ON",C'30,64,175');
      iBtn[CMD_BE]        =Button("b_be",TAB_BODY,L,y+31,bw,26,"BREAK EVEN",C'51,65,85');
      iBtn[CMD_CLOSE_ALL] =Button("b_all",TAB_BODY,L+bw+6,y+31,bw,26,"CLOSE ALL",C'153,27,27');
      iBtn[CMD_EMERGENCY] =Button("b_emg",TAB_BODY,L+2*(bw+6),y+31,bw,26,"EMERGENCY",C'127,29,29');
      iBtn[CMD_CLOSE_BUY] =Button("b_cb",TAB_BODY,L,y+62,bw,26,"CLOSE BUY",C'51,65,85');
      iBtn[CMD_CLOSE_SELL]=Button("b_cs",TAB_BODY,L+bw+6,y+62,bw,26,"CLOSE SELL",C'51,65,85');
      iBtn[CMD_CLOSE_PROFIT]=Button("b_cp",TAB_BODY,L+2*(bw+6),y+62,bw,26,"CLOSE PROFIT",C'22,78,60');
      iBtn[CMD_RESET]     =Button("b_rst",TAB_BODY,L,y+93,W,24,"RESET LOCK",C'30,41,59');
      ApplyVisibility();
     }
   void              Destroy() { if(m_on) { ObjectsDeleteAll(0,PX); ChartRedraw(0); } }

   //--- traduz o clique; acoes criticas exigem 2o clique em ate 5 s
   int               Click(const string name)
     {
      if(!m_on || StringFind(name,PX)!=0) return CMD_NONE;
      string id=StringSubstr(name,StringLen(PX));
      if(StringFind(id,"b_")==0 || StringFind(id,"t_")==0) ObjectSetInteger(0,name,OBJPROP_STATE,false);
      if(id=="b_min") { m_min=!m_min; ApplyVisibility(); return CMD_REFRESH; }
      if(StringFind(id,"t_")==0) { m_tab=(int)StringToInteger(StringSubstr(id,2)); ApplyVisibility(); return CMD_REFRESH; }
      for(int c=CMD_START;c<=CMD_RESET;c++)
        {
         if(m_name[iBtn[c]]!=name) continue;
         bool critical=(c==CMD_CLOSE_ALL || c==CMD_EMERGENCY || c==CMD_CLOSE_BUY || c==CMD_CLOSE_SELL || c==CMD_CLOSE_PROFIT || c==CMD_RESET);
         if(!critical) return c;
         if(m_confirm==c && TimeLocal()<=m_confirmUntil) { m_confirm=CMD_NONE; return c; }
         m_confirm=c; m_confirmUntil=TimeLocal()+5;
         return CMD_REFRESH;
        }
      return CMD_NONE;
     }
   //--- no tester visual nao ha OnChartEvent: le o estado dos botoes
   int               Poll()
     {
      if(!m_on) return CMD_NONE;
      int n=ArraySize(m_name);
      for(int i=0;i<n;i++)
        {
         if(StringFind(m_name[i],PX+"b_")!=0 && StringFind(m_name[i],PX+"t_")!=0) continue;
         if(ObjectGetInteger(0,m_name[i],OBJPROP_STATE)!=0) return Click(m_name[i]);
        }
      return CMD_NONE;
     }

   void              Update()
     {
      if(!m_on) return;
      color bg=cCard,fg=cText;
      string st=Status(bg,fg);
      Set(iStatus,st,fg);
      Paint(iStatusBg,bg,bg);
      if(m_min) { ChartRedraw(0); return; }
      SBasketState b;
      SSnapshot s;
      g_basket.State(b);
      g_basket.Snap(s);
      g_stats.RefreshHistory();
      double eq=AccountInfoDouble(ACCOUNT_EQUITY);
      double fl=g_basket.NetProfit();
      if(m_tab==TAB_MAIN)
        {
         double day=g_stats.pDay+s.floating;
         Set(iEq,g_sym.MoneyText(eq),cText);
         Set(iDay,g_sym.SignedMoney(day),Pnl(day));
         Set(iFloat,g_sym.SignedMoney(s.floating),Pnl(s.floating));
         double dd=g_risk.Drawdown();
         Set(iDD,Pct(dd),dd>0.6*g_prof.maxDD ? cRed : (dd>0.01 ? cYellow : cGreen));
         Set(iAsset,g_sym.Name()+" • "+StringSubstr(EnumToString(InpEntryTimeframe),7),cText);
         Set(iTrend,Arrow(g_regime.trendDir),g_regime.trendDir>0 ? cGreen : (g_regime.trendDir<0 ? cRed : cMuted));
         Set(iConf,Arrow(g_regime.confDir),g_regime.confDir>0 ? cGreen : (g_regime.confDir<0 ? cRed : cMuted));
         Set(iRegime,RegimeToString(g_regime.Current()),cBlue);
         int strat=(b.active ? b.strategy : g_view.strategy);
         int d=(b.active ? b.dir : g_view.dir);
         Set(iStrat,strat==STRAT_NONE ? "Aguardando" : StrategyToString(strat)+(d!=0 ? " "+DirToString(d) : ""),cText);
         Set(iSession,g_time.SessionName(TimeCurrent()),cText);
         double sc=(b.active ? b.score : g_view.score);
         color cs=(sc>=g_prof.minScore ? cGreen : (sc>=g_prof.minScore-15.0 ? cYellow : cMuted));
         Set(iScore,DoubleToString(sc,0)+"/100",cs);
         Bar(iScoreBar,sc/100.0,PANEL_W-28,cs);
         double rk=g_risk.OpenRiskPercent();
         color cr=(rk>0.9*g_prof.riskOpen ? cRed : cYellow);
         Set(iRisk,Pct(rk)+" / "+Pct(g_prof.riskOpen),cr);
         Bar(iRiskBar,g_prof.riskOpen>0.0 ? rk/g_prof.riskOpen : 0.0,PANEL_W-28,cr);
         int maxL=(b.active ? MathMax(b.maxLevels,b.used) : g_prof.maxLevels);
         for(int i=0;i<SSG_MAX_LEVELS;i++)
           {
            if(iTile[i]<0) continue;
            bool on=(b.active && i<s.count);
            bool closed=(b.active && !on && i<b.used);
            bool wait=(i<maxL && !closed);
            Paint(iTile[i],on ? cTileOn : cCard,on ? cTileOnBd : cLine);
            Set(iTileL[i],"L"+IntegerToString(i+1),on ? cGreen : (wait ? cMuted : C'71,85,105'));
            Set(iTileS[i],on ? "Ativo" : (closed ? "Fechado" : (wait ? "Espera" : "—")),cMuted);
           }
         Set(iPos,IntegerToString(s.count)+" / "+IntegerToString(maxL),cText);
         Set(iBE,!b.active ? "—" : (b.trail ? "Trailing ativo" : (b.be ? "Protegido" : "Pendente")),b.active && (b.be || b.trail) ? cGreen : cMuted);
         string nn="";
         bool win=g_news.InWindow(TimeCurrent(),nn);
         if(!InpEnableNewsFilter)       Set(iNews,"Desligado",cMuted);
         else if(!g_news.Available())   Set(iNews,"Indisponível",cYellow);
         else Set(iNews,win ? "Bloqueado" : "Liberado",win ? cYellow : cGreen);
        }
      else if(m_tab==TAB_GRID)
        {
         int i=0;
         bool a=b.active;
         Row(i++,"Expansão do grid",g_basket.gridOn ? "LIGADA" : "DESLIGADA",g_basket.gridOn ? cGreen : cYellow);
         Row(i++,"Cesta",a ? BasketModeToString(b.mode) : "Nenhuma",cText);
         Row(i++,"Direção",a ? (b.dir>0 ? "COMPRA" : "VENDA") : "-",a ? (b.dir>0 ? cGreen : cRed) : cMuted);
         Row(i++,"Nível atual / máximo",a ? IntegerToString(b.used)+" / "+IntegerToString(b.maxLevels) : "- / "+IntegerToString(g_prof.maxLevels),cText);
         Row(i++,"Lote total",a ? DoubleToString(s.volume,3) : "-",cText);
         Row(i++,"Preço médio",a ? Px(s.avg) : "-",cText);
         Row(i++,"Próximo nível",Px(g_basket.NextLevel()),cBlue);
         Row(i++,"Espaçamento congelado",a && b.spacing>0.0 ? Px(b.spacing) : "-",cText);
         Row(i++,"Stop global",a ? Px(b.sl) : "-",cRed);
         Row(i++,"Alvo global",a ? (b.runner ? "Trailing" : Px(b.tp)) : "-",cGreen);
         Row(i++,"Lucro da cesta",a ? g_sym.SignedMoney(fl) : "-",Pnl(fl));
         Row(i++,"Perda máxima planejada",a ? g_sym.MoneyText(b.risk) : "-",cYellow);
         Row(i++,"Risco restante",a ? g_sym.MoneyText(g_basket.RiskNow()) : "-",cYellow);
         Row(i++,"Maior lucro alcançado",a ? g_sym.SignedMoney(b.maxProfit) : "-",cText);
         Row(i++,"Duração",a ? Duration((long)TimeCurrent()-(long)b.openTime) : "-",cText);
         Row(i++,"Break-even",a ? (b.be ? "Protegido" : "Pendente") : "-",a && b.be ? cGreen : cMuted);
         Row(i++,"Trailing",a ? (b.trail ? "Ativo" : "Pendente") : "-",a && b.trail ? cGreen : cMuted);
         Row(i++,"Última expansão",BlockToString(g_basket.lastExpansion),cBlue);
         long cd=(long)g_basket.NextEntry()-(long)TimeCurrent();
         Row(i++,"Cooldown",cd>0 ? Duration(cd+59) : "Livre",cd>0 ? cYellow : cGreen);
         ClearRows(i);
        }
      else if(m_tab==TAB_ACCOUNT)
        {
         int i=0;
         double bal=AccountInfoDouble(ACCOUNT_BALANCE),mg=AccountInfoDouble(ACCOUNT_MARGIN);
         Row(i++,"Saldo",g_sym.MoneyText(bal),cText);
         Row(i++,"Patrimônio",g_sym.MoneyText(eq),cText);
         Row(i++,"Lucro semanal",g_sym.SignedMoney(g_stats.pWeek),Pnl(g_stats.pWeek));
         Row(i++,"Lucro mensal",g_sym.SignedMoney(g_stats.pMonth),Pnl(g_stats.pMonth));
         Row(i++,"Lucro acumulado",g_sym.SignedMoney(g_stats.pTotal),Pnl(g_stats.pTotal));
         Row(i++,"Resultado da conta hoje",g_sym.SignedMoney(g_risk.DayResult()),Pnl(g_risk.DayResult()));
         Row(i++,"Margem utilizada",g_sym.MoneyText(mg),cText);
         Row(i++,"Margem livre",g_sym.MoneyText(AccountInfoDouble(ACCOUNT_MARGIN_FREE)),cText);
         Row(i++,"Nível de margem",mg>0.0 ? DoubleToString(AccountInfoDouble(ACCOUNT_MARGIN_LEVEL),0)+"%" : "-",cText);
         Row(i++,"Drawdown atual / máximo",Pct(g_risk.Drawdown())+" / "+Pct(g_risk.MaxDD()),cYellow);
         Row(i++,"Exposição (x patrimônio)",eq>0.0 ? DoubleToString(g_risk.AccountNotional("")/eq,2)+"x" : "-",cText);
         double room=MathMax(0.0,g_prof.riskOpen/100.0*g_risk.SizingBase()-g_risk.OpenRisk(true));
         Row(i++,"Risco disponível",g_sym.MoneyText(room),cBlue);
         Row(i++,"ATR "+StringSubstr(EnumToString(InpEntryTimeframe),7),DoubleToString(g_iEntry.atr,g_sym.Digits()),cText);
         Row(i++,"ADX "+StringSubstr(EnumToString(InpConfirmTimeframe),7),DoubleToString(g_iConf.adx,1),cText);
         Row(i++,"Spread",DoubleToString(g_sym.SpreadPoints(),0)+" pts",cText);
         Row(i++,"Próxima notícia",g_news.NextText(TimeCurrent()),cYellow);
         Row(i++,"Operações hoje / sessão",IntegerToString(g_basket.DayCount())+" / "+IntegerToString(g_basket.SessionCount()),cText);
         Row(i++,"Última entrada",g_basket.lastEntry!="" ? g_basket.lastEntry : "-",cText);
         Row(i++,"Último bloqueio",BlockToString(g_view.block),cBlue);
         Row(i++,"Conta",(g_sym.Hedging() ? "Hedging" : "Netting")+(g_sym.IsCent() ? " • Cent" : ""),cText);
         ClearRows(i);
        }
      else
        {
         int i=0;
         Row(i++,"Total de cestas",IntegerToString(g_stats.Total()),cText);
         Row(i++,"Vencedoras",IntegerToString(g_stats.Wins()),cGreen);
         Row(i++,"Perdedoras",IntegerToString(g_stats.Losses()),cRed);
         Row(i++,"Taxa de acerto",Pct(g_stats.WinRate()),cText);
         Row(i++,"Profit Factor",g_stats.Losses()>0 ? DoubleToString(g_stats.ProfitFactor(),2) : "-",cText);
         Row(i++,"Expectativa por cesta",g_sym.SignedMoney(g_stats.Expectancy()),Pnl(g_stats.Expectancy()));
         Row(i++,"Expectativa em R",DoubleToString(g_stats.ExpectancyR(),3)+"R",Pnl(g_stats.ExpectancyR()));
         Row(i++,"Média de ganhos",g_sym.MoneyText(g_stats.AvgWin()),cGreen);
         Row(i++,"Média de perdas",g_sym.MoneyText(g_stats.AvgLoss()),cRed);
         Row(i++,"Maior sequência de ganhos",IntegerToString(g_stats.MaxWinSeq()),cText);
         Row(i++,"Maior sequência de perdas",IntegerToString(g_stats.MaxLossSeq()),cText);
         Row(i++,"Resultado acumulado",DoubleToString(g_stats.SumR(),2)+"R",Pnl(g_stats.SumR()));
         Row(i++,"Duração média",Duration((long)(g_stats.AvgMinutes()*60.0)),cText);
         Row(i++,"Avaliações registradas",IntegerToString(g_log.Evaluations()),cText);
         Row(i++,"Maiores bloqueios (desde o início)","",cMuted);
         string t=g_log.BlockSummary(4);
         string f[];
         int n=(t=="" ? 0 : StringSplit(t,'|',f));
         for(int k=0;k<n;k++) { StringTrimLeft(f[k]); StringTrimRight(f[k]); Row(i++,"",f[k],cBlue); }
         ClearRows(i);
        }
      string l1="",l2="";
      int lk=g_risk.LockBlock();
      Wrap(lk!=BLOCK_NONE ? BlockToText(lk)+(g_risk.CriticalLock() ? ". Exige RESET LOCK." : ".") : g_view.decision,44,l1,l2);
      Set(iDec1,l1,cBlue); Set(iDec2,l2,cBlue);
      //--- botoes dinamicos
      Caption(iBtn[CMD_GRID],g_basket.gridOn ? "GRID ON" : "GRID OFF",g_basket.gridOn ? C'30,64,175' : C'51,65,85');
      Caption(iBtn[CMD_START],g_basket.paused ? "START" : "● ATIVO",C'22,101,52');
      Caption(iBtn[CMD_PAUSE],g_basket.paused ? "● PAUSADO" : "PAUSE",C'133,77,14');
      if(m_confirm!=CMD_NONE && TimeLocal()>m_confirmUntil) m_confirm=CMD_NONE;
      Confirmable(CMD_CLOSE_ALL,"CLOSE ALL",C'153,27,27');      Confirmable(CMD_EMERGENCY,"EMERGENCY",C'127,29,29');
      Confirmable(CMD_CLOSE_BUY,"CLOSE BUY",C'51,65,85');       Confirmable(CMD_CLOSE_SELL,"CLOSE SELL",C'51,65,85');
      Confirmable(CMD_CLOSE_PROFIT,"CLOSE PROFIT",C'22,78,60'); Confirmable(CMD_RESET,g_risk.LockBlock()!=BLOCK_NONE ? "RESET LOCK — TRAVA ATIVA" : "RESET LOCK",g_risk.LockBlock()!=BLOCK_NONE ? C'146,64,14' : C'30,41,59');
      ChartRedraw(0);
     }
   void              Confirmable(const int cmd,const string text,const color bg)
     {
      if(m_confirm==cmd) Caption(iBtn[cmd],"CONFIRMAR?",C'202,138,4');
      else Caption(iBtn[cmd],text,bg);
     }
  };

CDashboard g_dash;

#endif
//+------------------------------------------------------------------+
