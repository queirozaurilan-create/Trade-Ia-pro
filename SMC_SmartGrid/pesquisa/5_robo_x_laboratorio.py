import sys,csv,glob; sys.path.insert(0,'pesquisa')
from lab import *
def ea(n):
    f=glob.glob(f'{os.environ["B"]}/x/{n}/**/*_cestas.csv',recursive=True)[0]; r=pd.read_csv(f,sep=';',encoding='utf-8-sig'); r['t']=pd.to_datetime(r.abertura,format='mixed').astype('datetime64[s]').astype('int64'); return r
for n,q,de,ate in(('ia','BTCOLD','2017-08-01','2021'),('ib','BTCUSDT','2021','2025-07-01'),('ic','BTCUSDT','2025-03-01','2026-12-01')):
    a=m1(q,de,ate); b=barras(a,240); X,atr=sinais(b,240); r=simular(a,b['prox'],X['SMC Deslocamento'],atr,3e-4,0,2.,0.,0.,1e-9,3.,0.,10**9); e=ea(n)
    r=r[r[:,0]>=e.t.min()-60]; L={int(x[0])//3600:x for x in r}; m=[(L[t//3600][2],R) for t,R in zip(e.t,e.resultado_R) if t//3600 in L]; m=np.array(m)
    print(n,'robo',len(e),round(e.resultado_R.mean(),3),'lab',len(r),round(r[:,2].mean(),3),'coincidem',len(m),'correl',round(np.corrcoef(m.T)[0,1],3),'dif media',round((m[:,1]-m[:,0]).mean(),3))
