// T040, regra do video: motor causal por tick. So decide com o que ja aconteceu. NAO foi rodado em preco real.
// Uso: 100_t040_motor ticks.csv [conta|mede] [estresse] [ponto]    ticks.csv: "ms,bid,ask", ms UTC, na ordem de chegada
// L;pernada;ms;origem;ponta            ficou elegivel          F;pernada;celula;ms;motivo   fim da celula (viva = ainda aberta no corte)
// S;pernada;celula;ms;ok|motivos       sinal                   N;pernada;celula;envio;entrada;preco;stop;alvo    entrada preenchivel
// R;pernada;celula;saida;preco;motivo;R                        so em "mede"
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <string>
#include <vector>
#include <list>
#include <algorithm>
using namespace std; typedef long long ll;
static const ll ATRASO=200,MIN=60000; static const double EPS=1e-9; static bool MEDE=false; static double PONTO=0.01;
// relogio de Nova York
static ll dias(int y,int m,int d){ y-=m<=2; ll e=(y>=0?y:y-399)/400; unsigned a=(unsigned)(y-e*400),b=(153*(m+(m>2?-3:9))+2)/5+d-1,c=a*365+a/4-a/100+b; return e*146097+(ll)c-719468; }
static int ano(ll d){ int y=1970+(int)(d/365.2425); while(dias(y+1,1,1)<=d) y++; while(dias(y,1,1)>d) y--; return y; }
static ll domingo(int y,int m,int n){ ll d=dias(y,m,1); int w=(int)((d+4)%7); return d+(7-w)%7+7*(n-1); }
static ll NY(ll ms){ static int ya=0; static ll a=0,b=0,i0=0,i1=0; if(ms<i0||ms>=i1){ ya=ano(ms/86400000); i0=dias(ya,1,1)*86400000; i1=dias(ya+1,1,1)*86400000; a=domingo(ya,3,2)*86400000+7*3600000; b=domingo(ya,11,1)*86400000+6*3600000; } return ms-(ms>=a&&ms<b?4:5)*3600000LL; }
static ll dia17(ll ms){ return (NY(ms)+7*3600000LL)/86400000; }
static bool fechado(ll ms,int ini){ ll t=NY(ms); int m=(int)(t%86400000/MIN),w=(int)((t/86400000+4)%7); return w==6||(w==5&&m>=ini)||(w==0&&m<1080)||(m>=ini&&m<1080); }

struct Barra{ double o=0,h=0,l=0,c=0; ll t1=0; size_t a=0; };                       // t1 = hora do primeiro tick; a = posicao dele na fita
struct Serie{ ll per; vector<Barra> B; Barra cur; ll k=-1; vector<double> tr; Serie(ll p):per(p){}
  bool virou(ll T)const{ return k>=0&&T/per!=k; } void fecha(){ int n=(int)B.size(); tr.push_back(n?max(cur.h,B[n-1].c)-min(cur.l,B[n-1].c):cur.h-cur.l); B.push_back(cur); k=-1; }
  void soma(ll T,double c,size_t i){ if(k<0){ k=T/per; cur.o=cur.h=cur.l=cur.c=c; cur.t1=T; cur.a=i; return; } cur.h=max(cur.h,c); cur.l=min(cur.l,c); cur.c=c; }
  double atr(int ate)const{ if(ate<13) return -1; double s=0; for(int i=ate-13;i<=ate;i++) s+=tr[i]; return s/14; }
  bool topo(int i)const{ return i>=2&&i+2<(int)B.size()&&B[i].h>=B[i-1].h&&B[i].h>=B[i-2].h&&B[i].h>B[i+1].h&&B[i].h>B[i+2].h; }
  bool fundo(int i)const{ return i>=2&&i+2<(int)B.size()&&B[i].l<=B[i-1].l&&B[i].l<=B[i-2].l&&B[i].l<B[i+1].l&&B[i].l<B[i+2].l; } };

struct Cel{ string nome; bool reg,conf; double z; bool semLado=false,semReg=false,semConf=false,sem50=false,semSpread=false,semAlvo=false; };
struct Zona{ double lo,x0,x1; bool viu; };
enum{ ESPERA,CEDO,TOCADA,ENVIADA,FIM };
struct Est{ int st=ESPERA; ll toque=0; double lo=0; vector<Zona> z; bool teve=false; };
struct Perna{ bool viva=false,eleg=false,susp=false,f60=false; double O=0,E=0,low=0; ll to=0,te=0,dia=0; int io=0,ie=0,ne=0; string id; vector<Est> c; };
struct Ordem{ string id; int k; ll envio; double nivel,stop,alvo; };
struct Pos{ string id; int k; double e,stop,alvo; ll t,sai=0; const char*mot=""; };

struct Lado{ int d; vector<Cel> cel; Serie m1{MIN},m5{5*MIN},m15{15*MIN}; vector<ll> ft; vector<double> fc; size_t base=0; Perna p; ll minMs=-1; vector<int> pf; int ptM1=-1,gasto=-1; list<Ordem> Q; list<Pos> X; ll T=0,Tant=-1; double c=0,e=0,x=0,s=0;
  int L15=0; double O15=0,E15=0; int pt15=-1,pb15=-1,ut15=-1,ub15=-1;                                                 // L15: 1 = a favor deste lado, -1 = contra
  double pr(double v)const{ v*=d; return v==0?0.0:v; }
  double nivel(double r)const{ return p.E-r*(p.E-p.O); }
  void acaba(int k,const char*w){ p.c[k].st=FIM; printf("F;%s;%s;%lld;%s\n",p.id.c_str(),cel[k].nome.c_str(),T,w); }
  void morre(const char*w,ll mms){ for(size_t k=0;k<cel.size()&&p.eleg;k++){ int st=p.c[k].st; if(st==TOCADA) acaba((int)k,w); else if(st==ESPERA) acaba((int)k,"nunca tocou"); else if(st==CEDO) acaba((int)k,"toque cedo demais"); } p.viva=false; minMs=mms; }
  // ---- M15: de que lado esta o tempo maior
  void fechaM15(){ m15.fecha(); int n=(int)m15.B.size()-1; const auto&B=m15.B; if(L15) E15=L15>0?max(E15,B[n].h):min(E15,B[n].l);
    bool up=false,dn=false; if(n>=1&&pt15>=0&&pt15!=ut15&&B[n].c>B[pt15].h&&B[n-1].c<=B[pt15].h){ up=true; ut15=pt15; } if(n>=1&&pb15>=0&&pb15!=ub15&&B[n].c<B[pb15].l&&B[n-1].c>=B[pb15].l){ dn=true; ub15=pb15; }
    if(up&&dn) L15=0; else if(up||dn){ int P=up?pt15:pb15,o=P+1; for(int i=P+1;i<=n;i++) if(up?B[i].l<=B[o].l:B[i].h>=B[o].h) o=i; L15=up?1:-1; O15=up?B[o].l:B[o].h; E15=up?B[o].h:B[o].l; for(int i=o;i<=n;i++) E15=up?max(E15,B[i].h):min(E15,B[i].l); }
    if(m15.topo(n-2)) pt15=n-2; if(m15.fundo(n-2)) pb15=n-2; }                       // so agora conhecidos: valem do proximo fechamento em diante
  const char* lado()const{ return L15>0?"":L15<0?"contra o lado":"sem lado"; }
  bool regiao(double v)const{ return L15>0?v<=E15-0.5*(E15-O15)+EPS:v<=O15-0.5*(O15-E15)+EPS; }        // desconto da pernada do M15 que estiver valendo
  // ---- M5: pernada
  void niveis(){ for(auto&q:p.c) if(q.st==ESPERA||q.st==CEDO) q.st=p.low<=nivel(0.5+cel[&q-&p.c[0]].z)+EPS?CEDO:ESPERA; }
  void medePonta(size_t de,size_t ate){ for(size_t i=de;i<ate;i++){ double v=fc[i-base]; if(v>p.E){ p.E=v; p.te=ft[i-base]; p.low=v; p.ie=bar5(i); } else p.low=min(p.low,v); } }
  int bar5(size_t i)const{ int n=(int)m5.B.size()-1; while(m5.B[n].a>i) n--; return n; }
  void fechaM5(){ m5.fecha(); int n=(int)m5.B.size()-1; auto&B=m5.B; size_t fim=base+ft.size(); if(m5.fundo(n-2)) pf.push_back(n-2); bool mudou=false;
    if(p.viva){ if(B[n].h>p.E){ medePonta(max(B[n].a,p0),fim); mudou=true; } p.susp=false; for(auto&q:p.c) if(q.st==TOCADA) for(size_t i=0;i<q.z.size();) if(B[n].c<q.z[i].lo) q.z.erase(q.z.begin()+i); else i++; }
    else { int o=-1; for(int i:pf) if(B[i].t1>minMs&&(o<0||B[i].l<=B[o].l)) o=i; if(o>=0){ p=Perna(); p.viva=true; p.io=o; p.O=B[o].l; p.dia=dia17(Tant); p.c.resize(cel.size()); size_t a=B[o].a; for(size_t i=a;i<B[o+1].a;i++) if(fc[i-base]==p.O) a=i; p.to=ft[a-base]; p.E=-1e300; medePonta(a+1,fim); } }
    if(!p.viva) return; if(!p.eleg){ double at=m5.atr(n); if(at>=0&&p.E-p.O>=3*at-EPS){ p.eleg=true; p.ne=n; mudou=true; char b[60]; snprintf(b,60,"%s-%lld-%lld",d>0?"C":"V",p.to,(B[n].t1/m5.per+1)*m5.per); p.id=b; } } if(p.eleg&&mudou){ if(p.ne==n) printf("L;%s;%lld;%.5f;%.5f\n",p.id.c_str(),T,pr(p.O),pr(p.E)); niveis(); }
    p.f60=p.eleg?n-p.ne>=60:n-p.io>=60; p0=fim; }
  size_t p0=0;
  // ---- entrada: a mesma funcao para contar e para medir
  void zonas(int k){ Est&q=p.c[k]; double a=nivel(0.764+cel[k].z),b=nivel(0.5+cel[k].z); const auto&B=m5.B; int n=(int)B.size()-1; auto poe=[&](double lo,double hi,int sabe){ double x0=max(lo,a),x1=min(hi,b); if(x1-x0<PONTO-EPS) return; for(int i=sabe+1;i<=n;i++) if(B[i].c<lo) return; q.z.push_back({lo,x0,x1,false}); };
    for(int i=p.io+1;i+1<=n;i++) if(B[i+1].l>B[i-1].h) poe(B[i-1].h,B[i+1].l,i+1); for(int i=p.io;i<=p.ie&&i+1<=n;i++) if(B[i].c<B[i].o&&B[i+1].c>B[i].h) poe(B[i].l,B[i].h,i+1); }
  void sinal(int k){ Est&q=p.c[k]; const Cel&z=cel[k]; double off=d>0?0:-s,lo=min(q.lo,c),st=lo-s+off,al=p.E+off,S=e-st,nv=nivel(0.5+z.z); string w; auto m=[&](const char*a){ if(!w.empty()) w+=","; w+=a; };
    if(!z.semLado&&*lado()) m(lado()); if(z.reg&&!z.semReg&&!regiao(e)) m("regiao"); if(!z.sem50&&e>nv+EPS) m("50%"); if(!z.semSpread&&s>0.15*S+EPS) m("spread"); if(!z.semAlvo&&al-e<1.5*S-EPS) m("alvo minimo"); if(fechado(T,990)) m("horario");
    printf("S;%s;%s;%lld;%s\n",p.id.c_str(),z.nome.c_str(),T,w.empty()?"ok":w.c_str()); if(!w.empty()) return; q.st=ENVIADA; Q.push_back({p.id,k,T,z.sem50?1e300:nv,st,al}); }
  void fechaM1(){ ll fim=(m1.k+1)*MIN; m1.fecha(); int n=(int)m1.B.size()-1; const auto&B=m1.B; int P=ptM1; bool rompe=P>=0&&P!=gasto&&n>=1&&B[n].c>B[P].h&&B[n-1].c<=B[P].h; if(rompe) gasto=P; double at=m1.atr(n-1);
    if(rompe&&p.viva&&p.eleg&&at>=0&&B[n].c-B[n].o>=at-EPS&&B[P].t1>p.te) for(size_t k=0;k<cel.size();k++){ Est&q=p.c[k]; if(q.st!=TOCADA||fim>q.toque+25*MIN) continue; if(cel[k].conf&&!cel[k].semConf){ bool v=false; for(auto&g:q.z) v|=g.viu; if(!v) continue; } sinal((int)k); }
    if(m1.topo(n-2)) ptM1=n-2; }
  void executa(){ for(auto q=Q.begin();q!=Q.end();){ if(T<q->envio+ATRASO){ ++q; continue; } const char*w=T>q->envio+MIN?"sem cotacao":x<=q->stop?"passou do stop":x>=q->alvo?"passou do alvo":e>q->nivel+EPS?"fora dos 50%":"preenchivel";
      printf("F;%s;%s;%lld;%s\n",q->id.c_str(),cel[q->k].nome.c_str(),T,w); if(string(w)=="preenchivel"){ printf("N;%s;%s;%lld;%lld;%.5f;%.5f;%.5f\n",q->id.c_str(),cel[q->k].nome.c_str(),q->envio,T,pr(e),pr(q->stop),pr(q->alvo)); if(MEDE) X.push_back({q->id,q->k,e,q->stop,q->alvo,T}); } q=Q.erase(q); } }
  void sai(Pos&q,double px){ printf("R;%s;%s;%lld;%.5f;%s;%.6f\n",q.id.c_str(),cel[q.k].nome.c_str(),T,pr(px),q.mot,(px-q.e)/(q.e-q.stop)); }
  void posicoes(){ for(auto q=X.begin();q!=X.end();){ bool f=false; if(q->sai){ if(T>=q->sai){ sai(*q,x); f=true; } } else if(x<=q->stop){ q->sai=T+ATRASO; q->mot="stop"; } else if(x>=q->alvo&&T>q->t){ q->mot="alvo"; sai(*q,q->alvo); f=true; } else if(dia17(T)!=dia17(q->t)){ q->sai=T+ATRASO; q->mot="virada"; } else if(fechado(T,1005)){ q->sai=T+ATRASO; q->mot="tempo"; } if(f) q=X.erase(q); else ++q; } }
  // ---- por ultimo: toque, fins e descartes
  void toques(){ if(!p.viva) return; if(!p.susp){ if(c<=p.E) p.low=min(p.low,c); if(p.eleg&&c<=p.E) for(size_t k=0;k<cel.size();k++){ Est&q=p.c[k]; const Cel&z=cel[k]; if(q.st==ESPERA&&c<=nivel(0.5+z.z)+EPS){ if(!z.semLado&&*lado()){ acaba((int)k,(string("toque: ")+lado()).c_str()); continue; } if(z.reg&&!z.semReg&&!regiao(c)){ acaba((int)k,"toque: fora da regiao"); continue; } q.st=TOCADA; q.toque=T; q.lo=c; if(z.conf) zonas((int)k); }
        if(q.st==TOCADA){ q.lo=min(q.lo,c); for(auto&g:q.z) if(g.x0-EPS<=c&&c<=g.x1+EPS) g.viu=q.teve=true; } } }
    if(c<p.O){ morre("origem furada",T); return; }
    if(p.eleg) for(size_t k=0;k<cel.size();k++) if(p.c[k].st==TOCADA&&c>=p.E) acaba((int)k,"volta a ponta");
    if(!p.susp&&c>p.E){ if(p.low<=p.E-0.5*(p.E-p.O)+EPS){ morre("volta a ponta",p.te); return; } p.susp=true; }
    if(dia17(T)!=p.dia){ morre("17:00",T-1); return; } if(p.f60){ morre("60 candles",T-1); return; }
    if(p.eleg) for(size_t k=0;k<cel.size();k++) if(p.c[k].st==TOCADA&&T>p.c[k].toque+25*MIN) acaba((int)k,cel[k].conf&&!cel[k].semConf&&!p.c[k].teve?"sem confluencia":"prazo"); }
  void tick(ll t,double bid,double ask){ T=t; s=ask-bid; c=d*bid; e=d>0?ask:-bid; x=d>0?bid:-ask;
    if(m15.virou(T)) fechaM15(); if(m5.virou(T)) fechaM5(); if(m1.virou(T)) fechaM1(); executa(); posicoes(); toques(); if(L15>0&&c<O15) L15=0; else if(L15<0&&c>O15) L15=0; pf.erase(remove_if(pf.begin(),pf.end(),[&](int i){return c<m5.B[i].l;}),pf.end());
    size_t i=base+ft.size(); m1.soma(T,c,i); m5.soma(T,c,i); m15.soma(T,c,i); ft.push_back(T); fc.push_back(c); Tant=T;
    if(ft.size()>4000000&&m5.B.size()>400){ size_t a=min(m5.B[m5.B.size()-400].a,p0)-base; ft.erase(ft.begin(),ft.begin()+a); fc.erase(fc.begin(),fc.begin()+a); base+=a; } }
  void corte(){ if(p.viva&&p.eleg) for(size_t k=0;k<cel.size();k++) if(p.c[k].st<ENVIADA) acaba((int)k,"viva"); for(auto&q:Q) printf("F;%s;%s;%lld;viva\n",q.id.c_str(),cel[q.k].nome.c_str(),T); for(auto&q:X) printf("R;%s;%s;%lld;0;viva;0\n",q.id.c_str(),cel[q.k].nome.c_str(),T); } };

int main(int n,char**v){ if(n<2) return 2; MEDE=n>2&&string(v[2])=="mede"; double est=n>3?atof(v[3]):1; if(n>4) PONTO=atof(v[4]); vector<Cel> C; for(int k=0;k<4;k++) for(int z:{0,-25,-15,10,20}){ char b[20]; snprintf(b,20,z?"%c%+d":"%c","ABCD"[k],z); C.push_back({b,(k&1)==1,k>=2,z/100.0}); }
  for(int k=0;k<4;k++){ bool r=k&1,f=k>=2; string a(1,"ABCD"[k]); auto poe=[&](const char*w,bool Cel::*m){ Cel q{a+" sem "+w,r,f,0}; q.*m=true; C.push_back(q); }; poe("lado",&Cel::semLado); if(r) poe("regiao",&Cel::semReg); if(f) poe("confluencia",&Cel::semConf); poe("50%",&Cel::sem50); poe("spread",&Cel::semSpread); poe("alvo",&Cel::semAlvo); }
  Lado L[2]; L[0].d=1; L[1].d=-1; L[0].cel=L[1].cel=C; FILE*f=fopen(v[1],"r"); if(!f) return 1; char s[200]; while(fgets(s,200,f)){ char*p; ll t=strtoll(s,&p,10); if(*p!=',') continue; double b=strtod(p+1,&p),a=strtod(p+1,&p); a=b+(a-b)*est; for(auto&l:L) l.tick(t,b,a); } fclose(f); for(auto&l:L) l.corte(); return 0; }
