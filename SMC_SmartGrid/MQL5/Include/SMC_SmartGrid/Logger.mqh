//+------------------------------------------------------------------+
//| Logger.mqh - Logging Engine: diario, CSV de decisoes e cestas    |
//+------------------------------------------------------------------+
#ifndef SSG_LOGGER_MQH
#define SSG_LOGGER_MQH
#include "TimeEngine.mqh"

class CLogger
  {
private:
   string            m_sym;
   bool              m_csv;
   int               m_hDecision;
   int               m_hTrades;
   int               m_hEvents;
   int               m_hSignals;
   int               m_month;
   string            m_keys[];          // controle de repeticao
   datetime          m_keyTime[];
   int               m_blocks[BLOCK_COUNT];
   int               m_evals;

   bool              m_tester;

   //--- no tester grava em Common\Files\SSG\tester e recomeca a cada teste
   int               OpenAppend(const string name,const string header)
     {
      int flags=FILE_WRITE|FILE_TXT|FILE_ANSI|FILE_SHARE_READ;
      if(m_tester) flags|=FILE_COMMON; else flags|=FILE_READ;
      int h=FileOpen(name,flags,0,CP_UTF8);
      if(h==INVALID_HANDLE) { Print("SSG: falha ao abrir ",name," erro ",GetLastError()); return INVALID_HANDLE; }
      if(FileSize(h)==0) FileWriteString(h,header+"\r\n");
      FileSeek(h,0,SEEK_END);
      return h;
     }
   void              CloseFiles()
     {
      if(m_hDecision!=INVALID_HANDLE) FileClose(m_hDecision);
      if(m_hTrades!=INVALID_HANDLE)   FileClose(m_hTrades);
      if(m_hEvents!=INVALID_HANDLE)   FileClose(m_hEvents);
      if(m_hSignals!=INVALID_HANDLE)  FileClose(m_hSignals);
      m_hSignals=INVALID_HANDLE;
      m_hDecision=INVALID_HANDLE; m_hTrades=INVALID_HANDLE; m_hEvents=INVALID_HANDLE;
     }
   //--- arquivos mensais, para nao crescerem sem limite
   void              Rotate(const datetime now)
     {
      if(!m_csv) return;
      MqlDateTime s;
      TimeToStruct(now,s);
      int key=(m_tester ? 1 : s.year*100+s.mon);
      if(key==m_month && m_hTrades!=INVALID_HANDLE) return;
      CloseFiles();
      m_month=key;
      string base="SSG\\"+m_sym+"_"+IntegerToString(InpMagicNumber)+"_"+IntegerToString(key);
      if(m_tester) base="SSG\\tester\\"+m_sym+"_"+IntegerToString(InpMagicNumber);
      m_hDecision=OpenAppend(base+"_decisoes.csv","data;simbolo;timeframe;estrategia;regime;direcao;score;c_tendencia;c_estrutura;c_fvg;c_ob;c_sweep;c_candle;c_regime;c_volume;c_pd;spread_pts;atr;adx;lote;risco;codigo;detalhe");
      m_hTrades  =OpenAppend(base+"_cestas.csv",CestaHeader());
      m_hEvents  =OpenAppend(base+"_eventos.csv","data;simbolo;nivel;evento;detalhe");
      if(InpSignalLog) m_hSignals=OpenAppend(base+"_sinais.csv",SignalHeader());
     }
   int               m_sigDay[SSG_STRATEGIES+1][3];     // hoje: identificados, aprovados, recusados
   int               m_sigWhy[BLOCK_COUNT];              // hoje: motivos de recusa de sinais identificados
   datetime          m_sigDate;

public:
                     CLogger():m_sym(""),m_csv(false),m_hDecision(INVALID_HANDLE),m_hTrades(INVALID_HANDLE),m_hEvents(INVALID_HANDLE),m_hSignals(INVALID_HANDLE),m_sigDate(0),m_month(0),m_evals(0),m_tester(false)
     { for(int i=0;i<BLOCK_COUNT;i++) m_blocks[i]=0; ClearDay(); }

   void              Init(const string sym)
     {
      m_sym=sym;
      m_tester=(MQLInfoInteger(MQL_TESTER)!=0);
      m_csv=(InpEnableCSVLogs && MQLInfoInteger(MQL_OPTIMIZATION)==0);
     }
   void              Shutdown() { CloseFiles(); }
   bool              Csv() const { return m_csv; }
   void              Flush()
     {
      if(m_hDecision!=INVALID_HANDLE) FileFlush(m_hDecision);
      if(m_hTrades!=INVALID_HANDLE)   FileFlush(m_hTrades);
      if(m_hEvents!=INVALID_HANDLE)   FileFlush(m_hEvents);
      if(m_hSignals!=INVALID_HANDLE)  FileFlush(m_hSignals);
     }
   void              ClearDay()
     {
      for(int i=0;i<=SSG_STRATEGIES;i++) { m_sigDay[i][0]=0; m_sigDay[i][1]=0; m_sigDay[i][2]=0; }
      for(int i=0;i<BLOCK_COUNT;i++) m_sigWhy[i]=0;
     }
   //--- diagnostico: um registro por sinal identificado, com o destino dele. Sai em SSG\\<ativo>_..._sinais.csv
   string            SignalHeader() const
     { return "data;simbolo;versao;preset;sinal;motor;aprovacao_do_motor;direcao;situacao;codigo;motivo;tf_entrada;tf_confirmacao;tf_contexto;tf_gatilho;nota;nota_minima;preco;stop;distancia_stop;distancia_stop_atr;spread_pts;spread_pct_do_stop;lote;niveis;risco;risco_pct;bloqueio_do_plano;zona;zona_topo;zona_base;zona_inicio;estrutura_externa;estrutura_interna;estrutura_confirmacao;tendencia_contexto;regime;detalhe"; }
   void              Signal(const int strat,const int code,const string line)
     {
      datetime d=TimeCurrent()-TimeCurrent()%86400;
      if(d!=m_sigDate) { m_sigDate=d; ClearDay(); }
      if(strat>0 && strat<=SSG_STRATEGIES)
        {
         m_sigDay[strat][0]++;
         m_sigDay[strat][code==BLOCK_NONE ? 1 : 2]++;
         if(code>=0 && code<BLOCK_COUNT) m_sigWhy[code]++;
        }
      if(!m_csv || !InpSignalLog) return;
      Rotate(TimeCurrent());
      if(m_hSignals!=INVALID_HANDLE) FileWriteString(m_hSignals,line+"\r\n");
     }
   int               SignalDay(const int strat,const int what) const
     {
      if(m_sigDate!=TimeCurrent()-TimeCurrent()%86400) return 0;
      if(strat>0) return m_sigDay[strat][what];
      int n=0;
      for(int i=1;i<=SSG_STRATEGIES;i++) n+=m_sigDay[i][what];
      return n;
     }
   //--- k-esimo motivo de recusa mais comum hoje; -1 = nao ha
   int               SignalTop(const int k,int &count) const
     {
      count=0;
      if(m_sigDate!=TimeCurrent()-TimeCurrent()%86400) return -1;
      int prev=-1,prevN=1000000000;
      for(int r=0;r<=k;r++)
        {
         int best=-1;
         for(int i=1;i<BLOCK_COUNT;i++)
           {
            if(m_sigWhy[i]<=0 || m_sigWhy[i]>prevN || (m_sigWhy[i]==prevN && i<=prev)) continue;
            if(best<0 || m_sigWhy[i]>m_sigWhy[best]) best=i;
           }
         if(best<0) return -1;
         prev=best; prevN=m_sigWhy[best];
        }
      count=prevN;
      return prev;
     }
   string            CestaHeader()
     { return "abertura;fechamento;simbolo;cesta;estrategia;modo;direcao;regime;sessao;posicoes;lotes;score;risco;resultado_bruto;custos;resultado_liquido;resultado_R;max_flutuante;min_flutuante;motivo_saida"; }

   void              Event(const int level,const string name,const string detail)
     {
      if(level>(int)InpLogLevel) return;
      if(MQLInfoInteger(MQL_OPTIMIZATION)!=0) return;
      Print("SSG [",m_sym,"] ",name,": ",detail);
      if(!m_csv) return;
      Rotate(TimeCurrent());
      if(m_hEvents!=INVALID_HANDLE)
         FileWriteString(m_hEvents,TimeToString(TimeCurrent(),TIME_DATE|TIME_SECONDS)+";"+m_sym+";"+IntegerToString(level)+";"+name+";"+Clean(detail)+"\r\n");
     }
   //--- mesma chave so e registrada novamente apos o intervalo
   void              EventOnce(const string key,const int seconds,const int level,const string name,const string detail)
     {
      datetime now=TimeCurrent();
      int n=ArraySize(m_keys);
      for(int i=0;i<n;i++)
         if(m_keys[i]==key)
           {
            if(now-m_keyTime[i]<seconds) return;
            m_keyTime[i]=now;
            Event(level,name,detail);
            return;
           }
      if(n<200)
        {
         ArrayResize(m_keys,n+1,50);
         ArrayResize(m_keyTime,n+1,50);
         m_keys[n]=key;
         m_keyTime[n]=now;
        }
      Event(level,name,detail);
     }
   void              Alarm(const string name,const string detail)
     {
      Event(LOG_BASIC,name,detail);
      if(MQLInfoInteger(MQL_TESTER)!=0) return;
      if(InpEnableAlerts) Alert("SSG ",m_sym,": ",detail);
      if(InpEnablePush)   SendNotification("SSG "+m_sym+": "+detail);
     }
   string            Clean(const string s)
     {
      string r=s;
      StringReplace(r,";",",");
      StringReplace(r,"\r"," ");
      StringReplace(r,"\n"," ");
      return r;
     }
   //--- uma linha por avaliacao de candle (ou tentativa de expansao)
   void              Decision(const SSignal &s,const int regime,const double spreadPts,const double atr,const double adx,
                              const double lots,const double risk,const int code,const string detail)
     {
      if(code>=0 && code<BLOCK_COUNT) m_blocks[code]++;
      m_evals++;
      if(!m_csv) return;
      //--- no nivel basico registra apenas entradas e bloqueios com candidato real
      if(InpLogLevel==LOG_BASIC && s.strategy==STRAT_NONE) return;
      Rotate(TimeCurrent());
      if(m_hDecision==INVALID_HANDLE) return;
      string line=TimeToString(TimeCurrent(),TIME_DATE|TIME_SECONDS)+";"+m_sym+";"+EnumToString(InpEntryTimeframe)+";"+
                  StrategyToString(s.strategy)+";"+RegimeToString(regime)+";"+DirToString(s.dir)+";"+DoubleToString(s.score,1);
      for(int i=0;i<SSG_COMPONENTS;i++) line+=";"+DoubleToString(s.comp[i],1);
      line+=";"+DoubleToString(spreadPts,0)+";"+DoubleToString(atr,3)+";"+DoubleToString(adx,1)+";"+DoubleToString(lots,3)+";"+
            DoubleToString(risk,2)+";"+BlockToString(code)+";"+Clean(detail);
      FileWriteString(m_hDecision,line+"\r\n");
     }
   string            CestaLine(const SBasketResult &r)
     {
      return TimeToString(r.openTime,TIME_DATE|TIME_SECONDS)+";"+TimeToString(r.closeTime,TIME_DATE|TIME_SECONDS)+";"+m_sym+";"+
             IntegerToString(r.id)+";"+StrategyToString(r.strategy)+";"+BasketModeToString(r.mode)+";"+DirToString(r.dir)+";"+
             RegimeToString(r.regime)+";"+IntegerToString(r.session)+";"+IntegerToString(r.positions)+";"+DoubleToString(r.lots,3)+";"+
             DoubleToString(r.score,1)+";"+DoubleToString(r.risk,2)+";"+DoubleToString(r.gross,2)+";"+DoubleToString(r.costs,2)+";"+
             DoubleToString(r.net,2)+";"+DoubleToString(r.r,3)+";"+DoubleToString(r.maxFloatProfit,2)+";"+DoubleToString(r.maxFloatLoss,2)+";"+Clean(r.reason);
     }
   void              Basket(const SBasketResult &r)
     {
      if(!m_csv) return;
      Rotate(TimeCurrent());
      if(m_hTrades==INVALID_HANDLE) return;
      FileWriteString(m_hTrades,CestaLine(r)+"\r\n");
      FileFlush(m_hTrades);
     }
   int               BlockCount(const int code) const { return (code>=0 && code<BLOCK_COUNT) ? m_blocks[code] : 0; }
   int               Evaluations() const              { return m_evals; }
   //--- diagnostico: quais filtros mais bloqueiam
   string            BlockSummary(const int top)
     {
      bool used[BLOCK_COUNT];
      for(int i=0;i<BLOCK_COUNT;i++) used[i]=false;
      string out="";
      for(int k=0;k<top;k++)
        {
         int best=-1;
         for(int i=1;i<BLOCK_COUNT;i++)
            if(!used[i] && m_blocks[i]>0 && (best<0 || m_blocks[i]>m_blocks[best])) best=i;
         if(best<0) break;
         used[best]=true;
         if(out!="") out+=" | ";
         out+=BlockToString(best)+"="+IntegerToString(m_blocks[best]);
        }
      return out;
     }
  };

CLogger g_log;

#endif
//+------------------------------------------------------------------+
