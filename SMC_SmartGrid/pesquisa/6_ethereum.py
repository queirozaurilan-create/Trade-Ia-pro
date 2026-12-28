import sys; sys.path.insert(0,'pesquisa')
from lab import *
def corpo(b,k):
    o,h,l,c=b['o'],b['h'],b['l'],b['c']; pc=desl(c); tr=np.fmax(h-l,np.fmax(abs(h-pc),abs(l-pc))); atr=S(tr).ewm(alpha=1/14,adjust=False).mean().values
    s=np.where(c-o>k*atr,1,0)-np.where(o-c>k*atr,1,0); s[:60]=0; return s.astype(np.int64),atr
def roda(a,mins,k=1.2,st=2.,tr=3.,c=5e-4,sw=SWAP):
    b=barras(a,mins); s,atr=corpo(b,k); return simular(a,b['prox'],s,atr,c,sw,st,0.,0.,1e-9,tr,0.,10**9),b,s,atr
for n,d,e in(('ETH 2017-20','2017','2021'),('ETH 2021-jun25','2021','2025-07-01'),('ETH jul25-nov26','2025-06-15','2026-12-01')):
    r=roda(m1('ETH',d,e),240,c=8e-4)[0]; print(n,len(r),'%+.3f t%+.2f'%tst(r[:,2])[1:])
