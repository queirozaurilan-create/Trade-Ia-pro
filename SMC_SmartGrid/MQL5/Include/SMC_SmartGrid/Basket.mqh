//+------------------------------------------------------------------+
//| Basket.mqh - Smart Grid Engine, Trend Pyramid Engine,            |
//| Smart Exit Engine e Recovery Engine                              |
//|                                                                  |
//| Toda operacao e uma CESTA (1 posicao = cesta de 1 nivel).        |
//| Uma cesta por simbolo, uma direcao por cesta.                    |
//| O stop global nunca e afastado e vai em cada posicao.            |
//+------------------------------------------------------------------+
#ifndef SSG_BASKET_MQH
#define SSG_BASKET_MQH
#include "Analytics.mqh"

struct SBasketState
  {
   bool              active;
   bool              degraded;          // recuperada sem dados criticos
   long              id;
   int               strategy;
   int               mode;
   int               dir;
   int               regime;
   int               session;
   double            score;
   datetime          openTime;
   int               maxLevels;
   int               used;              // niveis ja consumidos (nunca volta)
   double            price[SSG_MAX_LEVELS];
   double            lots[SSG_MAX_LEVELS];
   double            spacing;
   double            atr;
   double            sl;
   double            slInitial;
   double            tp;
   double            risk;              // perda maxima planejada
   double            peakMove;          // maior avanco do preco sobre o medio
   double            maxProfit;
   double            maxLoss;
   bool              be;
   bool              trail;
   bool              runner;            // TP removido, saida pelo trailing
   int               partial;
   double            lastAddPrice;
   datetime          lastAddTime;
   double            zoneTop;
   double            zoneBottom;
   string            closing;           // motivo; vazio = operacao normal
   ulong             ids[SSG_MAX_IDS];
   int               idCount;
   //--- intencao gravada ANTES do envio da ordem
   bool              intent;
   int               intentLevel;
   datetime          intentTime;
   double            intentLots;
   string            intentComment;

   void              Reset()
     {
      active=false; degraded=false; id=0; strategy=STRAT_NONE; mode=BASKET_SINGLE; dir=0; regime=REGIME_UNKNOWN; session=0; score=0.0; openTime=0;
      maxLevels=0; used=0; spacing=0.0; atr=0.0; sl=0.0; slInitial=0.0; tp=0.0; risk=0.0; peakMove=0.0; maxProfit=0.0; maxLoss=0.0;
      be=false; trail=false; runner=false; partial=0; lastAddPrice=0.0; lastAddTime=0; zoneTop=0.0; zoneBottom=0.0; closing=""; idCount=0;
      intent=false; intentLevel=0; intentTime=0; intentLots=0.0; intentComment="";
      for(int i=0;i<SSG_MAX_LEVELS;i++) { price[i]=0.0; lots[i]=0.0; }
      for(int i=0;i<SSG_MAX_IDS;i++) ids[i]=0;
     }
  };

struct SSnapshot
  {
   int               count;
   double            volume;
   double            avg;
   double            floating;          // profit + swap
   int               dirSum;            // +n compras, -n vendas
   int               noStop;
   double            worstSL;
   ulong             tickets[SSG_MAX_IDS];
  };

class CBasketManager
  {
private:
   SBasketState      m;
   SSnapshot         sn;
   CStateStore       m_store;
   double            m_realized;        // de todos os deals da cesta
   double            m_openVol;         // volume aberto na ultima leitura integra; -1 = nunca lido
   bool              m_histDirty;
   datetime          m_blindSince;      // historico ilegivel com posicao aberta desde quando; 0 = legivel
   datetime          m_goneSince;
   datetime          m_nextTry;         // recuo apos falha de envio
   datetime          m_nextClose;
   datetime          m_nextEntry;       // cooldown
   datetime          m_dayKey;
   int               m_dayCount;
   long              m_sesKey;
   int               m_sesCount;
   bool              m_saveNeeded;
   datetime          m_lastModify;
   string            m_armKey;          // para que versao, preset, conta e servidor o usuario ligou as ordens
   datetime          m_waitFrom;        // ultima queda de conexao/reinicio (reconciliacao)

   //--- leitura das posicoes proprias ---------------------------------
   bool              Own(const long magic) const { return magic>=InpMagicNumber && magic<InpMagicNumber+SSG_MAGIC_SPAN; }
   void              Snapshot()
     {
      sn.count=0; sn.volume=0.0; sn.avg=0.0; sn.floating=0.0; sn.dirSum=0; sn.noStop=0; sn.worstSL=0.0;
      double pv=0.0;
      int total=PositionsTotal();
      for(int i=0;i<total;i++)
        {
         ulong t=PositionGetTicket(i);
         if(t==0 || PositionGetString(POSITION_SYMBOL)!=g_sym.Name() || !Own(PositionGetInteger(POSITION_MAGIC))) continue;
         if(sn.count>=SSG_MAX_IDS) break;
         double v=PositionGetDouble(POSITION_VOLUME),sl=PositionGetDouble(POSITION_SL);
         int d=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY ? 1 : -1);
         sn.tickets[sn.count]=t;
         sn.count++;
         sn.volume+=v;
         pv+=v*PositionGetDouble(POSITION_PRICE_OPEN);
         sn.floating+=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
         sn.dirSum+=d;
         if(sl<=0.0) sn.noStop++;
         else if(sn.worstSL==0.0 || (sl-sn.worstSL)*d<0.0) sn.worstSL=sl;
        }
      if(sn.volume>0.0) sn.avg=pv/sn.volume;
      SortByTime();
     }
   //--- do mais antigo para o mais novo
   void              SortByTime()
     {
      for(int i=1;i<sn.count;i++)
        {
         ulong x=sn.tickets[i];
         int j=i-1;
         while(j>=0 && sn.tickets[j]>x) { sn.tickets[j+1]=sn.tickets[j]; j--; }
         sn.tickets[j+1]=x;
        }
     }
   bool              KnownId(const ulong id) const
     { for(int i=0;i<m.idCount;i++) if(m.ids[i]==id) return true; return false; }
   void              AddId(const ulong id)
     { if(id!=0 && !KnownId(id) && m.idCount<SSG_MAX_IDS) { m.ids[m.idCount]=id; m.idCount++; } }

   //--- resultado realizado (inclui comissao de entrada) ---------------
   //--- so altera os parametros se leu todos os registros; em falha eles ficam como estavam
   bool              Realized(double &net,double &gross,double &costs,double &lotsIn,double &lotsOut)
     {
      double g=0.0,c=0.0,vi=0.0,vo=0.0;
      for(int k=0;k<m.idCount;k++)
        {
         if(!HistorySelectByPosition((long)m.ids[k])) return false;
         int n=HistoryDealsTotal();
         for(int i=0;i<n;i++)
           {
            SDeal d;
            if(!ReadDeal(i,d)) return false;
            g+=d.profit; c+=d.costs;
            if(d.entry==DEAL_ENTRY_IN) vi+=d.volume; else vo+=d.volume;
           }
        }
      net=g+c; gross=g; costs=c; lotsIn=vi; lotsOut=vo;
      return true;
     }
   double            Net() const { return m_realized+sn.floating-ExitCost(); }
   double            ExitCost() const { return InpCommissionPerLot*0.5*sn.volume; }
   double            RDist() const
     {
      double d=(sn.avg-m.slInitial)*m.dir;
      return d>0.0 ? d : 1.5*g_iEntry.atr;
     }
   //--- risco ainda possivel: perda real ate o stop + niveis nao usados
   double            CurrentRisk() const
     {
      double r=0.0,cost=g_risk.CostPerLot(m.atr>0.0 ? m.atr : g_iEntry.atr);      // mesmos custos do plano
      for(int i=0;i<sn.count;i++)
        {
         if(!PositionSelectByTicket(sn.tickets[i])) continue;
         double sl=PositionGetDouble(POSITION_SL);
         if(sl<=0.0) return MathMax(m.risk,0.0);
         r+=cost*PositionGetDouble(POSITION_VOLUME)-g_sym.Money(m.dir,PositionGetDouble(POSITION_VOLUME),PositionGetDouble(POSITION_PRICE_OPEN),sl);
        }
      if(m.mode==BASKET_GRID && CanExpand())
         for(int i=m.used;i<m.maxLevels;i++) r+=cost*m.lots[i]-g_sym.Money(m.dir,m.lots[i],m.price[i],m.sl);
      return MathMax(r,0.0);
     }
   //--- antes de soltar a trava de envio: o proximo grafico ja ve o risco da expansao
   void              PublishNow() { Snapshot(); g_risk.Publish(m.intent ? MathMax(CurrentRisk(),m.risk) : CurrentRisk()); }
   bool              CanExpand() const { return (m.active && !m.degraded && !m.be && m.closing=="" && m.used<m.maxLevels); }

   string            Comment(const int level) const
     { return SSG_TAG+"|"+IntegerToString(m.id)+"|L"+IntegerToString(level+1); }

   //--- persistencia ----------------------------------------------------
   bool              Save()
     {
      m_saveNeeded=false;
      if(MQLInfoInteger(MQL_OPTIMIZATION)!=0) return true;
      m_store.Clear();
      m_store.PutL("ver",1);
      m_store.PutL("savedAt",(long)TimeCurrent());
      m_store.PutL("active",m.active ? 1 : 0);
      if(m.active)
        {
         m_store.PutL("degraded",m.degraded ? 1 : 0);
         m_store.PutL("id",m.id);           m_store.PutL("strategy",m.strategy); m_store.PutL("mode",m.mode);   m_store.PutL("dir",m.dir);
         m_store.PutL("regime",m.regime);   m_store.PutL("session",m.session);   m_store.PutD("score",m.score); m_store.PutL("openTime",(long)m.openTime);
         m_store.PutL("maxLevels",m.maxLevels); m_store.PutL("used",m.used);
         m_store.PutD("spacing",m.spacing); m_store.PutD("atr",m.atr);           m_store.PutD("sl",m.sl);       m_store.PutD("slInitial",m.slInitial);
         m_store.PutD("tp",m.tp);           m_store.PutD("risk",m.risk);         m_store.PutD("peakMove",m.peakMove);
         m_store.PutD("maxProfit",m.maxProfit); m_store.PutD("maxLoss",m.maxLoss);
         m_store.PutL("be",m.be ? 1 : 0);   m_store.PutL("trail",m.trail ? 1 : 0); m_store.PutL("runner",m.runner ? 1 : 0); m_store.PutL("partial",m.partial);
         m_store.PutD("lastAddPrice",m.lastAddPrice); m_store.PutL("lastAddTime",(long)m.lastAddTime);
         m_store.PutD("zoneTop",m.zoneTop); m_store.PutD("zoneBottom",m.zoneBottom);
         m_store.Put("closing",m.closing);
         for(int i=0;i<SSG_MAX_LEVELS;i++)
           {
            m_store.PutD("p"+IntegerToString(i),m.price[i]);
            m_store.PutD("l"+IntegerToString(i),m.lots[i]);
           }
         m_store.PutL("idCount",m.idCount);
         for(int i=0;i<m.idCount;i++) m_store.PutL("id"+IntegerToString(i),(long)m.ids[i]);
         m_store.PutL("intent",m.intent ? 1 : 0); m_store.PutL("intentLevel",m.intentLevel); m_store.PutL("intentTime",(long)m.intentTime);
         m_store.PutD("intentLots",m.intentLots); m_store.Put("intentComment",m.intentComment);
         m_store.PutD("realized",m_realized); m_store.PutD("openVol",m_openVol);
        }
      m_store.PutL("nextEntry",(long)m_nextEntry);
      m_store.PutL("dayKey",(long)m_dayKey); m_store.PutL("dayCount",m_dayCount);
      m_store.PutL("sesKey",m_sesKey);       m_store.PutL("sesCount",m_sesCount);
      m_store.Put("srv",g_risk.Server()); m_store.PutL("paused",paused ? 1 : 0); m_store.Put("armed",armed ? m_armKey : ""); m_store.PutL("hold",hold ? 1 : 0);
      m_store.PutL("gridOn",g_gridOn ? 1 : 0); m_store.PutL("visual",visual);
      g_risk.SaveTo(m_store);
      g_stats.SaveTo(m_store);
      if(m_store.Save()) return true;
      g_log.EventOnce("save",300,LOG_BASIC,"ERRO_ESTADO","falha ao gravar o arquivo de estado, erro "+IntegerToString(GetLastError()));
      return false;
     }
   void              LoadBasket()
     {
      m.active=(m_store.GetI("active",0)==1);
      if(!m.active) return;
      m.degraded=(m_store.GetI("degraded",0)==1);
      m.id=m_store.GetL("id",0);              m.strategy=m_store.GetI("strategy",0); m.mode=m_store.GetI("mode",0); m.dir=m_store.GetI("dir",0);
      m.regime=m_store.GetI("regime",0);      m.session=m_store.GetI("session",0);   m.score=m_store.GetD("score",0.0);
      m.openTime=(datetime)m_store.GetL("openTime",0);
      m.maxLevels=MathMin(m_store.GetI("maxLevels",1),SSG_MAX_LEVELS); m.used=m_store.GetI("used",1);
      m.spacing=m_store.GetD("spacing",0.0);  m.atr=m_store.GetD("atr",0.0);         m.sl=m_store.GetD("sl",0.0);  m.slInitial=m_store.GetD("slInitial",0.0);
      m.tp=m_store.GetD("tp",0.0);            m.risk=m_store.GetD("risk",0.0);       m.peakMove=m_store.GetD("peakMove",0.0);
      m.maxProfit=m_store.GetD("maxProfit",0.0); m.maxLoss=m_store.GetD("maxLoss",0.0);
      m.be=(m_store.GetI("be",0)==1);         m.trail=(m_store.GetI("trail",0)==1);  m.runner=(m_store.GetI("runner",0)==1); m.partial=m_store.GetI("partial",0);
      m.lastAddPrice=m_store.GetD("lastAddPrice",0.0); m.lastAddTime=(datetime)m_store.GetL("lastAddTime",0);
      m.zoneTop=m_store.GetD("zoneTop",0.0);  m.zoneBottom=m_store.GetD("zoneBottom",0.0);
      m.closing=m_store.Get("closing","");
      for(int i=0;i<SSG_MAX_LEVELS;i++)
        {
         m.price[i]=m_store.GetD("p"+IntegerToString(i),0.0);
         m.lots[i]=m_store.GetD("l"+IntegerToString(i),0.0);
        }
      m.idCount=MathMin(m_store.GetI("idCount",0),SSG_MAX_IDS);
      for(int i=0;i<m.idCount;i++) m.ids[i]=(ulong)m_store.GetL("id"+IntegerToString(i),0);
      m.intent=(m_store.GetI("intent",0)==1); m.intentLevel=m_store.GetI("intentLevel",0); m.intentTime=(datetime)m_store.GetL("intentTime",0);
      m.intentLots=m_store.GetD("intentLots",0.0); m.intentComment=m_store.Get("intentComment","");
      m_realized=m_store.GetD("realized",0.0); m_openVol=m_store.GetD("openVol",-1.0);
     }

   //--- alvo da cesta em preco, a partir do preco medio atual ----------
   double            GridTarget() const
     {
      double vpp=g_sym.ValuePerPrice()*sn.volume;
      double d=InpGridBasketTargetR*RDist();
      if(InpGridTargetMode==GRID_TP_MONEY && vpp>0.0)   d=InpGridTargetMoney*g_sym.MoneyFactor()/vpp;
      if(InpGridTargetMode==GRID_TP_PERCENT && vpp>0.0) d=InpGridTargetPercent/100.0*g_risk.SizingBase()/vpp;
      if(InpGridTargetMode==GRID_TP_POINTS)             d=InpGridTargetPoints*g_sym.Point();
      if(InpGridTargetMode==GRID_TP_ATR)                d=InpGridTargetATR*m.atr;
      if(InpGridTargetMode==GRID_TP_LIQUIDITY)
        {
         double lv=g_sConf.NextLiquidity(m.dir,sn.avg,0.6*RDist());
         if(lv>0.0) d=MathMin((lv-sn.avg)*m.dir,3.0*RDist());
        }
      //--- comissao e swap ja incorridos entram no alvo
      if(vpp>0.0) d+=MathMax(-SwapAndCommission()+ExitCost(),0.0)/vpp;
      return g_sym.NormPrice(sn.avg+d*m.dir);
     }
   double            SwapAndCommission() const
     {
      double s=0.0;
      for(int i=0;i<sn.count;i++) if(PositionSelectByTicket(sn.tickets[i])) s+=PositionGetDouble(POSITION_SWAP);
      return s-InpCommissionPerLot*0.5*sn.volume;
     }

   //--- aplica SL/TP a toda a cesta; o SL so anda a favor --------------
   bool              ApplyStops(const double newSL,const double newTP)
     {
      double sl=m.sl;
      if(newSL>0.0 && (newSL-m.sl)*m.dir>0.0) sl=newSL;
      bool ok=true;
      for(int i=0;i<sn.count;i++)
        {
         if(!PositionSelectByTicket(sn.tickets[i])) continue;
         double cur=PositionGetDouble(POSITION_SL);
         double use=((cur-sl)*m.dir>0.0 && cur>0.0) ? cur : sl;     // trailing individual ja melhor
         if(!g_exec.Modify(sn.tickets[i],use,newTP)) ok=false;
        }
      if(ok)
        {
         if(MathAbs(m.sl-sl)>0.0 || MathAbs(m.tp-newTP)>0.0) m_saveNeeded=true;
         m.sl=sl; m.tp=newTP;
        }
      return ok;
     }
   bool              MoveStop(const double price,const bool force)
     {
      double p=g_sym.NormPrice(price);
      double minStep=(force ? g_sym.Point() : MathMax(0.10*g_iEntry.atr,g_sym.Point()));
      if((p-m.sl)*m.dir<minStep) return false;
      if((g_sym.ExitPrice(m.dir)-p)*m.dir<=g_sym.StopsDistance()+g_sym.FreezeDistance()) return false;
      if(!force && TimeCurrent()-m_lastModify<2) return false;
      m_lastModify=TimeCurrent();
      return ApplyStops(p,m.tp);
     }
   //--- preco de equilibrio incluindo comissao, swap e folga
   double            BreakEvenPrice() const
     {
      double vpp=g_sym.ValuePerPrice()*sn.volume;
      double cost=(vpp>0.0 ? MathMax(-SwapAndCommission()+ExitCost(),0.0)/vpp : 0.0);
      return sn.avg+(cost+InpSlippageATR*g_iEntry.atr+InpBreakEvenExtraATR*g_iEntry.atr)*m.dir;
     }

   //--- encerramento -----------------------------------------------------
   void              BeginClose(const string why)
     {
      if(m.closing!="") return;
      m.closing=why;
      g_log.Event(LOG_BASIC,"SAIDA","cesta "+IntegerToString(m.id)+": "+why+StringFormat(" (líquido %.2f)",Net()));
      Save();
      CloseRemaining();
     }
   void              CloseRemaining()
     {
      if(TimeCurrent()<m_nextClose) return;
      bool all=true;
      for(int i=0;i<sn.count;i++)
        {
         double v=0.0;
         if(!PositionSelectByTicket(sn.tickets[i])) continue;
         v=PositionGetDouble(POSITION_VOLUME);
         if(!g_exec.Close(sn.tickets[i],v)) all=false;
        }
      if(!all)
        {
         m_nextClose=TimeCurrent()+2;
         g_log.EventOnce("close",60,LOG_BASIC,"ERRO_FECHAMENTO","retcode "+IntegerToString((long)g_exec.lastRetcode)+" "+g_exec.lastText+"; nova tentativa automática");
        }
      m_histDirty=true;
     }

   //--- confirma o destino de uma ordem de resultado incerto -----------
   void              ReconcileIntent()
     {
      if(!m.intent) return;
      string other;
      if(!g_risk.PendingOrder(other)) g_risk.MarkSend();   // marca liberada a mao enquanto este grafico estava parado: volta ate conferir
      ulong found=0;
      for(int i=0;i<sn.count;i++)
        {
         if(KnownId(sn.tickets[i]) || !PositionSelectByTicket(sn.tickets[i])) continue;
         bool same=(PositionGetString(POSITION_COMMENT)==m.intentComment);
         //--- corretora pode truncar o comentario: aceita horario compativel
         if(!same) same=((datetime)PositionGetInteger(POSITION_TIME)>=m.intentTime-5);
         if(same) { found=sn.tickets[i]; break; }
        }
      bool hist=(found!=0 || HistorySelect(m.intentTime-5,TimeCurrent()+86400));
      if(found==0 && hist)
        {
         //--- pode ter aberto e fechado antes da confirmacao
         int n=HistoryDealsTotal();
         for(int i=n-1;i>=0;i--)
           {
            ulong t=HistoryDealGetTicket(i);
            if(t==0) { hist=false; continue; }       // registro ilegivel: a busca ficou incompleta e nao prova ausencia
            if(HistoryDealGetInteger(t,DEAL_ENTRY)!=DEAL_ENTRY_IN) continue;
            if(HistoryDealGetString(t,DEAL_COMMENT)!=m.intentComment || HistoryDealGetString(t,DEAL_SYMBOL)!=g_sym.Name()) continue;
            ulong pid=(ulong)HistoryDealGetInteger(t,DEAL_POSITION_ID);
            if(!KnownId(pid)) { found=pid; break; }
           }
        }
      if(found!=0)
        {
         double pr=0.0;
         if(PositionSelectByTicket(found)) pr=PositionGetDouble(POSITION_PRICE_OPEN);
         g_log.Event(LOG_BASIC,"ORDEM_CONFIRMADA","ordem incerta localizada: posição "+IntegerToString((long)found));
         Filled(found,pr);
         return;
        }
      for(int i=PositionsTotal()-1;i>=0 && hist;i--) if(PositionGetTicket(i)==0) hist=false;
      //--- so desiste com conexao ativa, historico lido, sem ordem em transito e apos SSG_CONFIRM_SECONDS seguidos assim
      if(!hist || TerminalInfoInteger(TERMINAL_CONNECTED)==0) { m_waitFrom=TimeCurrent(); return; }
      if(TimeCurrent()-MathMax(m.intentTime,m_waitFrom)<SSG_CONFIRM_SECONDS || g_exec.DeletePendings()>0) return;
      g_log.Event(LOG_BASIC,"ORDEM_NAO_EXECUTADA","ordem "+m.intentComment+" não chegou à corretora; intenção cancelada");
      m.intent=false;
      g_risk.ClearSend();
      m_nextTry=TimeCurrent()+30;
      if(m.idCount==0) { Discard(); return; }
      Save();
     }
   void              Filled(const ulong id,const double price)
     {
      int lv=m.intentLevel;
      AddId(id);
      m.intent=false;
      g_risk.ClearSend();
      m.used=MathMax(m.used,lv+1);
      m.lastAddTime=TimeCurrent();
      lastEntry=StrategyToString(m.strategy)+(m.dir>0 ? " COMPRA " : " VENDA ")+(lv>0 ? "nível "+IntegerToString(lv+1)+" " : "")+StringSubstr(TimeToString(TimeCurrent(),TIME_DATE|TIME_MINUTES),5);
      if(price>0.0) { m.lastAddPrice=price; if(lv<SSG_MAX_LEVELS) m.price[lv]=price; }
      m.peakMove=0.0;                    // o preco medio mudou
      m_histDirty=true;
      Snapshot();
      UpdateTargets();
      Save();
     }
   //--- recalcula alvo apos nova posicao
   void              UpdateTargets()
     {
      if(sn.count==0) return;
      double tp=m.tp;
      if(m.mode==BASKET_GRID) tp=GridTarget();
      if(m.runner) tp=0.0;
      ApplyStops(m.sl,tp);
     }
   void              Discard()
     {
      g_risk.Publish(0.0);
      m.Reset();
      Save();
     }

   //--- envio de um nivel ------------------------------------------------
   int               SendLevel(const int level,const double lots,const double sl,const double tp,const double room)
     {
      if(!CheckArm() || !Authorized()) return BLOCK_PAUSED; // conta ou servidor mudou depois da autorizacao
      double cost=g_risk.CostPerLot(g_iEntry.atr);
      m.intent=true; m.intentLevel=level; m.intentTime=TimeCurrent(); m.intentLots=lots; m.intentComment=Comment(level);
      //--- marca e intencao gravadas antes do envio: sem registro, nao envia
      if(!g_risk.MarkSend() || !Save())
        {
         g_risk.ClearSend();
         m.intent=false;
         m_nextTry=TimeCurrent()+30;
         g_exec.lastText="não foi possível registrar a ordem antes do envio";
         g_log.Event(LOG_BASIC,"ORDEM_RECUSADA",m.intentComment+" "+g_exec.lastText);
         return BLOCK_DATA_UNAVAILABLE;
        }
      ulong pos=0;
      double pr=0.0,vol=0.0;
      int r=g_exec.Open(m.dir,lots,sl,tp,InpMagicNumber+MagicOffset(m.strategy),m.intentComment,pos,pr,vol,room,cost);
      if(r==EXEC_OK)
        {
         if(vol<lots-1e-9) g_log.Event(LOG_BASIC,"EXECUCAO_PARCIAL",StringFormat("solicitado %.3f, executado %.3f",lots,vol));
         if(level<SSG_MAX_LEVELS) m.lots[level]=vol;
         Filled(pos,pr);
         double real=cost*vol-g_sym.Money(m.dir,vol,pr,sl);
         if(room>0.0 && real>room*1.0001) g_log.Event(LOG_BASIC,"RISCO_NA_EXECUCAO",StringFormat("%s abriu em preço pior que o pedido: risco até o stop %.2f, planejado até %.2f",m.intentComment,real,room));
         return BLOCK_NONE;
        }
      if(r==EXEC_UNCERTAIN)
        {
         g_log.Event(LOG_BASIC,"ORDEM_INCERTA",m.intentComment+" retcode "+IntegerToString((long)g_exec.lastRetcode)+"; aguardando confirmação, sem reenvio");
         return BLOCK_ORDER_UNCERTAIN;
        }
      m.intent=false;
      g_risk.ClearSend();
      m_nextTry=TimeCurrent()+30;
      if(pos!=0)                         // abriu, mas o stop nao foi aceito: contabiliza e encerra
        {
         AddId(pos);
         m.used=MathMax(m.used,level+1);
         Snapshot();
         BeginClose("SEM_STOP_VALIDO");
         return BLOCK_INVALID_STOP;
        }
      g_log.Event(LOG_BASIC,"ORDEM_RECUSADA",m.intentComment+" retcode "+IntegerToString((long)g_exec.lastRetcode)+" "+g_exec.lastText);
      return BLOCK_ORDER_REJECTED;
     }

   //--- Smart Exit -------------------------------------------------------
   int               TimeLimit() const
     {
      if(m.mode==BASKET_GRID)      return InpGridMaximumDuration;
      if(m.strategy==STRAT_DAY) return InpDayMaxMinutes;
      if(!InpEnableTimeStop || SelfManaged(m.strategy)) return 0;
      if(m.strategy==STRAT_TREND)  return InpTimeStopTrend;
      if(m.strategy==STRAT_SCALP)  return InpTimeStopScalping;
      return InpTimeStopIntraday;
     }
   //--- atualiza o realizado. Em falha vale o ultimo valor bom e a cesta nao aumenta
   void              ReadRealized()
     {
      double net=0.0,gross=0.0,costs=0.0,volIn=0.0,volOut=0.0;
      bool ok=Realized(net,gross,costs,volIn,volOut);
      if(ok && sn.count>0 && volIn-volOut>sn.volume+1e-6) { ok=false; m_openVol=volIn-volOut; }   // lido, mas falta a saida de uma parte
      if(ok)
        {
         if(MathAbs(volIn-volOut-m_openVol)>1e-6) m_saveNeeded=true;       // quem religar precisa saber o que ja foi contado
         m_realized=net; m_openVol=volIn-volOut;
         m_histDirty=false; m_blindSince=0;
         return;
        }
      if(m_blindSince==0) m_blindSince=TimeCurrent();
      if(TimeCurrent()-m_blindSince>=5) g_log.EventOnce("histblind",300,LOG_BASIC,"HISTORICO_ILEGIVEL","resultado já realizado da cesta não pode ser lido; ela não aumenta até conferir");
     }
   //--- parte da posicao ja saiu e o resultado dela e desconhecido: o stop financeiro ficaria cego
   bool              BlindExit() const
     { return m_blindSince>0 && m_openVol>=0.0 && sn.volume<m_openVol-1e-6 && TimeCurrent()-m_blindSince>=SSG_BLIND_SECONDS; }
   bool              ExitByTick()
     {
      string why="";
      if(g_risk.MustClose(why)) { BeginClose(why); return true; }
      if(BlindExit()) { BeginClose("HISTORICO_ILEGIVEL"); return true; }
      //--- stop financeiro e percentual: rede de seguranca do stop de preco
      double lim=m.risk*1.15;
      double cap=g_prof.riskBasket/100.0*g_risk.SizingBase()*1.25;
      if(cap>0.0 && (lim<=0.0 || cap<lim)) lim=cap;
      if(m.risk>0.0 && Net()<-lim) { BeginClose("STOP_FINANCEIRO"); return true; }
      int mins=(int)(((long)TimeCurrent()-(long)m.openTime)/60);
      int tl=TimeLimit();
      if(tl>0 && mins>=tl) { BeginClose("TIME_STOP"); return true; }
      if(m.strategy==STRAT_VIDEO && CVideoRule::DayOver(TimeCurrent(),m.openTime)) { BeginClose("FIM_DO_DIA"); return true; }
      if(!g_sym.Crypto() && InpCloseBeforeWeekend)
        {
         int w=g_time.MinutesToWeekend(TimeCurrent());
         if(w>=0 && w<=InpWeekendCloseMinutes) { BeginClose("FIM_DE_SEMANA"); return true; }
        }
      return false;
     }
   bool              ExitByBar(const bool newEntry,const bool newConf)
     {
      if(SelfManaged(m.strategy)) return false;        // sai apenas pelo stop, alvo/trailing proprio ou travas de risco
      SStructEvent e;
      e.Reset();
      //--- grid e tendencia respeitam a estrutura maior; scalp, a operacional
      bool big=(m.mode!=BASKET_SINGLE || m.strategy==STRAT_TREND || m.strategy==STRAT_GRID);
      if(InpExitOnCHoCH && ((big && newConf) || (!big && newEntry)))
        {
         if(big) g_sConf.LastBreak(-m.dir,true,e); else g_sEntry.LastBreak(-m.dir,true,e);
         if(e.dir==-m.dir && e.type==EVENT_CHOCH && e.time>=m.openTime) { BeginClose("CHOCH_CONTRARIO"); return true; }
        }
      if(InpExitOnRegimeChange && newConf && g_regime.RegimeDir()==-m.dir && g_regime.Since()>=m.openTime) { BeginClose("REGIME_CONTRARIO"); return true; }
      if(newEntry && InpExitVolatilitySpike>0.0 && g_iEntry.AtrRatio()>=InpExitVolatilitySpike && Net()<0.0) { BeginClose("VOLATILIDADE_ANORMAL"); return true; }
      if(newEntry && InpExitOnMomentumLoss && Net()>0.0 && (g_iEntry.rsi-50.0)*m.dir<0.0 && (g_iEntry.rsiPrev-50.0)*m.dir>=0.0) { BeginClose("PERDA_DE_MOMENTUM"); return true; }
      return false;
     }
   void              Partials(const double move,const double r)
     {
      if(!InpEnablePartialClose || m.mode==BASKET_GRID || SelfManaged(m.strategy) || m.partial>=2) return;
      double trig=(m.partial==0 ? InpPartialCloseR : InpPartial2R)*r;
      if(move<trig) return;
      //--- a 2a parcial e % do volume inicial: converte para % do restante
      double pct=InpPartialClosePercent/100.0;
      if(m.partial==1) pct=InpPartial2Percent/MathMax(1.0,100.0-InpPartialClosePercent);
      m.partial++;
      double done=0.0;
      for(int i=0;i<sn.count;i++)
        {
         if(!PositionSelectByTicket(sn.tickets[i])) continue;
         double have=PositionGetDouble(POSITION_VOLUME);
         double v=g_sym.NormLots(have*pct);
         if(v<=0.0 || g_sym.NormLots(have-v)<=0.0) continue;       // volume nao permite
         if(g_exec.Close(sn.tickets[i],v)) done+=v;
        }
      if(done>0.0)
        {
         g_log.Event(LOG_BASIC,"PARCIAL",StringFormat("parcial %d: %.3f lotes",m.partial,done));
         m_histDirty=true;
         Snapshot();
        }
      else g_log.Event(LOG_DETAILED,"PARCIAL_IGNORADA","volume mínimo não permite fechamento parcial");
      if(m.partial>=2 && done>0.0 && InpRunnerWithoutTP && InpEnableTrailing && !m.runner)
        {
         m.runner=true;
         MoveStop(BreakEvenPrice(),true);
         ApplyStops(m.sl,0.0);
        }
      Save();
     }
   void              BreakEven(const double move,const double r)
     {
      if(m.be || SelfManaged(m.strategy)) return;
      bool on=(m.mode==BASKET_GRID ? InpEnableGridBreakEven : InpEnableBreakEven);
      if(!on) return;
      double target=(m.tp>0.0 ? MathAbs(m.tp-sn.avg) : 2.0*r);
      double trig=InpBreakEvenTrigger*r;
      if(m.mode==BASKET_GRID)                        trig=InpGridBreakEvenPercent/100.0*target;
      else if(InpBreakEvenMode==BE_ATR)              trig=InpBreakEvenTrigger*g_iEntry.atr;
      else if(InpBreakEvenMode==BE_POINTS)           trig=InpBreakEvenTrigger*g_sym.Point();
      else if(InpBreakEvenMode==BE_TARGET_PERCENT)   trig=InpBreakEvenTrigger/100.0*target;
      if(move<trig) return;
      ActivateBreakEven();
     }
   bool              ActivateBreakEven()
     {
      double p=g_sym.NormPrice(BreakEvenPrice());
      if((m.sl-p)*m.dir>=0.0) { m.be=true; m_saveNeeded=true; return true; }
      if(!MoveStop(p,true)) return false;
      m.be=true;
      g_log.Event(LOG_BASIC,"BREAK_EVEN","stop da cesta em "+DoubleToString(m.sl,g_sym.Digits()));
      Save();
      return true;
     }
   double            TrailPrice(const double ex,const double refAvg,const double peak) const
     {
      double p=0.0;
      switch(InpTrailingMode)
        {
         case TRAIL_FIXED: p=ex-InpTrailingPoints*g_sym.Point()*m.dir; break;
         case TRAIL_STRUCTURE:
            p=g_sEntry.LastSwing(m.dir<0,false);
            if(p>0.0) p-=(InpStopBufferATR*g_iEntry.atr+(m.dir<0 ? g_sym.Spread() : 0.0))*m.dir;
            break;
         case TRAIL_MA:    p=g_iEntry.ema20-InpStopBufferATR*g_iEntry.atr*m.dir; break;
         case TRAIL_PEAK:  p=refAvg+peak*(1.0-InpTrailingGiveback/100.0)*m.dir; break;
         default:          p=ex-InpTrailingATRMultiplier*g_iEntry.atr*m.dir; break;
        }
      return p;
     }
   void              Trailing(const double move,const double r)
     {
      double ex=g_sym.ExitPrice(m.dir);
      if(m.mode==BASKET_GRID)
        {
         //--- trailing financeiro: devolucao maxima do pico, gravada como SL no servidor
         if(!InpEnableGridTrailing || m.tp<=0.0) return;
         double target=MathAbs(m.tp-sn.avg);
         if(m.peakMove<InpGridTrailStartPercent/100.0*target) return;
         if(MoveStop(sn.avg+m.peakMove*(1.0-InpGridTrailGiveback/100.0)*m.dir,false) && !m.trail)
           { m.trail=true; g_log.Event(LOG_BASIC,"TRAILING_CESTA","proteção de lucro ativada"); }
         return;
        }
      if(m.strategy==STRAT_IMPULSE)      // ATR congelado na entrada (m.atr), desde o primeiro tick
        {
         if(m.atr>0.0 && MoveStop(sn.avg+(m.peakMove-InpImpulseTrailATR*m.atr)*m.dir,false)) m.trail=true;
         return;
        }
      if(m.strategy==STRAT_SCORE || m.strategy==STRAT_DAY || m.strategy==STRAT_VIDEO || !InpEnableTrailing) return;      // Pontuação, day trade e regra do vídeo: stop e alvo fixos
      if(InpTrailIndividually && sn.count>1)
        {
         if(TimeCurrent()-m_lastModify<2) return;
         for(int i=0;i<sn.count;i++)
           {
            if(!PositionSelectByTicket(sn.tickets[i])) continue;
            double op=PositionGetDouble(POSITION_PRICE_OPEN),sl=PositionGetDouble(POSITION_SL),tp=PositionGetDouble(POSITION_TP);
            double mv=(ex-op)*m.dir;
            if(mv<InpTrailingStartR*r) continue;
            double p=g_sym.NormPrice(TrailPrice(ex,op,mv));
            if(p<=0.0 || (p-sl)*m.dir<MathMax(0.10*g_iEntry.atr,g_sym.Point())) continue;
            if(g_exec.Modify(sn.tickets[i],p,tp)) { m.trail=true; m_lastModify=TimeCurrent(); }
           }
         return;
        }
      if(!m.trail && move<InpTrailingStartR*r) return;
      double p=TrailPrice(ex,sn.avg,m.peakMove);
      if(p<=0.0) return;
      if(MoveStop(p,false) && !m.trail) { m.trail=true; g_log.Event(LOG_DETAILED,"TRAILING","trailing ativado"); }
     }
   //--- usa parte do lucro da posicao mais nova para reduzir a mais antiga
   void              Overlap()
     {
      if(!InpEnableOverlap || m.mode!=BASKET_GRID || sn.count<3 || TimeCurrent()<m_nextTry) return;
      ulong tn=sn.tickets[sn.count-1],to=sn.tickets[0];
      if(!PositionSelectByTicket(tn)) return;
      double vn=PositionGetDouble(POSITION_VOLUME);
      double pn=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP)-InpCommissionPerLot*vn;
      if(pn<=0.0 || !PositionSelectByTicket(to)) return;
      double vo=PositionGetDouble(POSITION_VOLUME);
      double po=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP)-InpCommissionPerLot*vo;
      if(po>=0.0) return;
      double v=g_sym.NormLots(MathMin(vo,0.8*pn/(-po/vo)));
      if(v<=0.0) return;
      if(vo-v>1e-9 && g_sym.NormLots(vo-v)<=0.0) return;
      m_nextTry=TimeCurrent()+60;
      if(!g_exec.Close(tn,vn)) return;                  // realiza o lucro primeiro
      bool ok=g_exec.Close(to,v);
      m_histDirty=true;
      m.maxLevels=m.used;                               // exposicao reduzida nao e reposta
      Snapshot();
      UpdateTargets();
      g_log.Event(LOG_BASIC,"OVERLAP",StringFormat("fechou %.3f da mais nova (%.2f) e %.3f da mais antiga%s",vn,pn,v,ok ? "" : " (falhou)"));
      Save();
     }

   //--- filtros comuns a grid e piramide --------------------------------
   int               ExpansionGate(string &why)
     {
      int c=g_exec.Environment(why);
      if(c!=BLOCK_NONE) return c;
      CheckArm();
      if(paused) return BLOCK_PAUSED;
      if(hold)   return BLOCK_HOLD;
      if(!InpEnableTrading) return BLOCK_DISABLED;
      if(!PresetOk(why)) return BLOCK_NO_PRESET;
      if(!g_gridOn) return BLOCK_GRID_OFF;
      c=g_risk.LockBlock();
      if(c!=BLOCK_NONE) return c;
      double f=1.0;
      c=g_news.Check(TimeCurrent(),f,why);
      if(c!=BLOCK_NONE) return c;
      if(SpreadTooHigh(why)) return BLOCK_HIGH_SPREAD;
      if(g_regime.Current()==REGIME_HIGH_VOL) return BLOCK_HIGH_VOLATILITY;
      if(g_regime.RegimeDir()==-m.dir || g_regime.trendDir==-m.dir) { why="viés mudou contra a cesta"; return BLOCK_NO_TREND; }
      SStructEvent e;
      e.Reset();
      g_sConf.LastBreak(-m.dir,true,e);
      if(e.dir==-m.dir && e.time>=m.openTime) { why="estrutura rompeu contra a cesta"; return BLOCK_STRUCTURE_INVALID; }
      if(InpEnableRollover && !g_sym.Crypto() && g_time.NearRollover(TimeCurrent(),InpRolloverBefore,InpRolloverAfter)) return BLOCK_ROLLOVER;
      int cnt=0; double lots=0.0;
      g_risk.OwnTotals(cnt,lots);
      if(cnt>=InpMaxPositions) return BLOCK_MAX_POSITIONS;
      return BLOCK_NONE;
     }
   double            CurrentScore(const int strat,double &comp[])
     {
      SZone z; z.Reset();
      bool hz=false;
      return g_signals.Score(strat,m.dir,comp,z,hz);
     }
   void              LogExpansion(const int code,const string what,const string why,const double score,const double lots,double &comp[])
     {
      lastExpansion=code;
      SSignal s;
      s.Reset();
      s.strategy=m.strategy; s.dir=m.dir; s.score=score;
      for(int i=0;i<SSG_COMPONENTS && i<ArraySize(comp);i++) s.comp[i]=comp[i];
      g_log.Decision(s,g_regime.Current(),g_sym.SpreadPoints(),g_iEntry.atr,g_iConf.adx,lots,m.risk,code,what+(why!="" ? ": "+why : ""));
     }
   //--- o novo nivel precisa caber no risco planejado da cesta e na conta
   int               ExpansionLot(const double wanted,const double riskCap,double &lots,double &room,string &why) const
     {
      lots=0.0; room=0.0;
      double entry=g_sym.EntryPrice(m.dir);
      double cost=g_risk.CostPerLot(g_iEntry.atr);
      double loss=-g_sym.Money(m.dir,1.0,entry,m.sl)+cost;
      if(loss<=0.0) return BLOCK_INVALID_STOP;
      double open=0.0;
      for(int i=0;i<sn.count;i++)
         if(PositionSelectByTicket(sn.tickets[i]))
            open+=cost*PositionGetDouble(POSITION_VOLUME)-g_sym.Money(m.dir,PositionGetDouble(POSITION_VOLUME),PositionGetDouble(POSITION_PRICE_OPEN),PositionGetDouble(POSITION_SL));
      open=MathMax(open,0.0)+MathMax(-m_realized,0.0);
      double account=g_prof.riskOpen/100.0*g_risk.SizingBase()-g_risk.OpenRisk(false)-open;
      room=MathMin(riskCap-open,account);
      if(room<=0.0) { why="risco da cesta esgotado"; return BLOCK_OPEN_RISK; }
      double l=MathMin(wanted,room/loss);
      double eq=AccountInfoDouble(ACCOUNT_EQUITY);
      double npl=g_sym.NotionalPerLot(),mpl=g_sym.MarginPerLot(m.dir);
      if(npl>0.0) l=MathMin(l,(InpMaxSymbolExposure*eq-g_risk.AccountNotional(g_sym.Name()))/npl);
      if(npl>0.0) l=MathMin(l,(InpMaxAccountExposure*eq-g_risk.AccountNotional(""))/npl);
      if(mpl<0.0) return BLOCK_DATA_UNAVAILABLE;
      double used=AccountInfoDouble(ACCOUNT_MARGIN);
      double mr=MathMin(InpMaxMarginUsagePercent/100.0*eq-used,AccountInfoDouble(ACCOUNT_MARGIN_FREE)*0.95);
      if(InpMinimumMarginLevel>0.0) mr=MathMin(mr,eq*100.0/InpMinimumMarginLevel-used);
      if(mpl>0.0 && mr/mpl<l) { l=mr/mpl; if(g_sym.NormLots(l)<=0.0) return BLOCK_LOW_MARGIN; }
      lots=g_sym.NormLots(l);
      if(lots<=0.0) { why="lote mínimo não cabe no risco restante"; return BLOCK_MIN_LOT_RISK; }
      return BLOCK_NONE;
     }
   //--- Smart Grid: novo nivel ------------------------------------------
   void              TryGrid()
     {
      if(m.mode!=BASKET_GRID || !CanExpand() || m.intent || TimeCurrent()<m_nextTry) return;
      int lv=m.used;
      double entry=g_sym.EntryPrice(m.dir);
      double level=m.price[lv];
      if(!InpGridFreezeSpacing)          // sem congelar: o espacamento so pode aumentar
        {
         double sp=MathMax(m.spacing,InpGridATRMultiplier*g_risk.GridAtr());
         double alt=m.lastAddPrice-sp*m.dir;
         if((alt-level)*m.dir<0.0) level=alt;
        }
      if((entry-level)*m.dir>0.0) return;  // ainda nao atingiu o nivel
      if((m.lastAddPrice-entry)*m.dir<0.5*m.spacing) return;         // evita niveis colados apos gap
      double comp[];
      ArrayResize(comp,0);
      string why="",what="GRID nível "+IntegerToString(lv+1);
      double score=0.0,lots=0.0,room=0.0;
      int c=ExpansionGate(why);
      if(c==BLOCK_GRID_OFF) { lastExpansion=c; return; }          // desligado no botao: sem registro a cada minuto
      double gap=(entry-m.sl)*m.dir;
      if(c==BLOCK_NONE && gap<MathMax(0.30*m.atr,g_sym.StopsDistance()+2.0*g_sym.Spread())) { c=BLOCK_INVALID_STOP; why="nível próximo demais do stop global"; }
      if(c==BLOCK_NONE)
        {
         score=CurrentScore(STRAT_GRID,comp);
         if(score<g_prof.minGridScore) { c=BLOCK_LOW_SCORE; why=StringFormat("%.0f < %.0f",score,g_prof.minGridScore); }
        }
      if(c==BLOCK_NONE && InpGridRequireConfirm && !CSignalEngine::RefineConfirms(m.dir)) { c=BLOCK_GRID_WAIT_CONFIRM; why="aguardando candle de rejeição"; }
      if(c==BLOCK_NONE)
        {
         g_risk.FreshCash();
         if(!g_risk.Lock()) return;                  // risco e margem conferidos com a trava na mao
         c=g_risk.FreshLockBlock(why);
         if(c==BLOCK_NONE) c=ExpansionLot(m.lots[lv],m.risk,lots,room,why);
         if(c==BLOCK_NONE) { c=SendLevel(lv,lots,m.sl,m.tp,room); PublishNow(); }
         g_risk.Unlock();
        }
      LogExpansion(c,what,why,score,lots,comp);
     }
   //--- piramide: somente a favor, com novo BOS e stop protegido --------
   void              TryPyramid()
     {
      if(!InpEnablePyramid || m.mode==BASKET_GRID || m.degraded || m.closing!="" || m.intent || TimeCurrent()<m_nextTry) return;
      if(m.strategy!=STRAT_TREND && m.strategy!=STRAT_BREAKOUT) return;
      if(m.used>=MathMin(InpMaxPyramidPositions,SSG_MAX_LEVELS) || !g_sym.Hedging()) return;
      if(g_regime.RegimeDir()!=m.dir || g_regime.trendDir!=m.dir) return;
      double entry=g_sym.EntryPrice(m.dir);
      if((entry-m.lastAddPrice)*m.dir<InpPyramidDistanceATR*g_iConf.atr || Net()<=0.0) return;
      SStructEvent a,b;
      a.Reset(); b.Reset();
      g_sEntry.LastBreak(m.dir,true,a);
      g_sEntry.LastBreak(m.dir,false,b);
      if(a.time<=m.lastAddTime && b.time<=m.lastAddTime) return;   // exige novo BOS
      double comp[];
      ArrayResize(comp,0);
      string why="",what="PIRAMIDE posição "+IntegerToString(m.used+1);
      double score=0.0,lots=0.0,room=0.0;
      int c=ExpansionGate(why);
      if(c==BLOCK_NONE && InpPyramidNeedProtected && !m.be) { c=BLOCK_GRID_WAIT_CONFIRM; why="stop inicial ainda não protegido"; }
      if(c==BLOCK_NONE)
        {
         score=CurrentScore(m.strategy,comp);
         if(score<g_prof.minPyramidScore) { c=BLOCK_LOW_SCORE; why=StringFormat("%.0f < %.0f",score,g_prof.minPyramidScore); }
        }
      if(c==BLOCK_NONE && (g_sym.ExitPrice(m.dir)-m.sl)*m.dir<0.5*g_iEntry.atr+g_sym.StopsDistance()) { c=BLOCK_INVALID_STOP; why="stop atual muito próximo"; }
      if(c==BLOCK_NONE) g_risk.FreshCash();
      if(c==BLOCK_NONE && !g_risk.Lock()) return;     // risco e margem conferidos com a trava na mao
      bool locked=(c==BLOCK_NONE);
      if(c==BLOCK_NONE) c=g_risk.FreshLockBlock(why);
      if(c==BLOCK_NONE)
        {
         double want=m.lots[0]*MathPow(InpPyramidLotFactor,m.used);
         double cap=MathMin(g_prof.riskBasket/100.0*g_risk.SizingBase(),MathMax(m.risk,g_prof.riskTrade/100.0*g_risk.SizingBase()));
         c=ExpansionLot(want,cap,lots,room,why);
        }
      if(c==BLOCK_NONE)
        {
         m.mode=BASKET_PYRAMID;
         m.maxLevels=MathMax(m.maxLevels,m.used+1);
         //--- com adicao, o TP fixo daria pouco espaco a posicao nova
         if(m.tp>0.0)
           {
            double far=g_sym.NormPrice(entry+InpRiskRewardRatio*(entry-m.sl));
            if((far-m.tp)*m.dir>0.0) m.tp=far;
           }
         c=SendLevel(m.used,lots,m.sl,m.tp,room);
         if(c==BLOCK_NONE) { m.be=false; m_saveNeeded=true; }     // o break-even passa a valer para o novo preco medio
         PublishNow();
        }
      if(locked) g_risk.Unlock();
      LogExpansion(c,what,why,score,lots,comp);
     }

   void              Finalize(const bool force=false)
     {
      double net=0.0,gross=0.0,costs=0.0,volIn=0.0,volOut=0.0;
      bool ok=Realized(net,gross,costs,volIn,volOut);
      bool full=(ok && volIn>0.0 && volOut>=volIn-1e-6);
      if(!full)
        {
         //--- o historico pode chegar depois do fechamento. Sem ele nao ha resultado: a cesta fica pendente
         //--- (gravada no arquivo, sem novas entradas) e a conta e feita uma unica vez, quando der para ler
         if(m_goneSince==0) { m_goneSince=TimeCurrent(); Save(); }
         long wait=(long)(TimeCurrent()-m_goneSince);
         if(wait>=15) g_log.EventOnce("pend",300,LOG_BASIC,"HISTORICO_PENDENTE","cesta "+IntegerToString(m.id)+" saiu, mas o resultado ainda não pode ser lido; novas entradas suspensas");
         if(!force) return;
         g_log.Alarm("SEM_RESULTADO","cesta "+IntegerToString(m.id)+" liberada manualmente sem histórico completo; fica fora das estatísticas e da contagem de perdas");
        }
      m_goneSince=0;
      SBasketResult r;
      r.id=m.id; r.strategy=m.strategy; r.mode=m.mode; r.dir=m.dir; r.regime=m.regime; r.session=m.session; r.positions=m.idCount;
      r.lots=volIn; r.net=net; r.gross=gross; r.costs=costs; r.risk=m.risk; r.r=(m.risk>0.0 ? net/m.risk : 0.0); r.score=m.score;
      r.maxFloatProfit=m.maxProfit; r.maxFloatLoss=m.maxLoss; r.openTime=m.openTime; r.closeTime=TimeCurrent();
      r.reason=(full ? m.closing : "SEM_RESULTADO");
      if(r.reason=="")
        {
         if(m.trail && net>0.0)   r.reason="TRAILING_STOP";
         else if(m.be && net>-0.15*m.risk && net<0.35*m.risk) r.reason="BREAK_EVEN";
         else r.reason=(net>0.0 ? "TAKE_PROFIT" : "STOP_LOSS");
        }
      g_log.Basket(r);
      g_log.Event(LOG_BASIC,"CESTA_ENCERRADA",StringFormat("%I64d %s %s %s: líquido %.2f (%.2fR) motivo %s",r.id,StrategyToString(r.strategy),BasketModeToString(r.mode),DirToString(r.dir),net,r.r,r.reason));
      if(full) g_stats.Add(r);                       // resultado parcial nunca vira vitoria nem derrota
      g_risk.Publish(0.0);
      if(full) g_risk.OnBasketClosed(net);
      int cool=g_prof.cooldownMin;
      if(m.mode==BASKET_GRID) cool=MathMax(cool,InpGridCooldownMinutes);
      if(net<0.0 || !full)
        {
         cool+=InpLossCooldownMinutes;
         if(m.zoneTop>m.zoneBottom) g_signals.BanZone(m.dir,m.zoneTop,m.zoneBottom,TimeCurrent()+86400);
        }
      m_nextEntry=TimeCurrent()+cool*60;
      m.Reset();
      m_realized=0.0; m_openVol=-1.0; m_blindSince=0;
      Save();
     }
   void              RollCounters()
     {
      datetime now=TimeCurrent(),d=g_time.DayStart(now);
      if(d!=m_dayKey) { m_dayKey=d; m_dayCount=0; }
      long k=((long)d/86400)*10+g_time.SessionIndex(now);
      if(k!=m_sesKey) { m_sesKey=k; m_sesCount=0; }
     }

public:
   //--- a operacao saiu, mas o resultado nao aparece no historico. So o usuario pode liberar sem resultado
   bool              PendingResult() const { return m.active && m_goneSince>0 && TimeCurrent()-m_goneSince>=SSG_INCOMPLETE_SECONDS; }
   void              ReleasePending() { Snapshot(); if(PendingResult() && sn.count==0) Finalize(true); }
   bool              paused;
   bool              armed;             // o usuario clicou em LIGAR ORDENS com este preset
   bool              m_spaceOk,m_fromOld,m_foreign;
   bool              m_ask,m_oldFile,m_oldVars,m_oldAll;   // estado de versao antiga esperando a resposta do usuario
   string            m_mark,m_markVars;                    // o que existia quando a pergunta apareceu
   string            m_oldName[];                          // a mesma fotografia, para usar sem ler de novo
   double            m_oldVal[];
   CStateStore       m_oldStore;
   int               m_oldState;
   int               m_answer;                             // 1 = e a minha conta, -1 = comecar do zero
   datetime          m_spaceSince;
   bool              hold;              // PAUSAR: ordens continuam autorizadas, mas nada novo entra ate RETOMAR
   int               visual;            // desenho escolhido no painel; -1 = o do preset
   int               lastExpansion;
   string            lastEntry;                      // motivo da ultima entrada, para o painel

                     CBasketManager():m_realized(0),m_openVol(-1.0),m_histDirty(true),m_blindSince(0),m_goneSince(0),m_nextTry(0),m_nextClose(0),m_nextEntry(0),m_dayKey(0),m_dayCount(0),m_sesKey(0),m_sesCount(0),
                     m_saveNeeded(false),m_lastModify(0),m_waitFrom(0),m_armKey(""),paused(false),armed(false),m_spaceOk(false),m_fromOld(false),m_foreign(false),m_ask(false),m_oldFile(false),m_oldVars(false),m_oldAll(false),m_mark(""),m_markVars(""),m_oldState(0),m_answer(0),m_spaceSince(0),hold(false),visual(-1),lastExpansion(BLOCK_NONE),lastEntry("")
     { m.Reset(); sn.count=0; sn.volume=0.0; sn.avg=0.0; sn.floating=0.0; sn.dirSum=0; sn.noStop=0; sn.worstSL=0.0; }

   //--- autorizacao de ordens: vale so para esta versao, preset, conta e servidor
   //--- e para estes numeros de risco: mudar o risco nos parametros pede LIGAR ORDENS de novo
   static string     RiskKey()
     {
      string s=IntegerToString((int)InpTradingProfile)+"|"+IntegerToString((int)InpLotMode)+"|"+IntegerToString((int)InpGridMode)+"|"+IntegerToString(g_prof.maxLevels);
      s+="|"+DoubleToString(g_prof.riskTrade,4)+"|"+DoubleToString(g_prof.riskBasket,4)+"|"+DoubleToString(g_prof.riskOpen,4)+"|"+DoubleToString(g_prof.dayLoss,4);
      s+="|"+DoubleToString(g_prof.weekLoss,4)+"|"+DoubleToString(g_prof.maxDD,4)+"|"+DoubleToString(InpFixedLot,4)+"|"+(InpAllowRealAccount ? "R" : "D");
      return TextTag(s);
     }
   static string     ArmKey() { return SSG_VERSION+"|"+InpPresetId+"|"+IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN))+"|"+AccountInfoString(ACCOUNT_SERVER)+"|"+RiskKey(); }
   bool              Authorized() const { return armed || !InpStartInAnalysis || MQLInfoInteger(MQL_TESTER)!=0; }
   void              Arm()     { armed=true; paused=false; hold=false; m_armKey=ArmKey(); }
   void              Disarm()  { armed=false; paused=true; hold=false; m_armKey=""; }
   //--- a conta mudou com o robo ligado: volta para somente analise
   bool              CheckArm()
     {
      if(!armed || m_armKey==ArmKey()) return true;
      Disarm();
      g_log.Alarm("ORDENS_DESLIGADAS","conta ou servidor mudou; ligue as ordens de novo");
      m_saveNeeded=true;
      return false;
     }

   //--- Recovery Engine --------------------------------------------------
   string            StateFile() const { return FileOf(AccountSpace()); }
   string            FileOf(const string space) const { return "SSG\\estado_"+StringSubstr(space,StringLen(SSG_TAG)+1)+g_sym.Name()+"_"+IntegerToString(InpMagicNumber)+".txt"; }
   //--- estado de versao ate a V1.61, sem o servidor no nome. So e aproveitado com prova de que e desta conta:
   //--- uma posicao aberta que ele guarda ou o ultimo negocio conferido precisa existir aqui. O antigo nunca e apagado.
   bool              SpaceReady()
     {
      if(m_spaceOk) return true;
      CStateStore now,old;
      now.Init(StateFile());
      old.Init(FileOf(OldSpace()));
      int have=now.Load();
      if(have!=0 && now.Get("srv","")!="" && now.Get("srv","")!=AccountInfoString(ACCOUNT_SERVER))
        {
         if(m_spaceSince==0) { m_spaceSince=TimeLocal(); g_log.Alarm("ESTADO_DE_OUTRA_CONTA","o arquivo de estado é de outro servidor com a mesma marca; o robô não opera aqui"); }
         return false;
        }
      if(g_risk.Halfway() && !g_risk.FinishOld())
        {
         g_log.EventOnce("importacao",300,LOG_BASIC,"ESTADO_ANTIGO","a importação dos dados antigos parou no meio; o robô continua tentando e não opera até terminar");
         return false;
        }
      int oldState=(have==0 ? old.Load() : 0);
      bool file=(oldState!=0),vars=g_risk.HasOld();
      if(!file && !vars)
        {
         //--- sumiu depois da pergunta e nao foi outro grafico que respondeu: comeca em espera
         m_foreign=(m_ask && (m_mark!="" || !g_risk.Migrated()));
         m_spaceOk=true; m_ask=false;
         return true;
        }
      //--- a resposta vale para o que existia quando a pergunta apareceu. Mudou depois: prova e pergunta de novo.
      //--- Variaveis ja migradas foram respondidas em outro grafico desta conta
      string nm[];
      string nowVars="";
      double vl[];
      if(vars && !g_risk.OldVars(nm,vl,nowVars)) return false;          // leitura falhou: tenta de novo, sem decidir
      if(m_ask && m_answer>0 && (oldState!=m_oldState || old.All()!=m_mark || (nowVars!=m_markVars && !g_risk.Migrated())))
        {
         m_ask=false; m_answer=0; m_spaceSince=0;
         g_log.Alarm("ESTADO_ANTIGO","os dados da versão anterior mudaram depois da pergunta; a resposta não foi usada");
        }
      bool take=(m_answer>0);
      if(m_answer<0) { m_oldFile=false; m_oldVars=false; }
      else if(!m_ask)
        {
         //--- cada fonte precisa da propria prova: o arquivo pode ser de uma conta e as variaveis de outra
         m_oldFile=(file && (OwnsPosition(old) || g_risk.DealHere(old.GetD("risk.cashid",0.0),old.GetD("risk.casht",0.0),old.GetD("risk.cashbal",-1.0))));
         m_oldVars=(vars && g_risk.OldIsHere());
         m_oldAll=(m_oldFile==file && m_oldVars==vars);
         if(!m_oldAll)                                 // o historico pode ainda estar chegando do servidor
           {
            if(m_spaceSince==0) m_spaceSince=TimeLocal();
            if(TimeLocal()-m_spaceSince<30) return false;
           }
         if(m_oldFile || m_oldVars)
           {
            m_ask=true; m_mark=old.All(); m_markVars=nowVars;
            m_oldStore.From(old); m_oldState=oldState;
            int k=ArraySize(nm);
            ArrayResize(m_oldName,k); ArrayResize(m_oldVal,k);
            for(int i=0;i<k;i++) { m_oldName[i]=nm[i]; m_oldVal[i]=vl[i]; }
            g_log.Alarm("ESTADO_ANTIGO","o estado da versão anterior parece ser desta conta. Responda no painel: É MINHA CONTA ou COMEÇAR DO ZERO. Até lá o robô não abre, não fecha e não move nada; stop e alvo já enviados continuam na corretora. FECHAR POSIÇÕES e EMERGÊNCIA funcionam");
           }
        }
      //--- a semelhanca nunca e prova definitiva: antes da resposta, nem trava nem dado antigo pode orientar uma posicao
      if(m_ask && m_answer==0) return false;
      if(!g_risk.TakeOld(m_oldName,m_oldVal,take && m_oldVars)) return false;
      m_fromOld=(take && m_oldFile);
      m_foreign=!(take && m_oldAll);
      m_spaceOk=true; m_ask=false;
      if(take) g_log.Event(LOG_BASIC,"RECOVERY","estado da versão anterior usado: o usuário confirmou que é desta conta");
      else if(m_answer<0) g_log.Event(LOG_BASIC,"RECOVERY","estado da versão anterior não usado, por escolha do usuário; o antigo continua guardado");
      else g_log.Alarm("ESTADO_DE_OUTRA_CONTA","o estado da versão anterior não pôde ser ligado a este servidor; não foi usado nem apagado. Confira e retome no painel");
      return true;
     }
   bool              Asking() const { return m_ask; }
   bool              Answered() const { return m_answer!=0; }
   void              Answer(const bool mine) { if(m_ask && !g_risk.Halfway()) m_answer=(mine ? 1 : -1); }
   //--- FECHAR e EMERGENCIA antes de existir estado. Devolve quantas ficaram
   int               CloseRaw() const
     {
      int left=0;
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         ulong tk=PositionGetTicket(i);
         if(tk==0) { left++; continue; }
         if(PositionGetString(POSITION_SYMBOL)!=g_sym.Name()) continue;
         long mg=PositionGetInteger(POSITION_MAGIC);
         if(mg<InpMagicNumber || mg>=InpMagicNumber+SSG_MAGIC_SPAN) continue;
         g_exec.Close(tk,PositionGetDouble(POSITION_VOLUME));
         if(PositionSelectByTicket(tk)) left++;         // pedido aceito nao e posicao fechada: so conta quando ela some
        }
      return left;
     }
   //--- posicao deste grafico sem stop na corretora: enquanto espera a resposta, ninguem cuida dela
   static bool       NoStopHere()
     {
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         if(PositionGetTicket(i)==0 || PositionGetString(POSITION_SYMBOL)!=g_sym.Name()) continue;
         long mg=PositionGetInteger(POSITION_MAGIC);
         if(mg>=InpMagicNumber && mg<InpMagicNumber+SSG_MAGIC_SPAN && PositionGetDouble(POSITION_SL)<=0.0) return true;
        }
      return false;
     }
   static bool       OwnsPosition(const CStateStore &st)
     {
      if(st.GetI("active",0)!=1) return false;
      int n=MathMin(st.GetI("idCount",0),SSG_MAX_IDS);
      string mark=SSG_TAG+"|"+IntegerToString(st.GetL("id",0))+"|";      // comentario que o robo poe em toda posicao da cesta
      for(int i=0;i<n;i++)
        {
         ulong id=(ulong)st.GetL("id"+IntegerToString(i),0);
         if(id==0 || !PositionSelectByTicket(id) || PositionGetString(POSITION_SYMBOL)!=g_sym.Name()) continue;
         long mg=PositionGetInteger(POSITION_MAGIC);
         if(mg>=InpMagicNumber && mg<InpMagicNumber+SSG_MAGIC_SPAN && StringFind(PositionGetString(POSITION_COMMENT),mark)==0) return true;
        }
      return false;
     }
   //--- ao abrir o grafico, antes de conectar: se o arquivo guarda ordem em duvida, os outros graficos ja ficam sabendo
   void              MarkFromFile() const
     {
      CStateStore st;
      st.Init(StateFile());
      if(st.Load()!=1) return;
      string srv=st.Get("srv","");                     // arquivo de outro servidor com a mesma marca: a duvida e de la, nao daqui
      if(srv!="" && srv!=AccountInfoString(ACCOUNT_SERVER)) return;
      if(st.GetI("active",0)==1 && st.GetI("intent",0)==1) g_risk.MarkSend();
     }
   void              Recover()
     {
      m_store.Init(StateFile());
      m.Reset();
      m_waitFrom=TimeCurrent();
      int st=0;
      if(m_fromOld) { m_store.From(m_oldStore); st=m_oldState; }      // a fotografia respondida, sem ler o arquivo de novo
      else st=m_store.Load();
      if(st==1)
        {
         LoadBasket();
         m_nextEntry=(datetime)m_store.GetL("nextEntry",0);
         m_dayKey=(datetime)m_store.GetL("dayKey",0); m_dayCount=m_store.GetI("dayCount",0);
         m_sesKey=m_store.GetL("sesKey",0);           m_sesCount=m_store.GetI("sesCount",0);
         paused=(m_store.GetI("paused",0)==1);        g_gridOn=(m_store.GetI("gridOn",1)==1);
         hold=(m_store.GetI("hold",0)==1);            visual=m_store.GetI("visual",-1);
         g_risk.RestoreFrom(m_store);
         g_stats.LoadFrom(m_store);
         //--- estado lido: ele diz se ainda existe ordem em duvida. Sem estado, a marca antiga fica e bloqueia
         if(m.intent) g_risk.MarkSend(); else g_risk.ClearSend();
        }
      //--- fora do testador o robo so abre operacao se o usuario ligou neste mesmo preset
      if(InpStartInAnalysis && MQLInfoInteger(MQL_TESTER)==0)
        {
         m_armKey=ArmKey();                            // versao, preset, conta ou servidor diferente: liga de novo
         armed=(st==1 && InpPresetId!="" && m_store.Get("armed","")==m_armKey);
         paused=!armed;
         if(!armed) { m_armKey=""; hold=false; }
        }
      if(m_foreign && !paused) hold=true;              // estado de versao sem a marca do servidor: espera o usuario conferir
      Snapshot();
      if(st==-1) g_log.Alarm("BLOCK_RECOVERY","arquivo de estado corrompido");
      if(sn.count==0)
        {
         if(m.active) g_log.Event(LOG_BASIC,"RECOVERY","cesta "+IntegerToString(m.id)+" foi encerrada enquanto o robô estava desligado");
         else if(st==1) g_log.Event(LOG_BASIC,"RECOVERY","estado carregado; nenhuma cesta aberta");
         m_histDirty=true;
         return;
        }
      if(!m.active) { Adopt(); return; }
      //--- reconcilia ids: posicoes extras precisam pertencer a esta cesta
      string mark=SSG_TAG+"|"+IntegerToString(m.id)+"|";
      for(int i=0;i<sn.count;i++)
        {
         if(KnownId(sn.tickets[i]) || !PositionSelectByTicket(sn.tickets[i])) continue;
         if(StringFind(PositionGetString(POSITION_COMMENT),mark)==0 || m.intent) continue;   // tratado por ReconcileIntent/Attach
         m.degraded=true;
        }
      if(!m.intent) AttachByComment(mark);
      if(sn.dirSum!=sn.count*m.dir) m.degraded=true;
      m.used=MathMax(m.used,MathMin(sn.count,SSG_MAX_LEVELS));
      //--- a corretora e a fonte da verdade para o stop
      if(sn.worstSL>0.0) m.sl=sn.worstSL;
      if(m.degraded) g_log.Alarm("BLOCK_RECOVERY","posições não reconhecidas na cesta; novas entradas suspensas");
      g_log.Event(LOG_BASIC,"RECOVERY",StringFormat("cesta %I64d recuperada: %s, %d posições, preço médio %s, stop %s, nível %d/%d, BE %s",
                  m.id,DirToString(m.dir),sn.count,DoubleToString(sn.avg,g_sym.Digits()),DoubleToString(m.sl,g_sym.Digits()),m.used,m.maxLevels,m.be ? "sim" : "não"));
      m_histDirty=true;
      Save();
     }
   void              AttachByComment(const string mark)
     {
      for(int i=0;i<sn.count;i++)
         if(!KnownId(sn.tickets[i]) && PositionSelectByTicket(sn.tickets[i]) && StringFind(PositionGetString(POSITION_COMMENT),mark)==0) AddId(sn.tickets[i]);
     }
   //--- posicoes proprias sem estado: preserva a protecao, nao expande
   void              Adopt()
     {
      m.Reset();
      m.active=true; m.degraded=true;
      m.dir=(sn.dirSum>=0 ? 1 : -1);
      m.id=(long)TimeCurrent();
      m.openTime=TimeCurrent();
      if(PositionSelectByTicket(sn.tickets[0]))
        {
         m.strategy=StrategyOfMagic(PositionGetInteger(POSITION_MAGIC)-InpMagicNumber);
         if(m.strategy<STRAT_SCALP || m.strategy>SSG_STRATEGIES) m.strategy=STRAT_SCALP;
         m.openTime=(datetime)PositionGetInteger(POSITION_TIME);
         m.tp=PositionGetDouble(POSITION_TP);
         string f[];
         if(StringSplit(PositionGetString(POSITION_COMMENT),'|',f)>=2 && StringToInteger(f[1])>0) m.id=StringToInteger(f[1]);
        }
      m.mode=(m.strategy==STRAT_GRID ? BASKET_GRID : BASKET_SINGLE);
      for(int i=0;i<sn.count;i++) AddId(sn.tickets[i]);
      m.used=MathMin(sn.count,SSG_MAX_LEVELS); m.maxLevels=m.used;
      m.sl=sn.worstSL; m.slInitial=sn.worstSL;
      m.atr=g_risk.GridAtr();
      m.lastAddPrice=sn.avg; m.lastAddTime=m.openTime;
      m.risk=MathMax(CurrentRisk(),0.0);
      m_histDirty=true;
      g_log.Alarm("BLOCK_RECOVERY",StringFormat("%d posições próprias sem estado salvo; proteção mantida e novas entradas suspensas até o encerramento",sn.count));
      Save();
     }

   //--- ciclo principal --------------------------------------------------
   void              OnTick(const bool newEntry,const bool newConf,const bool newRefine)
     {
      RollCounters();
      Snapshot();
      if(!m.active)
        {
         if(sn.count>0) Adopt();
         else
           {
            if(m_saveNeeded || g_risk.TakeChanged()) Save();
            return;
           }
        }
      ReconcileIntent();
      if(!m.active) return;
      if(sn.count==0)
        {
         if(m.intent) { g_risk.Publish(m.risk); return; }      // ordem sem confirmacao: a reserva de risco continua valendo
         if(m.idCount==0) { Discard(); return; }
         Finalize();
         return;
        }
      m_goneSince=0;
      if(m_histDirty) ReadRealized();
      double net=Net();
      m.maxProfit=MathMax(m.maxProfit,net);
      m.maxLoss=MathMin(m.maxLoss,net);
      if(m.closing!="") { CloseRemaining(); Snapshot(); if(sn.count==0 && !m.intent) Finalize(); return; }
      if(sn.dirSum!=sn.count*m.dir)
        {
         g_log.EventOnce("mix",3600,LOG_BASIC,"ERRO_DIRECAO","posições próprias em direções opostas; gerenciamento automático suspenso, stops preservados");
         m.degraded=true;
         return;
        }
      if(sn.noStop>0) RepairStops();
      if(ExitByTick()) return;
      if((newEntry || newConf) && ExitByBar(newEntry,newConf)) return;
      double move=(g_sym.ExitPrice(m.dir)-sn.avg)*m.dir;
      double r=RDist();
      if(move>m.peakMove) m.peakMove=move;
      if(m.sl>0.0)
        {
         Partials(move,r);
         if(sn.count==0) return;
         BreakEven(move,r);
         Trailing(move,r);
         Overlap();
        }
      if(newRefine && m_blindSince==0) { TryGrid(); TryPyramid(); }
      g_risk.Publish(CurrentRisk());
      if(newEntry || m_saveNeeded || g_risk.TakeChanged()) Save();
     }
   //--- alguem removeu o stop: repoe o ultimo valido
   void              RepairStops()
     {
      double sl=m.sl;
      if(sl<=0.0) sl=g_sym.NormPrice(sn.avg-InpMaxStopATR*g_iEntry.atr*m.dir);
      if(sl<=0.0 || (g_sym.ExitPrice(m.dir)-sl)*m.dir<=0.0) { BeginClose("SEM_STOP_VALIDO"); return; }
      g_log.EventOnce("nostop",60,LOG_BASIC,"STOP_REPOSTO","posição sem stop loss; restaurando em "+DoubleToString(sl,g_sym.Digits()));
      for(int i=0;i<sn.count;i++)
         if(PositionSelectByTicket(sn.tickets[i]) && PositionGetDouble(POSITION_SL)<=0.0) g_exec.EnsureStop(sn.tickets[i],sl,PositionGetDouble(POSITION_TP));
      m.sl=sl;
     }

   //--- abertura de nova cesta --------------------------------------------
   int               OpenBasket(const SSignal &s,const SPlan &p)
     {
      if(m.active || sn.count>0) return BLOCK_DUPLICATE_ORDER;
      m.Reset();
      m.active=true;
      m.id=(long)TimeCurrent();
      m.strategy=s.strategy;
      m.mode=(p.levels>1 ? BASKET_GRID : BASKET_SINGLE);
      m.dir=s.dir; m.regime=g_regime.Current(); m.session=g_time.SessionIndex(TimeCurrent()); m.score=s.score;
      m.openTime=TimeCurrent(); m.maxLevels=p.levels;
      m.spacing=p.spacing; m.atr=p.atr; m.sl=p.sl; m.slInitial=p.sl; m.risk=p.risk;
      m.zoneTop=s.zoneTop; m.zoneBottom=s.zoneBottom;
      for(int i=0;i<SSG_MAX_LEVELS;i++) { m.price[i]=p.price[i]; m.lots[i]=p.lots[i]; }
      double tp=p.tp;
      if((s.strategy==STRAT_GRID && tp<=0.0) || p.levels>1) tp=g_sym.NormPrice(p.price[0]+InpGridBasketTargetR*(p.price[0]-p.sl));
      m.tp=tp;
      m_realized=0.0; m_openVol=-1.0; m_blindSince=0;
      g_risk.Publish(p.risk);
      int c=SendLevel(0,p.lots[0],p.sl,tp,p.room);
      if(c==BLOCK_NONE || c==BLOCK_ORDER_UNCERTAIN || m.idCount>0)
        {
         m_dayCount++; m_sesCount++;
         Save();
        }
      else Discard();
      return c;
     }

   //--- consultas e comandos -----------------------------------------------
   bool              Active() const      { return m.active; }
   bool              WaitingOrder() const { return m.active && m.intent; }
   bool              Degraded() const    { return m.active && m.degraded; }
   void              State(SBasketState &out) const { out=m; }
   void              Snap(SSnapshot &out) const     { out=sn; }
   double            NetProfit() const   { return m.active ? Net() : 0.0; }
   double            RiskNow() const     { return m.active ? CurrentRisk() : 0.0; }
   datetime          NextEntry() const   { return m_nextEntry; }
   datetime          NextTry() const     { return m_nextTry; }
   int               DayCount() const    { return m_dayCount; }
   int               SessionCount() const{ return m_sesCount; }
   void              MarkHistory()       { m_histDirty=true; g_stats.dirty=true; }
   void              RequestSave()       { Save(); }
   double            NextLevel() const   { return (m.mode==BASKET_GRID && CanExpand()) ? m.price[m.used] : 0.0; }
   static bool       SpreadTooHigh(string &why)
     {
      double sp=g_sym.Spread();
      if(InpMaxSpreadPoints>0 && g_sym.SpreadPoints()>InpMaxSpreadPoints) { why=StringFormat("%.0f pontos > %d",g_sym.SpreadPoints(),InpMaxSpreadPoints); return true; }
      if(InpMaxSpreadATR>0.0 && g_iEntry.atr>0.0 && sp>InpMaxSpreadATR*g_iEntry.atr) { why=StringFormat("%.0f%% do ATR",100.0*sp/g_iEntry.atr); return true; }
      return false;
     }
   void              CmdCloseAll(const string why)
     { Snapshot(); if(m.active && sn.count>0) BeginClose(why); g_exec.DeletePendings(); }
   void              CmdCloseDir(const int dir)
     { Snapshot(); if(m.active && m.dir==dir && sn.count>0) BeginClose(dir>0 ? "MANUAL_CLOSE_BUY" : "MANUAL_CLOSE_SELL"); }
   int               CmdCloseProfit()
     {
      Snapshot();
      int n=0;
      for(int i=0;i<sn.count;i++)
        {
         if(!PositionSelectByTicket(sn.tickets[i])) continue;
         double v=PositionGetDouble(POSITION_VOLUME);
         double p=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP)-InpCommissionPerLot*v;
         if(p>0.0 && g_exec.Close(sn.tickets[i],v)) n++;
        }
      if(n>0) { m.maxLevels=m.used; m_histDirty=true; Snapshot(); if(sn.count>0) UpdateTargets(); Save(); }
      return n;
     }
   bool              CmdBreakEven()
     {
      Snapshot();
      if(!m.active || sn.count==0) return false;
      if((g_sym.ExitPrice(m.dir)-BreakEvenPrice())*m.dir<=g_sym.StopsDistance()+g_sym.FreezeDistance()) return false;
      return ActivateBreakEven();
     }
  };

CBasketManager g_basket;

#endif
//+------------------------------------------------------------------+
