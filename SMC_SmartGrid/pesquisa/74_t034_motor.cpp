// T034, rascunho 6: motor causal por tick. So decide com o que ja aconteceu e escreve cada evento na hora em que ele ocorre.
// Uso: 74_t034_motor ticks.csv  (linhas "ms,bid,ask", ms UTC desde 1970, na ordem de chegada)
// Saida: E;<ms>;<pernada>;<celula>;<evento>;<detalhe>   e   T;<ms>;<pernada>;<celula>;entrada;stop;alvo;saida;motivo;R;ms_envio;ms_entrada
//        X;<ms>;<pernada>;<celula>;aberta|pendente   o que ainda estava vivo no ultimo tick: nao entra em conta nenhuma, so e contado
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <deque>
using namespace std; typedef long long ll;
static const ll ATRASO=200;                       // ms entre pedir e a corretora executar
static double EST=1.0;                            // 1,5 = estresse: so o ask sobe, os sinais nao mudam
struct Bar{ ll k=0; double o=0,h=0,l=0,c=0,minDepois=0; ll msMax=0; };
static ll dias(int y,int m,int d){ y-=m<=2; ll e=(y>=0?y:y-399)/400; unsigned a=(unsigned)(y-e*400),b=(153*(m+(m>2?-3:9))+2)/5+d-1,c=a*365+a/4-a/100+b; return e*146097+(ll)c-719468; }
static int ano(ll d){ d+=719468; ll e=(d>=0?d:d-146096)/146097; unsigned a=(unsigned)(d-e*146097),b=(a-a/1460+a/36524-a/146096)/365; int y=(int)b+(int)e*400; unsigned c=a-(365*b+b/4-b/100),m=(5*c+2)/153; return y+(m>=10); }
static ll domingo(int y,int m,int n){ ll d=dias(y,m,1); int w=(int)((d+4)%7); return d+(7-w)%7+7*(n-1); }          // 1970-01-01 foi quinta
static ll NY(ll ms){ static int ya=0; static ll a=0,b=0; int y=ano(ms/86400000); if(y!=ya){ ya=y; a=domingo(y,3,2)*86400000+7*3600000; b=domingo(y,11,1)*86400000+6*3600000; } return ms-(ms>=a&&ms<b?4:5)*3600000LL; }
static bool semEntrada(ll ms){ ll t=NY(ms); int m=(int)(t%86400000/60000),w=(int)((t/86400000+4)%7); if(w==6||(w==5&&m>=990)||(w==0&&m<1080)) return true; return m>=990&&m<1080; }
static ll ate1630(ll ms){ ll m=NY(ms)%86400000,a=990*60000LL-m; return ms+(a>0?a:a+86400000); }                           // o relogio cancela as 16:30 mesmo sem tick
static ll diaNY(ll ms){ return (NY(ms)+7*3600000LL)/86400000; }                                                       // vira as 17:00
struct Cel{ char regra; int sub; double desl; string nome; double borda,fundo,stop; };
struct Zona{ double lo,x0,x1; bool viu; };                                                                           // viu = houve bid dentro da parte comum
struct Est{ int st=0; double lo=0,O=0,E=0; ll venc=0; vector<Zona> z; };                 // 0 espera, 1 elegivel, 2 tocou, 3 acabou
struct Perna{ int t=0,o=0,e=0; double O=0,E=0,a=0,lowDep=0; bool eleg=false,susp=false,viva=true; string id; bool varreu=false; vector<Est> c; };
struct Ordem{ string id; int cel; double lim,stop,alvo; ll de,cancela,envio; bool ativa=false; bool merc=false; bool fora=false; Perna*p=nullptr; };
struct Pos{ string id; int cel; double e,stop,alvo; ll envio,t,sai=0; const char*mot=""; bool fim=false; };
struct Lado{
  int d,tf; vector<Cel> cel; vector<Bar> B; Bar cur; bool tem=false; vector<double> atr; vector<int> pt,pf; int usado=-1; deque<Perna> P; vector<Ordem> Q; vector<Pos> X; ll dia=-1; double c=0,e=0,x=0,s=0; ll T=0; double ponto=0.01;
  struct Sub{ int m; vector<Bar> B; Bar cur; bool tem=false; vector<int> pt; }; vector<Sub> S;
  void ev(const string&id,int k,const char*w,const string&det=""){ printf("E;%lld;%s;%s;%s;%s\n",T,id.c_str(),k<0?"-":cel[k].nome.c_str(),w,det.c_str()); }
  static string f(double v){ char b[40]; snprintf(b,40,"%.5f",v==0?0.0:v); return b; }
  static void soma(Bar&b,bool&tem,ll k,double c,ll T){ if(!tem){ b=Bar(); b.k=k; b.o=b.h=b.l=b.c=c; b.msMax=T; b.minDepois=1e300; tem=true; return; } if(c>b.h){ b.h=c; b.msMax=T; b.minDepois=1e300; } else b.minDepois=min(b.minDepois,c); b.l=min(b.l,c); b.c=c; }
  static void piv(const vector<Bar>&B,vector<int>&t,vector<int>*f){ int i=(int)B.size()-3; if(i<2) return; if(B[i].h>=B[i-1].h&&B[i].h>=B[i-2].h&&B[i].h>B[i+1].h&&B[i].h>B[i+2].h) t.push_back(i); if(f&&B[i].l<=B[i-1].l&&B[i].l<=B[i-2].l&&B[i].l<B[i+1].l&&B[i].l<B[i+2].l) f->push_back(i); }
  double niv(const Perna&p,double r)const{ return p.E-r*(p.E-p.O); }
  void acaba(Perna&p,int k,const char*w){ if(p.c[k].st==3) return; if(p.eleg) ev(p.id,k,"FIM",w); p.c[k].st=3; }
  void cancela(const string&id,int k){ for(auto&q:Q) if(q.id==id&&(k<0||q.cel==k)&&!q.merc&&!q.fora) q.cancela=min(q.cancela,T+ATRASO); }
  void morre(Perna&p,const char*w){ if(!p.viva) return; p.viva=false; if(p.eleg) ev(p.id,-1,"MORTE",w); for(size_t k=0;k<cel.size();k++) acaba(p,(int)k,w); cancela(p.id,-1); }
  // filtros no preco do envio; devolve motivo ou vazio
  string filtro(double ent,double st,double al){ if(semEntrada(T)) return "horario"; double S=ent-st; if(!(S>0)) return "stop invalido"; if(s>0.15*S+1e-9) return "custo"; if(al-ent<1.5*S-1e-9) return "alvo curto"; return ""; }
  double entOff(){ return d>0?s:0; } double saiOff(){ return d>0?0:-s; }
  void limitada(Perna&p,int k){ const Cel&z=cel[k]; cancela(p.id,k); double L=niv(p,z.borda)+entOff(),st=niv(p,z.stop)-s+saiOff(),al=p.E+saiOff(); string w=filtro(L,st,al); if(w!=""){ ev(p.id,k,"RECUSA",w); return; } Ordem q; q.id=p.id; q.cel=k; q.lim=L; q.stop=st; q.alvo=al; ll C=T; for(auto&v:Q) if(v.id==p.id&&v.cel==k&&!v.fora) C=max(C,v.cancela); q.de=C+ATRASO; q.cancela=ate1630(T)+ATRASO; q.envio=T; q.p=&p; Q.push_back(q); ev(p.id,k,"LIMITE",f(d*L)); }
  void niveis(Perna&p,bool mudou){ int n=(int)B.size()-1; bool antes=p.eleg; if(!p.eleg&&p.E-p.O>=3*p.a-1e-9) for(int i=p.o+1;i+1<=n;i++) if(B[i+1].l>B[i-1].h){ p.eleg=true; break; }
    if(!p.eleg||(antes&&!mudou)) return; if(!antes) ev(p.id,-1,"ELEGIVEL",f(d*p.O)); ev(p.id,-1,"PONTA",f(d*p.E));
    for(size_t k=0;k<cel.size();k++){ Est&c=p.c[k]; if(c.st>1) continue; if(cel[k].regra=='C'&&!p.varreu){ acaba(p,(int)k,"sem varredura"); continue; } if(p.lowDep<=niv(p,cel[k].borda)){ acaba(p,(int)k,"tocou antes"); if(cel[k].regra=='1') cancela(p.id,(int)k); continue; } c.st=1; if(cel[k].regra=='1') limitada(p,(int)k); } }
  void fechou(){ B.push_back(cur); int n=(int)B.size()-1; double tr=n?max(B[n].h,B[n-1].c)-min(B[n].l,B[n-1].c):B[n].h-B[n].l; trs.push_back(tr); double a=0; if(n>=13){ for(int i=n-13;i<=n;i++) a+=trs[i]; a/=14; } atr.push_back(a);
    int Pp=-1; for(size_t j=pt.size();j-->0;) if(pt[j]+2<=n-1){ Pp=pt[j]; break; }
    for(auto&p:P) if(p.viva){ p.susp=false; bool m=false; if(B[n].h>p.E){ p.E=B[n].h; p.e=n; p.lowDep=B[n].minDepois; m=true; }
        for(size_t k=0;k<cel.size();k++) if(p.c[k].st==2) for(size_t i=0;i<p.c[k].z.size();) if(B[n].c<p.c[k].z[i].lo) p.c[k].z.erase(p.c[k].z.begin()+i); else i++;
        if(n-p.t>=(tf==15?30:120)) morre(p,"prazo da pernada"); else niveis(p,m); }
    piv(B,pt,&pf);
    if(Pp>=0&&Pp!=usado&&n>=16&&B[n].c>B[Pp].h&&B[n-1].c<=B[Pp].h){ usado=Pp; int o=Pp+1; for(int i=Pp+1;i<=n;i++) if(B[i].l<=B[o].l) o=i; bool ja=false; for(auto&p:P) if(p.viva&&p.o==o) ja=true;
      if(!ja){ Perna p; p.t=n; p.o=o; p.O=B[o].l; p.a=a; int e=o; for(int i=o;i<=n;i++) if(B[i].h>B[e].h) e=i; p.e=e; p.E=B[e].h; p.lowDep=B[e].minDepois; for(int i=e+1;i<=n;i++) p.lowDep=min(p.lowDep,B[i].l); p.c.resize(cel.size());
        int q=-1; for(size_t j=pf.size();j-->0;) if(pf[j]+2<=o-1){ q=pf[j]; break; } p.varreu=q>=0&&B[o].l<B[q].l&&B[o].c>B[q].l; char b[60]; snprintf(b,60,"%s%d-%lld",d>0?"C":"V",tf,(B[n].k+1)*tf*60); p.id=b; P.push_back(p); niveis(P.back(),true); } } }
  vector<double> trs;
  void zonas(Perna&p,int k){ Est&c=p.c[k]; double a=niv(p,cel[k].fundo),b=niv(p,cel[k].borda); int n=(int)B.size()-1; auto poe=[&](double lo,double hi,int sabe){ double x0=max(lo,a),x1=min(hi,b); if(x1-x0<ponto-1e-9) return; for(int i=sabe+1;i<=n;i++) if(B[i].c<lo) return; c.z.push_back({lo,x0,x1,false}); };
    for(int i=p.o+1;i+1<=n;i++) if(B[i+1].l>B[i-1].h) poe(B[i-1].h,B[i+1].l,i+1); for(int i=p.t;i>=p.o;i--) if(B[i].c<B[i].o){ poe(B[i].l,B[i].h,p.t); break; } }
  void sinal(Perna&p,int k){ const Cel&z=cel[k]; Est&c=p.c[k]; double st=(z.regra=='B'?c.lo:niv2(c,z.stop))-s+saiOff(),al=c.E+saiOff(); ev(p.id,k,"SINAL",f(d*st)); string w=filtro(e,st,al); if(w!=""){ acaba(p,k,w.c_str()); return; } Ordem q; q.id=p.id; q.cel=k; q.lim=0; q.stop=st; q.alvo=al; q.de=T+ATRASO; q.cancela=1LL<<62; q.envio=T; q.merc=true; Q.push_back(q); c.st=3; }
  static double niv2(const Est&c,double r){ return c.E-r*(c.E-c.O); }
  void fechouSub(Sub&u){ u.B.push_back(u.cur); int n=(int)u.B.size()-1; ll fim=(u.B[n].k+1)*u.m*60000LL; int pp=-1; for(size_t j=u.pt.size();j-->0;) if(u.pt[j]+2<=n-1){ pp=u.pt[j]; break; }
    for(auto&p:P) if(p.viva) for(size_t k=0;k<cel.size();k++){ Est&c=p.c[k]; if(c.st!=2||cel[k].sub!=u.m) continue; if(fim>c.venc){ acaba(p,(int)k,"prazo do gatilho"); continue; }
      if(cel[k].regra=='B'){ if(pp>=0&&u.B[pp].k*u.m*60000LL>=ponta(p)&&u.B[n].c>u.B[pp].h) sinal(p,(int)k); continue; }
      if(n<1||!(u.B[n].c>u.B[n-1].h)) continue; if(cel[k].regra=='C'){ bool z=false; for(auto&v:c.z) if(v.viu) z=true; if(!z) continue; } sinal(p,(int)k); }
    piv(u.B,u.pt,nullptr); }
  ll ponta(const Perna&p){ return B[p.e].msMax; }
  void fechaPos(Pos&q,double px){ q.fim=true; double S=q.e-q.stop; printf("T;%lld;%s;%s;%.5f;%.5f;%.5f;%.5f;%s;%.6f;%lld;%lld\n",T,q.id.c_str(),cel[q.cel].nome.c_str(),d*q.e,d*q.stop,d*q.alvo,d*px,q.mot,(px-q.e)/S,q.envio,q.t); }
  void tick(ll t,double bid,double ask){ T=t; s=ask-bid; c=d*bid; e=d>0?ask:-bid; x=d>0?bid:-ask;
    // 1) candles que terminaram: tudo aqui usa so os ticks anteriores
    ll dn=diaNY(T); if(dia>=0&&dn!=dia) for(auto&p:P) morre(p,"fim do dia"); dia=dn;
    ll k=T/(tf*60000LL); if(tem&&k!=cur.k){ fechou(); tem=false; } for(auto&u:S){ ll j=T/(u.m*60000LL); if(u.tem&&j!=u.cur.k){ fechouSub(u); u.tem=false; } }
    
    // 2) ordens que estao na corretora
    for(size_t i=0;i<Q.size();i++){ Ordem&q=Q[i]; if(q.fora) continue; if(T>=q.cancela){ q.fora=true; continue; } if(T<q.de) continue; const Cel&z=cel[q.cel]; (void)z; auto fim=[&](const char*w){ q.fora=true; for(auto&v:Q) if(v.id==q.id&&v.cel==q.cel) v.fora=true; ev(q.id,q.cel,"FIM",w); for(auto&p:P) if(p.id==q.id) p.c[q.cel].st=3; };
      if(q.merc){ if(T>q.envio+60000){ fim("sem cotacao em 1 minuto"); continue; } if(x<=q.stop){ fim("stop ja passou no envio"); continue; } if(x>=q.alvo){ fim("alvo ja passou no envio"); continue; } }
      else if(!q.ativa){ if(e<=q.lim){ fim("preco ja passou do limite"); continue; } q.ativa=true; continue; } else if(e>q.lim) continue;
      Pos w; w.id=q.id; w.cel=q.cel; w.e=q.merc?e:q.lim; w.stop=q.stop; w.alvo=q.alvo; w.envio=q.envio; w.t=T; q.fora=true; for(auto&p:P) if(p.id==q.id) p.c[q.cel].st=3; for(auto&v:Q) if(v.id==w.id&&v.cel==w.cel) v.fora=true; ev(w.id,w.cel,"ENTRADA",f(d*w.e)); X.push_back(w); }   // a substituta so e enviada depois do cancelamento: entrou a antiga, ela nem sai
    Q.erase(remove_if(Q.begin(),Q.end(),[](const Ordem&q){return q.fora;}),Q.end());
    // 3) posicoes: stop antes do alvo
    ll ny=NY(T); int mn=(int)(ny%86400000/60000),wd=(int)((ny/86400000+4)%7); bool hora=(mn>=1005&&mn<1080)||wd==6||(wd==5&&mn>=1005)||(wd==0&&mn<1080);
    for(auto&q:X){ if(q.sai){ if(T>=q.sai) fechaPos(q,x); continue; } if(x<=q.stop){ q.sai=T+ATRASO; q.mot="stop"; } else if(x>=q.alvo&&T>q.t){ q.mot="alvo"; fechaPos(q,q.alvo); } else if(hora||diaNY(T)!=diaNY(q.t)){ q.sai=T+ATRASO; q.mot=hora?"tempo":"virada"; } }
    X.erase(remove_if(X.begin(),X.end(),[](const Pos&q){return q.fim;}),X.end());
    // 4) pernadas: origem, ponta nova, toque e descarte
    for(auto&p:P) if(p.viva){ if(c<p.O){ morre(p,"furou a origem"); continue; } if(c>p.E&&!p.susp){ p.susp=true; for(size_t k2=0;k2<cel.size();k2++) if(cel[k2].regra=='1'&&p.c[k2].st==1) cancela(p.id,(int)k2); } if(!p.susp) p.lowDep=min(p.lowDep,c);
      for(size_t k2=0;k2<cel.size();k2++){ Est&q=p.c[k2]; const Cel&z=cel[k2]; if(z.regra=='1') continue; bool agora=false;
        if(q.st==1&&!p.susp&&c<=niv(p,z.borda)){ q.st=2; agora=true; q.O=p.O; q.E=p.E; q.lo=c; int g=z.regra=='B'?9:6; q.venc=(T/(tf*60000LL)+g)*tf*60000LL; ev(p.id,(int)k2,"TOQUE",f(d*c)); if(z.regra=='C') zonas(p,(int)k2); }
        if(q.st!=2) continue; q.lo=min(q.lo,c); for(auto&v:q.z) if(v.x0<=c&&c<=v.x1) v.viu=true; if(z.regra!='B'&&c<=niv2(q,z.stop)) acaba(p,(int)k2,"passou do stop"); else if(!agora&&c>=q.E) acaba(p,(int)k2,"voltou a ponta"); else if(T>=q.venc+0&&T/(z.sub*60000LL)*z.sub*60000LL>q.venc) acaba(p,(int)k2,"prazo do gatilho"); } }
    while(!P.empty()&&!P.front().viva) P.pop_front();
    soma(cur,tem,k,c,T); for(auto&u:S) soma(u.cur,u.tem,T/(u.m*60000LL),c,T); }
};
int main(int n,char**v){ if(n>2) EST=atof(v[2]); double ponto=n>3?atof(v[3]):0.01; vector<Lado> L; for(int tf:{1,2,15}) for(int d:{1,-1}){ Lado l; l.d=d; l.tf=tf; l.ponto=ponto; for(int de:{0,-25,-15,10,20}){ double z=de/100.0; char b[40]; auto add=[&](char r,int sub,double bo,double fu,double st,const char*nm){ snprintf(b,40,"%s%+d",nm,de); l.cel.push_back({r,sub,z,de?string(b):string(nm),bo+z,fu+z,st+z}); }; if(tf<15){ add('1',0,.618,.618,.764,"A1"); add('2',1,.5,.618,.764,"A2"); add('C',1,.5,.618,.764,"C"); } else { add('B',5,.618,.786,1,"B5"); add('B',1,.618,.786,1,"B1"); } }
      if(tf<15) l.S.push_back({1}); else { l.S.push_back({5}); l.S.push_back({1}); } L.push_back(l); }
  FILE*f=fopen(v[1],"r"); if(!f) return 1; char s[200]; while(fgets(s,200,f)){ char*p; ll t=strtoll(s,&p,10); if(*p!=',') continue; double b=strtod(p+1,&p),a=strtod(p+1,&p); a=b+(a-b)*EST; for(auto&l:L) l.tick(t,b,a); } fclose(f); for(auto&l:L){ for(auto&q:l.X) printf("X;%lld;%s;%s;aberta\n",l.T,q.id.c_str(),l.cel[q.cel].nome.c_str()); for(auto&q:l.Q) if(!q.fora) printf("X;%lld;%s;%s;pendente\n",l.T,q.id.c_str(),l.cel[q.cel].nome.c_str()); } return 0; }
