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
  Q("regime",g_regime.Current()) Q("regimedir",g_regime.RegimeDir()) Q("nextEntry",g_basket.NextEntry()) Q("openrisk",g_risk.OpenRisk(true)) Q("espaco",g_prof.riskOpen/100.0*g_risk.SizingBase()-g_risk.OpenRisk(false)) Q("paused",g_basket.paused) Q("gridOn",g_gridOn) Q("armed",g_basket.armed) Q("pend",g_pending.active) Q("pendgrid",g_pending.active&&g_pending.sig.strategy==STRAT_GRID) Q("hold",g_basket.hold) Q("ask",g_basket.Asking()) Q("visual",g_vis.ModeNow()) Q("lock.dia",g_risk.Locks()&1) Q("fib.nivel",InpFibLevel) Q("atrEntrada",g_iEntry.atr) Q("sig.vistos",g_log.SignalDay(0,0)) Q("sig.entraram",g_log.SignalDay(0,1)) Q("sig.recusados",g_log.SignalDay(0,2)) Q("dirty",g_risk.Reconciling()) Q("block",g_view.block) Q("gate",g_view.gate) Q("ready",g_view.ready)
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
// o que os motores enxergam agora: zonas vivas, liquidez e pernada (comparar com o desenho); "sinal" = ultimo sinal escolhido em Evaluate
const char* ea_zonas(const char* q){ static std::string s; s.clear(); char b[256];
  if(!strcmp(q,"zonas")) for(int c=0;c<2;c++){ CStructure&g=c?g_sConf:g_sEntry; for(int i=0;i<g.ZoneCount();i++){ SZone z; z.Reset(); g.ZoneAt(i,z); if(z.state>=ZSTATE_EXHAUSTED) continue; snprintf(b,256,"%ld|%d|%d|%.5f|%.5f|%d\n",(long)z.time,z.type,z.dir,z.top,z.bottom,c); s+=b; } }
  if(!strcmp(q,"liq")) for(int i=0;i<g_sEntry.LiqCount();i++){ SLiquidity l; g_sEntry.LiqAt(i,l); if(!l.active) continue; snprintf(b,256,"%ld|%.5f\n",(long)l.time,l.price); s+=b; }
  if(!strcmp(q,"fib")) for(int d=-1;d<2;d+=2){ double x=0,y=0; datetime ta=0,tb=0; if(g_sEntry.Leg(d,x,y,ta,tb)){ snprintf(b,256,"%d|%.5f\n",d,y-InpFibLevel*(y-x)); s+=b; } }
  if(!strcmp(q,"sinal")) for(int i=0;i<g_signals.CandidateCount();i++){ SCandidate c; g_signals.CandidateAt(i,c); if(c.code!=BLOCK_NONE||c.s.zoneName=="") continue; snprintf(b,256,"%ld|%d|%d|%.5f|%.5f|%.5f|%.5f|%.5f|%s|%ld\n",(long)c.s.barTime,c.s.strategy,c.s.dir,c.s.zoneTop,c.s.zoneBottom,c.s.sl,c.s.legA,c.s.legB,c.s.zoneName.s.c_str(),(long)c.s.legTimeB); s+=b; }
  return s.c_str(); }
// regra do video, direto nos ticks de um arquivo "ms,bid,ask": so precos inventados. Escreve cada sinal, aceito ou recusado
int ea_video(const char* in,const char* out){ FILE*f=fopen(in,"r"),*o=fopen(out,"w"); if(!f||!o) return -1; char s[200]; int n=0; g_video.Reset(); bool first=true;
  while(fgets(s,200,f)){ char*p; long t=strtol(s,&p,10); if(*p!=',') continue; double b=strtod(p+1,&p),a=strtod(p+1,&p); if(first){ g_video.Start(t); first=false; } g_video.Tick(t,b,a);
    for(int d=1;d>=-1;d-=2){ SSignal q; q.Reset(); if(!g_video.Formed(d)) continue; g_video.Signal(d,q); n++; fprintf(o,"%s;%ld;%s;%.5f;%.5f;%.5f;%.5f;%s\n",d>0?"C":"V",t,g_video.Refused(d)?"recusado":"ok",q.sl,q.tpHint,q.legA,q.legB,g_video.Note(d).s.c_str()); } }
  fclose(f); fclose(o); return n; }
// sessoes e fuso
// para cada sinal aceito: move o preco e volta em menos de 3 s. O sinal so pode sobreviver se nada da estrutura acabou
int ea_espera(const char* in,int*c){ FILE*f=fopen(in,"r"); if(!f) return -1; char s[200]; int ruim=0; g_video.Reset(); bool first=true;
  while(fgets(s,200,f)){ char*p; long t=strtol(s,&p,10); if(*p!=',') continue; double b=strtod(p+1,&p),a=strtod(p+1,&p); if(first){ g_video.Start(t); first=false; } g_video.Tick(t,b,a);
    for(int d=1;d>=-1;d-=2){ if(!g_video.Formed(d)||g_video.Refused(d)) continue; SSignal q; q.Reset(); g_video.Signal(d,q); double x0=d>0?b:a,lo=q.sl-d*(0.2*fabs(x0-q.sl)); c[0]++;
      for(int k=0;k<=240;k++){ CVideoRule r=g_video; double x=x0+(lo-x0)*k/240.0,sp=a-b,nb=d>0?x:x-sp; r.Tick(t+500,nb,nb+sp); double A,B; datetime ta,tb; int st; bool leg=r.Leg(d,A,B,ta,tb,st)&&A==q.legA,lado=r.Side15()==d,stop=(x-q.sl)*d<=0; r.Tick(t+1000,b,a); SSignal z; z.Reset(); bool vivo=r.Signal(d,z),quer=leg&&lado&&!stop; if(k==0&&!vivo&&quer) ruim++; if(vivo!=quer) ruim++; if(!quer){ if(stop) c[1]++; else if(!leg) c[2]++; else c[3]++; } else c[4]++; } } }
  fclose(f); return ruim; }
// folga da confirmacao M1: poe um sinal pendente a x ATR do preco e pergunta se ele continua esperando. passo=1: candle M1 fechou
int ea_folga(int d,double x,int caso,int bars){ g_sym.Refresh(); double at=g_iEntry.atr,px=g_sym.ExitPrice(d); if(at<=0||px<=0) return -1; SSignal s; s.Reset(); s.valid=true; s.dir=d; s.strategy=STRAT_BREAKOUT; s.score=90; s.refPrice=px-d*x*at; s.sl=caso==1?px+d*0.01*at:px-d*3*at;
  bool ok=g_pending.active; SPending v=g_pending; g_pending.active=true; g_pending.bars=bars; g_pending.sig=s; ProcessPending(caso==2); int r=g_pending.active?1:0; g_pending=v; return r; }
long ea_sesstart(long t){ return g_time.SessionStart(t); }
int ea_session(long t){ return g_time.SessionMask(t); }
int ea_rollover(long t){ return g_time.MinutesFromRollover(t); }
int ea_weekend(long t){ return g_time.MinutesToWeekend(t); }
void ea_dash(){ g_dash.Update(); }
}
#endif
