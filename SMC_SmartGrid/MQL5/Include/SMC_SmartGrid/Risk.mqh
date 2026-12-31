//+------------------------------------------------------------------+
//| Risk.mqh - Dynamic Risk Engine + Capital Growth Engine           |
//|                                                                  |
//| O estado de risco da CONTA fica em variaveis globais do terminal |
//| e e compartilhado por todos os graficos do EA. Cada cesta        |
//| publica seu risco; ninguem assume ter todo o patrimonio para si. |
//+------------------------------------------------------------------+
#ifndef SSG_RISK_MQH
#define SSG_RISK_MQH
#include "StateStore.mqh"

#define LOCK_DAILY      1
#define LOCK_WEEKLY     2
#define LOCK_DRAWDOWN   4
#define LOCK_EMERGENCY  8
#define LOCK_DAYPROFIT  16
#define LOCK_SESPROFIT  32         // lucro protegido por sessao: separada da diaria, cada uma com o seu vencimento
#define SSG_RESERVE_SECONDS 600.0  // risco publicado sem posicao visivel: so depois disso e orfao
#define SSG_LOCK_SECONDS 60.0      // trava entre graficos sem renovacao: dono travou

//--- um registro do historico, lido inteiro ou nao lido (V1.49)
struct SDeal
  {
   ulong             ticket;
   long              type;
   long              entry;
   datetime          time;
   double            profit;
   double            costs;             // swap + comissao + taxa
   double            volume;
  };
bool ReadDeal(const int i,SDeal &d)
  {
   d.ticket=HistoryDealGetTicket(i);
   if(d.ticket==0) return false;
   double swap=0.0,comm=0.0,fee=0.0;
   long tm=0;
   if(!HistoryDealGetInteger(d.ticket,DEAL_TYPE,d.type) || !HistoryDealGetInteger(d.ticket,DEAL_ENTRY,d.entry) || !HistoryDealGetInteger(d.ticket,DEAL_TIME,tm)) return false;
   if(!HistoryDealGetDouble(d.ticket,DEAL_PROFIT,d.profit) || !HistoryDealGetDouble(d.ticket,DEAL_VOLUME,d.volume)) return false;
   if(!HistoryDealGetDouble(d.ticket,DEAL_SWAP,swap) || !HistoryDealGetDouble(d.ticket,DEAL_COMMISSION,comm) || !HistoryDealGetDouble(d.ticket,DEAL_FEE,fee)) return false;
   d.time=(datetime)tm;
   d.costs=swap+comm+fee;
   return true;
  }

class CRiskEngine
  {
private:
   string            m_pre;             // prefixo das variaveis globais
   string            m_riskVar;
   string            m_riskTick;
   string            m_uncVar;          // ordem deste grafico enviada e ainda sem confirmacao
   string            m_askRest;                      // graficos parados a espera do segundo DESTRAVAR
   datetime          m_askTime;
   double            m_start;           // relogio da trava quando este grafico iniciou
   double            m_token;
   double            m_lock;            // valor com que esta instancia tomou a trava
   int               m_gridAtrHandle;
   double            m_gridAtr;

   int               m_locks;
   int               m_pendAdd;         // trava pedida e ainda nao gravada para os outros graficos
   bool              m_lockSeen;        // a trava compartilhada ja foi lida alguma vez
   bool              m_lockUnread;      // existe trava, mas o valor atual nao e conhecido: sem entradas
   double            m_dayEq,m_weekEq,m_peak,m_dayPeak,m_initial,m_maxDD;
   //--- protecao do lucro por sessao: patrimonio e pico da sessao, hora em que ela comecou (UTC) e dia do servidor
   double            m_sesEq,m_sesPeak,m_sesKey,m_sesDay;
   int               m_sesSt;           // -1 ilegivel, 0 nao existe, 1 troca de sessao pela metade, 2 valida
   bool              m_turnReady;       // dia e semana conferidos: sem eles nao abre operacao
   bool              m_sesReady;        // referencia conferida: sem ela nao abre operacao
   double            m_sesLost;         // pico visto e ainda nao gravado
   datetime          m_day,m_week;
   datetime          m_lastSync;
   int               m_lossSeq;
   datetime          m_pauseUntil;
   bool              m_changed;         // travas mudaram (pede persistencia)
   string            m_lockReason;
   double            m_refBal;          // saldo ja conciliado com o historico
   datetime          m_balSince;
   bool              m_cashBlind;                    // o saldo mudou e o historico nao se le: nao da para saber se foi saque, deposito ou resultado
   bool              m_dealNew;                      // chegou aviso de negocio ainda nao conferido
   ulong             m_told[];                       // registros avisados pelo MT5 e ainda nao publicados para os outros graficos
   datetime          m_dealAt,m_lastLook;
   bool              m_gap;                          // historico legivel, mas falta registro que explique o saldo
   double            m_cashId,m_cashT,m_cashBal;     // ponto conferido que acompanha as referencias, para o arquivo de estado
   double            m_win,m_kbal,m_kold,m_csum;
   double            m_x[];                          // diferencas aceitas pelo usuario cujo registro ainda nao apareceu, uma a uma
   bool              m_accept;                       // o usuario aceitou a diferenca
   string            m_space;                        // conta e servidor em que o robo iniciou
   string            m_server;
   string            m_histMark;                     // historico na hora da ultima releitura antes de abrir
   long              m_login;

   double            GV(const string n,const double def) const
     { double v=0.0; if(GlobalVariableGet(m_pre+n,v)) return v; return def; }
   bool              SV(const string n,const double v) const
     {
      if(GlobalVariableSet(m_pre+n,v)!=0) return true;
      Print("SSG: falha ao gravar variável global ",m_pre+n);
      return false;
     }
   //--- nao existir e nao conseguir ler sao coisas diferentes: a segunda nunca pode parecer sessao nova
   void              ReadSession()
     {
      string n[5]={"SP_OK","SP_EQ","SP_PEAK","SP_KEY","SP_DAY"};
      double v[5];
      int have=0;
      m_sesSt=0;
      for(int i=0;i<5;i++)
        {
         v[i]=0.0;
         if(GlobalVariableGet(m_pre+n[i],v[i])) { have++; continue; }
         if(GlobalVariableCheck(m_pre+n[i])) { m_sesSt=-1; return; }
        }
      if(have<5) return;
      m_sesEq=v[1]; m_sesPeak=v[2]; m_sesKey=v[3]; m_sesDay=v[4];
      if(m_sesEq>0.0) m_sesSt=(v[0]==1.0 ? 2 : 1);
     }
   //--- pico: so sobe, mesmo com dois graficos gravando ao mesmo tempo
   bool              Raise(const string n,const double v) const
     {
      double cur=0.0;
      for(int i=0;i<20;i++)
        {
         if(!GlobalVariableGet(m_pre+n,cur)) return GlobalVariableCheck(m_pre+n) ? false : SV(n,v);
         if(cur>=v || GlobalVariableSetOnCondition(m_pre+n,v,cur)) return true;
        }
      return false;
     }
   bool              Readable(const string n) const { double v=0.0; return GlobalVariableGet(m_pre+n,v) || !GlobalVariableCheck(m_pre+n); }
   //--- dia ou semana nova: com a vez na mao, grava a referencia, solta as travas do periodo e so entao grava a data.
   //--- Qualquer falha deixa a data antiga: as travas ficam ou a virada e refeita. Ate dar certo ninguem abre operacao
   bool              PeriodTurn(const datetime now,const datetime start,const double eq,const bool week)
     {
      if(start<=(week ? m_week : m_day)) return true;
      string n=(week ? "WEEK" : "DAY");
      if(!g_time.Plausible(now) || !Lock()) return false;
      ReadShared();                                    // outro grafico pode ter acabado de virar
      bool ok=Readable(n) && !m_lockUnread,had=false;
      if(ok && start>(week ? m_week : m_day))
        {
         int clear=(week ? LOCK_WEEKLY : LOCK_DAILY|LOCK_DAYPROFIT|LOCK_SESPROFIT);
         if(week && InpTesterResetDDWeekly && MQLInfoInteger(MQL_TESTER)!=0 && (m_locks & LOCK_DRAWDOWN)!=0) clear|=LOCK_DRAWDOWN;
         had=((m_locks & clear)!=0);
         ok=SV(n+"EQ",eq) && (week || SV("DAYPEAK",eq));
         if(ok && (clear & LOCK_DRAWDOWN)!=0) { ok=SV("PEAK",eq); m_peak=eq; }
         if(ok) GlobalVariablesFlush();
         if(ok && had) ok=ChangeLocks(0,clear);
         ok=ok && SV(n,(double)(long)start);
         if(ok) { if(week) { m_week=start; m_weekEq=eq; } else { m_day=start; m_dayEq=eq; m_dayPeak=eq; } }
         m_changed=true;
        }
      Unlock();
      if(ok && had) g_log.Event(LOG_BASIC,"TRAVA",week ? "trava semanal liberada: nova semana" : "trava diária liberada: novo dia");
      return ok;
     }
   //--- comecou outra sessao (ou outro dia)? Grava tudo com a vez na mao e so por ultimo solta a trava de lucro da sessao.
   //--- Se cair no meio, SP_OK=0 faz refazer. Sem referencia anterior conferida, a trava nao e solta: espera a proxima virada
   void              SessionTurn(const datetime now,const datetime day,const double eq)
     {
      double start=(double)(long)g_time.SessionStart(now),d=(double)(long)day;
      if(m_sesSt==2 && d<=m_sesDay && start<=m_sesKey)
        {
         m_sesReady=true;
         double top=MathMax(eq,m_sesLost);
         if(top>m_sesPeak) { if(Raise("SP_PEAK",top)) m_sesLost=0.0; else { m_sesLost=top; m_sesReady=false; } m_sesPeak=top; }     // pico nao gravado: nao abre
         return;
        }
      m_sesReady=false;
      if(m_sesSt<0 || !g_time.Plausible(now) || !Lock()) return;
      ReadShared();                                    // outro grafico pode ter acabado de virar
      bool ok=(m_sesSt>=0),had=false;
      if(ok && !(m_sesSt==2 && d<=m_sesDay && start<=m_sesKey))
        {
         bool known=(m_sesSt>0);
         bool done=(m_sesSt==1 && d<=m_sesDay && start<=m_sesKey);     // caiu depois de gravar a referencia: aproveita, nao mede de novo
         if(known && !done) ok=SV("SP_OK",0.0);
         ok=ok && (done || (SV("SP_EQ",eq) && SV("SP_PEAK",eq) && SV("SP_DAY",known ? MathMax(d,m_sesDay) : d) && SV("SP_KEY",known ? MathMax(start,m_sesKey) : start)));
         if(ok) GlobalVariablesFlush();
         had=(ok && known && (m_locks & LOCK_SESPROFIT)!=0);
         if(had) ok=ChangeLocks(0,LOCK_SESPROFIT);
         ok=ok && SV("SP_OK",1.0);
         m_sesLost=0.0;
         ReadSession();
         ok=ok && m_sesSt==2;
         m_changed=true;
        }
      Unlock();
      if(ok && had) { GlobalVariablesFlush(); g_log.Event(LOG_BASIC,"TRAVA","proteção do lucro liberada: "+g_time.SessionName(now)); }
      m_sesReady=ok;
     }
   void              ReadShared()
     {
      ReadLock();
      m_dayEq=GV("DAYEQ",0.0); m_weekEq=GV("WEEKEQ",0.0); m_peak=GV("PEAK",0.0); m_dayPeak=GV("DAYPEAK",0.0);
      ReadSession();
      m_day=(datetime)(long)GV("DAY",0.0); m_week=(datetime)(long)GV("WEEK",0.0);
      m_lossSeq=(int)GV("LOSSSEQ",0.0); m_pauseUntil=(datetime)(long)GV("PAUSE",0.0);
      m_initial=GV("INITIAL",0.0); m_maxDD=GV("MAXDD",0.0);
      m_cashId=GV("CASHID",0.0); m_cashT=GV("CASHT",0.0); m_cashBal=GV("CASHBAL",-1.0);
      m_win=GV("WIN",0.0); m_kbal=GV("KBAL",0.0); m_kold=GV("KOLD",0.0); m_csum=GV("CSUM",0.0);
      ReadExc(m_x,m_kbal,m_kold);
     }
   static string     XN(const int i) { return "X"+IntegerToString(i); }
   void              ReadExc(double &x[],const double kbal,const double kold) const
     {
      bool has=GlobalVariableCheck(m_pre+XN(0));
      for(int i=0;i<SSG_EXC;i++) x[i]=(has ? GV(XN(i),0.0) : 0.0);
      if(!has && MathAbs(kbal-kold)>=0.02) x[0]=kbal-kold;            // estado ate a V1.61: guardava uma so
     }
   static double     SumExc(const double &x[]) { double s=0.0; for(int i=0;i<SSG_EXC;i++) s+=x[i]; return s; }
   //--- a diferenca some quando o registro aparece: acha quais aceitas somam exatamente o que mudou (a menor combinacao)
   static bool       Settle(double &x[],const double d)
     {
      int best=0,bn=SSG_EXC+1;
      for(int k=1;k<(1<<SSG_EXC);k++)
        {
         double s=0.0;
         int n=0;
         bool ok=true;
         for(int i=0;i<SSG_EXC;i++)
            if((k&(1<<i))!=0) { if(x[i]==0.0) ok=false; s+=x[i]; n++; }
         if(ok && n<bn && MathAbs(s+d)<0.02) { best=k; bn=n; }
        }
      if(best==0) return false;
      int w=0;                                       // tira as que voltaram e mantem a ordem de chegada
      for(int i=0;i<SSG_EXC;i++) if((best&(1<<i))==0) { double v=x[i]; x[i]=0.0; x[w]=v; if(v!=0.0) w++; }
      for(int i=w;i<SSG_EXC;i++) x[i]=0.0;
      return true;
     }
   static void       AddExc(double &x[],const double d)
     {
      int f=-1;
      for(int i=0;i<SSG_EXC && f<0;i++) if(x[i]==0.0) f=i;
      if(f<0)                                         // cheio: junta as duas mais antigas. Se voltarem separadas, veta e pede DESTRAVAR
        {
         x[0]+=x[1];
         for(int i=1;i<SSG_EXC-1;i++) x[i]=x[i+1];
         f=SSG_EXC-1;
        }
      x[f]=d;
     }
   //--- falha de leitura nunca vira "sem trava": guarda o ultimo valor conhecido e bloqueia entradas
   void              ReadLock()
     {
      double v=0.0;
      if(GlobalVariableGet(m_pre+"LOCK",v)) { m_locks=((int)v)|m_pendAdd; m_lockSeen=true; m_lockUnread=false; return; }
      m_lockUnread=(m_lockSeen || GlobalVariableCheck(m_pre+"LOCK"));
      m_locks|=m_pendAdd;
     }
   //--- muda so os bits pedidos, com troca atomica: a trava gravada por outro grafico
   //--- no mesmo segundo nao se perde. m_locks sai com o valor compartilhado.
   //--- Nunca grava por cima de valor que nao leu. Se nao conseguir, retorna false:
   //--- a trava pedida vale neste grafico, entradas ficam bloqueadas e Reconcile tenta de novo.
   bool              ChangeLocks(const int add,const int clear)
     {
      string n=m_pre+"LOCK";
      m_pendAdd|=add;                                // o que se quer liberar so sai da pendencia depois de gravado
      double cur=0.0;
      if(!GlobalVariableGet(n,cur) && !GlobalVariableCheck(n))
        {
         if(m_lockSeen) return LockFailed();         // ja existiu: sumiu ou esta fora do ar; nao recriar com copia antiga
         bool mine=false;
         if(m_lock==0.0) { mine=Lock(); if(!mine) return LockFailed(); }     // criacao: um grafico de cada vez
         if(!GlobalVariableGet(n,cur) && !GlobalVariableCheck(n)) SV("LOCK",m_locks);
         if(mine) Unlock();
        }
      for(int i=0;i<100;i++)
        {
         if(!GlobalVariableGet(n,cur)) break;
         int next=((((int)cur)|m_pendAdd) & ~clear) | add;
         if(GlobalVariableSetOnCondition(n,(double)next,cur)) { m_locks=next; m_pendAdd=0; m_lockSeen=true; m_lockUnread=false; return true; }
        }
      return LockFailed();
     }
   bool              LockFailed()
     {
      m_locks|=m_pendAdd;
      m_lockUnread=true;
      return false;
     }
   void              Reconcile() { if(m_pendAdd!=0 || m_lockUnread) ChangeLocks(m_pendAdd,0); }
   void              SetLock(const int bit,const string name,const string why)
     {
      if((m_locks & bit)!=0) return;
      ChangeLocks(bit,0);
      GlobalVariablesFlush();
      m_changed=true;
      m_lockReason=why;
      g_log.Alarm(name,why);
     }
   //--- depositos e saques nao sao lucro nem prejuizo: as referencias sao escaladas
   //--- na mesma proporcao, preservando as porcentagens de perda e drawdown.
   //--- V1.53: a conta nao depende da ordem em que os registros aparecem. Numa janela de 1 a 2 dias (WIN),
   //--- KBAL = saldo - soma de todos os registros, que nao muda enquanto o historico estiver completo, e
   //--- CSUM = depositos e saques ja ajustados. Registro atrasado entra na soma quando aparecer, uma vez so.
   //--- Retorna false enquanto o historico nao explica o saldo: sem entradas e sem travas falsas.
   double            Balance() const { return AccountInfoDouble(ACCOUNT_BALANCE)+AccountInfoDouble(ACCOUNT_CREDIT); }
   bool              SyncBalance(const datetime now)
     {
      double bal=Balance();
      bool same=(m_refBal>=0.0 && MathAbs(bal-m_refBal)<0.005);
      //--- saldo igual nao prova que nada aconteceu: um deposito pode cobrir exatamente uma perda (V1.51).
      //--- Confere o historico a cada aviso de negocio, por 10 s depois dele (o registro pode atrasar) e a cada minuto
      bool look=(m_dealNew || (now!=m_lastLook && (now-m_dealAt<=10 || now-m_lastLook>=60)));
      bool dirty=SharedDirty();                       // aviso ou ajuste pela metade deixado por qualquer grafico
      if(same && !look && !m_cashBlind && !dirty) { m_balSince=0; return true; }
      bool must=(!same || m_dealNew || m_cashBlind || dirty);
      if(m_balSince==0 && must) m_balSince=now;
      if(!PublishDeals() || !Lock()) { if(must) m_cashBlind=true; return !must; }
      m_gap=false;
      bool ok=RedoFlow();
      if(ok)
        {
         ReadShared();
         bal=Balance();                                // lido ja com a vez: outro grafico pode ter demorado
         ok=Conciliate(bal,now);
        }
      Unlock();
      if(ok) { m_refBal=bal; m_balSince=0; m_cashBlind=false; m_gap=false; m_accept=false; m_dealNew=false; m_lastLook=now; return true; }
      if(!must && !m_gap) return true;                 // conferencia de rotina, sem nada novo: tenta de novo no proximo segundo
      if(m_balSince==0) m_balSince=now;
      m_cashBlind=true;
      if(now-m_balSince>=10)
         g_log.EventOnce("blind",300,LOG_BASIC,"HISTORICO_ILEGIVEL",m_gap ? "o saldo mudou e o histórico ainda não mostra por quê; novas entradas suspensas" : "o saldo mudou e o histórico não pode ser lido; novas entradas suspensas até conferir");
      return false;
     }
   //--- avisos do MT5: uma variavel por registro, criada numa operacao so. Nenhum grafico apaga o aviso do outro
   bool              PublishDeals()
     {
      int n=ArraySize(m_told);
      if(n==0) return true;
      while(n>0)
        {
         if(!SV("DIRTY",1.0)) return false;            // o veto comum vem antes; o aviso sozinho tambem veta (SharedDirty)
         if(!SV("N_"+IntegerToString((long)m_told[n-1]),1.0)) return false;
         n--;
         ArrayResize(m_told,n);
        }
      return true;
     }
   int               ToldDeals(ulong &id[]) const
     {
      string pre=m_pre+"N_";
      int k=0;
      ArrayResize(id,0);
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,pre)!=0) continue;
         ArrayResize(id,k+1);
         id[k]=(ulong)StringToInteger(StringSubstr(n,StringLen(pre)));
         k++;
        }
      return k;
     }
   bool              Flag(const string n) const
     {
      double v=0.0;
      if(GlobalVariableGet(m_pre+n,v)) return v!=0.0;
      return GlobalVariableCheck(m_pre+n);            // existe e nao se le: na duvida, vale
     }
   //--- qualquer aviso pendente veta, mesmo sem a marca DIRTY (falha entre as duas gravacoes, T032 do Codex)
   bool              AnyTold() const
     {
      string pre=m_pre+"N_";
      for(int i=GlobalVariablesTotal()-1;i>=0;i--) if(StringFind(GlobalVariableName(i),pre)==0) return true;
      return false;
     }
   bool              SharedDirty() const { return ArraySize(m_told)>0 || Flag("DIRTY") || Flag("J_ON") || AnyTold(); }
   bool              Conciliate(const double bal,const datetime now)
     {
      m_gap=false;
      bool first=(GV("CASHT",0.0)<=0.0);
      ulong cashId=(ulong)GV("CASHID",0.0);
      double ref=GV("CASHBAL",-1.0);                  // -1: estado de versao anterior a V1.50, sem saldo guardado
      datetime win=(datetime)(long)GV("WIN",0.0);
      double kbal=GV("KBAL",0.0),kold=GV("KOLD",0.0),csum=GV("CSUM",0.0);
      double x[];
      ArrayResize(x,SSG_EXC);
      ReadExc(x,kbal,kold);
      //--- estado de versao anterior, ou mexido por ela depois desta: monta a janela a partir do ponto conferido
      bool old=(!first && (win==0 || GV("WID",-1.0)!=(double)cashId || MathAbs(GV("WBAL",-1.0)-ref)>=0.005));
      if(first)    win=now-86400;
      else if(old) win=(datetime)(long)GV("CASHT",0.0)-120;
      //--- com diferenca aceita sem registro a janela espera ate 30 dias, para o registro atrasado ainda ser visto
      bool wait=false;
      if(!first && !old) for(int i=0;i<SSG_EXC;i++) if(x[i]!=0.0) wait=true;
      datetime next=(now-win>(wait ? 2592000 : 172800) ? now-86400 : win);
      ulong told[];
      int seen[];
      int nt=ToldDeals(told);
      ArrayResize(seen,nt);
      for(int k=0;k<nt;k++) seen[k]=0;
      if(!HistorySelect(win,now+86400)) return false;
      //--- uma leitura so, em variaveis locais: se um registro falhar, nada e aplicado
      double all=0.0,cash=0.0,all1=0.0,cash1=0.0,allOld=0.0,cashOld=0.0;
      datetime newest=(datetime)(long)GV("CASHT",0.0);
      ulong last=cashId;
      int n=HistoryDealsTotal();
      for(int i=0;i<n;i++)
        {
         SDeal d;
         if(!ReadDeal(i,d)) return false;
         for(int k=0;k<nt;k++) if(told[k]==d.ticket) seen[k]=1;
         if(d.time<win) continue;
         double v=d.profit+d.costs,c=(d.type==DEAL_TYPE_BALANCE || d.type==DEAL_TYPE_CREDIT || d.type==DEAL_TYPE_BONUS ? d.profit : 0.0);
         all+=v; cash+=c;
         if(d.time>=next) { all1+=v; cash1+=c; }
         if(d.ticket<=cashId) { allOld+=v; cashOld+=c; }
         if(d.ticket>last) last=d.ticket;
         if(d.time>newest) newest=d.time;
        }
      //--- registro avisado que ainda nao apareceu: os ausentes podem se anular e o saldo bater
      int miss=0;
      for(int k=0;k<nt;k++) if(seen[k]==0) miss++;
      if(miss>0 && !m_accept) { m_gap=true; return false; }
      if(first)    { kbal=bal-all; csum=cash; }
      else if(old) { kbal=(ref>=0.0 ? ref-allOld : bal-all); csum=cashOld; }
      if(first || old) for(int i=0;i<SSG_EXC;i++) x[i]=0.0;
      double diff=bal-all-kbal;
      if(MathAbs(diff)>=0.02)
        {
         if(!Settle(x,diff))                           // apareceu o registro de diferencas aceitas antes?
           {
            if(!m_accept) { m_gap=true; return false; }
            AddExc(x,diff);
           }
         kbal=bal-all;
        }
      kold=kbal-SumExc(x);
      double flow=cash-csum;
      if(MathAbs(flow)<0.005) flow=0.0;
      if(first || old || next!=win || flow!=0.0 || last!=cashId || MathAbs(bal-ref)>=0.005 || kbal!=GV("KBAL",0.0))
         if(!CommitFlow(flow,last,first ? now : newest,bal,next,kbal+all-all1,kold+all-all1,cash1,x)) return false;
      //--- apaga os avisos ja conferidos. O que chegou durante a conferencia fica para a proxima
      for(int k=0;k<nt;k++) GlobalVariableDel(m_pre+"N_"+IntegerToString((long)told[k]));
      if(!Flag("DIRTY")) return true;
      if(!SV("DIRTY",0.0)) return false;
      return (ToldDeals(told)==0 || SV("DIRTY",1.0));
     }
   //--- grava tudo num rascunho, marca como valido e so entao aplica. Se o robo cair no meio,
   //--- quem vier depois repete a aplicacao, que da sempre o mesmo resultado
   bool              CommitFlow(const double cash,const ulong id,const datetime tm,const double bal,const datetime win,const double kbal,const double kold,const double csum,const double &x[])
     {
      double k=1.0,eq=AccountInfoDouble(ACCOUNT_EQUITY),before=eq-cash;
      bool zero=(cash!=0.0 && (before<=0.0 || eq<=0.0));
      if(cash!=0.0 && !zero) k=eq/before;
      bool ok=SV("J_DAYEQ",zero ? eq : m_dayEq*k);
      ok=SV("J_WEEKEQ",zero ? eq : m_weekEq*k) && ok;
      ok=SV("J_PEAK",zero ? eq : m_peak*k) && ok;
      ok=SV("J_DAYPEAK",zero ? eq : m_dayPeak*k) && ok;
      if(m_sesSt<0) return false;                      // referencia da sessao ilegivel: tenta de novo
      ok=SV("J_SP_ON",m_sesSt>0 ? 1.0 : 0.0) && ok;
      if(m_sesSt>0) { ok=SV("J_SP_EQ",zero ? eq : m_sesEq*k) && ok; ok=SV("J_SP_PEAK",zero ? eq : m_sesPeak*k) && ok; }
      if(cash!=0.0) m_sesLost=0.0;
      ok=SV("J_INITIAL",zero ? eq : m_initial*k) && ok;
      ok=SV("J_CASHID",(double)id) && ok;
      ok=SV("J_CASHT",(double)(long)tm) && ok;
      ok=SV("J_CASHBAL",bal) && ok;
      ok=SV("J_WIN",(double)(long)win) && ok; ok=SV("J_KBAL",kbal) && ok; ok=SV("J_KOLD",kold) && ok;
      ok=SV("J_CSUM",csum) && ok; ok=SV("J_WID",(double)id) && ok; ok=SV("J_WBAL",bal) && ok;
      for(int i=0;i<SSG_EXC;i++) ok=SV("J_"+XN(i),x[i]) && ok;
      ok=SV("J_FLOW",cash) && ok;
      if(!ok || !SV("J_ON",1.0)) return false;
      if(cash!=0.0) GlobalVariablesFlush();
      if(!RedoFlow()) return false;
      if(cash!=0.0) ReadShared();
      return true;
     }
   bool              CopyFlow(const string n) { double v=0.0; return GlobalVariableGet(m_pre+"J_"+n,v) && SV(n,v); }
   bool              RedoFlow()
     {
      double on=0.0;
      if(!GlobalVariableGet(m_pre+"J_ON",on)) return !GlobalVariableCheck(m_pre+"J_ON");
      if(on==0.0) return true;
      bool ok=true,flow=(GV("J_FLOW",1.0)!=0.0);
      if(flow)                                         // sem deposito ou saque as referencias nao mudam
        {
         ok=CopyFlow("DAYEQ") && ok; ok=CopyFlow("WEEKEQ") && ok; ok=CopyFlow("PEAK") && ok;
         ok=CopyFlow("DAYPEAK") && ok; ok=CopyFlow("INITIAL") && ok;
         double sp=0.0;                                // rascunho ate a V1.76 nao tem
         if(GlobalVariableGet(m_pre+"J_SP_ON",sp)) { if(sp==1.0) { ok=CopyFlow("SP_EQ") && ok; ok=CopyFlow("SP_PEAK") && ok; } }
         else if(GlobalVariableCheck(m_pre+"J_SP_ON")) ok=false;
        }
      ok=CopyFlow("CASHID") && ok; ok=CopyFlow("CASHT") && ok; ok=CopyFlow("CASHBAL") && ok;
      if(GlobalVariableCheck(m_pre+"J_WIN"))          // rascunho de versao anterior nao tem a janela
        {
         ok=CopyFlow("WIN") && ok; ok=CopyFlow("KBAL") && ok; ok=CopyFlow("KOLD") && ok;
         if(GlobalVariableCheck(m_pre+"J_"+XN(0)))    // antes do WBAL: sem ele a janela e remontada
            for(int i=0;i<SSG_EXC;i++) ok=CopyFlow(XN(i)) && ok;
         ok=CopyFlow("CSUM") && ok; ok=CopyFlow("WID") && ok; ok=CopyFlow("WBAL") && ok;
        }
      if(!ok || !SV("J_ON",0.0)) return false;
      if(flow)                                         // registra aqui: vale tambem para o ajuste terminado por outro grafico
        {
         GlobalVariablesFlush();
         m_changed=true;
         g_log.Event(LOG_BASIC,"FLUXO_DE_CAIXA","depósito/saque de "+DoubleToString(GV("J_FLOW",0.0),2)+" ajustado nas referências de risco");
        }
      return true;
     }

public:
                     CRiskEngine():m_pre(""),m_riskVar(""),m_riskTick(""),m_uncVar(""),m_askRest(""),m_askTime(0),m_start(0),m_token(0),m_lock(0),m_gridAtrHandle(INVALID_HANDLE),m_gridAtr(0),m_locks(0),m_pendAdd(0),m_lockSeen(false),m_lockUnread(false),m_dayEq(0),m_weekEq(0),m_peak(0),m_dayPeak(0),
                     m_initial(0),m_maxDD(0),m_sesEq(0),m_sesPeak(0),m_sesKey(0),m_sesDay(0),m_sesSt(0),m_turnReady(false),m_sesReady(false),m_sesLost(0),m_day(0),m_week(0),m_lastSync(0),m_lossSeq(0),m_pauseUntil(0),m_changed(false),m_lockReason(""),m_refBal(-1.0),m_balSince(0),m_cashBlind(false),m_dealNew(false),m_dealAt(0),m_lastLook(0),m_gap(false),m_cashId(0),m_cashT(0),m_cashBal(-1.0),m_win(0),m_kbal(0),m_kold(0),m_csum(0),m_accept(false),m_space(""),m_server(""),m_login(0) { ArrayResize(m_x,SSG_EXC); for(int i=0;i<SSG_EXC;i++) m_x[i]=0.0; }

   bool              Init(const double token)
     {
      m_token=token;
      m_start=LockClock();
      m_space=AccountSpace();
      m_server=AccountInfoString(ACCOUNT_SERVER);
      m_login=AccountInfoInteger(ACCOUNT_LOGIN);
      m_pre=m_space;
      m_riskVar=m_pre+"RISK_"+IntegerToString(InpMagicNumber)+"_"+g_sym.Name();
      m_riskTick=m_pre+"RT_"+IntegerToString(InpMagicNumber)+"_"+g_sym.Name();
      m_uncVar=m_pre+"UNC_"+IntegerToString(InpMagicNumber)+"_"+g_sym.Name();
      m_gridAtrHandle=iATR(g_sym.Name(),InpGridATRTimeframe,InpGridATRPeriod);
      ReadShared();
      if(m_initial<=0.0) { m_initial=AccountInfoDouble(ACCOUNT_BALANCE); SV("INITIAL",m_initial); }
      return (m_gridAtrHandle!=INVALID_HANDLE);
     }
   bool              SameAccount() const { return m_space!="" && m_login==AccountInfoInteger(ACCOUNT_LOGIN) && m_server==AccountInfoString(ACCOUNT_SERVER); }
   //--- estado de versao ate a V1.61, sem servidor no nome -------------
   bool              HasOld() const { return !GlobalVariableCheck(m_pre+"MIG") && (GlobalVariableCheck(OldSpace()+"PEAK") || GlobalVariableCheck(OldSpace()+"INITIAL")); }
   string            Server() const { return m_server; }
   //--- o estado antigo e desta conta? O negocio de numero id tem de existir ate a hora tm E o saldo guardado,
   //--- somado a tudo o que veio depois dele, tem de dar o saldo de agora. Numero igual em outro servidor nao basta
   static bool       DealHere(const double id,const double tm,const double bal)
     {
      if(id<=0.0 || tm<=0.0 || bal<0.0 || !HistorySelect((datetime)(long)(tm-7776000.0),TimeCurrent()+86400)) return false;
      int n=HistoryDealsTotal();
      bool has=false;
      double later=0.0;
      for(int i=0;i<n;i++)
        {
         SDeal d;
         if(!ReadDeal(i,d)) return false;
         if((double)d.ticket==id && (double)(long)d.time<=tm+1.0) has=true;
         if((double)d.ticket>id) later+=d.profit+d.costs;
        }
      return (has && MathAbs(bal+later-AccountInfoDouble(ACCOUNT_BALANCE)-AccountInfoDouble(ACCOUNT_CREDIT))<0.02);
     }
   bool              OldIsHere() const
     {
      double id=0.0,tm=0.0,bal=-1.0;
      return GlobalVariableGet(OldSpace()+"CASHID",id) && GlobalVariableGet(OldSpace()+"CASHT",tm) && GlobalVariableGet(OldSpace()+"CASHBAL",bal) && DealHere(id,tm,bal);
     }
   //--- nome que ja tem servidor: seis letras ou numeros hexadecimais e um traco
   static bool       HasServer(const string rest)
     {
      if(StringLen(rest)<7 || StringSubstr(rest,6,1)!="_") return false;
      for(int i=0;i<6;i++) if(StringFind("0123456789ABCDEF",StringSubstr(rest,i,1))<0) return false;
      return true;
     }
   //--- MIG: ausente = ninguem respondeu; 2 = aceito, copia pela metade; 1 = pronto
   bool              Migrated() const { return GlobalVariableCheck(m_pre+"MIG") && !Halfway(); }
   bool              Halfway() const { double v=0.0; return GlobalVariableCheck(m_pre+"MIG") && !(GlobalVariableGet(m_pre+"MIG",v) && v==1.0); }
   //--- valores a espera de copia, em nomes temporarios
   int               Staged(string &name[]) const
     {
      string pre=m_pre+"TMP_";
      int k=0;
      ArrayResize(name,0);
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,pre)!=0) continue;
         ArrayResize(name,k+1);
         name[k]=StringSubstr(n,StringLen(pre));
         k++;
        }
      return k;
     }
   //--- conferencia de nome e valor, em numero inteiro: a ordem de leitura nao muda a soma
   static double     Mark(const string name,const double v)
     {
      string s=name+"="+DoubleToString(v,8);
      long h=7;
      for(int i=0;i<StringLen(s);i++) h=(h*31+StringGetCharacter(s,i))%1000000007;
      return (double)h;
     }
   bool              DropStaged()
     {
      string nm[];
      int k=Staged(nm);
      bool ok=true;
      for(int i=0;i<k;i++) if(!GlobalVariableDel(m_pre+"TMP_"+nm[i])) ok=false;
      if(GlobalVariableCheck(m_pre+"MIGN") && !GlobalVariableDel(m_pre+"MIGN")) ok=false;
      if(GlobalVariableCheck(m_pre+"MIGS") && !GlobalVariableDel(m_pre+"MIGS")) ok=false;
      return ok;
     }
   //--- copia o que foi aceito para o lugar definitivo. Pode ser repetida: da sempre no mesmo resultado
   bool              CopyStaged()
     {
      string nm[];
      double vl[];
      int k=Staged(nm);
      double want=0.0,sum=0.0,has=0.0;
      ArrayResize(vl,k);
      if(!GlobalVariableGet(m_pre+"MIGN",want) || !GlobalVariableGet(m_pre+"MIGS",sum)) return false;
      //--- so copia se esta tudo la: mesma quantidade e mesma conferencia de quando foi aceito
      for(int i=0;i<k;i++)
        {
         if(!GlobalVariableGet(m_pre+"TMP_"+nm[i],vl[i])) return false;
         has+=Mark(nm[i],vl[i]);
        }
      if((double)k!=want || has!=sum) return false;
      for(int i=0;i<k;i++) if(!SV(nm[i],vl[i])) return false;
      if(!SV("MIG",1.0)) return false;
      GlobalVariablesFlush();                        // a conclusao vai para o disco antes de apagar os temporarios
      if(!DropStaged()) g_log.Event(LOG_BASIC,"ESTADO_ANTIGO","importação pronta; sobraram variáveis temporárias sem efeito");
      GlobalVariablesFlush();
      ReadShared();
      return true;
     }
   //--- termina uma importacao aceita que parou no meio (falha de gravacao ou MT5 fechado)
   bool              FinishOld()
     {
      if(!Lock()) return false;
      bool ok=(Halfway() ? CopyStaged() : true);
      Unlock();
      return ok;
     }
   //--- fotografia das variaveis do estado antigo: nomes e valores. Falso se alguma nao pode ser lida agora
   bool              OldVars(string &name[],double &val[],string &all) const
     {
      string old=OldSpace();
      int k=0;
      all="";
      ArrayResize(name,0);
      ArrayResize(val,0);
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,old)!=0) continue;
         string r=StringSubstr(n,StringLen(old));
         if(HasServer(r) || StringFind(r,"INST_")==0 || StringFind(r,"MUTEX")==0) continue;
         double v=0.0;
         if(!GlobalVariableGet(n,v)) return false;
         ArrayResize(name,k+1);
         ArrayResize(val,k+1);
         name[k]=r;
         val[k]=v;
         k++;
         all+=r+"="+DoubleToString(v,8)+"\n";
        }
      return true;
     }
   //--- grava a fotografia no espaco com servidor, uma vez so por conta. Nao le o antigo de novo: vale o que o usuario
   //--- respondeu. Sem fotografia, so marca que ja foi decidido. O antigo fica como estava
   bool              TakeOld(const string &name[],const double &val[],const bool mine)
     {
      if(!Lock()) return false;
      bool ok=!Halfway();                              // aceita pela metade: so FinishOld() resolve
      if(ok && !Migrated())
        {
         int k=(mine ? ArraySize(name) : 0);
         ok=DropStaged();                              // resto de tentativa que falhou antes de valer
         double sum=0.0;
         for(int i=0;i<k && ok;i++) { ok=SV("TMP_"+name[i],val[i]); sum+=Mark(name[i],val[i]); }
         if(ok && k>0) ok=(SV("MIGN",k) && SV("MIGS",sum));
         //--- ate aqui nada mudou no lugar definitivo; uma unica gravacao decide
         if(ok && k>0) { GlobalVariablesFlush(); ok=(SV("MIG",2.0) && CopyStaged()); }
         else if(ok)
           {
            ok=SV("MIG",1.0);
            if(ok) { GlobalVariablesFlush(); ReadShared(); }
           }
        }
      Unlock();
      return ok;
     }
   void              Deinit() { if(m_gridAtrHandle!=INVALID_HANDLE) IndicatorRelease(m_gridAtrHandle); m_gridAtrHandle=INVALID_HANDLE; }

   //--- exclusao mutua entre graficos para conferir limite + enviar ordem.
   //--- hora e dono ficam no MESMO valor (hora*2^20 + dono): adquirir, renovar e tomar de
   //--- quem travou sao uma unica troca atomica, sem intervalo em que dois sejam donos.
   //--- segundos desde que o Windows ligou: iguais para todos os graficos e imunes a acerto de relogio
   static double     LockClock() { return (double)(long)(GetTickCount64()/1000); }
   double            LockStamp() const
     { return LockClock()*1048576.0+(double)((long)m_token%1048575+1); }
   bool              Lock()
     {
      string n=m_pre+"MUTEX";
      if(!GlobalVariableCheck(n) && !GlobalVariableTemp(n) && !GlobalVariableCheck(n)) return false;
      for(int i=0;i<20;i++)
        {
         double mine=LockStamp(),cur=0.0;
         if(GlobalVariableSetOnCondition(n,mine,0.0)) { m_lock=mine; return true; }
         if(GlobalVariableGet(n,cur) && cur!=0.0 && MathAbs(LockClock()-MathFloor(cur/1048576.0))>SSG_LOCK_SECONDS)
            if(GlobalVariableSetOnCondition(n,mine,cur)) { m_lock=mine; return true; }     // dono anterior travou
         Sleep(25);
        }
      return false;
     }
   //--- confirma a posse e renova a hora; false = outro grafico assumiu, nao enviar
   bool              RenewLock()
     {
      double mine=LockStamp();
      if(m_lock==0.0 || !GlobalVariableSetOnCondition(m_pre+"MUTEX",mine,m_lock)) return false;
      m_lock=mine;
      return true;
     }
   void              Unlock()
     {
      if(m_lock!=0.0) GlobalVariableSetOnCondition(m_pre+"MUTEX",0.0,m_lock);
      m_lock=0.0;
     }

   double            GridAtr()
     {
      double b[];
      if(CopyBuffer(m_gridAtrHandle,0,1,1,b)==1 && b[0]>0.0 && b[0]!=EMPTY_VALUE) m_gridAtr=b[0];
      return m_gridAtr;
     }

   //--- restaura travas guardadas no arquivo caso as globais tenham se perdido
   void              RestoreFrom(const CStateStore &st)
     {
      int fl=st.GetI("risk.locks",0);
      if(GlobalVariableCheck(m_pre+"LOCK")) return;
      if(fl==0 && st.GetD("risk.peak",0.0)<=0.0) return;
      SV("LOCK",fl);
      //--- outro grafico ainda mantem as referencias: as do arquivo podem ser de antes de um saque
      if(GV("PEAK",0.0)>0.0) { ReadShared(); return; }
      if(st.GetD("risk.cashbal",-1.0)>=0.0)
        { SV("CASHID",st.GetD("risk.cashid",0.0)); SV("CASHT",st.GetD("risk.casht",0.0)); SV("CASHBAL",st.GetD("risk.cashbal",-1.0)); }
      if(st.GetD("risk.win",0.0)>0.0)
        {
         SV("WIN",st.GetD("risk.win",0.0)); SV("KBAL",st.GetD("risk.kbal",0.0)); SV("KOLD",st.GetD("risk.kold",0.0)); SV("CSUM",st.GetD("risk.csum",0.0));
         if(st.Get("risk.x0","")!="") for(int i=0;i<SSG_EXC;i++) SV(XN(i),st.GetD("risk.x"+IntegerToString(i),0.0));
         SV("WID",st.GetD("risk.cashid",0.0)); SV("WBAL",st.GetD("risk.cashbal",-1.0));
        }
      SV("DAYEQ",st.GetD("risk.dayeq",0.0));   SV("WEEKEQ",st.GetD("risk.weekeq",0.0));
      SV("PEAK",st.GetD("risk.peak",0.0));     SV("DAYPEAK",st.GetD("risk.daypeak",0.0));
      if(st.GetI("risk.sp_st",0)>0)
        {
         SV("SP_EQ",st.GetD("risk.sp_eq",0.0)); SV("SP_PEAK",st.GetD("risk.sp_peak",0.0)); SV("SP_KEY",st.GetD("risk.sp_key",0.0)); SV("SP_DAY",st.GetD("risk.sp_day",0.0));
         SV("SP_OK",st.GetI("risk.sp_st",0)==2 ? 1.0 : 0.0);
        }
      SV("DAY",(double)st.GetL("risk.day",0)); SV("WEEK",(double)st.GetL("risk.week",0));
      SV("LOSSSEQ",st.GetD("risk.lossseq",0.0)); SV("PAUSE",(double)st.GetL("risk.pause",0));
      SV("INITIAL",st.GetD("risk.initial",m_initial)); SV("MAXDD",st.GetD("risk.maxdd",0.0));
      ReadShared();
      g_log.Event(LOG_BASIC,"RECOVERY","travas de risco restauradas do arquivo (código "+IntegerToString(fl)+")");
     }
   void              SaveTo(CStateStore &st) const
     {
      st.PutL("risk.locks",m_locks);   st.PutD("risk.dayeq",m_dayEq);  st.PutD("risk.weekeq",m_weekEq);
      st.PutD("risk.peak",m_peak);     st.PutD("risk.daypeak",m_dayPeak);
      st.PutL("risk.sp_st",m_sesSt); st.PutD("risk.sp_eq",m_sesEq); st.PutD("risk.sp_peak",m_sesPeak); st.PutD("risk.sp_key",m_sesKey); st.PutD("risk.sp_day",m_sesDay);
      st.PutL("risk.day",(long)m_day); st.PutL("risk.week",(long)m_week);
      st.PutL("risk.lossseq",m_lossSeq); st.PutL("risk.pause",(long)m_pauseUntil);
      st.PutD("risk.cashid",m_cashId); st.PutD("risk.casht",m_cashT); st.PutD("risk.cashbal",m_cashBal);
      st.PutD("risk.win",m_win); st.PutD("risk.kbal",m_kbal); st.PutD("risk.kold",m_kold); st.PutD("risk.csum",m_csum);
      for(int i=0;i<SSG_EXC;i++) st.PutD("risk.x"+IntegerToString(i),m_x[i]);
      st.PutD("risk.initial",m_initial); st.PutD("risk.maxdd",m_maxDD);
     }
   bool              TakeChanged() { bool c=m_changed; m_changed=false; return c; }

   //--- atualizacao por tick: referencias, travas de perda e drawdown
   void              Update()
     {
      double eq=AccountInfoDouble(ACCOUNT_EQUITY);
      if(eq<=0.0) return;
      datetime now=TimeCurrent();
      if(now!=m_lastSync) { m_lastSync=now; ReadShared(); Reconcile(); }
      if(!SyncBalance(now)) return;                  // aguarda o historico explicar o saldo
      datetime d=g_time.DayStart(now),w=g_time.WeekStart(now);
      if(m_peak<=0.0) { m_peak=eq; SV("PEAK",eq); }
      m_turnReady=PeriodTurn(now,d,eq,false);
      if(!m_turnReady) return;                       // travas seguem valendo; nova tentativa no proximo segundo
      //--- protecao do lucro por sessao. Fora de sessao (fim de semana e intervalo) nada recomeca, so na virada do dia. A perda diaria nao muda
      if(InpProfitLockScope==PROFIT_BY_SESSION) SessionTurn(now,d,eq);
      m_turnReady=PeriodTurn(now,w,eq,true);
      if(!m_turnReady) return;
      if(eq>m_peak)    { m_peak=eq; Raise("PEAK",eq); }
      if(eq>m_dayPeak) { m_dayPeak=eq; Raise("DAYPEAK",eq); }
      double dd=Drawdown();
      if(dd>m_maxDD+0.005) { m_maxDD=dd; SV("MAXDD",dd); }
      if(m_dayEq>0.0)
        {
         double day=100.0*(eq-m_dayEq)/m_dayEq;
         if(day<=-g_prof.dayLoss) SetLock(LOCK_DAILY,"BLOCK_DAILY_LOSS",StringFormat("perda diária de %.2f%% atingiu o limite de %.2f%%",-day,g_prof.dayLoss));
         double top=100.0*(m_dayPeak-m_dayEq)/m_dayEq;
         double mf=g_sym.MoneyFactor(),won=eq-m_dayEq,best=m_dayPeak-m_dayEq;
         if(InpDailyLossMoney>0.0 && won<=-InpDailyLossMoney*mf) SetLock(LOCK_DAILY,"BLOCK_DAILY_LOSS","perda diária de "+g_sym.MoneyText(-won)+" atingiu o limite de "+g_sym.MoneyText(InpDailyLossMoney*mf));
         if(InpDailyTargetMoney>0.0 && won>=InpDailyTargetMoney*mf) SetLock(LOCK_DAYPROFIT,"BLOCK_DAILY_TARGET","meta diária de "+g_sym.MoneyText(InpDailyTargetMoney*mf)+" atingida");
         if(InpDailyProtectMoney>0.0 && best>=InpDailyProtectMoney*mf && won<=best*(1.0-InpDailyProfitGiveback/100.0))
            SetLock(LOCK_DAYPROFIT,"BLOCK_DAILY_TARGET","lucro diário protegido: pico "+g_sym.MoneyText(best)+", atual "+g_sym.MoneyText(won));
         if(InpDailyProfitTarget>0.0 && day>=InpDailyProfitTarget) SetLock(LOCK_DAYPROFIT,"BLOCK_DAILY_TARGET",StringFormat("meta diária de %.2f%% atingida",InpDailyProfitTarget));
         if(InpProfitLockScope==PROFIT_BY_DAY)
           {
            if(InpDailyProfitStart>0.0 && top>=InpDailyProfitStart && day<=top*(1.0-InpDailyProfitGiveback/100.0))
               SetLock(LOCK_DAYPROFIT,"BLOCK_DAILY_TARGET",StringFormat("lucro diário protegido: pico %.2f%%, atual %.2f%%",top,day));
           }
         else if(m_sesReady && InpDailyProfitStart>0.0)
           {
            double gain=100.0*(eq-m_sesEq)/m_sesEq;
            top=100.0*(m_sesPeak-m_sesEq)/m_sesEq;
            if(top>=InpDailyProfitStart && gain<=top*(1.0-InpDailyProfitGiveback/100.0))
               SetLock(LOCK_SESPROFIT,"BLOCK_DAILY_TARGET",StringFormat("lucro da sessão protegido: pico %.2f%%, atual %.2f%%",top,gain));
           }
        }
      if(m_weekEq>0.0)
        {
         double wk=100.0*(eq-m_weekEq)/m_weekEq;
         if(wk<=-g_prof.weekLoss) SetLock(LOCK_WEEKLY,"BLOCK_WEEKLY_LOSS",StringFormat("perda semanal de %.2f%% atingiu o limite de %.2f%%",-wk,g_prof.weekLoss));
        }
      if(dd>=g_prof.maxDD) SetLock(LOCK_DRAWDOWN,"BLOCK_DRAWDOWN",StringFormat("drawdown de %.2f%% atingiu o limite de %.2f%%; exige DESTRAVAR",dd,g_prof.maxDD));
     }
   void              Emergency(const string why) { SetLock(LOCK_EMERGENCY,"EMERGENCY_STOP",why); }
   //--- reativacao manual: emergencia, drawdown e pausa por perdas.
   //--- limites diario e semanal so liberam na virada do periodo.
   //--- saldo que o historico nao explica ha mais de 10 s; so o usuario pode aceitar como resultado da conta
   //--- o MT5 avisa o numero do registro antes de ele aparecer no historico: proibe entradas em todos os graficos ate conferir
   void              MarkDeal(const ulong id)
     {
      m_dealNew=true;
      m_dealAt=TimeCurrent();
      if(id==0 || m_pre=="") return;
      int n=ArraySize(m_told);
      ArrayResize(m_told,n+1);
      m_told[n]=id;
      PublishDeals();
     }
   //--- antes de cada ordem que aumenta risco: le o historico de novo, sem depender do aviso de outro grafico.
   //--- Se nao conferir, FreshLockBlock recusa. Chamar antes de Lock()
   void              FreshCash() { m_histMark=HistoryMark(); m_dealNew=true; SyncBalance(TimeCurrent()); }
   //--- resumo do historico recente: se mudar entre a leitura e a vez de enviar, a leitura ja nao vale
   static string     HistoryMark()
     {
      datetime now=TimeCurrent();
      if(!HistorySelect(now-691200,now+86400)) return "";
      int n=HistoryDealsTotal();
      string s=IntegerToString(n)+"|"+DoubleToString(AccountInfoDouble(ACCOUNT_BALANCE),2)+"|"+DoubleToString(AccountInfoDouble(ACCOUNT_CREDIT),2);
      for(int i=0;i<n;i++)
        {
         SDeal d;
         if(!ReadDeal(i,d)) return "";
         s+="|"+IntegerToString((long)d.ticket)+","+DoubleToString(d.profit,2)+","+DoubleToString(d.costs,2)+","+IntegerToString(d.type)+","+IntegerToString(d.entry)+","+IntegerToString((long)d.time)+","+DoubleToString(d.volume,8);
        }
      return s;
     }
   bool              Reconciling() const { return m_cashBlind || SharedDirty(); }
   bool              BalanceGap() const { return m_cashBlind && m_gap && m_balSince>0 && TimeCurrent()-m_balSince>=10; }
   void              AcceptBalance() { m_accept=true; g_log.Event(LOG_BASIC,"SALDO_ACEITO","diferença de saldo sem registro aceita manualmente como resultado da conta"); }
   bool              ResetLocks(string &msg)
     {
      bool had=ManualLock();
      if(!ChangeLocks(0,LOCK_DRAWDOWN|LOCK_EMERGENCY))
        {
         msg="não foi possível liberar agora: falha ao acessar a trava compartilhada; tente de novo";
         g_log.Event(LOG_BASIC,"RESET_LOCK",msg);
         return false;
        }
      int left=m_locks;
      m_peak=AccountInfoDouble(ACCOUNT_EQUITY);
      m_lossSeq=0; m_pauseUntil=0;
      SV("PEAK",m_peak); SV("LOSSSEQ",0.0); SV("PAUSE",0.0);
      GlobalVariablesFlush();
      m_changed=true;
      msg=(left!=0 ? "travas diária/semanal permanecem até a virada do período" : (had ? "travas liberadas manualmente" : "nenhuma trava ativa"));
      //--- um RESET, uma decisao: com trava ativa libera so a trava; a ordem pendente pede outro RESET
      string pend="";
      if(PendingOrder(pend))
        {
         if(had) msg+="; "+pend+": confira as posições e use DESTRAVAR de novo para liberar";
         else
           {
            string ask="";
            int freed=ReleaseDeadPending(ask);
            if(ask!="") msg="o gráfico "+ask+" parou sem fechar: confira as posições na aba Negociação e use DESTRAVAR de novo em até 60 s para liberar a ordem dele";
            else if(freed>0 && !PendingOrder(pend)) msg="ordem pendente de gráfico fechado liberada manualmente";
            else msg+="; "+pend+", ainda em conferência";
           }
        }
      GlobalVariablesFlush();
      g_log.Event(LOG_BASIC,"RESET_LOCK",msg);
      return (left==0);
     }
   int               Locks() const { return m_locks; }
   bool              ManualLock() const { return ((m_locks & (LOCK_DRAWDOWN|LOCK_EMERGENCY))!=0 || m_pauseUntil>TimeCurrent()); }
   //--- le de novo as travas de todos os graficos; chamar com a trava de envio na mao
   int               FreshLockBlock(string &why)
     {
      ReadShared();
      Reconcile();
      if(Halfway()) { why="importação dos dados antigos em andamento"; return BLOCK_RECOVERY; }
      int c=LockBlock();
      if(c==BLOCK_NONE && (m_histMark=="" || HistoryMark()!=m_histMark)) { why="entrou um registro na conta durante a conferência"; c=BLOCK_DATA_UNAVAILABLE; }
      if(c==BLOCK_NONE && PendingOrder(why)) c=BLOCK_ORDER_UNCERTAIN;
      return c;
     }

   //--- ordem sem confirmacao -------------------------------------------
   //--- a marca e gravada ANTES do envio e so sai com destino conhecido. Enquanto existir,
   //--- nenhum grafico abre operacao nova. Quem envia segura a trava de envio, entao um
   //--- envio normal nunca e visto pelos outros como pendente.
   bool              MarkSend() const
     {
      if(GlobalVariableSet(m_uncVar,(double)(long)TimeCurrent())==0) return false;
      GlobalVariablesFlush();                        // sobrevive a queda de energia
      return true;
     }
   void              ClearSend() const
     {
      if(!GlobalVariableCheck(m_uncVar)) return;
      if(!GlobalVariableDel(m_uncVar)) Print("SSG: falha ao apagar a marca de ordem pendente ",m_uncVar);
      GlobalVariablesFlush();
     }
   bool              PendingOrder(string &why) const
     {
      string pre=m_pre+"UNC_";
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,pre)!=0) continue;
         double used=0.0;
         GlobalVariableGet(n,used);                   // o MT5 apaga variavel sem uso por 4 semanas: ler mantem a marca
         why="ordem sem confirmação em "+StringSubstr(n,StringLen(pre));
         return true;
        }
      return false;
     }
   //--- so diz que o grafico acabou com prova: ao fechar, ele apaga a propria hora. Falha de leitura ou hora
   //--- atrasada contam como ativo. Hora parada ha mais de 10 min (terminal travou ou caiu) nao e prova: idle=true
   //--- e a liberacao exige um segundo DESTRAVAR em ate 60 s, depois de conferir as posicoes.
   bool              InstanceGone(const string rest,bool &idle) const
     {
      idle=false;
      string n=m_pre+"INST_"+rest+"_T";
      bool listed=false;
      for(int i=GlobalVariablesTotal()-1;i>=0 && !listed;i--) listed=(GlobalVariableName(i)==n);
      if(!listed) return !GlobalVariableCheck(n);
      double beat=0.0;
      idle=(GlobalVariableGet(n,beat) && (double)(long)TimeLocal()-beat>600.0);
      return false;
     }
   //--- liberacao manual: so de grafico que nao esta mais rodando. O que esta ativo confere sozinho.
   int               ReleaseDeadPending(string &ask)
     {
      ask="";
      string asked=m_askRest;
      bool fresh=(m_askTime>0 && TimeLocal()-m_askTime<=60);
      m_askRest=""; m_askTime=0;
      string pre=m_pre+"UNC_";
      int freed=0;
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,pre)!=0) continue;
         string rest=StringSubstr(n,StringLen(pre));
         bool idle=false;
         if(!InstanceGone(rest,idle))
           {
            if(!idle) continue;
            if(!fresh || StringFind(asked,"|"+rest+"|")<0) { ask=rest; m_askRest+="|"+rest+"|"; m_askTime=TimeLocal(); continue; }
           }
         if(!GlobalVariableDel(n)) continue;
         freed++;
         g_log.Event(LOG_BASIC,"RESET_LOCK","ordem pendente de "+rest+" liberada manualmente");
        }
      return freed;
     }
   bool              CriticalLock() const { return (m_locks & (LOCK_DRAWDOWN|LOCK_EMERGENCY))!=0; }
   //--- travas que tambem encerram posicoes proprias
   bool              MustClose(string &why) const
     {
      if((m_locks & LOCK_EMERGENCY)!=0) { why="EMERGENCY_STOP"; return true; }
      if((m_locks & LOCK_DRAWDOWN)!=0)  { why="MAX_DRAWDOWN"; return true; }
      if(InpCloseOnDailyLock && (m_locks & LOCK_DAILY)!=0)     { why="DAILY_LOSS"; return true; }
      if(InpCloseOnDailyLock && (m_locks & LOCK_WEEKLY)!=0)    { why="WEEKLY_LOSS"; return true; }
      if(InpCloseOnDailyLock && (m_locks & (LOCK_DAYPROFIT|LOCK_SESPROFIT))!=0) { why="DAILY_PROFIT_LOCK"; return true; }
      why="";
      return false;
     }
   string            ProfitBack() const { return (m_locks & LOCK_DAYPROFIT)!=0 ? "na virada do dia" : "na próxima sessão ou na virada do dia"; }
   int               LockBlock() const
     {
      if((m_locks & LOCK_EMERGENCY)!=0) return BLOCK_EMERGENCY;
      if((m_locks & LOCK_DRAWDOWN)!=0)  return BLOCK_DRAWDOWN;
      if((m_locks & LOCK_WEEKLY)!=0)    return BLOCK_WEEKLY_LOSS;
      if((m_locks & LOCK_DAILY)!=0)     return BLOCK_DAILY_LOSS;
      if((m_locks & (LOCK_DAYPROFIT|LOCK_SESPROFIT))!=0) return BLOCK_DAILY_TARGET;
      if(!m_turnReady) return BLOCK_DATA_UNAVAILABLE;
      if(InpProfitLockScope==PROFIT_BY_SESSION && (!m_sesReady || m_sesSt!=2)) return BLOCK_DATA_UNAVAILABLE;     // sem a referencia da sessao nao abre
      if(m_lockUnread || m_pendAdd!=0 || m_cashBlind || SharedDirty()) return BLOCK_DATA_UNAVAILABLE;   // trava compartilhada ou historico fora do ar
      if(m_pauseUntil>TimeCurrent())    return BLOCK_CONSECUTIVE_LOSSES;
      return BLOCK_NONE;
     }
   void              OnBasketClosed(const double net)
     {
      ReadShared();
      if(net<0.0)
        {
         m_lossSeq++;
         if(InpMaxConsecutiveLosses>0 && m_lossSeq>=InpMaxConsecutiveLosses)
           {
            m_pauseUntil=TimeCurrent()+InpLossPauseMinutes*60;
            g_log.Alarm("BLOCK_CONSECUTIVE_LOSSES",StringFormat("%d cestas perdedoras seguidas; pausa de %d min",m_lossSeq,InpLossPauseMinutes));
            m_lossSeq=0;
           }
        }
      else m_lossSeq=0;
      SV("LOSSSEQ",m_lossSeq); SV("PAUSE",(double)(long)m_pauseUntil);
      m_changed=true;
     }

   //--- medidas para painel ------------------------------------------
   double            Drawdown() const
     {
      double eq=AccountInfoDouble(ACCOUNT_EQUITY);
      return (m_peak>0.0 && eq<m_peak) ? 100.0*(m_peak-eq)/m_peak : 0.0;
     }
   double            MaxDD() const       { return m_maxDD; }
   double            DayResult() const   { return m_dayEq>0.0 ? AccountInfoDouble(ACCOUNT_EQUITY)-m_dayEq : 0.0; }
   double            DayStart() const    { return m_dayEq; }

   //--- risco publicado ----------------------------------------------
   void              Publish(const double risk) const
     {
      if(risk<=0.0)
        {
         if(GlobalVariableCheck(m_riskVar)) GlobalVariableDel(m_riskVar);
         if(GlobalVariableCheck(m_riskTick)) GlobalVariableDel(m_riskTick);
         return;
        }
      GlobalVariableSet(m_riskTick,LockClock());      // antes do risco: quem le nunca ve risco novo com hora velha
      if(GlobalVariableSet(m_riskVar,risk)==0) Print("SSG: falha ao publicar risco");
     }
   //--- segundos desde a ultima publicacao, sem depender da hora do Windows.
   //--- Nunca maior que o tempo de vida deste grafico: apos reinicio, a reserva alheia ganha o prazo inteiro.
   double            RiskAge(const string riskName,const string rest) const
     {
      double t=0.0;
      double life=LockClock()-m_start;
      if(!GlobalVariableGet(m_pre+"RT_"+rest,t)) return life;      // publicado por versao anterior
      double d=LockClock()-t;
      return d<0.0 ? life : MathMin(d,life);          // d<0: o computador reiniciou depois da publicacao
     }
   static bool       HasPositions(const string sym,const long magic)
     {
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         ulong t=PositionGetTicket(i);
         if(t==0 || PositionGetString(POSITION_SYMBOL)!=sym) continue;
         long m=PositionGetInteger(POSITION_MAGIC);
         if(m>=magic && m<magic+SSG_MAGIC_SPAN) return true;
        }
      return false;
     }
   double            OpenRisk(const bool includeOwn) const
     {
      double sum=0.0;
      string pre=m_pre+"RISK_";
      int plen=StringLen(pre);
      for(int i=GlobalVariablesTotal()-1;i>=0;i--)
        {
         string n=GlobalVariableName(i);
         if(StringFind(n,pre)!=0) continue;
         double v=0.0;
         if(n==m_riskVar) { if(includeOwn && GlobalVariableGet(n,v)) sum+=v; continue; }
         string rest=StringSubstr(n,plen);
         int p=StringFind(rest,"_");
         if(p<=0) continue;
         if(!HasPositions(StringSubstr(rest,p+1),StringToInteger(StringSubstr(rest,0,p))) && RiskAge(n,rest)>SSG_RESERVE_SECONDS) continue;   // registro orfao
         if(GlobalVariableGet(n,v)) sum+=v;
        }
      return sum;
     }
   double            OpenRiskPercent() const
     { double b=SizingBase(); return b>0.0 ? 100.0*OpenRisk(true)/b : 0.0; }

   //--- Capital Growth -----------------------------------------------
   //--- base = min(saldo, patrimonio): lucro flutuante nunca aumenta o
   //--- lote, prejuizo flutuante ou realizado sempre reduz.
   double            SizingBase() const
     {
      double base=MathMin(AccountInfoDouble(ACCOUNT_BALANCE),AccountInfoDouble(ACCOUNT_EQUITY));
      if(!InpEnableCapitalGrowth && m_initial>0.0) base=MathMin(base,m_initial);
      if(InpLotMode==LOT_STEPS)
        {
         double step=InpCapitalGrowthStep*g_sym.MoneyFactor();
         if(step>0.0 && base>=step) base=MathFloor(base/step)*step;
        }
      return MathMax(base,0.0);
     }
   //--- lote sugerido pelo modo; o risco sempre pode reduzi-lo
   double            ModeLot(const int dir) const
     {
      double base=SizingBase(),mf=g_sym.MoneyFactor();
      double ref=InpLotReferenceMoney*mf;
      switch(InpLotMode)
        {
         case LOT_FIXED:   return InpFixedLot;
         case LOT_BALANCE: return ref>0.0 ? InpFixedLot*MathMin(AccountInfoDouble(ACCOUNT_BALANCE),(InpEnableCapitalGrowth ? DBL_MAX : m_initial))/ref : 0.0;
         case LOT_EQUITY:  return ref>0.0 ? InpFixedLot*base/ref : 0.0;
         case LOT_MARGIN:
           {
            double target=(InpTargetMarginMoney>0.0 ? InpTargetMarginMoney*mf : base*InpTargetMarginPercent/100.0);
            double m=g_sym.MarginPerLot(dir);
            return m>0.0 ? target/m : 0.0;
           }
         case LOT_PROFIT:
           {
            double grow=(m_initial>0.0 ? base/m_initial : 1.0);
            return InpFixedLot*MathMax(grow,0.1);
           }
         default: break;
        }
      return DBL_MAX;    // LOT_RISK e LOT_STEPS: somente o risco limita
     }

   //--- custos por lote (ida e volta) alem do spread, na moeda da conta
   double            CostPerLot(const double atr) const
     {
      double c=InpCommissionPerLot+InpSlippageATR*atr*g_sym.ValuePerPrice();
      //--- swap da virada, quando a entrada ocorre nas 4 h anteriores
      int m=g_time.MinutesFromRollover(TimeCurrent());
      if(m<0 && m>-240 && SymbolInfoInteger(g_sym.Name(),SYMBOL_SWAP_MODE)==SYMBOL_SWAP_MODE_POINTS)
        {
         double sw=MathMin(SymbolInfoDouble(g_sym.Name(),SYMBOL_SWAP_LONG),SymbolInfoDouble(g_sym.Name(),SYMBOL_SWAP_SHORT));
         if(sw<0.0) c+=-sw*g_sym.Point()*g_sym.ValuePerPrice();
        }
      return c;
     }
   double            AccountNotional(const string onlySymbol) const
     {
      double sum=0.0;
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         ulong t=PositionGetTicket(i);
         if(t==0) continue;
         string s=PositionGetString(POSITION_SYMBOL);
         if(onlySymbol!="" && s!=onlySymbol) continue;
         sum+=CSymbolSpec::PositionNotional(s,PositionGetDouble(POSITION_VOLUME),PositionGetDouble(POSITION_PRICE_CURRENT));
        }
      return sum;
     }
   void              OwnTotals(int &count,double &lots) const
     {
      count=0; lots=0.0;
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         ulong t=PositionGetTicket(i);
         if(t==0) continue;
         long m=PositionGetInteger(POSITION_MAGIC);
         if(m<InpMagicNumber || m>=InpMagicNumber+SSG_MAGIC_SPAN) continue;
         count++; lots+=PositionGetDouble(POSITION_VOLUME);
        }
     }

   //--- stop definitivo a partir do stop estrutural ------------------
   int               FinalStop(const SSignal &s,const double entry,const double atr,const double maxAtr,double &sl,string &why) const
     {
      double dist=0.0;
      double buf=InpStopBufferATR*g_iEntry.atr;
      if(s.strategy==STRAT_VIDEO)                               // o stop e o da regra, com o spread ja dentro; nao estica nem encurta
        {
         sl=g_sym.NormPrice(s.sl);
         dist=(entry-sl)*s.dir;
         if(sl<=0.0 || dist<=0.0) { why="preço já além do stop"; return BLOCK_INVALID_STOP; }
         if(dist<g_sym.StopsDistance()+g_sym.Spread()) { why="stop menor que o mínimo da corretora"; return BLOCK_INVALID_STOP; }
         return BLOCK_NONE;
        }
      switch(InpStopLossMode)
        {
         case SL_ATR:   dist=InpStopLossATRMultiplier*g_iEntry.atr; break;
         case SL_FIXED: dist=InpStopLossPoints*g_sym.Point(); break;
         case SL_MONEY:
           {
            double vpp=g_sym.ValuePerPrice()*InpFixedLot;
            dist=(vpp>0.0 ? InpStopLossMoney*g_sym.MoneyFactor()/vpp : 0.0);
            break;
           }
         case SL_ZONE:
            if(s.zoneTop>s.zoneBottom) { dist=(entry-(s.dir>0 ? s.zoneBottom : s.zoneTop))*s.dir+buf; break; }
            dist=(entry-s.sl)*s.dir+buf; break;
         default: dist=(entry-s.sl)*s.dir+buf; break;
        }
      //--- cesta de grid sempre usa a invalidacao estrutural
      if(s.strategy==STRAT_GRID) dist=(entry-s.sl)*s.dir+buf;
      if(s.strategy==STRAT_IMPULSE) dist=InpImpulseStopATR*atr;
      if(s.strategy==STRAT_SCORE)                               // suporte/resistencia de 20 candles, limitado em ATR
        {
         dist=(entry-(g_score.Stop20(s.dir)-InpScoreStopBufferATR*atr*s.dir))*s.dir;
         dist=MathMin(MathMax(dist,InpScoreMinStopATR*atr),InpScoreMaxStopATR*atr);
        }
      else if(s.strategy==STRAT_DAY) dist=InpDayStopATR*atr;
      else if(s.dir<0) dist+=g_sym.Spread();                         // venda e estopada pelo ask
      if(dist<=0.0) { why="preço já além do stop"; return BLOCK_INVALID_STOP; }
      double minD=MathMax(s.strategy==STRAT_SCORE ? 0.0 : InpMinStopATR*g_iEntry.atr,g_sym.StopsDistance()+2.0*g_sym.Spread());
      if(dist<minD) dist=minD;
      if(dist>maxAtr*atr) { why=StringFormat("stop de %.1f ATR excede o máximo de %.1f",dist/atr,maxAtr); return BLOCK_INVALID_STOP; }
      sl=g_sym.NormPrice(entry-dist*s.dir);
      if(sl<=0.0 || (entry-sl)*s.dir<=0.0) { why="stop inválido"; return BLOCK_INVALID_STOP; }
      return BLOCK_NONE;
     }
   //--- alvos do sistema de pontuacao: TP1 na maxima/minima de 50 candles, TP2 um ATR alem
   double            ScoreTarget(const SSignal &s,const double entry,const double atr) const
     {
      double d=(s.tpHint-entry)*s.dir;
      if(InpScoreTargetTP2) { d+=atr; if(d<=0.0) d=2.5*atr; }
      else if(d<=0.0) d=1.5*atr;
      d=MathMax(d,g_sym.StopsDistance()+g_sym.Spread());
      return g_sym.NormPrice(entry+d*s.dir);
     }
   //--- alvo da operacao simples/piramide
   int               FinalTarget(const SSignal &s,const double entry,const double sl,double &tp,string &why) const
     {
      double risk=MathAbs(entry-sl);
      double d=InpRiskRewardRatio*risk;
      if(InpTakeProfitMode==TP_ATR)   d=InpTakeProfitATR*g_iEntry.atr;
      if(InpTakeProfitMode==TP_FIXED) d=InpTakeProfitPoints*g_sym.Point();
      if(InpTakeProfitMode==TP_LIQUIDITY || InpTakeProfitMode==TP_STRUCTURE)
        {
         double lv=0.0;
         if(InpTakeProfitMode==TP_LIQUIDITY) lv=g_sConf.NextLiquidity(s.dir,entry,0.0);
         else lv=(s.dir>0 ? g_sConf.RangeHigh() : g_sConf.RangeLow());
         double t=(lv-entry)*s.dir;
         if(lv>0.0 && t>0.0)
           {
            if(t<InpMinRiskReward*risk) { why=StringFormat("alvo estrutural oferece apenas %.2fR",t/risk); return BLOCK_LOW_RR; }
            d=MathMin(t,5.0*risk);
           }
        }
      d=MathMax(d,g_sym.StopsDistance()+g_sym.Spread());
      tp=g_sym.NormPrice(entry+d*s.dir);
      return BLOCK_NONE;
     }

   //--- niveis da cesta entre a entrada e o stop
   int               GridLevels(const double entry,const double sl,const int dir,const int maxLevels,const double atr,SPlan &p) const
     {
      double depth=MathAbs(entry-sl);
      double floorSp=MathMax(InpGridMinSpreadMult*g_sym.Spread(),g_sym.StopsDistance());
      double tail=MathMax(0.35*atr,g_sym.StopsDistance()+2.0*g_sym.Spread());    // distancia minima do ultimo nivel ao stop
      p.price[0]=entry; p.levels=1; p.spacing=0.0;
      if(InpGridMode==GRID_OFF) return 1;
      for(int n=MathMin(maxLevels,SSG_MAX_LEVELS);n>=2;n--)
        {
         double sp=InpGridATRMultiplier*atr;
         if(InpGridMode==GRID_FIXED)      sp=InpGridFixedDistance*g_sym.Point();
         if(InpGridMode==GRID_STRUCTURAL) sp=(depth-tail)/(n-1);
         if(InpGridMode==GRID_HYBRID)     sp=MathMax(sp,(depth-tail)/(n-1));
         if(InpGridMode==GRID_STRUCTURAL && sp<0.35*atr) continue;
         sp=MathMax(sp,floorSp);
         double off=0.0,step=sp;
         double prices[SSG_MAX_LEVELS];
         prices[0]=entry;
         for(int i=1;i<n;i++)
           {
            off+=step;
            prices[i]=g_sym.NormPrice(entry-off*dir);
            if(InpGridMode==GRID_PROGRESSIVE) step*=InpGridDistanceMultiplier;
           }
         if(off+tail<=depth+g_sym.Point())
           {
            for(int i=0;i<n;i++) p.price[i]=prices[i];
            p.levels=n; p.spacing=sp;
            return n;
           }
        }
      return 1;
     }

   //--- dimensiona TODOS os niveis antes da primeira entrada ---------
   int               Size(const int dir,const double budget,const double perLevel,SPlan &p,string &why) const
     {
      double equity=AccountInfoDouble(ACCOUNT_EQUITY);
      double mpl=g_sym.MarginPerLot(dir);
      if(mpl<0.0) { why="OrderCalcMargin falhou"; return BLOCK_DATA_UNAVAILABLE; }
      double npl=g_sym.NotionalPerLot();
      int cnt=0; double own=0.0;
      OwnTotals(cnt,own);
      double symRoom=InpMaxSymbolExposure*equity-AccountNotional(g_sym.Name());
      double accRoom=InpMaxAccountExposure*equity-AccountNotional("");
      double used=AccountInfoDouble(ACCOUNT_MARGIN);
      double marginRoom=MathMin(InpMaxMarginUsagePercent/100.0*equity-used,AccountInfoDouble(ACCOUNT_MARGIN_FREE)*0.95);
      if(InpMinimumMarginLevel>0.0) marginRoom=MathMin(marginRoom,equity*100.0/InpMinimumMarginLevel-used);
      double mode=ModeLot(dir);
      int code=BLOCK_MIN_LOT_RISK;
      for(int n=p.levels;n>=1;n--)
        {
         if(cnt+n>InpMaxPositions) { code=BLOCK_MAX_POSITIONS; why="limite de posições simultâneas"; continue; }
         double w[SSG_MAX_LEVELS],loss[SSG_MAX_LEVELS];
         double sumW=0.0,sumLoss=0.0,wi=1.0;
         bool ok=true;
         for(int i=0;i<n;i++)
           {
            w[i]=wi;
            loss[i]=-g_sym.Money(dir,1.0,p.price[i],p.sl)+p.costPerLot;
            if(loss[i]<=0.0) ok=false;
            sumW+=w[i]; sumLoss+=w[i]*loss[i];
            if(InpGridLotMode==GRID_LOT_DECREASING) wi*=InpGridLotDecay;
           }
         if(!ok) { why="perda por lote inválida"; code=BLOCK_INVALID_STOP; continue; }
         double base=budget/sumLoss;
         int limiter=BLOCK_MIN_LOT_RISK;
         for(int i=0;i<n;i++) base=MathMin(base,perLevel/(w[i]*loss[i]));
         double riskLot=base;
         if(mode<base) base=mode;
         if(InpMaximumLot<base) base=InpMaximumLot;
         if(InpMaxTotalLots>0.0 && (InpMaxTotalLots-own)/sumW<base) { base=(InpMaxTotalLots-own)/sumW; limiter=BLOCK_EXPOSURE; }
         if(g_sym.VolLimit()>0.0 && g_sym.VolLimit()/sumW<base) { base=g_sym.VolLimit()/sumW; limiter=BLOCK_EXPOSURE; }
         if(npl>0.0 && symRoom/(npl*sumW)<base) { base=symRoom/(npl*sumW); limiter=BLOCK_EXPOSURE; }
         if(npl>0.0 && accRoom/(npl*sumW)<base) { base=accRoom/(npl*sumW); limiter=BLOCK_EXPOSURE; }
         if(mpl>0.0 && marginRoom/(mpl*sumW)<base) { base=marginRoom/(mpl*sumW); limiter=BLOCK_LOW_MARGIN; }
         double risk=0.0,margin=0.0;
         for(int i=0;i<n && ok;i++)
           {
            p.lots[i]=g_sym.NormLots(base*w[i]);
            if(p.lots[i]<=0.0) ok=false;
            risk+=p.lots[i]*loss[i]; margin+=p.lots[i]*mpl;
           }
         if(!ok)
           {
            code=limiter;
            double need=(perLevel>0.0 && SizingBase()>0.0) ? g_sym.VolMin()*loss[0]*SizingBase()/perLevel : 0.0;
            p.minEquity=need;
            if(limiter==BLOCK_MIN_LOT_RISK)
               why=StringFormat("lote mínimo %.3f arrisca %.2f; permitido %.2f. Patrimônio mínimo estimado: %.2f",g_sym.VolMin(),g_sym.VolMin()*loss[0],perLevel,need);
            else why=StringFormat("lote por risco %.4f reduzido para %.4f, abaixo do mínimo",riskLot,base);
            continue;
           }
         for(int i=n;i<SSG_MAX_LEVELS;i++) { p.lots[i]=0.0; p.price[i]=0.0; }
         if(n<p.levels) why=StringFormat("níveis reduzidos de %d para %d",p.levels,n);
         p.levels=n; p.risk=risk; p.margin=margin;
         p.room=MathMin(perLevel,budget-(risk-p.lots[0]*loss[0]));
         return BLOCK_NONE;
        }
      return code;
     }

   //--- custo total de ida e volta em % da distancia do stop
   double            CostPercent(const double slDist,const double costPerLot) const
     {
      double v=g_sym.ValuePerPrice();
      if(slDist<=0.0 || v<=0.0) return 100.0;
      return 100.0*(g_sym.Spread()*v+costPerLot)/(slDist*v);
     }

   //--- plano completo -----------------------------------------------
   //--- basket: divide em niveis tambem os sinais GridCapable, com o risco total da cesta
   int               BuildPlan(const SSignal &s,const double factor,SPlan &p,string &why,const bool basket=false)
     {
      p.Reset();
      why="";
      bool grid=(s.strategy==STRAT_GRID);
      double entry=g_sym.EntryPrice(s.dir);
      bool impulse=(s.strategy==STRAT_IMPULSE);
      bool score=(s.strategy==STRAT_SCORE);
      bool day=(s.strategy==STRAT_DAY);
      double atr=(grid ? GridAtr() : day ? g_day.Atr() : (SelfManaged(s.strategy) ? g_sEntry.Atr() : g_iEntry.atr));
      if(atr<=0.0) { why="ATR indisponível"; return BLOCK_DATA_UNAVAILABLE; }
      p.atr=atr;
      if(score && InpScoreMaxSpreadATR>0.0 && g_sym.Spread()>=InpScoreMaxSpreadATR*atr) { why=StringFormat("spread = %.0f%% do ATR",100.0*g_sym.Spread()/atr); return BLOCK_HIGH_SPREAD; }
      int code=FinalStop(s,entry,atr,grid ? InpGridMaxStopATR : (impulse ? MathMax(InpMaxStopATR,2.0*InpImpulseStopATR) : (score ? MathMax(InpMaxStopATR,2.0*InpScoreMaxStopATR) : (day ? 2.0*InpDayStopATR : InpMaxStopATR))),p.sl,why);
      if(code!=BLOCK_NONE) return code;
      double dist=MathAbs(entry-p.sl);
      if(InpMaxSpreadStop>0.0 && g_sym.Spread()>InpMaxSpreadStop*dist) { why=StringFormat("spread = %.0f%% do stop",100.0*g_sym.Spread()/dist); return BLOCK_HIGH_SPREAD; }
      p.costPerLot=CostPerLot(g_iEntry.atr);
      double cp=CostPercent(dist,p.costPerLot);
      if(cp>InpMaxCostPercent) { why=StringFormat("custos = %.1f%% do stop",cp); return BLOCK_COST_TOO_HIGH; }
      p.price[0]=entry; p.levels=1;
      if(grid) GridLevels(entry,p.sl,s.dir,g_prof.maxLevels,atr,p);
      else if(basket && GridCapable(s.strategy) && GridAtr()>0.0) GridLevels(entry,p.sl,s.dir,g_prof.maxLevels,GridAtr(),p);
      if(s.strategy==STRAT_VIDEO)
        {
         p.tp=g_sym.NormPrice(s.tpHint);
         if((entry-(s.legB-VR_LEVEL*(s.legB-s.legA)))*s.dir>VR_EPS) { why="preço já passou de 50%"; return BLOCK_VIDEO_RULE; }
         if((p.tp-entry)*s.dir<VR_MIN_RR*dist-VR_EPS) { why=StringFormat("alvo oferece %.2fR",(p.tp-entry)*s.dir/dist); return BLOCK_LOW_RR; }
        }
      else if(score) p.tp=ScoreTarget(s,entry,atr);
      else if(day)   p.tp=g_sym.NormPrice(entry+InpDayTargetR*dist*s.dir);
      else if(!impulse && !grid)                                // impulso nao tem alvo: sai pelo trailing
        {
         code=FinalTarget(s,entry,p.sl,p.tp,why);
         if(code!=BLOCK_NONE) return code;
        }
      double base=SizingBase();
      double room=g_prof.riskOpen/100.0*base-OpenRisk(false);
      if(room<=0.0) { why="risco aberto total no limite"; return BLOCK_OPEN_RISK; }
      double perLevel=MathMin(g_prof.riskTrade/100.0*base*factor,room);
      double budget=MathMin((p.levels>1 ? g_prof.riskBasket : g_prof.riskTrade)/100.0*base*factor,room);
      int planned=p.levels;
      code=Size(s.dir,budget,perLevel,p,why);
      //--- cesta dividida: o espacamento e o tempo do grid passam a valer
      if(code==BLOCK_NONE && !grid && planned>1) { if(p.levels>1) p.atr=GridAtr(); else p.spacing=0.0; }
      return code;
     }
  };

CRiskEngine g_risk;

#endif
//+------------------------------------------------------------------+
