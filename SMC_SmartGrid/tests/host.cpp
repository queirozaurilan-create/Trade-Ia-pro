// Corretora simulada + API MQL5 para testar o EA fora do MetaTrader.
#include "host.h"
#include <ctime>
#include <algorithm>
#include <filesystem>
#include <fstream>
namespace fs=std::filesystem;
Host H; MString g_curSymbol;
unsigned long long avisoDeal(){ return H.avisado?H.avisado:H.deals.empty()?0:H.deals.back().ticket; }   // registro citado no aviso do MT5, mesmo que ainda falte no historico

// ---------- series ----------
static int psec(ENUM_TIMEFRAMES t){ switch(t){case PERIOD_M1:return 60;case PERIOD_M5:return 300;case PERIOD_M15:return 900;case PERIOD_M30:return 1800;case PERIOD_H1:return 3600;case PERIOD_H4:return 14400;case PERIOD_D1:return 86400;default:return 300;} }
int PeriodSeconds(ENUM_TIMEFRAMES t){ return psec(t); }
static const ENUM_TIMEFRAMES TFS[]={PERIOD_M1,PERIOD_M5,PERIOD_M15,PERIOD_M30,PERIOD_H1,PERIOD_H4};
Sym& Host::sym(const std::string&n){ auto it=syms.find(n); if(it==syms.end()){ fprintf(stderr,"simbolo %s?\n",n.c_str()); abort(); } return it->second; }
static void addTick(std::vector<MqlRates>&v,int ps,long t,double p,long vol,double o){
  long bt=t-t%ps; if(v.empty()||v.back().time!=bt){ MqlRates r; r.time=bt; r.open=r.high=r.low=r.close=o; v.push_back(r);} auto&r=v.back(); r.high=std::max(r.high,p); r.low=std::min(r.low,p); r.close=p; r.tick_volume+=vol; }
void Host::preload(const std::string&n,const M1Bar&b){ Sym&s=sym(n); for(auto tf:TFS){ auto&v=s.bars[tf]; int ps=psec(tf); addTick(v,ps,b.t,b.o,b.v,b.o); addTick(v,ps,b.t,b.h,0,b.o); addTick(v,ps,b.t,b.l,0,b.o); addTick(v,ps,b.t,b.c,0,b.o);} s.bid=b.c; s.ask=b.c+s.spread; }
double rnd(double x,int d){ double m=std::pow(10,d); return std::round(x*m)/m; }
void Host::tick(const std::string&n,double bid,long t,long vol){
  Sym&s=sym(n); now=t; s.bid=rnd(bid,s.digits); s.ask=rnd(s.bid+s.spread*F.spreadMult,s.digits); s.lastTick=t;
  for(auto tf:TFS) addTick(s.bars[tf],psec(tf),t,s.bid,vol,s.bid);
  checkStops(s); }
double Host::ppl(const Pos&p){ Sym&s=sym(p.sym); double cl=p.dir>0?s.bid:s.ask; return (cl-p.open)*p.dir*p.vol*s.contract*money; }
double Host::equity(){ double e=balance; for(auto&p:pos) e+=ppl(p)+p.swap; return e; }
double Host::margin(){ double m=0; for(auto&p:pos){ Sym&s=sym(p.sym); m+=p.vol*s.contract*p.open*money/s.lev; } return m; }
void Host::closePos(size_t i,double vol,double price,const char*why){
  Pos p=pos[i]; Sym&s=sym(p.sym); vol=std::min(vol,p.vol); if(std::string(why)!="tp") price-=p.dir*F.slippage*s.point; double pr=(price-p.open)*p.dir*vol*s.contract*money; double c=-s.commission*vol*money; double sw=p.swap*vol/p.vol;
  Deal d; d.ticket=++seq; d.pos=p.ticket; d.sym=p.sym; d.t=now; d.type=p.dir>0?DEAL_TYPE_SELL:DEAL_TYPE_BUY; d.entry=DEAL_ENTRY_OUT; d.vol=vol; d.price=price; d.profit=rnd(pr,2); d.comm=rnd(c,2); d.swap=rnd(sw,2); d.magic=p.magic; d.comment=why; d.spr=s.ask-s.bid; d.slip=std::string(why)!="tp"?F.slippage*s.point:0; deals.push_back(d);
  balance+=d.profit+d.comm+d.swap; pos[i].swap-=sw; pos[i].vol=rnd(p.vol-vol,8); if(pos[i].vol<1e-9) pos.erase(pos.begin()+(long)i); dealFlag=true; }
// cont: o preco andou de forma continua desde o ponto anterior (mesmo minuto): executa no nivel.
// Na abertura do minuto pode haver gap: executa no preco disponivel, como na corretora.
void Host::checkStops(Sym&s){
  for(size_t i=0;i<pos.size();){ Pos&p=pos[i]; if(p.sym!=s.name){i++;continue;} double px=p.dir>0?s.bid:s.ask;
    if(p.sl>0&&(px-p.sl)*p.dir<=0){ closePos(i,p.vol,cont?p.sl:px,"sl"); continue; }
    if(p.tp>0&&(px-p.tp)*p.dir>=0){ closePos(i,p.vol,cont?p.tp:px,"tp"); continue; } i++; }
  double m=margin(); if(m>0&&equity()<0.3*m){ stopOuts++; while(!pos.empty()){ Sym&q=sym(pos[0].sym); closePos(0,pos[0].vol,pos[0].dir>0?q.bid:q.ask,"so"); } } }
void Host::rollSwap(){ for(auto&p:pos){ Sym&s=sym(p.sym); p.swap+=(p.dir>0?s.swapL:s.swapS)*s.point*p.vol*s.contract*money; } }
void Host::cash(double v){ balance+=v; Deal d; d.ticket=++seq; d.pos=0; d.t=now; d.type=DEAL_TYPE_BALANCE; d.entry=0; d.profit=v; deals.push_back(d); }

// ---------- tempo ----------
datetime TimeCurrent(){ return H.now; } datetime TimeLocal(){ return H.now+H.localSkew; } datetime TimeTradeServer(){ return H.now+H.serverSkew; } datetime TimeGMT(){ return H.now-H.gmtOffset; }
void TimeToStruct(datetime t,MqlDateTime&s){ time_t x=t; tm g; gmtime_r(&x,&g); s={g.tm_year+1900,g.tm_mon+1,g.tm_mday,g.tm_hour,g.tm_min,g.tm_sec,g.tm_wday,g.tm_yday}; }
datetime StructToTime(MqlDateTime&s){ tm g{}; g.tm_year=s.year-1900; g.tm_mon=s.mon-1; g.tm_mday=s.day; g.tm_hour=s.hour; g.tm_min=s.min; g.tm_sec=s.sec; return timegm(&g); }
MString TimeToString(datetime t,int f){ MqlDateTime s; TimeToStruct(t,s); char b[64]; std::string r; if(f&TIME_DATE){ snprintf(b,64,"%04d.%02d.%02d",s.year,s.mon,s.day); r=b; } if(f&(TIME_MINUTES|TIME_SECONDS)){ if(!r.empty()) r+=" "; snprintf(b,64,(f&TIME_SECONDS)?"%02d:%02d:%02d":"%02d:%02d",s.hour,s.min,s.sec); r+=b; } return r; }
datetime StringToTime(const MString&x){ MqlDateTime s{}; if(sscanf(x.s.c_str(),"%d.%d.%d %d:%d",&s.year,&s.mon,&s.day,&s.hour,&s.min)<3) return 0; return StructToTime(s); }
ulong GetTickCount64(){ return (ulong)H.now*1000; } ulong GetMicrosecondCount(){ return (ulong)(H.usec+=1234); } void Sleep(int){}
// ---------- texto (UTF-8, indices por caractere) ----------
static size_t bpos(const std::string&s,int n){ size_t i=0; while(n>0&&i<s.size()){ i++; while(i<s.size()&&((unsigned char)s[i]&0xC0)==0x80) i++; n--; } return i; }
int StringLen(const MString&x){ int n=0; for(char c:x.s) if(((unsigned char)c&0xC0)!=0x80) n++; return n; }
int StringFind(const MString&a,const MString&b,int st){ size_t p=a.s.find(b.s,bpos(a.s,st)); if(p==std::string::npos) return -1; return StringLen(MString(a.s.substr(0,p))); }
MString StringSubstr(const MString&a,int p,int n){ size_t i=bpos(a.s,p); if(n<0) return a.s.substr(i); std::string r=a.s.substr(i); return r.substr(0,bpos(r,n)); }
int StringReplace(MString&a,const MString&f,const MString&t){ int n=0; size_t p=0; while((p=a.s.find(f.s,p))!=std::string::npos){ a.s.replace(p,f.s.size(),t.s); p+=t.s.size(); n++; } return n; }
int StringTrimLeft(MString&a){ size_t i=0; while(i<a.s.size()&&isspace((unsigned char)a.s[i])) i++; a.s.erase(0,i); return (int)i; }
int StringTrimRight(MString&a){ int n=0; while(!a.s.empty()&&isspace((unsigned char)a.s.back())){ a.s.pop_back(); n++; } return n; }
bool StringToUpper(MString&a){ for(auto&c:a.s) if(!((unsigned char)c&0x80)) c=(char)toupper(c); return true; } bool StringToLower(MString&a){ for(auto&c:a.s) if(!((unsigned char)c&0x80)) c=(char)tolower(c); return true; }
ushort StringGetCharacter(const MString&a,int i){ size_t p=bpos(a.s,i); return p<a.s.size()?(ushort)(unsigned char)a.s[p]:(ushort)0; }
int StringSplit(const MString&a,ushort sep,MArr<MString>&o){ o.v.clear(); std::string c; for(char x:a.s){ if((unsigned char)x==sep){ o.v.push_back(c); c.clear(); } else c+=x; } o.v.push_back(c); return (int)o.v.size(); }
double StringToDouble(const MString&a){ return atof(a.s.c_str()); } long StringToInteger(const MString&a){ return atol(a.s.c_str()); }
MString IntegerToString(long x){ return std::to_string(x); } MString DoubleToString(double x,int d){ char b[400]; snprintf(b,400,"%.*f",d,x); return std::string(b); }
MString EnumToString(ENUM_TIMEFRAMES t){ switch(t){case PERIOD_M1:return "PERIOD_M1";case PERIOD_M5:return "PERIOD_M5";case PERIOD_M15:return "PERIOD_M15";case PERIOD_M30:return "PERIOD_M30";case PERIOD_H1:return "PERIOD_H1";case PERIOD_H4:return "PERIOD_H4";default:return "PERIOD_D1";} }
std::string fixFmt(const char*f){ std::string s=f; size_t p; while((p=s.find("I64"))!=std::string::npos) s.replace(p,3,"l"); return s; }
void hostPrint(const std::string&s){ H.log.push_back(s); if(H.verbose) printf("%s  %s\n",TimeToString(H.now,7).s.c_str(),s.c_str()); }
void hostAlert(const std::string&s){ H.alerts.push_back(s); if(H.verbose) printf("%s  ALERTA %s\n",TimeToString(H.now,7).s.c_str(),s.c_str()); } bool SendNotification(const MString&){ return true; }
double NormalizeDouble(double x,int d){ return rnd(x,d); } void MathSrand(uint s){ srand(s); } int MathRand(){ return rand()%32768; }
// ---------- ambiente ----------
int GetLastError(){ return H.err; } void ResetLastError(){ H.err=0; } long ChartID(){ return 1000+H.chart; } void ChartRedraw(long){} bool EventSetTimer(int){ return true; } void EventKillTimer(){}
long MQLInfoInteger(int p){ return p==MQL_TESTER?H.tester:p==MQL_OPTIMIZATION?H.optim:p==MQL_VISUAL_MODE?H.visual:1; }
long TerminalInfoInteger(int p){ return p==TERMINAL_CONNECTED?!H.F.disconnected:p==TERMINAL_SCREEN_DPI?96:1; } double TesterStatistics(int){ return H.maxDD; }
double AccountInfoDouble(int p){ double e=H.equity(),m=H.margin(); switch(p){case ACCOUNT_BALANCE:return rnd(H.balance,2);case ACCOUNT_EQUITY:return rnd(e,2);case ACCOUNT_MARGIN:return m;case ACCOUNT_MARGIN_FREE:return e-m;case ACCOUNT_MARGIN_LEVEL:return m>0?100*e/m:0;case ACCOUNT_CREDIT:return 0;} return e-H.balance; }
long AccountInfoInteger(int p){ switch(p){case ACCOUNT_LOGIN:return H.login;case ACCOUNT_LEVERAGE:return 500;case ACCOUNT_MARGIN_MODE:return H.netting?ACCOUNT_MARGIN_MODE_RETAIL_NETTING:ACCOUNT_MARGIN_MODE_RETAIL_HEDGING;case ACCOUNT_TRADE_MODE:return H.real?ACCOUNT_TRADE_MODE_REAL:ACCOUNT_TRADE_MODE_DEMO;} return 1; }
MString AccountInfoString(int p){ return p==ACCOUNT_SERVER?H.server:H.currency; }
double SymbolInfoDouble(const MString&n,ENUM_SYMBOL_INFO_DOUBLE p){ Sym&s=H.sym(n.s); switch(p){case SYMBOL_BID:return s.bid;case SYMBOL_ASK:return s.ask;case SYMBOL_POINT:return s.point;case SYMBOL_TRADE_TICK_SIZE:return s.point;case SYMBOL_TRADE_CONTRACT_SIZE:return s.contract;case SYMBOL_VOLUME_MIN:return s.vmin;case SYMBOL_VOLUME_MAX:return s.vmax;case SYMBOL_VOLUME_STEP:return s.vstep;case SYMBOL_VOLUME_LIMIT:return 0;case SYMBOL_SWAP_LONG:return s.swapL;case SYMBOL_SWAP_SHORT:return s.swapS;default:return s.point*s.contract*H.money;} }
long SymbolInfoInteger(const MString&n,ENUM_SYMBOL_INFO_INTEGER p){ Sym&s=H.sym(n.s); switch(p){case SYMBOL_DIGITS:return s.digits;case SYMBOL_TRADE_STOPS_LEVEL:return s.stops;case SYMBOL_TRADE_FREEZE_LEVEL:return s.freeze;case SYMBOL_FILLING_MODE:return s.fill;case SYMBOL_TRADE_EXEMODE:return SYMBOL_TRADE_EXECUTION_MARKET;case SYMBOL_TRADE_MODE:return SYMBOL_TRADE_MODE_FULL;case SYMBOL_ORDER_MODE:return 127;case SYMBOL_SWAP_MODE:return SYMBOL_SWAP_MODE_POINTS;} return 0; }
bool SymbolInfoTick(const MString&n,MqlTick&t){ Sym&s=H.sym(n.s); t={}; t.time=H.now; t.bid=s.bid; t.ask=s.ask; return s.bid>0; }
bool SymbolInfoSessionTrade(const MString&n,ENUM_DAY_OF_WEEK d,uint i,datetime&a,datetime&b){ Sym&s=H.sym(n.s); if(i>0) return false; if(s.is24x7){ a=0;b=86400;return true; } if(d==SATURDAY) return false; a=d==SUNDAY?22*3600+300:0; b=d==FRIDAY?21*3600+3540:86400; return true; }
datetime iTime(const MString&n,ENUM_TIMEFRAMES tf,int sh){ auto&v=H.sym(n.s).bars[tf]; long i=(long)v.size()-1-sh; return i<0?0:v[(size_t)i].time; } double iClose(const MString&n,ENUM_TIMEFRAMES tf,int sh){ auto&v=H.sym(n.s).bars[tf]; long i=(long)v.size()-1-sh; return i<0?0:v[(size_t)i].close; }
int Bars(const MString&n,ENUM_TIMEFRAMES tf){ return (int)H.sym(n.s).bars[tf].size(); }
int CopyRates(const MString&n,ENUM_TIMEFRAMES tf,int st,int c,MArr<MqlRates>&o){ auto&v=H.sym(n.s).bars[tf]; long e=(long)v.size()-st,b=std::max(0L,e-c); if(e<=0) return -1; o.v.assign(v.begin()+b,v.begin()+e); return (int)(e-b); }
// ---------- indicadores (formulas do MT5) ----------
struct Ind{ std::string s; ENUM_TIMEFRAMES tf; int type,per; std::vector<double> b[3]; double st[6]={0}; size_t n=0; }; static std::vector<Ind> inds;
static int mk(const MString&s,ENUM_TIMEFRAMES tf,int ty,int per){ for(size_t i=0;i<inds.size();i++) if(inds[i].s==s.s&&inds[i].tf==tf&&inds[i].type==ty&&inds[i].per==per) return (int)i; Ind x; x.s=s.s; x.tf=tf; x.type=ty; x.per=per; inds.push_back(x); return (int)inds.size()-1; }
void resetIndicators(){ inds.clear(); }
int iMA(const MString&s,ENUM_TIMEFRAMES tf,int p,int,ENUM_MA_METHOD,int){ return mk(s,tf,0,p);} int iADX(const MString&s,ENUM_TIMEFRAMES tf,int p){ return mk(s,tf,1,p);} int iATR(const MString&s,ENUM_TIMEFRAMES tf,int p){ return mk(s,tf,2,p);} int iRSI(const MString&s,ENUM_TIMEFRAMES tf,int p,int){ return mk(s,tf,3,p);} int iBands(const MString&s,ENUM_TIMEFRAMES tf,int p,int,double,int){ return mk(s,tf,4,p);} bool IndicatorRelease(int){ return true; }
static void calc(Ind&x){ auto&v=H.sym(x.s).bars[x.tf]; if(v.empty()) return; size_t end=v.size()-1; for(size_t i=x.n;i<end;i++){ double c=v[i].close; double tr=i?std::max(v[i].high,v[i-1].close)-std::min(v[i].low,v[i-1].close):v[i].high-v[i].low; double a=2.0/(x.per+1);
  if(x.type==0){ x.st[0]=i?x.st[0]+a*(c-x.st[0]):c; x.b[0].push_back(x.st[0]); }
  else if(x.type==1){ double pd=0,md=0; if(i){ double u=v[i].high-v[i-1].high,d=v[i-1].low-v[i].low; if(u<0)u=0; if(d<0)d=0; if(u>d)d=0; else if(d>u)u=0; else u=d=0; if(tr>0){ pd=100*u/tr; md=100*d/tr; } } x.st[0]+=a*(pd-x.st[0]); x.st[1]+=a*(md-x.st[1]); double s=x.st[0]+x.st[1],dx=s>0?100*fabs(x.st[0]-x.st[1])/s:0; x.st[2]+=a*(dx-x.st[2]); x.b[0].push_back(x.st[2]); x.b[1].push_back(x.st[0]); x.b[2].push_back(x.st[1]); }
  else if(x.type==2){ double s=0; int k=0; for(size_t j=i+1;j-->0&&k<x.per;k++){ s+=j?std::max(v[j].high,v[j-1].close)-std::min(v[j].low,v[j-1].close):v[j].high-v[j].low; } x.b[0].push_back(s/k); }
  else if(x.type==3){ double d=i?c-v[i-1].close:0; double w=1.0/std::min<double>((double)i+1,x.per); x.st[0]+=w*(std::max(d,0.0)-x.st[0]); x.st[1]+=w*(std::max(-d,0.0)-x.st[1]); double s=x.st[0]+x.st[1]; x.b[0].push_back(s>0?100*x.st[0]/s:50); }
  else { double s=0,q=0; int k=0; for(size_t j=i+1;j-->0&&k<x.per;k++) s+=v[j].close; s/=k; k=0; for(size_t j=i+1;j-->0&&k<x.per;k++) q+=(v[j].close-s)*(v[j].close-s); q=sqrt(q/k); x.b[0].push_back(s); x.b[1].push_back(s+2*q); x.b[2].push_back(s-2*q); }
  x.n=i+1; } }
int CopyBuffer(int h,int buf,int st,int c,MArr<double>&o){ if(H.F.noData||(H.F.lagBars&&H.now%60<1)) return -1; Ind&x=inds[(size_t)h]; calc(x); auto&b=x.b[buf]; long e=(long)b.size()-(st-1),s=e-c; if(s<0||st<1) return -1; o.v.assign(b.begin()+s,b.begin()+e); return c; }
// ---------- ordens ----------
bool OrderCalcProfit(ENUM_ORDER_TYPE t,const MString&n,double v,double o,double c,double&p){ Sym&s=H.sym(n.s); p=(c-o)*(t==ORDER_TYPE_BUY?1:-1)*v*s.contract*H.money; return true; }
bool OrderCalcMargin(ENUM_ORDER_TYPE,const MString&n,double v,double pr,double&m){ Sym&s=H.sym(n.s); m=v*s.contract*pr*H.money/s.lev; return true; }
static uint validate(const MqlTradeRequest&r){ Sym&s=H.sym(r.symbol.s); if(H.F.disconnected) return TRADE_RETCODE_CONNECTION; if(r.position==0){ double k=r.volume/s.vstep; if(r.volume<s.vmin-1e-9||r.volume>s.vmax+1e-9||fabs(k-round(k))>1e-6) return TRADE_RETCODE_INVALID_VOLUME; double m=r.volume*s.contract*s.ask*H.money/s.lev; if(m>H.equity()-H.margin()) return TRADE_RETCODE_NO_MONEY; }
  int f=r.type_filling==ORDER_FILLING_FOK?1:r.type_filling==ORDER_FILLING_IOC?2:0; if(!f||!(s.fill&f)) return TRADE_RETCODE_INVALID_FILL;
  if(r.position==0){ int d=r.type==ORDER_TYPE_BUY?1:-1; double ex=d>0?s.bid:s.ask; if(r.sl>0&&(ex-r.sl)*d<s.stops*s.point) return TRADE_RETCODE_INVALID_STOPS; if(r.tp>0&&(r.tp-ex)*d<s.stops*s.point) return TRADE_RETCODE_INVALID_STOPS; } return 0; }
bool OrderCheck(const MqlTradeRequest&r,MqlTradeCheckResult&c){ c={}; c.retcode=validate(r); H.checks++; return c.retcode==0; }
static bool res(MqlTradeResult&o,uint rc){ o.retcode=rc; H.rets[rc]++; return rc==TRADE_RETCODE_DONE||rc==TRADE_RETCODE_DONE_PARTIAL; }
bool OrderSend(const MqlTradeRequest&r,MqlTradeResult&o){ o={}; H.sends++;
  if(H.F.disconnected) return res(o,TRADE_RETCODE_CONNECTION); Sym&s=H.sym(r.symbol.s.empty()?g_curSymbol.s:r.symbol.s);
  if((r.position!=0||r.action==TRADE_ACTION_REMOVE)&&H.server==H.F.trocaPara) H.F.mexeFora++;
  if(r.action==TRADE_ACTION_SLTP){ for(auto&p:H.pos) if(p.ticket==r.position){ double ex=p.dir>0?s.bid:s.ask; if(r.sl>0&&(ex-r.sl)*p.dir<=s.stops*s.point) return res(o,TRADE_RETCODE_INVALID_STOPS); if(r.tp>0&&(r.tp-ex)*p.dir<=s.stops*s.point) return res(o,TRADE_RETCODE_INVALID_STOPS); if(H.F.failModify>0){ H.F.failModify--; return res(o,TRADE_RETCODE_REJECT);} p.sl=r.sl; p.tp=r.tp; H.mods++; return res(o,TRADE_RETCODE_DONE); } return res(o,TRADE_RETCODE_REJECT); }
  if(r.action==TRADE_ACTION_REMOVE) return res(o,TRADE_RETCODE_REJECT);
  if(r.position!=0&&H.F.trocaFechar>0){ H.F.trocaFechar--; H.F.trocas++; H.server=H.F.trocaPara; return res(o,TRADE_RETCODE_REQUOTE); }
  if(r.position!=0){ if(H.F.placedClose>0){ H.F.placedClose--; return res(o,TRADE_RETCODE_PLACED); } if(H.F.halfClose>0) for(size_t i=0;i<H.pos.size();i++) if(H.pos[i].ticket==r.position&&H.pos[i].vol>=2*s.vmin-1e-9){ H.F.halfClose--; double v=std::max(s.vmin,std::floor(H.pos[i].vol/2/s.vstep+1e-9)*s.vstep); H.closePos(i,v,H.pos[i].dir>0?s.bid:s.ask,"ea"); o.volume=v; return res(o,TRADE_RETCODE_DONE_PARTIAL); } if(H.F.failClose>0){ H.F.failClose--; return res(o,TRADE_RETCODE_REJECT);} for(size_t i=0;i<H.pos.size();i++) if(H.pos[i].ticket==r.position){ double left=H.pos[i].vol-r.volume; if(left>1e-9&&(left<s.vmin-1e-9||r.volume<s.vmin-1e-9)){ H.badVolume++; return res(o,TRADE_RETCODE_INVALID_VOLUME);} H.closePos(i,r.volume,H.pos[i].dir>0?s.bid:s.ask,"ea"); o.volume=r.volume; return res(o,TRADE_RETCODE_DONE);} return res(o,TRADE_RETCODE_REJECT); }
  uint v=validate(r); if(v) return res(o,v); H.opens++; H.baseAntes=std::min(H.balance,H.equity());
  if(H.F.requote>0){ H.F.requote--; if(H.F.requoteMove>0){ double k=(r.type==ORDER_TYPE_BUY?1:-1)*H.F.requoteMove*s.bid; s.bid+=k; s.ask+=k; } if(H.F.trocaRequote) H.server=H.F.trocaPara; return res(o,TRADE_RETCODE_REQUOTE);} if(H.F.trocaRequote&&H.server==H.F.trocaPara) H.F.abertasFora++; if(H.F.timeoutLost>0){ H.F.timeoutLost--; return res(o,TRADE_RETCODE_TIMEOUT);}
  double vol=r.volume; bool part=false; if(H.F.partial>0&&vol>2*s.vmin){ H.F.partial--; vol=std::max(s.vmin,std::floor(vol/2/s.vstep)*s.vstep); part=true; }
  Pos p; p.ticket=++H.seq; p.sym=s.name; p.dir=r.type==ORDER_TYPE_BUY?1:-1; p.vol=rnd(vol,8); p.open=rnd((p.dir>0?s.ask:s.bid)+p.dir*H.F.slippage*s.point,s.digits); p.sl=H.F.dropSL>0?0:r.sl; if(H.F.dropSL>0)H.F.dropSL--; p.tp=r.tp; p.magic=(long)r.magic; p.comment=r.comment.s.substr(0,31); p.t=H.now; H.pos.push_back(p);
  Deal d; d.ticket=++H.seq; d.pos=p.ticket; d.sym=p.sym; d.t=H.now; d.type=p.dir>0?DEAL_TYPE_BUY:DEAL_TYPE_SELL; d.entry=DEAL_ENTRY_IN; d.vol=p.vol; d.price=p.open; d.comm=rnd(-s.commission*p.vol*H.money,2); d.magic=p.magic; d.comment=p.comment; d.spr=s.ask-s.bid; d.slip=H.F.slippage*s.point; H.balance+=d.comm; H.deals.push_back(d); H.dealFlag=true; H.filled++; if(H.onOpen) H.onOpen(); if(H.F.trocaAbrir>0){ H.F.trocaAbrir--; H.F.trocas++; H.server=H.F.trocaPara; }
  if(H.F.timeoutDone>0){ H.F.timeoutDone--; return res(o,TRADE_RETCODE_TIMEOUT);} 
  o.order=p.ticket; o.deal=d.ticket; o.volume=p.vol; o.price=p.open; return res(o,part?TRADE_RETCODE_DONE_PARTIAL:TRADE_RETCODE_DONE); }
static Pos cur; 
int PositionsTotal(){ return (int)H.pos.size(); } ulong PositionGetTicket(int i){ if(i<0||(size_t)i>=H.pos.size()) return 0; cur=H.pos[(size_t)i]; return cur.ticket; }
bool PositionSelectByTicket(ulong t){ for(auto&p:H.pos) if(p.ticket==t){ cur=p; return true;} return false; } bool PositionSelect(const MString&n){ for(auto&p:H.pos) if(p.sym==n.s){ cur=p; return true;} return false; }
long PositionGetInteger(ENUM_POSITION_PROPERTY_INTEGER p){ switch(p){case POSITION_MAGIC:return cur.magic;case POSITION_TYPE:return cur.dir>0?0:1;case POSITION_TIME:return cur.t;default:return (long)cur.ticket;} }
double PositionGetDouble(ENUM_POSITION_PROPERTY_DOUBLE p){ switch(p){case POSITION_VOLUME:return cur.vol;case POSITION_PRICE_OPEN:return cur.open;case POSITION_SL:return cur.sl;case POSITION_TP:return cur.tp;case POSITION_PROFIT:return H.ppl(cur);case POSITION_SWAP:return cur.swap;default:{ Sym&s=H.sym(cur.sym); return cur.dir>0?s.bid:s.ask; }} }
MString PositionGetString(ENUM_POSITION_PROPERTY_STRING p){ return p==POSITION_SYMBOL?cur.sym:cur.comment; }
int OrdersTotal(){ return 0; } ulong OrderGetTicket(int){ return 0; } long OrderGetInteger(ENUM_ORDER_PROPERTY_INTEGER){ return 0; } MString OrderGetString(ENUM_ORDER_PROPERTY_STRING){ return ""; }
static std::vector<size_t> sel;
bool HistorySelect(datetime a,datetime b){ if(H.F.noHist) return false;  sel.clear(); auto it=std::lower_bound(H.deals.begin(),H.deals.end(),a,[](const Deal&d,long x){return d.t<x;}); for(size_t i=(size_t)(it-H.deals.begin());i<H.deals.size();i++) if(H.deals[i].t<=b) sel.push_back(i); return true; }
bool HistorySelectByPosition(long id){ sel.clear(); for(size_t i=H.deals.size();i-->0;){ if(H.deals[i].pos==(ulong)id) sel.insert(sel.begin(),i); if(H.deals[i].ticket<(ulong)id) break; } return true; }
int HistoryDealsTotal(){ return (int)sel.size(); } ulong HistoryDealGetTicket(int i){ if(H.F.noTicket){ H.F.usadas++; return 0; } if(H.F.badTicket&&H.deals[sel[(size_t)i]].ticket==H.F.badTicket){ if(H.F.badSkip>0) H.F.badSkip--; else if(H.F.badTimes>0){ H.F.badTimes--; H.F.usadas++; return 0; } } return H.deals[sel[(size_t)i]].ticket; }
static Deal& dl(ulong t){ auto it=std::lower_bound(H.deals.begin(),H.deals.end(),t,[](const Deal&d,ulong x){return d.ticket<x;}); if(it==H.deals.end()||it->ticket!=t) for(it=H.deals.begin();it!=H.deals.end()&&it->ticket!=t;) ++it; static Deal vazio; if(it==H.deals.end()){ vazio=Deal(); return vazio; } return *it; } // registros podem ter chegado fora de ordem
long HistoryDealGetInteger(ulong t,ENUM_DEAL_PROPERTY_INTEGER p){ Deal&d=dl(t); switch(p){case DEAL_TYPE:return d.type;case DEAL_TIME:return d.t;case DEAL_MAGIC:return d.magic;case DEAL_ENTRY:return d.entry;default:return (long)d.pos;} }
double HistoryDealGetDouble(ulong t,ENUM_DEAL_PROPERTY_DOUBLE p){ Deal&d=dl(t); switch(p){case DEAL_PROFIT:return d.profit;case DEAL_SWAP:return d.swap;case DEAL_COMMISSION:return d.comm;case DEAL_VOLUME:return d.vol;default:return 0;} }
static bool propRuim(ulong t){ if(H.F.badProp!=t||t==0) return false; H.F.usadas++; return true; }
bool HistoryDealGetInteger(ulong t,ENUM_DEAL_PROPERTY_INTEGER p,long&v){ if(propRuim(t)) return false; v=HistoryDealGetInteger(t,p); return true; }
bool HistoryDealGetDouble(ulong t,ENUM_DEAL_PROPERTY_DOUBLE p,double&v){ if(propRuim(t)) return false; v=HistoryDealGetDouble(t,p); return true; }
MString HistoryDealGetString(ulong t,ENUM_DEAL_PROPERTY_STRING p){ Deal&d=dl(t); return p==DEAL_SYMBOL?d.sym:d.comment; }
bool CalendarValueHistory(MArr<MqlCalendarValue>&v,datetime a,datetime b,decltype(NULL),const MString&){ v.v.clear(); if(H.F.noCalendar||H.tester){ H.err=4014; return false; } for(size_t i=0;i<H.news.size();i++) if(H.news[i].first>=a&&H.news[i].first<=b) v.v.push_back({i,i,H.news[i].first}); return true; }
bool CalendarEventById(ulong i,MqlCalendarEvent&e){ e={}; e.id=i; e.importance=CALENDAR_IMPORTANCE_HIGH; e.name=H.news[i].second; e.event_code=H.news[i].second; return true; }
// ---------- variaveis globais ----------
bool GlobalVariableCheck(const MString&n){ if(H.hook){ auto f=H.hook; H.hook=nullptr; auto cs=g_curSymbol; auto ch=H.chart; f(n.s); if(!H.hook) H.hook=f; g_curSymbol=cs; H.chart=ch; } if(H.gvFail&&H.gvFail('C',n.s)) return false; return H.gv.count(n.s)>0; } datetime GlobalVariableSet(const MString&n,double v){ if(H.gvFail&&H.gvFail('S',n.s)) return 0; H.gv[n.s]={v,TimeLocal()}; if(H.onSet) H.onSet(n.s,v); return TimeLocal(); } bool GlobalVariableGet(const MString&n,double&v){ if(H.gvFail&&H.gvFail('L',n.s)) return false; auto i=H.gv.find(n.s); if(i==H.gv.end()) return false; v=i->second.first; return true; }
bool GlobalVariableTemp(const MString&n){ if(H.gv.count(n.s)) return false; H.gv[n.s]={0,TimeLocal()}; H.gvTemp.insert(n.s); return true; } bool GlobalVariableSetOnCondition(const MString&n,double v,double c){ if(H.gvFail&&H.gvFail('T',n.s)) return false; auto i=H.gv.find(n.s); if(i==H.gv.end()||i->second.first!=c) return false; i->second={v,TimeLocal()}; return true; }
bool GlobalVariableDel(const MString&n){ if(H.onDel) H.onDel(n.s); return H.gv.erase(n.s)>0; } int GlobalVariablesTotal(){ return (int)H.gv.size(); } MString GlobalVariableName(int i){ auto it=H.gv.begin(); std::advance(it,i); return it->first; } datetime GlobalVariableTime(const MString&n){ auto i=H.gv.find(n.s); return i==H.gv.end()?0:i->second.second; } void GlobalVariablesFlush(){ H.flushes++; }
// ---------- arquivos ----------
struct Fl{ std::string path,data; size_t rd=0; bool w=false,open=false; size_t saved=0; }; static std::vector<Fl> fls;
static std::string fp(const MString&n,bool c){ std::string p=n.s; for(auto&x:p) if(x=='\\') x='/'; return H.dir+(c?"/Common/":"/Files/")+p; }
static void fsave(Fl&f){ if(!f.w) return; std::ofstream o; if(f.saved==0){ fs::create_directories(fs::path(f.path).parent_path()); o.open(f.path,std::ios::binary);} else o.open(f.path,std::ios::binary|std::ios::app); o.write(f.data.data()+f.saved,(long)(f.data.size()-f.saved)); f.saved=f.data.size(); }
int FileOpen(const MString&n,int fl,int,uint){ Fl f; f.path=fp(n,fl&FILE_COMMON); f.w=fl&FILE_WRITE; bool ex=fs::exists(f.path); if((fl&FILE_READ)&&ex){ std::ifstream i(f.path,std::ios::binary); f.data.assign(std::istreambuf_iterator<char>(i),{}); f.saved=f.w?f.data.size():0; } else if(!f.w){ H.err=5004; return -1; } f.open=true; for(size_t i=0;i<fls.size();i++) if(!fls[i].open){ fls[i]=f; return (int)i; } fls.push_back(f); return (int)fls.size()-1; }
void FileClose(int h){ Fl&f=fls[(size_t)h]; fsave(f); if(f.w&&f.data.empty()){ fs::create_directories(fs::path(f.path).parent_path()); std::ofstream o(f.path); } f.open=false; f.data.clear(); } ulong FileSize(int h){ return fls[(size_t)h].data.size(); } uint FileWriteString(int h,const MString&s){ fls[(size_t)h].data+=s.s; return (uint)s.s.size(); } bool FileSeek(int,long,ENUM_FILE_POSITION){ return true; } void FileFlush(int h){ fsave(fls[(size_t)h]); }
bool FileIsEnding(int h){ return fls[(size_t)h].rd>=fls[(size_t)h].data.size(); } MString FileReadString(int h){ Fl&f=fls[(size_t)h]; size_t e=f.data.find('\n',f.rd); std::string r=f.data.substr(f.rd,e==std::string::npos?std::string::npos:e-f.rd); f.rd=e==std::string::npos?f.data.size():e+1; if(!r.empty()&&r.back()=='\r') r.pop_back(); return r; }
bool FileMove(const MString&a,int,const MString&b,int){ std::error_code e; fs::rename(fp(a,false),fp(b,false),e); return !e; } bool FileIsExist(const MString&n,int c){ return fs::exists(fp(n,c&FILE_COMMON)); }
// ---------- objetos ----------
std::map<std::string,Obj>& objs(){ return H.objs[H.chart]; }
bool ObjectCreate(long,const MString&n,ENUM_OBJECT t,int,datetime t1,double p1,datetime t2,double p2){ static int z=0; auto&o=objs()[n.s]; if(o.type==0) o.z=++z; o.type=t; o.t1=t1; o.t2=t2; o.p1=p1; o.p2=p2; H.objCalls++; return true; } bool ObjectDelete(long,const MString&n){ return objs().erase(n.s)>0; } int ObjectFind(long,const MString&n){ return objs().count(n.s)?0:-1; }
int ObjectsDeleteAll(long,const MString&p){ int k=0; auto&m=objs(); for(auto i=m.begin();i!=m.end();) if(i->first.compare(0,p.s.size(),p.s)==0){ i=m.erase(i); k++; } else ++i; return k; }
bool ObjectSetInteger(long,const MString&n,ENUM_OBJECT_PROPERTY_INTEGER p,long v){ auto i=objs().find(n.s); if(i==objs().end()) return false; i->second.i[p]=v; H.objCalls++; return true; } bool ObjectSetInteger(long,const MString&n,ENUM_OBJECT_PROPERTY_INTEGER,int m,long v){ auto i=objs().find(n.s); if(i==objs().end()) return false; (m?i->second.t2:i->second.t1)=v; return true; }
bool ObjectSetDouble(long,const MString&n,ENUM_OBJECT_PROPERTY_DOUBLE,double v){ auto i=objs().find(n.s); if(i==objs().end()) return false; i->second.p1=v; return true; } bool ObjectSetString(long,const MString&n,ENUM_OBJECT_PROPERTY_STRING p,const MString&v){ auto i=objs().find(n.s); if(i==objs().end()) return false; i->second.s[p]=v.s; H.objCalls++; return true; }
long ObjectGetInteger(long,const MString&n,ENUM_OBJECT_PROPERTY_INTEGER p){ auto i=objs().find(n.s); return i==objs().end()?0:i->second.i[p]; } double ObjectGetDouble(long,const MString&n,ENUM_OBJECT_PROPERTY_DOUBLE){ auto i=objs().find(n.s); return i==objs().end()?0:i->second.p1; }
