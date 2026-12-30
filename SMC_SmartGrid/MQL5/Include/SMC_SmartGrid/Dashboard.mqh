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
#define SSG_ROWS     20
#define SSG_BIAS     5
#define PANEL_W      300
#define PANEL_H      480
#define PANEL_MIN_H  44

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
   int               signal;          // direcao do ultimo sinal valido; 0 = a ultima leitura nao pediu entrada
   bool              ready;
  };
SEngineView g_view;

//--- direcao de cada tempo para leitura no painel: medias 20 e 50 em candles fechados.
//--- so informa; nenhuma estrategia usa este valor
class CBias
  {
private:
   ENUM_TIMEFRAMES   m_tf[SSG_BIAS];
   datetime          m_bar[SSG_BIAS];
   int               m_dir[SSG_BIAS];     // 1, -1, 0; 9 = sem historico ainda
public:
                     CBias() { m_tf[0]=PERIOD_D1; m_tf[1]=PERIOD_H4; m_tf[2]=PERIOD_H1; m_tf[3]=PERIOD_M15; m_tf[4]=PERIOD_M5; Reset(); }
   void              Reset() { for(int i=0;i<SSG_BIAS;i++) { m_bar[i]=0; m_dir[i]=9; } }
   int               Dir(const int i) const { return m_dir[i]; }
   string            Name(const int i) const { return StringSubstr(EnumToString(m_tf[i]),7); }
   void              Update()
     {
      for(int i=0;i<SSG_BIAS;i++)
        {
         datetime b=iTime(g_sym.Name(),m_tf[i],0);
         if(b==0 || (b==m_bar[i] && m_dir[i]!=9)) continue;
         MqlRates r[];
         int n=CopyRates(g_sym.Name(),m_tf[i],1,200,r);
         if(n<60) { m_dir[i]=9; continue; }
         double f=r[0].close,s=r[0].close;
         for(int k=1;k<n;k++) { f+=(r[k].close-f)*2.0/21.0; s+=(r[k].close-s)*2.0/51.0; }
         double c=r[n-1].close;
         m_dir[i]=(f>s && c>s ? 1 : (f<s && c<s ? -1 : 0));
         m_bar[i]=b;
        }
     }
  };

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
   color             cBg,cCard,cLine,cText,cMuted,cGreen,cRed,cBlue,cYellow;

   //--- indices dos elementos dinamicos
   CBias             m_bias;
   int               iBg,iStatusBg,iStatus,iEq,iDay,iDD,iRisk,iStrat,iSmc,iTrend,iRegime,iSession,iSpread,iNews,iSignal,iGrid,iRecon,iBal,iTotal,iWeek,iPos;
   int               iCell[SSG_BIAS],iDirL[SSG_BIAS],iDec[3],iDecT,iDecS;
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
   color             cBlueBtn() const { return C'58,66,82'; }
   color             Pnl(const double v) const { return v>0.004 ? cGreen : (v<-0.004 ? cRed : cText); }

   void              Row(const int i,const string l,const string v,const color c) { if(i<SSG_ROWS) { Set(iRowL[i],l,cMuted); Set(iRowV[i],v,c); } }
   void              ClearRows(const int from) { for(int i=from;i<SSG_ROWS;i++) { Set(iRowL[i],"",cMuted); Set(iRowV[i],"",cText); } }
   //--- quebra em ate tres linhas, no espaco mais proximo do limite
   void              Card(string s,const int width,const color c)
     {
      for(int k=0;k<3;k++)
        {
         string a=s;
         if(StringLen(s)>width)
           {
            int cut=width;
            for(int i=width;i>width/2;i--) if(StringSubstr(s,i,1)==" ") { cut=i; break; }
            a=StringSubstr(s,0,cut); s=StringSubstr(s,cut); StringTrimLeft(s);
            if(k==2) a=StringSubstr(a,0,width-1)+"…";
           }
         else s="";
         Set(iDec[k],a,c);
        }
     }
   static string     Arrow(const int d) { return d>0 ? "↑ COMPRA" : (d<0 ? "↓ VENDA" : "• NEUTRO"); }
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
      if(!g_view.ready)                { bg=cCard; fg=cBlue;         return "CARREGANDO"; }
      if(g_basket.paused)              { bg=cCard; fg=cYellow;       return "SÓ ANÁLISE"; }
      if(g_view.gate==BLOCK_NOT_CONNECTED || g_view.gate==BLOCK_TRADE_NOT_ALLOWED || g_view.gate==BLOCK_REAL_ACCOUNT || g_view.gate==BLOCK_DISABLED)
                                       { bg=C'70,16,16'; fg=cRed;    return "OFFLINE"; }
      if(g_view.gate!=BLOCK_NONE)      { bg=C'70,44,8'; fg=cYellow;  return "AGUARDA"; }
      return "OPERANDO";
     }

   //--- o que de fato pode abrir operacao, e nao o que existe no codigo
   static string     Strategies()
     {
      string nm="";
      int n=0;
      for(int i=STRAT_SCALP;i<=STRAT_DAY;i++) if(CSignalEngine::Enabled(i)) { n++; nm=StrategyToString(i); }
      return n==0 ? "Nenhuma" : (n==1 ? nm : IntegerToString(n)+" em conjunto");
     }
   static bool       SmcTrades() { return CSignalEngine::Enabled(STRAT_SCALP) || CSignalEngine::Enabled(STRAT_TREND) || CSignalEngine::Enabled(STRAT_REVERSAL); }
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
      cBg=(black ? C'0,0,0' : C'18,20,24');   cCard=(black ? C'18,18,20' : C'30,33,39'); cLine=C'48,52,60';
      cText=C'228,230,234'; cMuted=C'140,146,156'; cGreen=C'96,190,144'; cRed=C'224,112,112'; cBlue=C'138,168,206'; cYellow=C'214,174,96';
      m_bias.Reset();
      double L=14,Rx=PANEL_W-14,W=PANEL_W-28;
      iBg=Rect("bg",TAB_ALWAYS,0,0,PANEL_W,PANEL_H,cBg,cLine);
      Label("title",TAB_ALWAYS,L,5,SSG_NAME,10.5,cText,true);
      Label("sub",TAB_ALWAYS,L,25,g_sym.Name()+" • "+StringSubstr(EnumToString(InpEntryTimeframe),7)+" • V"+SSG_VERSION,7.5,cMuted);
      iStatusBg=Rect("stbg",TAB_ALWAYS,PANEL_W-126,11,84,22,cCard,cCard);
      iStatus=Label("st",TAB_ALWAYS,PANEL_W-84,22,"CARREGANDO",7.5,cBlue,true,ANCHOR_CENTER);
      Button("b_min",TAB_ALWAYS,PANEL_W-36,11,22,22,"–",cCard,9);
      string tabs[5];
      tabs[0]=""; tabs[1]="ANÁLISE"; tabs[2]="POSIÇÃO"; tabs[3]="CONTA"; tabs[4]="HISTÓRICO";
      iTab[0]=0;
      for(int t=1;t<=4;t++) iTab[t]=Button("t_"+IntegerToString(t),TAB_BODY,L+(t-1)*68.6,46,66,20,tabs[t],t==1 ? cBlueBtn() : cCard,7);
      //--- aba ANALISE: direcao por tempo
      double y=74;
      Label("l_bias",TAB_MAIN,L,y,"Direção por tempo (médias 20 e 50)",7.5,cMuted);
      double cw=(W-16)/SSG_BIAS;
      for(int i=0;i<SSG_BIAS;i++)
        {
         double cx=L+i*(cw+4);
         iCell[i]=Rect("bc"+IntegerToString(i),TAB_MAIN,cx,y+17,cw,36,cCard,cCard);
         Label("bn"+IntegerToString(i),TAB_MAIN,cx+cw/2,y+26,m_bias.Name(i),7.5,cMuted,false,ANCHOR_CENTER);
         iDirL[i]=Label("bd"+IntegerToString(i),TAB_MAIN,cx+cw/2,y+42,"…",8,cMuted,true,ANCHOR_CENTER);
        }
      //--- leitura do robo
      y=134;
      string rl[10];
      rl[0]="Estratégia ligada"; rl[1]="Último sinal"; rl[2]="SMC"; rl[3]="Filtro do robô ("+StringSubstr(EnumToString(InpTrendTimeframe),7)+")"; rl[4]="Mercado";
      rl[5]="Sessão"; rl[6]="Spread"; rl[7]="Notícias"; rl[8]="Grid"; rl[9]="Saldo e histórico";
      int rv[10];
      for(int i=0;i<10;i++)
        {
         Label("rl"+IntegerToString(i),TAB_MAIN,L,y+i*15,rl[i],8,cMuted);
         rv[i]=Label("rv"+IntegerToString(i),TAB_MAIN,Rx,y+i*15,"-",8,cText,true,ANCHOR_RIGHT_UPPER);
        }
      iStrat=rv[0]; iSignal=rv[1]; iSmc=rv[2]; iTrend=rv[3]; iRegime=rv[4]; iSession=rv[5]; iSpread=rv[6]; iNews=rv[7]; iGrid=rv[8]; iRecon=rv[9];
      //--- situacao: por que nao entra, ou a operacao aberta
      y=288;
      Rect("decbg",TAB_MAIN,L,y,W,66,cCard,cCard);
      iDecT=Label("l_dec",TAB_MAIN,L+8,y+4,"Situação",7.5,cMuted);
      iDecS=Label("sc",TAB_MAIN,Rx-8,y+4,"",7.5,cMuted,false,ANCHOR_RIGHT_UPPER);
      for(int i=0;i<3;i++) iDec[i]=Label("dec"+IntegerToString(i+1),TAB_MAIN,L+8,y+18+i*15,i==0 ? "Iniciando análise" : "",8,cText);
      //--- conta
      y=358;
      double q=W/4.0;
      string al[8];
      al[0]="Patrimônio"; al[1]="Hoje"; al[2]="Queda"; al[3]="Risco aberto";
      al[4]="Saldo"; al[5]="Acumulado"; al[6]="Semana"; al[7]="Posições";
      int av[8];
      double ax[4];
      ax[0]=0.0; ax[1]=q*1.15; ax[2]=q*2.2; ax[3]=q*3.1;
      for(int i=0;i<8;i++)
        {
         double ry=y+(i/4)*28;
         Label("al"+IntegerToString(i),TAB_MAIN,L+ax[i%4],ry,al[i],7,cMuted);
         av[i]=Label("av"+IntegerToString(i),TAB_MAIN,L+ax[i%4],ry+12,"-",8,cText,true);
        }
      iEq=av[0]; iDay=av[1]; iDD=av[2]; iRisk=av[3]; iBal=av[4]; iTotal=av[5]; iWeek=av[6]; iPos=av[7];
      //--- abas de linhas
      for(int i=0;i<SSG_ROWS;i++)
        {
         iRowL[i]=Label("gl"+IntegerToString(i),TAB_ROWS,L,74+i*15.5,"",8,cMuted);
         iRowV[i]=Label("gv"+IntegerToString(i),TAB_ROWS,Rx,74+i*15.5,"",8,cText,true,ANCHOR_RIGHT_UPPER);
        }
      //--- comandos da posicao, na aba dela
      y=294;
      double bw=(W-12)/3.0,hw=(W-6)/2.0;
      color gray=C'52,57,67';
      iBtn[CMD_BE]        =Button("b_be",TAB_GRID,L,y,bw,24,"EMPATE",gray,7.5);
      iBtn[CMD_CLOSE_PROFIT]=Button("b_cp",TAB_GRID,L+bw+6,y,bw,24,"FECHA LUCRO",gray,7.5);
      iBtn[CMD_GRID]      =Button("b_grid",TAB_GRID,L+2*(bw+6),y,bw,24,"GRID",gray,7.5);
      iBtn[CMD_CLOSE_BUY] =Button("b_cb",TAB_GRID,L,y+29,bw,24,"FECHA COMPRA",gray,7);
      iBtn[CMD_CLOSE_SELL]=Button("b_cs",TAB_GRID,L+bw+6,y+29,bw,24,"FECHA VENDA",gray,7);
      iBtn[CMD_RESET]     =Button("b_rst",TAB_GRID,L+2*(bw+6),y+29,bw,24,"DESTRAVAR",gray,7.5);
      //--- comandos sempre visiveis
      y=416;
      iBtn[CMD_START]     =Button("b_start",TAB_BODY,L,y,hw,24,"LIGAR ORDENS",C'40,92,66');
      iBtn[CMD_PAUSE]     =Button("b_pause",TAB_BODY,L+hw+6,y,hw,24,"SÓ ANÁLISE",gray);
      iBtn[CMD_CLOSE_ALL] =Button("b_all",TAB_BODY,L,y+29,hw,24,"FECHAR TUDO",gray);
      iBtn[CMD_EMERGENCY] =Button("b_emg",TAB_BODY,L+hw+6,y+29,hw,24,"EMERGÊNCIA",C'120,48,48');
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
         bool critical=(c==CMD_CLOSE_ALL || c==CMD_EMERGENCY || c==CMD_CLOSE_BUY || c==CMD_CLOSE_SELL || c==CMD_CLOSE_PROFIT || c==CMD_RESET || (c==CMD_START && g_basket.paused));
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
         m_bias.Update();
         string wait="";
         for(int i=0;i<SSG_BIAS;i++)
           {
            int d=m_bias.Dir(i);
            if(d==9) wait+=(wait=="" ? "" : ", ")+m_bias.Name(i);
            Set(iDirL[i],d==9 ? "…" : (d>0 ? "↑ alta" : (d<0 ? "↓ baixa" : "lateral")),d==9 ? cMuted : (d>0 ? cGreen : (d<0 ? cRed : cMuted)));
           }
         string pw="";
         bool preset=PresetOk(pw);
         Set(iStrat,preset ? Strategies() : "Nenhuma (sem preset)",preset ? cText : cYellow);
         Set(iSmc,preset && SmcTrades() ? "Abre operação" : (InpShowSMCZones ? "Só desenho, não opera" : "Desligado"),preset && SmcTrades() ? cGreen : cMuted);
         if(g_view.ready)
           {
            Set(iTrend,Arrow(g_regime.trendDir),g_regime.trendDir>0 ? cGreen : (g_regime.trendDir<0 ? cRed : cMuted));
            Set(iRegime,RegimeToString(g_regime.Current()),cText);
           }
         Set(iSession,g_time.SessionName(TimeCurrent()),cText);
         string sw="";
         bool wide=CBasketManager::SpreadTooHigh(sw);
         double sp=g_sym.Spread();
         Set(iSpread,DoubleToString(sp,g_sym.Digits())+(g_iEntry.atr>0.0 ? StringFormat(" (%.0f%% do ATR)",100.0*sp/g_iEntry.atr) : "")+(wide ? " alto" : ""),wide ? cYellow : cText);
         string nn="";
         bool win=g_news.InWindow(TimeCurrent(),nn);
         if(!InpEnableNewsFilter)       Set(iNews,"Filtro desligado",cMuted);
         else if(!g_news.Available())   Set(iNews,"Calendário indisponível",cYellow);
         else Set(iNews,win ? "Bloqueando agora" : "Livre",win ? cYellow : cText);
         //--- sinal: so aparece quando a estrategia pediu mesmo uma entrada
         int sd=g_view.signal;
         string sn=(sd>0 ? "COMPRA" : "VENDA");
         if(sd==0) Set(iSignal,"Nenhum",cMuted);
         else Set(iSignal,sn+(g_view.block==BLOCK_NONE ? "" : (g_view.block==BLOCK_PAUSED ? " (só análise)" : " recusada")),g_view.block==BLOCK_NONE ? (sd>0 ? cGreen : cRed) : cYellow);
         bool gridNow=(b.active ? b.mode==BASKET_GRID : CSignalEngine::Enabled(STRAT_GRID));
         Set(iGrid,gridNow ? (g_basket.gridOn ? "Ligado" : "Pausado")+" "+IntegerToString(b.used)+"/"+IntegerToString(b.active ? b.maxLevels : g_prof.maxLevels) : "Desligado",gridNow ? cYellow : cMuted);
         bool gap=(g_risk.BalanceGap() || g_basket.PendingResult());
         bool rec=g_risk.Reconciling();
         Set(iRecon,gap ? "Não batem, entrada proibida" : (rec ? "Conferindo" : "Conferidos"),gap ? cRed : (rec ? cYellow : cGreen));
         //--- situacao
         int lk=g_risk.LockBlock();
         if(b.active && s.count>0)
           {
            Set(iDecT,"Operação aberta",cMuted); Set(iDecS,StrategyToString(b.strategy),cMuted);
            Set(iDec[0],(b.dir>0 ? "COMPRA " : "VENDA ")+DoubleToString(s.volume,2)+" lote   "+g_sym.SignedMoney(fl),Pnl(fl));
            Set(iDec[1],"Stop "+Px(b.sl)+"   Alvo "+(b.runner ? "móvel" : Px(b.tp)),cText);
            Set(iDec[2],b.trail ? "Stop móvel ativo" : (b.be ? "Já protegida no empate" : "Risco até o stop: "+g_sym.MoneyText(g_basket.RiskNow())),cMuted);
           }
         else
           {
            Set(iDecT,g_view.ready && (g_view.block!=BLOCK_NONE || (g_view.gate!=BLOCK_NONE && g_view.gate!=BLOCK_PAUSED)) ? "Por que não entra" : "Situação",cMuted);
            Set(iDecS,g_view.ready && g_view.score>0.0 ? "nota "+DoubleToString(g_view.score,0) : "",cMuted);
            if(g_basket.PendingResult() && !g_risk.ManualLock())
               Card("Operação fechou, mas o MT5 não mostrou o resultado. Espere. Se não voltar, confira o Histórico e use DESTRAVAR.",42,cYellow);
            else if(g_risk.BalanceGap() && !g_risk.ManualLock())
               Card("O saldo mudou e o histórico não diz por quê. Espere. Se não voltar, confira a conta e use DESTRAVAR.",42,cYellow);
            else if(lk!=BLOCK_NONE) Card(BlockToText(lk)+(g_risk.CriticalLock() ? ". Só volta com DESTRAVAR, na aba POSIÇÃO." : "."),42,cYellow);
            else if(!g_view.ready)  Card("Carregando histórico do MT5"+(wait!="" ? " ("+wait+")" : "")+". A análise aparece sozinha quando chegar.",42,cBlue);
            else                    Card(g_view.decision,42,cText);
           }
         //--- conta
         double day=g_stats.pDay+s.floating,dd=g_risk.Drawdown(),rk=g_risk.OpenRiskPercent();
         Set(iEq,g_sym.MoneyText(eq),cText);
         Set(iDay,g_sym.SignedMoney(day),Pnl(day));
         Set(iDD,Pct(dd),dd>0.6*g_prof.maxDD ? cRed : cText);
         Set(iRisk,Pct(rk),rk>0.9*g_prof.riskOpen ? cRed : cText);
         Set(iBal,g_sym.MoneyText(AccountInfoDouble(ACCOUNT_BALANCE)),cText);
         Set(iTotal,g_sym.SignedMoney(g_stats.pTotal),Pnl(g_stats.pTotal));
         Set(iWeek,g_sym.SignedMoney(g_stats.pWeek),Pnl(g_stats.pWeek));
         Set(iPos,IntegerToString(s.count),cText);
        }
      else if(m_tab==TAB_GRID)
        {
         int i=0;
         bool a=b.active;
         bool grid=(a ? b.mode==BASKET_GRID : CSignalEngine::Enabled(STRAT_GRID));
         Row(i++,"Operação",a ? BasketModeToString(b.mode) : "Nenhuma",cText);
         Row(i++,"Direção",a ? (b.dir>0 ? "COMPRA" : "VENDA") : "-",a ? (b.dir>0 ? cGreen : cRed) : cMuted);
         Row(i++,"Lote total",a ? DoubleToString(s.volume,3) : "-",cText);
         Row(i++,"Preço médio",a ? Px(s.avg) : "-",cText);
         Row(i++,"Stop",a ? Px(b.sl) : "-",cText);
         Row(i++,"Alvo",a ? (b.runner ? "Móvel" : Px(b.tp)) : "-",cText);
         Row(i++,"Resultado agora",a ? g_sym.SignedMoney(fl) : "-",Pnl(fl));
         Row(i++,"Perda máxima planejada",a ? g_sym.MoneyText(b.risk) : "-",cText);
         Row(i++,"Risco até o stop",a ? g_sym.MoneyText(g_basket.RiskNow()) : "-",cText);
         Row(i++,"Duração",a ? Duration((long)TimeCurrent()-(long)b.openTime) : "-",cText);
         Row(i++,"Proteção",a ? (b.trail ? "Stop móvel" : (b.be ? "No empate" : "Stop inicial")) : "-",a && (b.be || b.trail) ? cGreen : cMuted);
         Row(i++,"Grid",grid ? (g_basket.gridOn ? "Ligado, nível " : "Pausado, nível ")+IntegerToString(b.used)+" de "+IntegerToString(a ? b.maxLevels : g_prof.maxLevels) : "Desligado",grid ? cYellow : cMuted);
         if(grid) Row(i++,"Próximo nível",Px(g_basket.NextLevel()),cText);
         long cd=(long)g_basket.NextEntry()-(long)TimeCurrent();
         Row(i++,"Espera entre operações",cd>0 ? Duration(cd+59) : "Livre",cd>0 ? cYellow : cMuted);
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
      //--- botoes dinamicos
      color gray=C'52,57,67',on=C'40,92,66';
      if(m_confirm!=CMD_NONE && TimeLocal()>m_confirmUntil) m_confirm=CMD_NONE;
      Caption(iBtn[CMD_GRID],g_basket.gridOn ? "GRID: PODE" : "GRID: NÃO",gray);
      if(g_basket.paused) Confirmable(CMD_START,"LIGAR ORDENS",on); else Caption(iBtn[CMD_START],"● ORDENS LIGADAS",on);
      Caption(iBtn[CMD_PAUSE],g_basket.paused ? "● SÓ ANÁLISE" : "SÓ ANÁLISE",g_basket.paused ? cBlueBtn() : gray);
      Confirmable(CMD_CLOSE_ALL,"FECHAR TUDO",gray);     Confirmable(CMD_EMERGENCY,"EMERGÊNCIA",C'120,48,48');
      Confirmable(CMD_CLOSE_BUY,"FECHA COMPRA",gray);    Confirmable(CMD_CLOSE_SELL,"FECHA VENDA",gray);
      Confirmable(CMD_CLOSE_PROFIT,"FECHA LUCRO",gray);  Confirmable(CMD_RESET,"DESTRAVAR",g_risk.LockBlock()!=BLOCK_NONE || g_basket.PendingResult() ? C'140,96,30' : gray);
      ChartRedraw(0);
     }
   void              Confirmable(const int cmd,const string text,const color bg)
     {
      if(m_confirm==cmd) Caption(iBtn[cmd],"CONFIRMAR?",C'160,112,30');
      else Caption(iBtn[cmd],text,bg);
     }
  };

CDashboard g_dash;

#endif
//+------------------------------------------------------------------+
