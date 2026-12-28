import sys; sys.path.insert(0,'pesquisa')
from lab import *
print('SENSIBILIDADE Donchian H4, trailing, desenvolvimento 2021-jun/2025: media R (t)')
for at,q in(('BTC','BTCUSDT'),('XAU','PAXGUSDT')):
    a=m1(q,'2021','2025-07-01'); b=barras(a,240); X,atr=sinais(b,240)
    for N in (10,15,20,30,40,55,80):
        H=desl(mx(b['h'],N)); L=desl(mn_(b['l'],N)); s=np.where(b['c']>H,1,0)-np.where(b['c']<L,1,0); s[1:][s[1:]==s[:-1]]=0; s[:250]=0; o=[]
        for st in (1.5,2,3):
            for tr in (2,3,4):
                r=simular(a,b['prox'],s.astype(np.int64),atr,CUSTO[at],SWAP,st,0.,0.,1e-9,tr,0.,240*240)[:,2]; o.append('%+.2f(%+.1f)'%tst(r)[1:])
        print(at,N,' '.join(o))
print('\nPROVA FINAL: 3 hipoteses registradas, H4, stop 2 ATR, trailing 3 ATR')
def mostra(n,q,de,ate,at,c=1):
    a=m1(q,de,ate); b=barras(a,240); X,atr=sinais(b,240)
    for k in ('Donchian 20','SMC Deslocamento','SMC CHoCH'):
        r=simular(a,b['prox'],X[k],atr,CUSTO[at]*c,SWAP,2.,0.,0.,1e-9,3.,0.,240*240); R=r[:,2]; g=R[R>0].sum(); p=-R[R<0].sum(); eq=np.cumsum(R); dd=(np.maximum.accumulate(np.r_[0,eq])[1:]-eq).max()
        an=pd.to_datetime(r[:,0],unit='s').year; print(f'{n:<26}{k:<18} n{len(R):4d} {R.mean():+.3f}R t{tst(R)[2]:+.2f} PF {g/p:.2f} DD {dd:.0f}R compra {R[r[:,1]>0].mean():+.2f} venda {R[r[:,1]<0].mean():+.2f} |',' '.join(f'{y}:{R[an==y].sum():+.0f}' for y in sorted(set(an))))
mostra('BTC dev','BTCUSDT','2021','2025-07-01','BTC')
mostra('BTC INTOCADO 2017-20','BTCOLD','2017','2021','BTC'); mostra('  idem custo 2x','BTCOLD','2017','2021','BTC',2)
mostra('BTC jul25-nov26','BTCUSDT','2025-05-15','2026-12-01','BTC'); mostra('XAU dev','PAXGUSDT','2021','2025-07-01','XAU'); mostra('XAU jul25-nov26','PAXGUSDT','2025-05-15','2026-12-01','XAU'); mostra('XAU futuro 2026','XAUF','2025-12-01','2026-12-01','XAU')
