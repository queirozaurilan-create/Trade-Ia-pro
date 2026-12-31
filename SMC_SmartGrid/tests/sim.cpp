// Condutor: carrega o EA, alimenta precos, verifica invariantes e roda cenarios.
#include "host.h"
#include <random>
#include <fstream>
#include <sstream>
#include <iostream>
#include <filesystem>
#include <algorithm>
#include <functional>
#include <unistd.h>
#include <climits>
#include <array>
namespace fs=std::filesystem;
static std::string SO; static int soN=0;
#define L(n) *(void**)(&e.n)=dlsym(e.h,"ea_" #n)
bool load(EA&e){ std::string p=H.dir+"/ea_"+std::to_string(getpid())+"_"+std::to_string(soN++)+".so"; fs::create_directories(H.dir); fs::copy_file(SO,p,fs::copy_options::overwrite_existing); e.h=dlopen(p.c_str(),RTLD_NOW|RTLD_LOCAL); fs::remove(p); if(!e.h){ fprintf(stderr,"%s\n",dlerror()); exit(2);} 
  L(init);L(deinit);L(tick);L(timer);L(deal);L(click);L(tester);L(get);L(block);L(events);L(zonas);L(session);L(sesstart);L(rollover);L(weekend);L(dash); *(void**)(&e.set)=dlsym(e.h,"ea_set_input"); *(void**)(&e.blockName)=dlsym(e.h,"ea_block_name"); *(void**)(&e.blockTotal)=dlsym(e.h,"ea_block_total");
  for(auto&kv:e.inputs) if(!e.set(kv.first.c_str(),kv.second.c_str())){ fprintf(stderr,"input desconhecido %s\n",kv.first.c_str()); exit(2);} g_curSymbol=e.sym; H.chart=e.chart; return true; }
int start(EA&e){ load(e); return e.init(); }
void ctx(EA&e){ g_curSymbol=e.sym; H.chart=e.chart; }
void stop(EA&e,bool crash=false){ ctx(e); if(!crash) e.deinit(1); dlclose(e.h); e.h=nullptr; if(crash){ for(auto&n:H.gvTemp) H.gv.erase(n); H.gvTemp.clear(); } }

// ---------- dados ----------
std::vector<M1Bar> synth(uint seed,long t0,int days,double p0,double volM1,bool gold,bool rw=false){ std::mt19937 g(seed); std::normal_distribution<double> n; std::uniform_real_distribution<double> u; std::vector<M1Bar> o; double p=p0,anchor=p0,drift=0,vm=1,mr=0; long left=0; double shock=1;
  for(long t=t0;t<t0+days*86400L;t+=60){ long dow=(t/86400+4)%7,h=(t%86400)/3600; if(gold&&(dow==6||(dow==5&&h>=21)||(dow==0&&h<23)||(h==21))) continue;
    if(left--<=0){ double r=u(g); left=(long)(240+u(g)*2600); anchor=p; vm=0.8+u(g)*0.5; mr=0; drift=0; if(r<0.45){ drift=(u(g)<0.5?-1:1)*volM1*(0.035+0.05*u(g)); } else if(r<0.85){ mr=0.006+0.01*u(g);} else if(r<0.93){ vm=2.2+u(g); left/=4; } else { vm=0.45; left/=3; } if(rw){ drift=0; mr=0; } }
    if(u(g)<0.0004) shock=3+4*u(g); shock=1+(shock-1)*0.97; double sea=gold?(h>=7&&h<17?1.25:0.65):(h>=12&&h<21?1.2:0.85); double s=volM1*vm*sea*shock*p; double o0=p,hi=p,lo=p; for(int k=0;k<6;k++){ p+=n(g)*s/2.449+(drift*p-mr*(p-anchor)*(mr>0))/6; hi=std::max(hi,p); lo=std::min(lo,p);} o.push_back({t,o0,hi,lo,p,(long)(60*vm*sea*shock*(0.7+0.6*u(g)))}); }
  return o; }
std::vector<M1Bar> csvBars(const std::string&f){ std::ifstream i(f); std::string l; std::vector<M1Bar> o; while(getline(i,l)){ M1Bar b; if(sscanf(l.c_str(),"%ld,%lf,%lf,%lf,%lf,%ld,%lf",&b.t,&b.o,&b.h,&b.l,&b.c,&b.v,&b.sp)>=6) o.push_back(b);} return o; }
void setupSym(const std::string&n){ Sym s; s.name=n; if(n.find("BTC")!=std::string::npos){ s.spread=18; s.contract=1; s.digits=2; s.point=0.01; s.lev=400; s.vstep=0.01; s.vmin=0.01; } else if(n.find("ETH")!=std::string::npos){ s.spread=1.5; s.contract=1; s.digits=2; s.point=0.01; s.lev=400; s.vstep=0.1; s.vmin=0.1; } else { s.spread=0.20; s.contract=100; s.digits=3; s.point=0.001; s.lev=500; s.is24x7=false; s.swapL=-40; } H.syms[n]=s; }

// ---------- invariantes ----------
struct Watch{ std::map<ulong,double> sl; std::map<std::string,std::vector<double>> lots; std::map<std::string,std::set<ulong>> seen; std::map<std::string,double> risk,bal; std::vector<std::string> bad; double worstR=0; int maxPos=0; double maxOpenRisk=0; long ticks=0; int maxLv=0; std::map<std::string,int> dirs; };
struct Run{ std::vector<EA*> eas; Watch w; bool noCheckSL=false; double peak=0; };
void fail(Run&r,const std::string&s){ if(r.w.bad.size()<20) r.w.bad.push_back(TimeToString(H.now,7).s+" "+s); }
// cada grafico (simbolo + base do magic) e fiscalizado a parte: 260100 = H4, 260200 = H1, 260300 = recuo, 260400 = day trade
void check(Run&r){ Watch&w=r.w; w.ticks++; std::map<std::string,int> cnt,dir; int own=0;
  for(auto&p:H.pos){ if(p.magic<260100||p.magic>=261000) continue; own++; std::string g=p.sym+(p.magic<260200?"":"/"+std::to_string(p.magic/100*100)); cnt[g]++; if(dir.count(g)&&dir[g]!=p.dir) fail(r,"duas direcoes em "+g); dir[g]=p.dir; if(p.sl<=0&&!r.noCheckSL) fail(r,"posicao sem SL "+std::to_string(p.ticket));
    if(w.sl.count(p.ticket)&&p.sl>0&&(p.sl-w.sl[p.ticket])*p.dir<-1e-6) fail(r,"SL afastado "+std::to_string(p.ticket)); if(p.sl>0) w.sl[p.ticket]=p.sl;
    if(!w.seen[g].count(p.ticket)){ auto&l=w.lots[g]; if(!l.empty()&&w.seen[g].size()&&p.vol>l.front()+1e-9) fail(r,"lote maior que o primeiro da cesta (martingale?)"); l.push_back(p.vol); w.seen[g].insert(p.ticket);} }
  for(auto&k:w.seen) if(!cnt.count(k.first)){ k.second.clear(); w.lots[k.first].clear(); }
  for(auto&k:cnt){ w.maxLv=std::max(w.maxLv,k.second); if(k.second>6) fail(r,"mais de 6 posicoes"); }
  w.maxPos=std::max(w.maxPos,own); double eq=H.equity(); r.peak=std::max(r.peak,eq); H.maxDD=std::max(H.maxDD,100*(r.peak-eq)/r.peak);
  if(!r.eas.empty()&&r.eas[0]->h&&w.ticks%7==0){ ctx(*r.eas[0]); double b=r.eas[0]->get("base"),o=r.eas[0]->get("openrisk"); if(b>0){ double pc=100*o/b; w.maxOpenRisk=std::max(w.maxOpenRisk,pc); if(pc>r.eas[0]->get("prof.riskOpen")*1.10+0.02) fail(r,"risco aberto "+std::to_string(pc)+"%"); } } }
void drive(Run&r,const std::string&sym,double bid,long t,long vol){ H.tick(sym,bid,t,vol); for(auto e:r.eas){ if(!e->h||e->sym!=sym) continue; ctx(*e); if(H.dealFlag){ H.dealFlag=false; for(auto x:r.eas) if(x->h){ ctx(*x); x->deal(); } ctx(*e);} e->tick(); } check(r); }
// caminho dentro do minuto: 0 = pela cor do candle; 1 = pessimista (com posicao aberta, primeiro o extremo contrario)
int pathMode=0; double spreadPct=0,spreadVar=0; uint32_t spRnd=12345;
void bar(Run&r,const std::string&sym,const M1Bar&b,int dens=1){ bool lowFirst=b.c>=b.o; if(pathMode==1) for(auto&p:H.pos) if(p.sym==sym) lowFirst=p.dir>0;
  if(spreadPct>0) H.sym(sym).spread=b.o*spreadPct/100; if(spreadVar>1){ spRnd=spRnd*1664525u+1013904223u; double u=(spRnd>>8)/16777216.0; H.F.spreadMult=1+(spreadVar-1)*u*u*u; }
  double pts[4]={b.o,lowFirst?b.l:b.h,lowFirst?b.h:b.l,b.c}; int n=0; long tot=3*dens+1; for(int k=0;k<3;k++) for(int j=(k?1:0);j<=dens;j++){ double p=pts[k]+(pts[k+1]-pts[k])*j/dens; H.cont=(n>0); drive(r,sym,p,b.t+n*58/tot,std::max(1L,b.v/tot)); n++; } H.cont=false;
  for(auto e:r.eas) if(e->h&&e->sym==sym){ ctx(*e); e->timer(); } }
void warm(const std::string&sym,const std::vector<M1Bar>&v,size_t n){ for(size_t i=0;i<n&&i<v.size();i++) H.preload(sym,v[i]); if(n) H.now=v[n-1].t+59; }
void reset(double bal){ std::string d=H.dir; bool vb=H.verbose; H=Host(); H.dir=d; H.verbose=vb; H.balance=bal; resetIndicators(); fs::remove_all(H.dir); }

int fails=0,passes=0; std::ofstream rep;
void ok(bool c,const std::string&n,const std::string&d=""){ (c?passes:fails)++; std::string s=std::string(c?"PASSOU ":"FALHOU ")+n+(d.empty()?"":" — "+d); std::cout<<s<<std::endl; rep<<s<<"\n"; }
std::string f2(double x,int d=2){ char b[64]; snprintf(b,64,"%.*f",d,x); return b; }
bool logHas(const std::string&k,size_t from=0){ for(size_t i=from;i<H.log.size();i++) if(H.log[i].find(k)!=std::string::npos) return true; return false; }
int logCount(const std::string&k){ int n=0; for(auto&s:H.log) if(s.find(k)!=std::string::npos) n++; return n; }
void inv(Run&r,const std::string&n){ std::string d; for(auto&b:r.w.bad) d+="["+b+"] "; ok(r.w.bad.empty(),n+": invariantes (SL sempre presente e nunca afastado, uma direcao, sem martingale, risco aberto)",d); }
#include "scenarios.inc"
int main(int c,char**v){ setvbuf(stdout,nullptr,_IOLBF,0); SO=v[1]; std::string mode=v[2]; H.dir=std::string(v[3]); if(mode=="tests"){ rep.open(c>4?v[4]:"/dev/null"); tests(c>5?v[5]:""); std::string s="\nTOTAL: "+std::to_string(passes)+" passaram, "+std::to_string(fails)+" falharam"; std::cout<<s<<"\n"; rep<<s<<"\n"; return fails?1:0; } if(mode=="video"){ reset(10000); setupSym("BTCUSDm"); auto d=synth(1,T0,3,60000,0.00055,false); warm("BTCUSDm",d,2000); In in; for(int k=6;k<c;k++){ std::string x=v[k]; size_t q=x.find('='); in.push_back({x.substr(0,q),x.substr(q+1)}); } in.push_back({"InpStrategyMode","10"}); in.push_back({"InpEntryTimeframe","1"}); EA e=mkEA("BTCUSDm",1,in); if(start(e)) return 2; auto fn=(int(*)(const char*,const char*))dlsym(e.h,"ea_video"); if(getenv("ESPERA")){ auto g=(int(*)(const char*,int*))dlsym(e.h,"ea_espera"); int c[5]={0,0,0,0,0},r=g(v[4],c); std::cout<<r; for(int k:c) std::cout<<" "<<k; std::cout<<"\n"; stop(e); return 0; } int n=fn(v[4],v[5]); std::cout<<n<<" sinais\n"; stop(e); return n<0; } if(mode=="render"){ render(v[4]); return 0; } if(mode=="back") return back(c-4,v+4); if(mode=="conta") return conta(c-4,v+4); return 2; }
