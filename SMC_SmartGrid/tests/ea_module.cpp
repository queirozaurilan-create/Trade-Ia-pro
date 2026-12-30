// Uma instancia do EA (um grafico) como biblioteca carregavel.
#include "mql5.h"
#include "gen_fwd.h"
#ifndef INPUT_CONST
#define INPUT_CONST
#endif
#define string MString
#include "ea.inc"
#undef string
#ifndef SYNTAX_ONLY
#include "gen_tail.inc"
unsigned long long avisoDeal();
extern "C" {
int  ea_init(){ return OnInit(); }
void ea_deinit(int r){ OnDeinit(r); }
void ea_tick(){ OnTick(); }
void ea_timer(){ OnTimer(); }
void ea_deal(){ MqlTradeTransaction t{}; t.type=TRADE_TRANSACTION_DEAL_ADD; t.deal=avisoDeal(); MqlTradeRequest q{}; MqlTradeResult r{}; OnTradeTransaction(t,q,r); }
void ea_click(const char* n){ OnChartEvent(CHARTEVENT_OBJECT_CLICK,0,0.0,MString(n)); }
double ea_tester(){ return OnTester(); }
double ea_get(const char* k){
  SBasketState b; g_basket.State(b);
  #define Q(n,e) if(!strcmp(k,n)) return (double)(e);
  Q("paused",g_basket.paused) Q("active",b.active) Q("degraded",b.degraded) Q("id",b.id) Q("dir",b.dir) Q("mode",b.mode) Q("strategy",b.strategy) Q("used",b.used) Q("maxLevels",b.maxLevels)
  Q("sl",b.sl) Q("slInitial",b.slInitial) Q("tp",b.tp) Q("risk",b.risk) Q("spacing",b.spacing) Q("atr",b.atr) Q("be",b.be) Q("trail",b.trail) Q("intent",b.intent) Q("peakMove",b.peakMove) Q("partial",b.partial) Q("ids",b.idCount) Q("closing",b.closing.s.size())
  Q("locks",g_risk.Locks()) Q("lockblock",g_risk.LockBlock()) Q("total",g_stats.Total()) Q("wins",g_stats.Wins()) Q("pf",g_stats.ProfitFactor()) Q("net",g_stats.Net()) Q("expR",g_stats.ExpectancyR()) Q("sumR",g_stats.SumR())
  Q("regime",g_regime.Current()) Q("regimedir",g_regime.RegimeDir()) Q("nextEntry",g_basket.NextEntry()) Q("openrisk",g_risk.OpenRisk(true)) Q("espaco",g_prof.riskOpen/100.0*g_risk.SizingBase()-g_risk.OpenRisk(false)) Q("paused",g_basket.paused) Q("gridOn",g_basket.gridOn) Q("block",g_view.block) Q("gate",g_view.gate) Q("ready",g_view.ready)
  Q("prof.riskBasket",g_prof.riskBasket) Q("prof.riskOpen",g_prof.riskOpen) Q("prof.maxLevels",g_prof.maxLevels) Q("base",g_risk.SizingBase()) Q("dd",g_risk.MaxDD()) Q("ddnow",g_risk.Drawdown()) Q("day",g_risk.DayResult()*100/AccountInfoDouble(ACCOUNT_EQUITY)) Q("evals",g_log.Evaluations()) Q("lastExp",g_basket.lastExpansion)
  if(!strcmp(k,"try.enche")){ g_risk.Publish(g_prof.riskOpen/100.0*g_risk.SizingBase()); return 0; } if(!strcmp(k,"try.emerg")){ g_risk.Emergency("teste"); return 0; }
  if(!strcmp(k,"try.libera")){ if(!g_basket.WaitingOrder()) g_risk.ClearSend(); return 0; }
  if(!strcmp(k,"try.reset")){ MString m; return g_risk.ResetLocks(m); }
  if(!strcmp(k,"try.publish")){ g_risk.Publish(700.0); return 0; }
  Q("try.lock",g_risk.Lock()) Q("try.renew",g_risk.RenewLock()) if(!strcmp(k,"try.unlock")){ g_risk.Unlock(); return 0; }
  Q("evtotal",g_sEntry.EventTotal()) Q("moneyFactor",g_sym.MoneyFactor()) Q("lossseq",g_stats.MaxLossSeq())
  return NAN; }
int ea_block(int c){ return g_log.BlockCount(c); }
const char* ea_block_name(int c){ static std::string s; s=BlockToString(c).s; return s.c_str(); }
int ea_block_total(){ return BLOCK_COUNT; }
// eventos estruturais serializados (teste de repintura)
const char* ea_events(int last){ static std::string s; s.clear(); int n=g_sEntry.EventCount();
  for(int i=(n>last?n-last:0);i<n;i++){ SStructEvent e; e.Reset(); g_sEntry.EventAt(i,e); char b[160]; snprintf(b,160,"%ld|%d|%d|%d|%.5f\n",(long)e.time,e.type,e.dir,(int)e.external,e.level); s+=b; } return s.c_str(); }
// sessoes e fuso
int ea_session(long t){ return g_time.SessionMask(t); }
int ea_rollover(long t){ return g_time.MinutesFromRollover(t); }
int ea_weekend(long t){ return g_time.MinutesToWeekend(t); }
void ea_dash(){ g_dash.Update(); }
}
#endif
