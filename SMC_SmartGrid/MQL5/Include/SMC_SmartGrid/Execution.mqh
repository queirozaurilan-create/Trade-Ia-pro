//+------------------------------------------------------------------+
//| Execution.mqh - Execution Engine                                 |
//| Regra central: apos resultado INCERTO (timeout, queda de rede)   |
//| nada e reenviado ate a corretora confirmar o que aconteceu.      |
//+------------------------------------------------------------------+
#ifndef SSG_EXECUTION_MQH
#define SSG_EXECUTION_MQH
#include "Risk.mqh"

#define EXEC_OK         0
#define EXEC_FAIL       1
#define EXEC_UNCERTAIN  2

class CExecution
  {
private:
   int               m_filling;        // indice do filling mode que funcionou

   ulong             Deviation() const
     {
      if(InpMaxDeviationPoints>0) return (ulong)InpMaxDeviationPoints;
      double d=MathMax(0.05*g_iEntry.atr,2.0*g_sym.Spread());
      return (ulong)MathMax(1.0,MathRound(d/g_sym.Point()));
     }
   static bool       IsDone(const uint rc)      { return rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_DONE_PARTIAL || rc==TRADE_RETCODE_PLACED; }
   static bool       IsRequote(const uint rc)   { return rc==TRADE_RETCODE_REQUOTE || rc==TRADE_RETCODE_PRICE_CHANGED || rc==TRADE_RETCODE_PRICE_OFF; }
   static bool       IsUncertain(const uint rc) { return rc==0 || rc==TRADE_RETCODE_TIMEOUT || rc==TRADE_RETCODE_CONNECTION || rc==TRADE_RETCODE_ERROR; }

public:
   uint              lastRetcode;
   string            lastText;

                     CExecution():m_filling(0),lastRetcode(0),lastText("") {}

   //--- ambiente ------------------------------------------------------
   int               Environment(string &why) const
     {
      why="";
      if(TerminalInfoInteger(TERMINAL_CONNECTED)==0) return BLOCK_NOT_CONNECTED;
      if(TerminalInfoInteger(TERMINAL_TRADE_ALLOWED)==0 || MQLInfoInteger(MQL_TRADE_ALLOWED)==0) return BLOCK_TRADE_NOT_ALLOWED;
      if(AccountInfoInteger(ACCOUNT_TRADE_ALLOWED)==0 || AccountInfoInteger(ACCOUNT_TRADE_EXPERT)==0) { why="conta sem permissão para robôs"; return BLOCK_TRADE_NOT_ALLOWED; }
      if(AccountInfoInteger(ACCOUNT_TRADE_MODE)==ACCOUNT_TRADE_MODE_REAL && !InpAllowRealAccount) return BLOCK_REAL_ACCOUNT;
      if(!g_time.MarketOpen(g_sym.Name(),TimeCurrent())) return BLOCK_MARKET_CLOSED;
      if(!g_sym.StopsSupported()) { why="símbolo não aceita stop na abertura"; return BLOCK_INVALID_STOP; }
      return BLOCK_NONE;
     }

   //--- abertura a mercado com SL obrigatorio -------------------------
   //--- room = perda maxima ate o stop, com custo. Conferida no preco de cada tentativa, nao no preco do plano
   int               Open(const int dir,const double lots,const double sl,const double tp,const long magic,const string comment,
                          ulong &position,double &price,double &volume,const double room,const double costPerLot)
     {
      position=0; price=0.0; volume=0.0;
      lastText="";
      double sl0=g_sym.NormPrice(sl),tp0=(tp>0.0 ? g_sym.NormPrice(tp) : 0.0);
      double firstPrice=0.0;
      int fill=m_filling;
      for(int attempt=0;attempt<=InpMaxRetries;attempt++)
        {
         //--- conta e servidor conferidos em toda tentativa: podem mudar durante a espera do requote
         if(!g_risk.SameAccount()) { lastText="conta ou servidor mudou durante o envio"; return EXEC_FAIL; }
         if(!g_sym.Tick()) { lastText="sem cotação"; return EXEC_FAIL; }
         double p=g_sym.EntryPrice(dir),ex=g_sym.ExitPrice(dir);
         if(firstPrice==0.0) firstPrice=p;
         if((p-firstPrice)*dir>(double)Deviation()*g_sym.Point()) { lastText="preço fugiu durante requote"; return EXEC_FAIL; }
         double need=costPerLot*lots-g_sym.Money(dir,lots,p,sl0);
         if(room>0.0 && need>room*1.0001)                 { lastText=StringFormat("risco no preço atual %.2f passa do permitido %.2f",need,room); return EXEC_FAIL; }
         double minD=g_sym.StopsDistance();
         if(sl0<=0.0 || (ex-sl0)*dir<=minD)               { lastText="SL dentro da distância mínima"; lastRetcode=TRADE_RETCODE_INVALID_STOPS; return EXEC_FAIL; }
         if(tp0>0.0 && (tp0-ex)*dir<=minD)                { lastText="TP dentro da distância mínima"; lastRetcode=TRADE_RETCODE_INVALID_STOPS; return EXEC_FAIL; }
         MqlTradeRequest rq;
         MqlTradeResult  rs;
         MqlTradeCheckResult ck;
         ZeroMemory(rq); ZeroMemory(rs); ZeroMemory(ck);
         rq.action=TRADE_ACTION_DEAL;
         rq.symbol=g_sym.Name();
         rq.volume=lots;
         rq.type=(dir>0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
         rq.price=g_sym.NormPrice(p);
         rq.sl=sl0; rq.tp=tp0;
         rq.deviation=Deviation();
         rq.magic=(ulong)magic;
         rq.comment=comment;
         rq.type_filling=g_sym.Filling(fill);
         if(!OrderCheck(rq,ck))
           {
            lastRetcode=ck.retcode; lastText=ck.comment;
            if(ck.retcode==TRADE_RETCODE_INVALID_FILL && fill<2) { fill++; continue; }
            return EXEC_FAIL;
           }
         if(!g_risk.RenewLock()) { lastText="outro gráfico assumiu a trava de envio"; return EXEC_FAIL; }
         if(!g_risk.SameAccount()) { lastText="conta ou servidor mudou durante o envio"; return EXEC_FAIL; }
         ResetLastError();
         bool sent=OrderSend(rq,rs);
         lastRetcode=rs.retcode; lastText=rs.comment;
         if(sent && IsDone(rs.retcode))
           {
            m_filling=fill;
            price=(rs.price>0.0 ? rs.price : p);
            volume=(rs.volume>0.0 ? rs.volume : lots);
            position=(g_risk.SameAccount() ? FindPosition(rs.order,magic,comment) : 0);
            if(position==0) return EXEC_UNCERTAIN;      // aceita, mas ainda nao visivel
            if(PositionSelectByTicket(position))
              {
               price=PositionGetDouble(POSITION_PRICE_OPEN);
               volume=PositionGetDouble(POSITION_VOLUME);
               if(PositionGetDouble(POSITION_SL)<=0.0 && !EnsureStop(position,sl0,tp0)) return g_risk.SameAccount() ? EXEC_FAIL : EXEC_UNCERTAIN;
              }
            return EXEC_OK;
           }
         if(rs.retcode==TRADE_RETCODE_INVALID_FILL && fill<2) { fill++; continue; }
         if(IsRequote(rs.retcode)) { Sleep(200); continue; }
         if(IsUncertain(rs.retcode)) return EXEC_UNCERTAIN;
         return EXEC_FAIL;
        }
      return EXEC_FAIL;
     }
   //--- posicao sem stop e inaceitavel: tenta anexar; se falhar, encerra
   bool              EnsureStop(const ulong ticket,const double sl,const double tp)
     {
      for(int i=0;i<3;i++)
        {
         if(!g_risk.SameAccount()) return false;
         if(Modify(ticket,sl,tp)) return true;
         Sleep(150);
        }
      g_log.Alarm("BLOCK_INVALID_STOP","corretora não anexou o stop; posição "+IntegerToString((long)ticket)+" será encerrada");
      double v=0.0;
      if(PositionSelectByTicket(ticket)) v=PositionGetDouble(POSITION_VOLUME);
      if(v>0.0 && !Close(ticket,v)) g_log.Alarm("ERRO_CRITICO","falha ao encerrar posição sem stop "+IntegerToString((long)ticket));
      return false;
     }
   static ulong      FindPosition(const ulong order,const long magic,const string comment)
     {
      if(order>0 && PositionSelectByTicket(order) && PositionGetString(POSITION_SYMBOL)==g_sym.Name() && PositionGetInteger(POSITION_MAGIC)==magic) return order;
      for(int i=PositionsTotal()-1;i>=0;i--)
        {
         ulong t=PositionGetTicket(i);
         if(t==0) continue;
         if(PositionGetString(POSITION_SYMBOL)!=g_sym.Name() || PositionGetInteger(POSITION_MAGIC)!=magic) continue;
         if(PositionGetString(POSITION_COMMENT)==comment) return t;
        }
      return 0;
     }

   //--- a posicao selecionada e deste robo? Numero igual em outra conta, ativo ou magic nao serve
   static bool       MineSelected()
     {
      long mg=PositionGetInteger(POSITION_MAGIC);
      return (PositionGetString(POSITION_SYMBOL)==g_sym.Name() && mg>=InpMagicNumber && mg<InpMagicNumber+SSG_MAGIC_SPAN);
     }
   //--- conta e servidor conferidos em toda ordem que mexe em posicao, e de novo a cada tentativa
   bool              Here()
     {
      if(g_risk.SameAccount()) return true;
      lastText="conta ou servidor mudou; nada foi enviado";
      return false;
     }

   //--- SL/TP: nunca altera se estiver na zona de freeze --------------
   bool              Modify(const ulong ticket,const double sl,const double tp)
     {
      if(!Here() || !PositionSelectByTicket(ticket) || !MineSelected()) return false;
      int dir=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY ? 1 : -1);
      double csl=PositionGetDouble(POSITION_SL),ctp=PositionGetDouble(POSITION_TP);
      double nsl=(sl>0.0 ? g_sym.NormPrice(sl) : 0.0),ntp=(tp>0.0 ? g_sym.NormPrice(tp) : 0.0);
      double half=g_sym.Point()*0.5;
      if(MathAbs(csl-nsl)<half && MathAbs(ctp-ntp)<half) return true;
      double ex=g_sym.ExitPrice(dir);
      double minD=g_sym.StopsDistance(),fr=g_sym.FreezeDistance();
      if(nsl>0.0 && (ex-nsl)*dir<=minD) { lastText="SL muito próximo do preço"; return false; }
      if(ntp>0.0 && (ntp-ex)*dir<=minD) { lastText="TP muito próximo do preço"; return false; }
      if(fr>0.0 && ((csl>0.0 && MathAbs(ex-csl)<=fr) || (ctp>0.0 && MathAbs(ctp-ex)<=fr))) { lastText="freeze level"; return false; }
      MqlTradeRequest rq;
      MqlTradeResult  rs;
      ZeroMemory(rq); ZeroMemory(rs);
      rq.action=TRADE_ACTION_SLTP;
      rq.position=ticket;
      rq.symbol=g_sym.Name();
      rq.sl=nsl; rq.tp=ntp;
      rq.magic=(ulong)PositionGetInteger(POSITION_MAGIC);
      if(!Here()) return false;
      bool sent=OrderSend(rq,rs);
      lastRetcode=rs.retcode; lastText=rs.comment;
      return (sent && (IsDone(rs.retcode) || rs.retcode==TRADE_RETCODE_NO_CHANGES));
     }
   bool              Close(const ulong ticket,const double volume)
     {
      int fill=m_filling;
      for(int attempt=0;attempt<=InpMaxRetries;attempt++)
        {
         if(!Here()) return false;                                 // em outra conta, posicao ausente nao quer dizer encerrada
         if(!PositionSelectByTicket(ticket)) return true;          // ja encerrada
         if(!MineSelected()) return false;
         if(!g_sym.Tick()) return false;
         int dir=(PositionGetInteger(POSITION_TYPE)==POSITION_TYPE_BUY ? 1 : -1);
         double have=PositionGetDouble(POSITION_VOLUME);
         MqlTradeRequest rq;
         MqlTradeResult  rs;
         ZeroMemory(rq); ZeroMemory(rs);
         rq.action=TRADE_ACTION_DEAL;
         rq.position=ticket;
         rq.symbol=g_sym.Name();
         rq.volume=MathMin(volume,have);
         rq.type=(dir>0 ? ORDER_TYPE_SELL : ORDER_TYPE_BUY);
         rq.price=g_sym.NormPrice(g_sym.ExitPrice(dir));
         rq.deviation=Deviation()*3;                               // sair tem prioridade sobre preco
         rq.magic=(ulong)PositionGetInteger(POSITION_MAGIC);
         rq.comment=PositionGetString(POSITION_COMMENT);
         rq.type_filling=g_sym.Filling(fill);
         if(!Here()) return false;
         bool sent=OrderSend(rq,rs);
         lastRetcode=rs.retcode; lastText=rs.comment;
         if(sent && IsDone(rs.retcode)) { m_filling=fill; return true; }
         if(rs.retcode==TRADE_RETCODE_INVALID_FILL && fill<2) { fill++; continue; }
         if(IsRequote(rs.retcode)) { Sleep(150); continue; }
         return false;                                             // tentado de novo no proximo ciclo
        }
      return false;
     }
   //--- o EA nao usa pendentes; qualquer uma com seu magic e removida
   int               DeletePendings() const
     {
      int left=0;
      for(int i=OrdersTotal()-1;i>=0;i--)
        {
         if(!g_risk.SameAccount()) return left+1;
         ulong t=OrderGetTicket(i);
         if(t==0) { left++; continue; }              // ordem ilegivel conta como em transito
         if(OrderGetString(ORDER_SYMBOL)!=g_sym.Name()) continue;
         long m=OrderGetInteger(ORDER_MAGIC);
         if(m<InpMagicNumber || m>=InpMagicNumber+SSG_MAGIC_SPAN) continue;
         long type=OrderGetInteger(ORDER_TYPE);
         if(type==ORDER_TYPE_BUY || type==ORDER_TYPE_SELL) { left++; continue; }   // ordem a mercado em transito
         MqlTradeRequest rq;
         MqlTradeResult  rs;
         ZeroMemory(rq); ZeroMemory(rs);
         rq.action=TRADE_ACTION_REMOVE;
         rq.order=t;
         if(!g_risk.SameAccount() || !OrderSend(rq,rs)) left++;
        }
      return left;
     }
  };

CExecution g_exec;

#endif
//+------------------------------------------------------------------+
