import sys; sys.path.insert(0,'pesquisa')
from lab import *
def corpo(b,k):
    o,h,l,c=b['o'],b['h'],b['l'],b['c']; pc=desl(c); tr=np.fmax(h-l,np.fmax(abs(h-pc),abs(l-pc))); atr=S(tr).ewm(alpha=1/14,adjust=False).mean().values
    s=np.where(c-o>k*atr,1,0)-np.where(o-c>k*atr,1,0); s[:60]=0; return s.astype(np.int64),atr
def roda(a,mins,k=1.2,st=2.,tr=3.,c=5e-4,sw=SWAP):
    b=barras(a,mins); s,atr=corpo(b,k); return simular(a,b['prox'],s,atr,c,sw,st,0.,0.,1e-9,tr,0.,10**9),b,s,atr
P=[('2017-20','BTCOLD','2017','2021'),('2021-jun25','BTCUSDT','2021','2025-07-01'),('jul25-nov26','BTCUSDT','2025-06-15','2026-12-01')]; A={n:m1(q,d,e) for n,q,d,e in P}
f=lambda r:'%+.2f(%+.1f)'%tst(r[:,2])[1:]
print('corpo'); [print(k,*[f(roda(A[n],240,k)[0]) for n in A]) for k in(.8,1.,1.1,1.2,1.3,1.5,1.8)]
print('stop/trail'); [print(s,t,*[f(roda(A[n],240,1.2,s,t)[0]) for n in A]) for s in(1.5,2.,3.) for t in(2.,3.,4.)]
print('timeframe (min)'); [print(m,*[f(roda(A[n],m)[0]) for n in A]) for m in(60,120,180,240,360,480,720)]
rng=np.random.default_rng(1); T=[]
print('sorteio: mesmas quantidades e direcoes, horarios ao acaso')
for n in A:
    r,b,s,atr=roda(A[n],240); real=r[:,2].mean(); T.append(r[:,2]); v=[]; w=[]
    d=s[s!=0]
    for _ in range(400):
        z=np.zeros_like(s); i=rng.choice(np.arange(60,len(s)-1),len(d),False); z[i]=rng.permutation(d); v.append(simular(A[n],b['prox'],z,atr,5e-4,SWAP,2.,0.,0.,1e-9,3.,0.,10**9)[:,2].mean())
    v=np.array(v); print(n,'real %+.3f  sorteio media %+.3f  p=%.3f'%(real,v.mean(),(v>=real).mean()),'compra %+.2f venda %+.2f'%(r[r[:,1]>0,2].mean(),r[r[:,1]<0,2].mean()))
R=np.concatenate(T); bl=[np.concatenate([R[i:i+10] for i in rng.integers(0,len(R)-10,len(R)//10)]).mean() for _ in range(5000)]
print('tudo junto n',len(R),'media %+.3f t %.2f'%tst(R)[1:],'IC95 blocos',np.round(np.quantile(bl,[.025,.975]),3))
eq=np.cumsum(R); print('DD max em R',(np.maximum.accumulate(eq)-eq).max())
for risco in(.25,.5,1.):
    dd=[];fi=[]
    for _ in range(3000):
        x=np.concatenate([R[i:i+10] for i in rng.integers(0,len(R)-10,14)]); e=np.cumprod(1+x*risco/100); e=np.r_[1,e]; dd.append((1-e/np.maximum.accumulate(e)).max()*100); fi.append(e[-1]*100-100)
    print('risco',risco,'~2 anos: retorno p5/p50/p95',np.round(np.quantile(fi,[.05,.5,.95]),1),'prejuizo %.0f%%'%(100*np.mean(np.array(fi)<0)),'DD p50/p95',np.round(np.quantile(dd,[.5,.95]),1))
# teste de futuro truncado do laboratorio
a=A['2021-jun25']; X,_=sinais(barras(a,240),240); ruins=0
for cut in(300000,700001,1234567,1800003):
    Y,_=sinais(barras(a[:cut],240),240); m=len(Y['SMC BOS'])-1; ruins+=sum((X[k][:m]!=Y[k][:m]).sum() for k in X)
print('sinais que mudam ao esconder o futuro:',ruins)
