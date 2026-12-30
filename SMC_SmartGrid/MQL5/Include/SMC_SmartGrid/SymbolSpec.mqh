//+------------------------------------------------------------------+
//| SymbolSpec.mqh - especificacoes reais do simbolo e da conta      |
//| Nenhum valor de contrato, tick ou lote e presumido.              |
//+------------------------------------------------------------------+
#ifndef SSG_SYMBOL_MQH
#define SSG_SYMBOL_MQH
#include "Logger.mqh"
#include "PresetList.mqh"

class CSymbolSpec
  {
private:
   string            m_sym;
   int               m_asset;
   double            m_point,m_tickSize,m_contract;
   double            m_volMin,m_volMax,m_volStep,m_volLimit;
   int               m_digits,m_volDigits;
   double            m_moneyFactor;     // 100 em conta cent, 1 nas demais
   bool              m_hedging;

public:
   double            bid,ask;
   long              msc;               // hora do ultimo tick, em milissegundos

                     CSymbolSpec():m_sym(""),m_asset(ASSET_OTHER),m_point(0),m_tickSize(0),m_contract(0),m_volMin(0),m_volMax(0),m_volStep(0),m_volLimit(0),m_digits(0),m_volDigits(2),m_moneyFactor(1.0),m_hedging(true),bid(0),ask(0),msc(0) {}

   static int        DetectAsset(const string sym)
     {
      string u=sym;
      StringToUpper(u);
      if(StringFind(u,"BTCUSD")>=0) return ASSET_BTC;
      if(StringFind(u,"ETHUSD")>=0) return ASSET_ETH;
      if(StringFind(u,"XAUUSD")>=0 || StringFind(u,"GOLD")==0) return ASSET_XAU;
      return ASSET_OTHER;
     }
   static bool       IsCentCurrency(const string cur)
     {
      return (cur=="USC" || cur=="EUC" || cur=="GBC" || cur=="CENT" || cur=="USDC." || cur=="USc" || cur=="EUc" || cur=="GBc");
     }
   bool              Init(const string sym)
     {
      m_sym=sym;
      m_asset=DetectAsset(sym);
      m_hedging=(AccountInfoInteger(ACCOUNT_MARGIN_MODE)==ACCOUNT_MARGIN_MODE_RETAIL_HEDGING);
      m_moneyFactor=IsCentCurrency(AccountInfoString(ACCOUNT_CURRENCY)) ? 100.0 : 1.0;
      return Refresh();
     }
   bool              Refresh()
     {
      m_point   =SymbolInfoDouble(m_sym,SYMBOL_POINT);
      m_tickSize=SymbolInfoDouble(m_sym,SYMBOL_TRADE_TICK_SIZE);
      m_contract=SymbolInfoDouble(m_sym,SYMBOL_TRADE_CONTRACT_SIZE);
      m_volMin  =SymbolInfoDouble(m_sym,SYMBOL_VOLUME_MIN);
      m_volMax  =SymbolInfoDouble(m_sym,SYMBOL_VOLUME_MAX);
      m_volStep =SymbolInfoDouble(m_sym,SYMBOL_VOLUME_STEP);
      m_volLimit=SymbolInfoDouble(m_sym,SYMBOL_VOLUME_LIMIT);
      m_digits  =(int)SymbolInfoInteger(m_sym,SYMBOL_DIGITS);
      if(m_tickSize<=0.0) m_tickSize=m_point;
      m_volDigits=0;
      double st=m_volStep;
      while(m_volDigits<8 && st>0.0 && MathAbs(st-MathRound(st))>1e-9) { st*=10.0; m_volDigits++; }
      return (m_point>0.0 && m_volMin>0.0 && m_volStep>0.0 && m_contract>0.0);
     }
   bool              Tick()
     {
      MqlTick t;
      if(!SymbolInfoTick(m_sym,t)) return false;
      if(t.bid<=0.0 || t.ask<=0.0 || t.ask<t.bid) return false;
      bid=t.bid; ask=t.ask;
      msc=(t.time_msc>0 ? (long)t.time_msc : (long)t.time*1000);
      return true;
     }
   string            Name() const        { return m_sym; }
   int               Asset() const       { return m_asset; }
   bool              Crypto() const { return (m_asset==ASSET_BTC || m_asset==ASSET_ETH); }   // negociado 24x7
   double            Point() const       { return m_point; }
   int               Digits() const      { return m_digits; }
   double            VolMin() const      { return m_volMin; }
   double            VolMax() const      { return m_volMax; }
   double            VolLimit() const    { return m_volLimit; }
   double            Contract() const    { return m_contract; }
   double            MoneyFactor() const { return m_moneyFactor; }
   bool              IsCent() const      { return m_moneyFactor>1.0; }
   bool              Hedging() const     { return m_hedging; }
   double            Spread() const      { return ask-bid; }
   double            SpreadPoints() const{ return m_point>0.0 ? (ask-bid)/m_point : 0.0; }
   double            EntryPrice(const int dir) const { return dir>0 ? ask : bid; }
   double            ExitPrice(const int dir) const  { return dir>0 ? bid : ask; }

   double            NormPrice(const double p) const
     {
      if(m_tickSize<=0.0) return NormalizeDouble(p,m_digits);
      return NormalizeDouble(MathRound(p/m_tickSize)*m_tickSize,m_digits);
     }
   //--- sempre arredonda para baixo: arredondar para cima aumentaria o risco
   double            NormLots(const double lots) const
     {
      if(m_volStep<=0.0 || lots<=0.0) return 0.0;
      double v=MathFloor(lots/m_volStep+1e-7)*m_volStep;
      if(v>m_volMax) v=m_volMax;
      v=NormalizeDouble(v,m_volDigits);
      if(v<m_volMin-1e-9) return 0.0;
      return v;
     }
   double            StopsDistance() const
     { return (double)SymbolInfoInteger(m_sym,SYMBOL_TRADE_STOPS_LEVEL)*m_point; }
   double            FreezeDistance() const
     { return (double)SymbolInfoInteger(m_sym,SYMBOL_TRADE_FREEZE_LEVEL)*m_point; }

   //--- resultado financeiro de 'lots' entre dois precos, na moeda da conta
   double            Money(const int dir,const double lots,const double open,const double close) const
     {
      double p=0.0;
      ENUM_ORDER_TYPE type=(dir>0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
      if(OrderCalcProfit(type,m_sym,lots,open,close,p)) return p;
      double diff=(close-open)*dir;
      double tv=SymbolInfoDouble(m_sym,diff>=0.0 ? SYMBOL_TRADE_TICK_VALUE_PROFIT : SYMBOL_TRADE_TICK_VALUE_LOSS);
      if(tv<=0.0) tv=SymbolInfoDouble(m_sym,SYMBOL_TRADE_TICK_VALUE);
      if(m_tickSize<=0.0) return 0.0;
      return diff/m_tickSize*tv*lots;
     }
   //--- valor financeiro de 1 unidade de preco para 1 lote
   double            ValuePerPrice() const
     {
      double p=(bid>0.0 ? bid : SymbolInfoDouble(m_sym,SYMBOL_BID));
      if(p<=0.0) return 0.0;
      double step=p*0.01;
      return MathAbs(Money(1,1.0,p,p+step))/step;
     }
   double            MarginPerLot(const int dir) const
     {
      double m=0.0;
      ENUM_ORDER_TYPE type=(dir>0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL);
      if(OrderCalcMargin(type,m_sym,1.0,EntryPrice(dir),m)) return m;
      return -1.0;
     }
   double            NotionalPerLot() const { return ValuePerPrice()*bid; }
   //--- notional de uma posicao qualquer da conta
   static double     PositionNotional(const string sym,const double lots,const double price)
     {
      double p=0.0;
      if(price<=0.0) return 0.0;
      if(!OrderCalcProfit(ORDER_TYPE_BUY,sym,lots,price,price*1.01,p)) return 0.0;
      return MathAbs(p)*100.0;
     }
   //--- filling mode preferido e alternativo
   ENUM_ORDER_TYPE_FILLING Filling(const int attempt) const
     {
      long flags=SymbolInfoInteger(m_sym,SYMBOL_FILLING_MODE);
      long exec=SymbolInfoInteger(m_sym,SYMBOL_TRADE_EXEMODE);
      bool fok=((flags & SYMBOL_FILLING_FOK)!=0);
      bool ioc=((flags & SYMBOL_FILLING_IOC)!=0);
      if(attempt==0)
        {
         if(ioc) return ORDER_FILLING_IOC;
         if(fok) return ORDER_FILLING_FOK;
         return (exec==SYMBOL_TRADE_EXECUTION_EXCHANGE ? ORDER_FILLING_RETURN : ORDER_FILLING_FOK);
        }
      if(attempt==1) return (ioc ? ORDER_FILLING_FOK : ORDER_FILLING_IOC);
      return ORDER_FILLING_RETURN;
     }
   bool              DirectionAllowed(const int dir) const
     {
      long mode=SymbolInfoInteger(m_sym,SYMBOL_TRADE_MODE);
      if(mode==SYMBOL_TRADE_MODE_FULL) return true;
      if(mode==SYMBOL_TRADE_MODE_LONGONLY)  return (dir>0);
      if(mode==SYMBOL_TRADE_MODE_SHORTONLY) return (dir<0);
      return false;
     }
   bool              StopsSupported() const
     { return ((SymbolInfoInteger(m_sym,SYMBOL_ORDER_MODE) & SYMBOL_ORDER_SL)!=0); }
   string            MoneyText(const double v) const
     {
      string s=DoubleToString(MathAbs(v),2);
      int dot=StringFind(s,".");
      string ip=StringSubstr(s,0,dot),dp=StringSubstr(s,dot+1),out="";
      int n=StringLen(ip);
      for(int i=0;i<n;i++)
        {
         if(i>0 && (n-i)%3==0) out+=".";
         out+=StringSubstr(ip,i,1);
        }
      string cur=(m_moneyFactor>1.0 ? "¢" : (AccountInfoString(ACCOUNT_CURRENCY)=="USD" ? "$" : AccountInfoString(ACCOUNT_CURRENCY)+" "));
      return (v<-0.004 ? "-" : "")+cur+out+","+dp;
     }
   string            SignedMoney(const double v) const { return (v>0.004 ? "+" : "")+MoneyText(v); }
  };

CSymbolSpec g_sym;

//--- o arquivo .set identifica a regra e o ativo. Sem ele, o robo so cuida do que ja esta aberto
bool PresetOk(string &why)
  {
   if(InpPresetId=="") { why="em F7, aba Parâmetros de entrada, clique em Carregar"; return false; }
   string id=InpPresetId;
   StringToUpper(id);
   int a=g_sym.Asset();
   string need=(a==ASSET_BTC ? "BTC_" : (a==ASSET_ETH ? "ETH_" : (a==ASSET_XAU ? "XAU_" : "")));
   if(need!="" && StringFind(id,need)!=0) { why="o preset "+InpPresetId+" não é deste ativo"; return false; }
#ifdef SSG_TESTE
   if(StringFind(id,"_TESTE")>0) return true;        // so nos cenarios do simulador; nao existe no robo compilado
#endif
   string t=PresetTable(),k=";"+InpPresetId+"|";
   int p=StringFind(t,k);
   if(p<0) { why="o preset "+InpPresetId+" não existe nesta versão"; return false; }
   string mine=IntegerToString((int)InpStrategyMode)+"|"+IntegerToString((int)InpEntryTimeframe)+";";
   if(StringSubstr(t,p+StringLen(k),StringLen(mine))!=mine) { why="estratégia ou tempo diferente do preset "+InpPresetId; return false; }
   return true;
  }

#endif
//+------------------------------------------------------------------+
