//+------------------------------------------------------------------+
//| GERADO por tools/gerar_pronto.py: nao editar
//| SMC_SmartGrid_BTC_GRID_PRONTO.mq5                                     |
//| TRADE IA PRO (SMC SMART GRID SNIPER EA)                          |
//|                                                                  |
//| Sem DLL, sem WebRequest, sem licenca, sem prazo de expiracao.    |
//| Nenhum resultado financeiro e garantido. Teste em conta demo.    |
//+------------------------------------------------------------------+
#property copyright "SMC SMART GRID SNIPER EA"
#property version   "1.76"
#property description "EA adaptativo: SMC, regime de mercado, Smart Grid com risco limitado e pirâmide."
#property description "Sem martingale. Todo risco é calculado antes da primeira entrada."
#property strict

#include <SMC_SmartGrid/Inputs_BTC_GRID.mqh>   // tem o mesmo guarda do Inputs.mqh: so este vale
#include <SMC_SmartGrid/Visuals.mqh>

//--- sinal aguardando refinamento no timeframe menor
struct SPending
  {
   bool              active;
   int               bars;
   SSignal           sig;
  };

SPending  g_pending;
bool      g_recovered=false;
bool      g_flagEntry=false,g_flagConf=false,g_flagTrend=false,g_flagMacro=false;
datetime  g_refineBar=0,g_macroBar=0;
double    g_token=0.0;
string    g_instVar="";
datetime  g_lastMinute=0;
bool      g_started=false;
SPlan     g_plan;                            // plano da ultima tentativa de ordem, para o diagnostico
bool      g_planned=false;
int       g_planCode=BLOCK_NONE;
bool      g_early[3]={false,false,false};   // candles analisados pelo relogio, antes do primeiro preco

//+------------------------------------------------------------------+
//| Protecao contra duas instancias no mesmo simbolo/magic           |
//+------------------------------------------------------------------+
bool AcquireInstance()
  {
   g_instVar=AccountSpace()+"INST_"+IntegerToString(InpMagicNumber)+"_"+_Symbol;
   MathSrand((uint)(GetMicrosecondCount()%2147483647));
   g_token=(double)((ulong)ChartID()%1000003)*32768.0+MathRand()+1.0;
   //--- faixas de magic (base a base+9) que se cruzam no mesmo ativo misturariam posicoes
   string pre=AccountSpace()+"INST_",old=OldSpace()+"INST_";
   if(StringLen(g_instVar)>SSG_MAX_GV-2) { Print("SSG: nome do ativo longo demais para as variáveis do terminal"); return false; }
   for(int i=GlobalVariablesTotal()-1;i>=0;i--)
     {
      string n=GlobalVariableName(i),rest=StringSubstr(n,StringLen(pre));
      double beat0=0.0;
      if(StringFind(n,old)==0 && StringSubstr(n,StringLen(n)-2)=="_T" && GlobalVariableGet(n,beat0) && (double)(long)TimeLocal()-beat0<20.0)
        { Alert("SSG: há um gráfico com versão antiga do robô nesta conta. Atualize todos os gráficos para a mesma versão"); return false; }
      int p=StringFind(rest,"_");
      double t=0.0;
      if(StringFind(n,pre)!=0 || p<=0 || StringSubstr(rest,p+1)!=_Symbol) continue;
      long other=StringToInteger(StringSubstr(rest,0,p));
      if(other==InpMagicNumber || MathAbs((double)(other-InpMagicNumber))>=SSG_MAGIC_SPAN) continue;
      if(GlobalVariableGet(n+"_T",t) && (double)(long)TimeLocal()-t<20.0)
        { Print("SSG: magic ",InpMagicNumber," cruza a faixa do magic ",other," já ativo em ",_Symbol); return false; }
     }
   double mark=0.0;
   if(GlobalVariableGet(AccountSpace()+"SRV",mark) && mark!=ServerMark())
     { Alert("SSG: já existe neste MT5 o estado de outro servidor com a mesma marca. Use outra instalação do MT5 para esta conta"); return false; }
   if(mark==0.0) GlobalVariableSet(AccountSpace()+"SRV",ServerMark());
   if(!GlobalVariableCheck(g_instVar))      GlobalVariableTemp(g_instVar);
   if(!GlobalVariableCheck(g_instVar+"_T")) GlobalVariableTemp(g_instVar+"_T");
   double owner=0.0,beat=0.0;
   if(!GlobalVariableGet(g_instVar,owner)) return false;
   if(GlobalVariableGet(g_instVar+"_T",beat) && owner!=0.0 && (double)(long)TimeLocal()-beat<20.0) return false;
   GlobalVariableSet(g_instVar+"_T",(double)(long)TimeLocal());       // hora antes do dono: quem chega depois ja ve ativo
   return GlobalVariableSetOnCondition(g_instVar,g_token,owner);      // so um grafico consegue
  }
void Heartbeat() { GlobalVariableSet(g_instVar+"_T",(double)(long)TimeLocal()); }
void ReleaseInstance()
  {
   double owner=0.0;
   if(g_instVar!="" && GlobalVariableGet(g_instVar,owner) && owner==g_token)
     { GlobalVariableDel(g_instVar); GlobalVariableDel(g_instVar+"_T"); }
  }

//+------------------------------------------------------------------+
bool     g_rawClose=false,g_rawEmergency=false;
datetime g_rawAt=0;
string g_videoNote="";          // ultima etapa da regra do video ja registrada
int OnInit()
  {
   string err="";
   if(!ValidateInputs(err)) { Print("SSG: configuração inválida: ",err); return INIT_PARAMETERS_INCORRECT; }
   LoadProfile();
   g_view.signal=0; g_view.lastDir=0; g_view.lastEngine=STRAT_NONE; g_view.lastTime=0; g_view.lastCode=BLOCK_NONE; g_gridOn=true; g_view.gate=BLOCK_NONE; g_view.block=BLOCK_NONE; g_view.detail=""; g_view.decision="Iniciando análise"; g_view.score=0.0; g_view.strategy=STRAT_NONE; g_view.dir=0; g_view.ready=false;
   g_pending.active=false; g_pending.bars=0; g_pending.sig.Reset();
   if(!g_sym.Init(_Symbol)) { Print("SSG: especificações do símbolo indisponíveis"); return INIT_FAILED; }
   if(g_sym.Asset()==ASSET_OTHER && !InpAllowOtherSymbols)
     { Print("SSG: ",_Symbol," não é BTCUSD, ETHUSD nem XAUUSD; habilite InpAllowOtherSymbols para usar mesmo assim"); return INIT_FAILED; }
   if(!AcquireInstance())
     { Alert("SSG: já existe uma instância ativa em ",_Symbol," com o magic ",InpMagicNumber); g_instVar=""; return INIT_FAILED; }
   g_time.Refresh();
   g_log.Init(_Symbol);
   if(!g_iEntry.Init(_Symbol,InpEntryTimeframe) || !g_iConf.Init(_Symbol,InpConfirmTimeframe) || !g_iTrend.Init(_Symbol,InpTrendTimeframe) ||
      (InpUseMacroFilter && !g_iMacro.Init(_Symbol,InpMacroTimeframe)) || !g_risk.Init(g_token))
     { Print("SSG: falha ao criar indicadores, erro ",GetLastError()); return INIT_FAILED; }
   g_sEntry.Init(_Symbol,InpEntryTimeframe,InpSwingLookback,InpInternalLookback);
   g_sConf.Init(_Symbol,InpConfirmTimeframe,InpSwingLookback,InpInternalLookback);
   g_sTrend.Init(_Symbol,InpTrendTimeframe,InpSwingLookback,InpInternalLookback);
   g_video.Reset(); g_videoNote="";
   g_flagEntry=true; g_flagConf=true; g_flagTrend=true; g_flagMacro=InpUseMacroFilter;
   g_recovered=false; g_started=true;
   g_rawClose=false; g_rawEmergency=false;
   g_basket.MarkFromFile();
   if(InpStartInAnalysis && MQLInfoInteger(MQL_TESTER)==0) { g_basket.paused=true; g_basket.armed=false; }     // Recover() confirma
   g_dash.Create();
   g_vis.Init();
   EventSetTimer(1);
   g_log.Event(LOG_BASIC,"INICIO",StringFormat("v%s perfil %s | conta %s %s%s | lote %.3f..%.2f passo de %.3f | contrato %.2f | alavancagem 1:%d",
               SSG_VERSION,EnumToString(InpTradingProfile),AccountInfoString(ACCOUNT_CURRENCY),g_sym.Hedging() ? "hedging" : "netting (modo entrada única)",
               g_sym.IsCent() ? " cent" : "",g_sym.VolMin(),g_sym.VolMax(),SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP),g_sym.Contract(),(int)AccountInfoInteger(ACCOUNT_LEVERAGE)));
   string noPreset="";
   if(!PresetOk(noPreset))
     {
      g_view.gate=BLOCK_NO_PRESET;
      g_view.decision=BlockToText(BLOCK_NO_PRESET)+": "+noPreset+".";
      g_log.Alarm("BLOCK_NO_PRESET",BlockToText(BLOCK_NO_PRESET)+" ("+noPreset+"). O robô não abre operação; posições já abertas continuam protegidas");
     }
   else g_log.Event(LOG_BASIC,"PRESET",InpPresetId);
   if(CSignalEngine::Enabled(STRAT_IMPULSE))
     {
      if(!g_sym.Crypto())                  g_log.Event(LOG_BASIC,"AVISO","a estratégia Impulso não mostrou vantagem no ouro (docs/PARECER_RESPOSTA.md)");
      if(InpEntryTimeframe!=PERIOD_H4 && !(InpEntryTimeframe==PERIOD_H1 && InpImpulseH4Filter))
                                           g_log.Event(LOG_BASIC,"AVISO","a estratégia Impulso foi validada em H4, e em H1 com o filtro do H4; timeframe atual "+EnumToString(InpEntryTimeframe));
     }
   if(CSignalEngine::Enabled(STRAT_DAY) && (InpEntryTimeframe!=PERIOD_M5 || g_sym.Asset()!=ASSET_BTC))
      g_log.Event(LOG_BASIC,"AVISO","o Day trade M15/M5 é experimental e só teve resultado no BTC, com entrada em M5 (docs/V140_RESULTADO.md)");
   if(CSignalEngine::Enabled(STRAT_VIDEO))
      g_log.Event(LOG_BASIC,"AVISO","a Regra do vídeo é experimental e ainda não foi medida em preço real (docs/V176_RESULTADO.md)");
   if(CSignalEngine::Enabled(STRAT_SCORE) && InpScoreEntry==SCORE_ENTRY_FORCE && InpEntryTimeframe!=PERIOD_H4)
      g_log.Event(LOG_BASIC,"AVISO","a Pontuação por nota perdeu dinheiro de M1 a H1 nos testes; use H4 (docs/PONTUACAO_RESULTADO.md)");
   if(CSignalEngine::Enabled(STRAT_SCORE) && InpScoreEntry==SCORE_ENTRY_PULLBACK && InpEntryTimeframe!=PERIOD_M15)
      g_log.Event(LOG_BASIC,"AVISO","a entrada por recuo foi testada em M15; timeframe atual "+EnumToString(InpEntryTimeframe));
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   EventKillTimer();
   if(g_started)
     {
      if(g_recovered) g_basket.RequestSave();
      g_stats.Report();
      g_log.Event(LOG_BASIC,"BLOQUEIOS",g_log.BlockSummary(10));
      g_log.Event(LOG_BASIC,"FIM","motivo "+IntegerToString(reason));
     }
   g_dash.Destroy();
   g_vis.Deinit();
   g_iEntry.Deinit(); g_iConf.Deinit(); g_iTrend.Deinit(); g_iMacro.Deinit();
   g_risk.Deinit();
   g_log.Shutdown();
   ReleaseInstance();
  }

//+------------------------------------------------------------------+
//| Atualiza a analise apenas em candle novo de cada timeframe       |
//+------------------------------------------------------------------+
bool UpdateAnalysis(bool &newEntry,bool &newConf,bool &newRefine)
  {
   newEntry=false; newConf=false; newRefine=false;
   bool regime=false;
   if(g_sTrend.Update()) g_flagTrend=true;
   if(g_flagTrend && g_sTrend.Ready() && g_iTrend.Update()) { g_flagTrend=false; regime=true; }
   if(g_sConf.Update()) g_flagConf=true;
   if(g_flagConf && g_sConf.Ready() && g_iConf.Update()) { g_flagConf=false; newConf=true; regime=true; }
   if(InpUseMacroFilter)
     {
      datetime t=iTime(_Symbol,InpMacroTimeframe,0);
      if(t!=g_macroBar) { g_macroBar=t; g_flagMacro=true; }
      if(g_flagMacro && g_iMacro.Update()) { g_flagMacro=false; regime=true; }
     }
   if(g_sEntry.Update()) g_flagEntry=true;
   if(g_flagEntry && g_sEntry.Ready() && g_iEntry.Update()) { g_flagEntry=false; newEntry=true; }
   bool ready=(g_iTrend.ready && g_iConf.ready && g_iEntry.ready && g_sTrend.Ready() && g_sConf.Ready() && g_sEntry.Ready());
   if(ready && regime) g_regime.Update(newConf);
   datetime rb=iTime(_Symbol,InpRefineTimeframe,0);
   if(rb!=0 && rb!=g_refineBar) { g_refineBar=rb; newRefine=true; }
   g_view.ready=ready;
   return ready;
  }

//+------------------------------------------------------------------+
//| Filtros de ambiente. Retorna BLOCK_NONE quando pode entrar       |
//+------------------------------------------------------------------+
int SessionGate(string &why)
  {
   datetime now=TimeCurrent();
   if(g_sym.Crypto())
     {
      if(!InpEnableWeekendTrading && g_time.IsWeekendUTC(now)) return BLOCK_WEEKEND;
      if(!InpEnableSessionFilter) return BLOCK_NONE;
      if(InpBTCActiveSessions && (g_time.SessionMask(now) & (SES_LONDON|SES_NEWYORK))==0) return BLOCK_SESSION;
      if(InpLowLiquidityVolume>0.0)
        {
         double recent=0.0,avg=0.0;
         int n=MathMin(g_sEntry.BarsCount(),SSG_WINDOW);
         MqlRates r;
         for(int i=0;i<n;i++)
            if(g_sEntry.Bar(i,r)) { avg+=(double)r.tick_volume; if(i<6) recent+=(double)r.tick_volume; }
         if(n>=60 && avg>0.0 && recent/6.0<InpLowLiquidityVolume*avg/n) { why=StringFormat("liquidez em %.0f%% da média",100.0*recent/6.0/(avg/n)); return BLOCK_SESSION; }
        }
      return BLOCK_NONE;
     }
   int w=g_time.MinutesToWeekend(now);
   if(w<0 || (InpCloseBeforeWeekend && w<=InpWeekendCloseMinutes+60)) return BLOCK_WEEKEND;
   if(InpEnableRollover && g_time.NearRollover(now,InpRolloverBefore,InpRolloverAfter)) return BLOCK_ROLLOVER;
   if(!InpEnableSessionFilter) return BLOCK_NONE;
   int m=g_time.SessionMask(now);
   if(InpOnlyOverlap) return ((m & SES_LONDON)!=0 && (m & SES_NEWYORK)!=0) ? BLOCK_NONE : BLOCK_SESSION;
   if(InpSessionAsia && (m & SES_ASIA)!=0)       return BLOCK_NONE;
   if(InpSessionLondon && (m & SES_LONDON)!=0)   return BLOCK_NONE;
   if(InpSessionNewYork && (m & SES_NEWYORK)!=0) return BLOCK_NONE;
   why=g_time.SessionName(now);
   return BLOCK_SESSION;
  }

int EntryGate(double &factor,string &why)
  {
   factor=1.0; why="";
   if(!InpEnableTrading) return BLOCK_DISABLED;
   if(!PresetOk(why))    return BLOCK_NO_PRESET;
   g_basket.CheckArm();
   if(g_basket.paused)   return BLOCK_PAUSED;
   if(g_basket.hold)     return BLOCK_HOLD;
   if(g_basket.Degraded()) return BLOCK_RECOVERY;
   if(g_risk.Halfway()) { why="importação dos dados antigos em andamento"; return BLOCK_RECOVERY; }
   int c=g_exec.Environment(why);
   if(c!=BLOCK_NONE) return c;
   c=g_risk.LockBlock();
   if(c!=BLOCK_NONE) return c;
   if(g_basket.Active()) { why="cesta em andamento"; return BLOCK_MAX_POSITIONS; }
   if(!g_sym.Hedging() && PositionSelect(_Symbol)) return BLOCK_FOREIGN_POSITION;
   c=SessionGate(why);
   if(c!=BLOCK_NONE) return c;
   c=g_news.Check(TimeCurrent(),factor,why);
   if(c!=BLOCK_NONE) return c;
   if(CBasketManager::SpreadTooHigh(why)) return BLOCK_HIGH_SPREAD;
   if(TimeCurrent()<g_basket.NextEntry()) { why="até "+TimeToString(g_basket.NextEntry(),TIME_MINUTES); return BLOCK_COOLDOWN; }
   if(TimeCurrent()<g_basket.NextTry())   { why="aguardando após recusa"; return BLOCK_COOLDOWN; }
   if(g_prof.maxTradesDay>0 && g_basket.DayCount()>=g_prof.maxTradesDay)             return BLOCK_MAX_TRADES_DAY;
   if(g_prof.maxTradesSession>0 && g_basket.SessionCount()>=g_prof.maxTradesSession) return BLOCK_MAX_TRADES_SESSION;
   if(g_regime.Current()==REGIME_HIGH_VOL) factor*=InpHighVolRiskFactor;
   return BLOCK_NONE;
  }

//+------------------------------------------------------------------+
//| Diagnostico: uma linha por sinal identificado, com o destino     |
//+------------------------------------------------------------------+
bool BasketSplit() { return InpGridAllEngines && InpGridMode!=GRID_OFF && g_gridOn && g_sym.Hedging(); }
string Sep(const double v,const int d) { return ";"+DoubleToString(v,d); }
void SignalRow(const SSignal &s,const int code,const string why)
  {
   SPlan p;
   p.Reset();
   int pc=BLOCK_NONE;
   string pw="";
   if(g_planned) { p=g_plan; pc=g_planCode; g_planned=false; }
   else if(InpSignalLog && g_log.Csv()) pc=g_risk.BuildPlan(s,1.0,p,pw,BasketSplit());
   string line="";
   if(InpSignalLog && g_log.Csv())
     {
      int dg=g_sym.Digits();
      double entry=(p.price[0]>0.0 ? p.price[0] : s.refPrice),sl=(p.sl>0.0 ? p.sl : s.sl),dist=MathAbs(entry-sl),base=g_risk.SizingBase();
      string way=(code==BLOCK_NONE ? "APROVADO" : "RECUSADO");
      line=TimeToString(TimeCurrent(),TIME_DATE|TIME_SECONDS)+";"+_Symbol+";"+SSG_VERSION+";"+InpPresetId+";"+
           IntegerToString((long)s.barTime)+"-"+IntegerToString(s.strategy)+(s.dir>0 ? "C" : "V")+";"+StrategyToString(s.strategy)+";"+(StrategyApproved(s.strategy) ? "aprovado" : "experimental")+";"+
           (s.dir>0 ? "COMPRA" : "VENDA")+";"+way+";"+BlockToString(code)+";"+g_log.Clean(BlockToText(code)+(why!="" && code!=BLOCK_NONE ? ": "+why : ""));
      line+=";"+StringSubstr(EnumToString(InpEntryTimeframe),7)+";"+StringSubstr(EnumToString(InpConfirmTimeframe),7)+";"+StringSubstr(EnumToString(InpTrendTimeframe),7)+";"+(InpUseRefinement ? StringSubstr(EnumToString(InpRefineTimeframe),7) : "-");
      line+=Sep(s.score,1)+Sep(g_prof.minScore,0)+Sep(entry,dg)+Sep(sl,dg)+Sep(dist,dg)+Sep(g_iEntry.atr>0.0 ? dist/g_iEntry.atr : 0.0,2)+
            Sep(g_sym.SpreadPoints(),0)+Sep(dist>0.0 ? 100.0*g_sym.Spread()/dist : 0.0,1)+Sep(p.lots[0],3)+";"+IntegerToString(p.levels)+Sep(p.risk,2)+Sep(base>0.0 ? 100.0*p.risk/base : 0.0,2)+
            ";"+(pc==BLOCK_NONE ? "" : BlockToString(pc));
      line+=";"+g_log.Clean(s.zoneName)+Sep(s.zoneTop,dg)+Sep(s.zoneBottom,dg)+";"+(s.zoneTime>0 ? TimeToString(s.zoneTime,TIME_DATE|TIME_MINUTES) : "")+
            ";"+DirToString(g_sEntry.Trend(true))+";"+DirToString(g_sEntry.Trend(false))+";"+DirToString(g_sConf.Trend(true))+";"+DirToString(g_regime.trendDir)+";"+RegimeToString(g_regime.Current())+";"+g_log.Clean(s.note);
     }
   g_log.Signal(s.strategy,code,line);
  }
//--- os que ficaram pelo caminho nesta avaliacao; o escolhido ganha a linha dele quando tiver destino
void LogCandidates()
  {
   int n=g_signals.CandidateCount();
   for(int i=0;i<n;i++)
     {
      SCandidate c;
      if(!g_signals.CandidateAt(i,c) || c.code==BLOCK_NONE) continue;
      SignalRow(c.s,c.code,c.code==BLOCK_OUTRANKED ? StrategyToString(c.better) : (c.code==BLOCK_LOW_SCORE ? StringFormat("%.0f < %.0f",c.s.score,g_prof.minScore) : ""));
     }
  }

//--- registra a decisao no CSV e no painel
void Decide(const SSignal &s,const int code,const string detail,const double lots,const double risk)
  {
   g_view.block=code; g_view.detail=detail; g_view.signal=(s.valid ? s.dir : 0);
   if(s.valid) { SignalRow(s,code,detail); g_view.lastDir=s.dir; g_view.lastEngine=s.strategy; g_view.lastTime=TimeCurrent(); g_view.lastCode=code; }
   if(s.strategy!=STRAT_NONE) { g_view.score=s.score; g_view.strategy=(code==BLOCK_NO_SETUP || code==BLOCK_NO_TREND ? STRAT_NONE : s.strategy); g_view.dir=s.dir; }
   if(g_view.strategy==STRAT_NONE) g_view.dir=0;
   if(code==BLOCK_NONE) g_view.decision="Entrada "+DirToString(s.dir)+" "+StrategyToString(s.strategy)+": "+s.note;
   else g_view.decision=BlockToText(code)+(detail!="" ? ": "+detail : ".");
   g_log.Decision(s,g_regime.Current(),g_sym.SpreadPoints(),g_iEntry.atr,g_iConf.adx,lots,risk,code,detail);
   int lv=(code==BLOCK_NONE ? LOG_BASIC : (code==BLOCK_NO_SETUP || code==BLOCK_NO_TREND || code==BLOCK_SESSION || code==BLOCK_LOW_VOLATILITY ? LOG_DEBUG : LOG_DETAILED));
   if(code==BLOCK_NONE) g_log.Event(lv,"ENTRADA",StringFormat("%s %s score %.0f lote %.3f risco %.2f | %s",DirToString(s.dir),StrategyToString(s.strategy),s.score,lots,risk,s.note));
   else g_log.EventOnce(BlockToString(code),1800,lv,BlockToString(code),detail);     // sem repeticao a cada candle
  }

//+------------------------------------------------------------------+
//| Planeja, confere risco e envia; secao critica entre graficos     |
//+------------------------------------------------------------------+
void Execute(const SSignal &s)
  {
   double factor=1.0;
   string why="";
   int c=EntryGate(factor,why);
   if(c!=BLOCK_NONE) { Decide(s,c,why,0.0,0.0); return; }
   if(s.strategy==STRAT_GRID && !g_gridOn) { Decide(s,BLOCK_GRID_OFF,"",0.0,0.0); return; }      // desligado depois de o sinal ser escolhido
   if(!g_sym.DirectionAllowed(s.dir)) { Decide(s,BLOCK_DIRECTION,"símbolo não permite esta direção",0.0,0.0); return; }
   g_risk.FreshCash();
   if(!g_risk.Lock()) { Decide(s,BLOCK_DUPLICATE_ORDER,"outro gráfico está enviando ordem",0.0,0.0); return; }
   SPlan p;
   p.Reset();
   SSignal x=s;
   if(!g_sym.Hedging() && x.strategy==STRAT_GRID) x.strategy=STRAT_SCALP;    // netting: entrada unica
   c=g_risk.FreshLockBlock(why);                       // outro grafico pode ter travado a conta enquanto este esperava
   if(c==BLOCK_NONE) { c=g_risk.BuildPlan(x,factor,p,why,BasketSplit()); g_plan=p; g_planCode=c; g_planned=true; }
   if(c==BLOCK_NONE)
     {
      c=g_basket.OpenBasket(x,p);
      if(c==BLOCK_NONE) g_vis.Entry(x.dir,TimeCurrent(),p.price[0],StrategyToString(x.strategy)+" "+DoubleToString(x.score,0));
      else why=g_exec.lastText;
     }
   g_risk.Unlock();
   if(c==BLOCK_NONE) x.note+=StringFormat(" | níveis %d, SL %s, custo %.2f/lote",p.levels,DoubleToString(p.sl,g_sym.Digits()),p.costPerLot);
   Decide(x,c,c==BLOCK_NONE ? x.note : why,p.lots[0],p.risk);
  }

//--- avaliacao em candle novo do timeframe operacional
void EvaluateEntry()
  {
   g_signals.OnEntryBar();
   double factor=1.0;
   string why="";
   int gate=EntryGate(factor,why);
   g_view.gate=(g_basket.Active() ? BLOCK_NONE : gate);
   SSignal s;
   s.Reset();
   g_signals.Evaluate(s);
   g_video.Taken();
   LogCandidates();
   if(s.valid && !g_basket.Active()) g_vis.Chosen(s);     // com operacao aberta, a zona mostrada e a dela
   if(gate==BLOCK_PAUSED || gate==BLOCK_HOLD)      // so analise: diz o que o robo esta vendo
      why=(s.valid ? "haveria "+DirToString(s.dir)+" "+StrategyToString(s.strategy) : BlockToText(s.block)+(s.strategy==STRAT_VIDEO && s.note!="" ? ": "+s.note : ""));
   if(g_basket.Active())
     {
      SBasketState b;
      g_basket.State(b);
      if(s.valid) SignalRow(s,BLOCK_MAX_POSITIONS,"já há operação aberta neste gráfico");
      g_view.decision=(b.mode==BASKET_GRID && b.used<b.maxLevels && !b.be ? BlockToText(BLOCK_GRID_WAIT_CONFIRM)+"." : "Gerenciando cesta "+StrategyToString(b.strategy)+".");
      return;
     }
   if(!s.valid)            { Decide(s,gate!=BLOCK_NONE ? gate : s.block,gate!=BLOCK_NONE ? why : s.note,0.0,0.0); return; }
   if(gate!=BLOCK_NONE)    { Decide(s,gate,why,0.0,0.0); return; }
   if(InpUseRefinement && !SelfManaged(s.strategy) && PeriodSeconds(InpRefineTimeframe)<PeriodSeconds(InpEntryTimeframe))
     {
      g_pending.active=true; g_pending.bars=0; g_pending.sig=s;
      g_view.score=s.score; g_view.strategy=s.strategy; g_view.dir=s.dir; g_view.signal=s.dir;
      g_view.decision="Sinal "+DirToString(s.dir)+" "+StrategyToString(s.strategy)+": aguardando confirmação "+StringSubstr(EnumToString(InpRefineTimeframe),7)+".";
      return;
     }
   Execute(s);
  }

//--- refinamento: candle fechado do timeframe menor a favor
void ProcessPending(const bool newRefine)
  {
   if(!g_pending.active) return;
   SSignal s=g_pending.sig;
   double px=g_sym.ExitPrice(s.dir);
   string why="";
   if((px-s.sl)*s.dir<=0.0)                                   why="preço invalidou a estrutura";
   else if((px-s.refPrice)*s.dir>InpRefineMaxRunATR*g_iEntry.atr)            why="preço se afastou sem confirmação";
   if(why!="") { g_pending.active=false; Decide(s,BLOCK_REFINE_EXPIRED,why,0.0,0.0); return; }
   if(!newRefine) return;
   g_pending.bars++;
   if(CSignalEngine::RefineConfirms(s.dir)) { g_pending.active=false; Execute(s); return; }
   if(g_pending.bars>=InpRefineMaxBars) { g_pending.active=false; Decide(s,BLOCK_REFINE_EXPIRED,"sem candle de confirmação",0.0,0.0); }
  }

//+------------------------------------------------------------------+
//--- a conta mudou com o robo ligado: ate o MT5 recarregar, nada e lido, gravado nem enviado
bool WrongAccount()
  {
   if(!g_started || g_risk.SameAccount()) return false;
   g_basket.CheckArm();
   g_view.decision="A conta ou o servidor mudou. Recarregue o robô no gráfico.";
   g_log.EventOnce("conta",300,LOG_BASIC,"CONTA_MUDOU","conta ou servidor mudou; o robô parou de operar neste gráfico até ser recarregado");
   return true;
  }
string AskText()
  {
   if(!CBasketManager::NoStopHere()) return "Dados antigos: são desta conta? Responda nos botões. Até lá não cuido de posição. FECHAR e EMERGÊNCIA funcionam.";
   g_log.EventOnce("semstop",300,LOG_BASIC,"POSICAO_SEM_STOP","há posição sem stop na corretora e o robô não cuida dela até a resposta sobre os dados antigos");
   return "POSIÇÃO SEM STOP e eu não cuido dela. Responda se os dados antigos são desta conta, ou use FECHAR POSIÇÕES.";
  }
//--- le o estado salvo. Com estado de versao antiga, espera a resposta do usuario
bool RecoverNow()
  {
   if(!g_basket.SpaceReady()) { g_view.decision=(g_basket.Asking() ? AskText() : "Conferindo se o estado da versão anterior é desta conta."); return false; }
   g_basket.Recover();
   g_news.Refresh(true);
   g_recovered=true;
   //--- comando dado antes de o estado existir continua valendo
   if(g_rawEmergency) { g_risk.Emergency("acionada pelo painel"); g_basket.Disarm(); g_basket.RequestSave(); }
   if(g_rawEmergency || g_rawClose) g_basket.CmdCloseAll(g_rawEmergency ? "EMERGENCY_STOP" : "MANUAL_CLOSE_ALL");
   g_rawEmergency=false; g_rawClose=false;
   return true;
  }
//--- a regra do video acompanha cada tick, com ou sem ordens ligadas
void FollowVideo()
  {
   g_video.Tick(g_sym.msc,g_sym.bid,g_sym.ask);
   string lost="";
   if(g_video.Lost(lost)) g_log.Event(LOG_BASIC,"SINAL_PERDIDO","regra do vídeo sem entrada: "+lost);
   int d=g_video.Side15();
   if(!g_video.Ready() || d==0) return;
   string n=(d>0 ? "compra: " : "venda: ")+g_video.Note(d);
   if(n==g_videoNote) return;
   g_videoNote=n;
   g_log.Event(LOG_DETAILED,"REGRA_VIDEO",n);
  }
void OnTick()
  {
   if(WrongAccount()) return;
   if(!g_sym.Tick()) return;
   if(CSignalEngine::Enabled(STRAT_VIDEO)) FollowVideo();
   if(!g_recovered)
     {
      if(TerminalInfoInteger(TERMINAL_CONNECTED)==0) return;    // posicoes ainda nao sincronizadas
      if(!RecoverNow()) return;
     }
   g_risk.Update();
   bool ne=false,nc=false,nr=false;
   bool ready=UpdateAnalysis(ne,nc,nr);
   ne=(ne || g_early[0]); nc=(nc || g_early[1]); nr=(nr || g_early[2]);
   g_early[0]=false; g_early[1]=false; g_early[2]=false;
   g_basket.OnTick(ready && ne,ready && nc,ready && nr);         // stops e protecoes nao dependem da analise
   if(!ready)
     {
      if(ne) { SSignal s; s.Reset(); Decide(s,BLOCK_DATA_UNAVAILABLE,"histórico em carregamento",0.0,0.0); }
      return;
     }
   ProcessPending(nr);
   if(ne)
     {
      if(g_pending.active) g_pending.active=(g_pending.bars<InpRefineMaxBars && !g_basket.Active());
      if(!g_pending.active) EvaluateEntry(); else g_signals.OnEntryBar();
      g_vis.OnBar();
     }
  }

//--- conferencias antes de ligar as ordens. Mercado fechado nao impede: a ordem so sai quando abrir
bool ReadyToArm(string &why)
  {
   why="";
   if(!g_risk.SameAccount()) { why="a conta ou o servidor mudou; recarregue o robô no gráfico"; return false; }
   if(!g_recovered) { why="o MT5 ainda não conectou"; return false; }
   if(!PresetOk(why)) return false;
   int c=g_exec.Environment(why);
   if(c!=BLOCK_NONE && c!=BLOCK_MARKET_CLOSED) { why=BlockToText(c); return false; }
   if(!g_view.ready) { why="o histórico ainda está carregando"; return false; }
   if(g_risk.CriticalLock()) { why=BlockToText(g_risk.LockBlock())+", use DESTRAVAR na aba POSIÇÃO"; return false; }
   if(g_risk.Reconciling() || g_risk.BalanceGap() || g_basket.PendingResult()) { why="saldo e histórico ainda não conferem"; return false; }
   if(g_basket.Degraded()) { why=BlockToText(BLOCK_RECOVERY); return false; }
   why="";
   return true;
  }
//--- existe cesta neste preset?
bool GridInPreset() { return CDashboard::GridInPreset(); }
//--- sinal que esperava o gatilho quando o usuario mandou parar
void DropPending(const int code) { if(g_pending.active) { g_pending.active=false; SignalRow(g_pending.sig,code,"comando no painel"); } }

//--- FECHAR e EMERGENCIA sem estado carregado: fecha pelo ativo e numero magico, e repete ate nao sobrar nada
void RawClose()
  {
   g_rawAt=TimeLocal();
   if(WrongAccount()) return;
   int left=g_basket.CloseRaw();
   g_rawClose=(left>0);
   g_view.decision=(left==0 ? "Posições deste gráfico fechadas. O estado ainda não foi carregado; nada novo entra." : "Faltam "+IntegerToString(left)+" posições. Continuo tentando; se não fechar, feche pelo MT5.");
   if(left>0) g_log.EventOnce("fechar",60,LOG_BASIC,"FECHAR","ainda faltam "+IntegerToString(left)+" posições; feche pelo MT5 se não sumirem");
  }
void RunCommand(const int cmd)
  {
   if(cmd==CMD_NONE) return;
   string msg="";
   //--- estado de versao antiga: a resposta vem antes de qualquer outra coisa. Fechar tudo e emergencia nunca esperam
   if(g_basket.Asking() && WrongAccount()) { g_dash.Update(); return; }
   if(g_basket.Asking() && cmd!=CMD_VISUAL && cmd!=CMD_REFRESH)
     {
      bool urgent=(cmd==CMD_CLOSE_ALL || cmd==CMD_EMERGENCY);
      if(cmd!=CMD_HOLD && cmd!=CMD_PAUSE && !urgent) { g_view.decision=AskText(); g_dash.Update(); return; }
      g_basket.Answer(cmd==CMD_HOLD);
      g_log.Event(LOG_BASIC,"COMANDO",cmd==CMD_HOLD ? "É MINHA CONTA" : "COMEÇAR DO ZERO");
      bool okNow=RecoverNow();
      if(!okNow && urgent) { g_rawEmergency=(g_rawEmergency || cmd==CMD_EMERGENCY); if(cmd==CMD_EMERGENCY) g_risk.Emergency("acionada pelo painel"); RawClose(); g_dash.Update(); return; }
      if(!okNow) { g_view.decision=(g_basket.Asking() && !g_basket.Answered() ? "Os dados antigos mudaram depois da pergunta. Confira a conta e responda de novo." : "Não consegui ler o estado agora; tento de novo no próximo preço."); g_dash.Update(); return; }
      if(!urgent)
        {
         g_view.decision=(cmd==CMD_HOLD ? "Estado anterior carregado." : "Começando do zero. O estado antigo ficou guardado.");
         g_basket.RequestSave(); g_dash.Update();
         return;
        }
     }
   //--- estado ainda nao carregado e sem pergunta na tela (importacao parada, historico chegando)
   if(!g_recovered && (cmd==CMD_CLOSE_ALL || cmd==CMD_EMERGENCY) && !WrongAccount())
     {
      g_log.Event(LOG_BASIC,"COMANDO",cmd==CMD_EMERGENCY ? "EMERGENCIA sem estado" : "FECHAR sem estado");
      if(cmd==CMD_EMERGENCY) { g_rawEmergency=true; g_risk.Emergency("acionada pelo painel"); }
      RawClose();
      g_dash.Update();
      return;
     }
   switch(cmd)
     {
      case CMD_START:
         if(!ReadyToArm(msg)) { g_view.decision="Não liguei: "+msg+"."; g_log.Event(LOG_BASIC,"COMANDO","LIGAR ORDENS recusado: "+msg); break; }
         g_basket.Arm(); g_view.decision="Ordens ligadas. Esperando o próximo sinal."; g_log.Event(LOG_BASIC,"COMANDO","START"); break;
      case CMD_PAUSE:       DropPending(BLOCK_PAUSED); g_basket.Disarm(); g_view.decision="Só análise. Posição já aberta continua protegida."; g_log.Event(LOG_BASIC,"COMANDO","PAUSE"); break;
      case CMD_HOLD:
         if(g_basket.paused) { g_view.decision="As ordens já estão desligadas."; break; }
         g_basket.hold=!g_basket.hold;
         if(g_basket.hold) DropPending(BLOCK_HOLD);
         g_view.decision=(g_basket.hold ? "Pausado. Nada novo entra; posição aberta continua protegida." : "Retomado. Esperando o próximo sinal.");
         g_log.Event(LOG_BASIC,"COMANDO",g_basket.hold ? "PAUSAR" : "RETOMAR");
         break;
      case CMD_GRID:
         if(!GridInPreset()) { g_view.decision="Este preset é sem grid. Para usar, carregue o preset GRID ON."; break; }
         g_gridOn=!g_gridOn;
         g_view.decision=(g_gridOn ? "Grid ligado: vale para as próximas entradas." : "Grid desligado: nenhum nível novo. O que está aberto continua protegido.");
         g_log.Event(LOG_BASIC,"COMANDO",g_gridOn ? "GRID ON" : "GRID OFF");
         if(g_gridOn && g_basket.armed && InpStartInAnalysis)       // mais posicoes por operacao: pede autorizacao de novo
           {
            DropPending(BLOCK_PAUSED); g_basket.Disarm();
            g_view.decision="Grid ligado e ordens desligadas. Para operar com grid, clique em LIGAR ORDENS de novo.";
            g_log.Event(LOG_BASIC,"ORDENS_DESLIGADAS","o grid foi ligado depois da autorização");
           }
         break;
      case CMD_VISUAL:
         g_basket.visual=(g_vis.ModeNow()+1)%3;
         g_vis.OnBar();
         break;
      case CMD_BE:          g_view.decision=(g_basket.CmdBreakEven() ? "Break-even aplicado." : "Break-even ainda não é possível neste preço."); break;
      case CMD_CLOSE_ALL:   g_basket.CmdCloseAll("MANUAL_CLOSE_ALL"); g_view.decision="Encerrando posições próprias."; break;
      case CMD_CLOSE_BUY:   g_basket.CmdCloseDir(1);  g_view.decision="Encerrando compras próprias."; break;
      case CMD_CLOSE_SELL:  g_basket.CmdCloseDir(-1); g_view.decision="Encerrando vendas próprias."; break;
      case CMD_CLOSE_PROFIT:g_view.decision=IntegerToString(g_basket.CmdCloseProfit())+" posições lucrativas encerradas."; break;
      case CMD_EMERGENCY:   DropPending(BLOCK_EMERGENCY); g_risk.Emergency("acionada pelo painel"); g_basket.CmdCloseAll("EMERGENCY_STOP"); g_view.decision="PARADA DE EMERGÊNCIA. Use DESTRAVAR, na aba POSIÇÃO, para reativar."; break;
      case CMD_RESET:
         if(!g_risk.ManualLock() && g_basket.PendingResult()) { g_basket.ReleasePending(); g_view.decision="Operação liberada sem resultado. Ela não entra nas estatísticas."; break; }
         if(!g_risk.ManualLock() && g_risk.BalanceGap())      { g_risk.AcceptBalance(); g_view.decision="Diferença de saldo aceita como resultado da conta."; break; }
         if(g_recovered && !g_basket.WaitingOrder() && !g_risk.ManualLock()) g_risk.ClearSend(); g_risk.ResetLocks(msg); g_view.decision=msg+"."; break;
     }
   if(cmd!=CMD_REFRESH && g_recovered) g_basket.RequestSave();
   g_dash.Update();
  }

void OnTimer()
  {
   if(WrongAccount()) { g_dash.Update(); return; }
   datetime now=TimeLocal();
   if(g_dash.Enabled() && MQLInfoInteger(MQL_TESTER)!=0) RunCommand(g_dash.Poll());
   if(now-g_lastMinute>=5)
     {
      g_lastMinute=now;
      Heartbeat();
      g_time.Refresh();
      if(g_recovered) g_news.Refresh(false);
      g_sym.Refresh();
      g_log.Flush();
     }
   if(!g_recovered && g_rawClose && now-g_rawAt>=5) RawClose();
   if(!g_view.ready && MQLInfoInteger(MQL_TESTER)==0)     // analisa ja na abertura do grafico, mesmo com mercado parado
     {
      g_sym.Tick();
      bool e=false,c=false,r=false;
      UpdateAnalysis(e,c,r);
      g_early[0]=(g_early[0] || e); g_early[1]=(g_early[1] || c); g_early[2]=(g_early[2] || r);
      if(g_view.ready) g_view.decision="Análise pronta. Esperando o próximo preço.";
     }
   if(!g_basket.Active())
     {
      double f=1.0;
      string w="";
      g_view.gate=EntryGate(f,w);
      if(g_view.gate==BLOCK_NONE && g_risk.PendingOrder(w)) g_view.gate=BLOCK_ORDER_UNCERTAIN;
      if(g_view.gate==BLOCK_DAILY_TARGET) g_view.decision="Lucro protegido. Volta "+(InpProfitLockScope==PROFIT_BY_SESSION ? "na próxima sessão." : "na virada do dia.");
      if(g_view.gate==BLOCK_NO_PRESET || g_view.gate==BLOCK_ORDER_UNCERTAIN) g_view.decision=BlockToText(g_view.gate)+": "+w+".";
      if(g_view.gate==BLOCK_NOT_CONNECTED || g_view.gate==BLOCK_TRADE_NOT_ALLOWED || g_view.gate==BLOCK_REAL_ACCOUNT) g_view.decision=BlockToText(g_view.gate)+".";
     }
   if(g_basket.Asking()) g_view.decision=AskText();
   g_dash.Update();
   g_vis.OnTimer();
  }

void OnChartEvent(const int id,const long &lparam,const double &dparam,const string &sparam)
  {
   if(id==CHARTEVENT_OBJECT_CLICK && !WrongAccount()) RunCommand(g_dash.Click(sparam));
  }

void OnTradeTransaction(const MqlTradeTransaction &trans,const MqlTradeRequest &request,const MqlTradeResult &result)
  {
   if(WrongAccount()) return;
   if(trans.type==TRADE_TRANSACTION_DEAL_ADD || trans.type==TRADE_TRANSACTION_HISTORY_ADD) { g_basket.MarkHistory(); g_risk.MarkDeal(trans.type==TRADE_TRANSACTION_DEAL_ADD ? trans.deal : 0); }
  }

double OnTester()
  {
   return g_stats.Criterion(TesterStatistics(STAT_EQUITY_DDREL_PERCENT));
  }
//+------------------------------------------------------------------+
