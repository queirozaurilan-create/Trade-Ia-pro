# conferencia independente: laços simples em Python, sem usar o codigo da 63 (so os minutos). M5, sem contexto, dez/26
import numpy as np, pandas as pd, glob, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
B=os.environ['B']; X=pd.read_pickle(B+'/h910.pkl'); tot=0
for at in ('BTCUSDm','ETHUSDm','XAUUSDm'):
    E=np.vstack([np.load(f) for f in sorted(glob.glob(f'{B}/ex/d/{at}_*.npy'))]); E=E[np.argsort(E[:,0],kind='stable')]; E=[tuple(r) for r in E]; mi={int(r[0]):i for i,r in enumerate(E)}
    bars={}; h1={}
    for r in E:
        for D,z in ((bars,300),(h1,3600)):
            k=int(r[0])//z*z
            if k not in D: D[k]=[r[1],r[2],r[3],r[4],r[5]]
            else: q=D[k]; q[1]=max(q[1],r[2]); q[2]=min(q[2],r[3]); q[3]=r[4]; q[4]=r[5]
    ks=sorted(bars); b=[bars[k] for k in ks]; atr=[]; num=0.
    for i,x in enumerate(b): tr=x[1]-x[2] if i==0 else max(x[1]-x[2],abs(x[1]-b[i-1][3]),abs(x[2]-b[i-1][3])); num=tr if i==0 else num+(tr-num)/14; atr.append(num)
    hk=sorted(h1); piv=[]; T=F=None
    for i in range(len(hk)):
        if i>=6:
            w=[h1[hk[j]] for j in range(i-6,i+1)]
            if all(w[3][1]>w[j][1] for j in range(3)) and all(w[3][1]>=w[j][1] for j in (4,5,6)): T=w[3][1]
            if all(w[3][2]<w[j][2] for j in range(3)) and all(w[3][2]<=w[j][2] for j in (4,5,6)): F=w[3][2]
        piv.append((hk[i]+3600,T,F))
    dia={}; asi={}
    for k,x in zip(ks,b):
        for D,ok in ((dia,True),(asi,k%86400<25200)):
            if ok: q=D.setdefault(k//86400,[-1e18,1e18]); q[0]=max(q[0],x[1]); q[1]=min(q[1],x[2])
    ds=sorted(dia); ant={d:dia[ds[i-1]] for i,d in enumerate(ds) if i}
    S9=[];S10=[]; pi=0; niv={}; est={}; ses={}
    for i in range(1,len(ks)):
        k=ks[i]; o,h,l,c,_=b[i]; pc=b[i-1][3]; a=atr[i]; dt=datetime.fromtimestamp(k,timezone.utc)
        for pr,tz,ab in (('L','Europe/London',480),('N','America/New_York',570)):
            z=dt.astimezone(ZoneInfo(tz)); m=z.hour*60+z.minute-ab
            if not 0<=m<240: continue
            s=ses.setdefault((pr,z.date()),dict(H=-1e18,L=1e18,n=0,brk={1:None,-1:None},fez=set()))
            if m<30: s['H']=max(s['H'],h); s['L']=min(s['L'],l); s['n']+=1; continue
            if s['n']<4: continue
            for D in (1,-1):
                if D in s['fez']: continue
                nv=s['H'] if D>0 else s['L']; br=s['brk'][D]
                if br is not None and m+5-br[0]>60: br=s['brk'][D]=None
                if br is not None:
                    br[1].append(l if D>0 else h); meio=(s['H']+s['L'])/2
                    if (c<meio if D>0 else c>meio): s['brk'][D]=None; continue
                    if (l<=nv+.1*a and c>nv and c>o) if D>0 else (h>=nv-.1*a and c<nv and c<o): s['fez'].add(D); S9.append((i,D,min(br[1])-.1*a if D>0 else max(br[1])+.1*a))
                elif (c>nv and pc<=nv) if D>0 else (c<nv and pc>=nv): s['brk'][D]=(m+5,[])
        while pi<len(piv) and piv[pi][0]<=k+300: pi+=1
        P=piv[pi-1] if pi else (0,None,None); d=k//86400; A=asi.get(d) if k%86400>=25200 else None; Y=ant.get(d)
        L={('d',1):Y and Y[1],('d',-1):Y and Y[0],('a',1):A and A[1],('a',-1):A and A[0],('p',1):P[2],('p',-1):P[1]}; ac={1:[],-1:[]}
        for q,nv in L.items():
            D=q[1]
            if niv.get(q)!=nv: niv[q]=nv; est[q]=None
            if nv is None or est[q]=='gasto': continue
            if est[q] is None:
                if (l<nv-.1*a and pc>=nv) if D>0 else (h>nv+.1*a and pc<=nv): est[q]=[]
                else: continue
            est[q].append(l if D>0 else h)
            if (c>nv and c>o) if D>0 else (c<nv and c<o): ac[D].append(min(est[q]) if D>0 else max(est[q])); est[q]='gasto'
            elif len(est[q])==3: est[q]='gasto'
        if bool(ac[1])!=bool(ac[-1]) and 7*3600<=(k+300)%86400<20*3600: D=1 if ac[1] else -1; S10.append((i,D,min(ac[1])-.1*a if D>0 else max(ac[-1])+.1*a))
    for hp,SS in (('H9',S9),('H10',S10)):
        out=[]; t0=1796083200
        assert t0==int(datetime(2026,12,1,tzinfo=timezone.utc).timestamp())
        for i,D,st in SS:
            f=ks[i]+300
            if i<300 or ks[i]<t0 or f>=t0+28*86400: continue
            j=next((mi[u] for u in range(f,f+121,60) if u in mi),None)
            if j is None: continue
            med=np.median([b[q][4] for q in range(i-199,i+1)]); r=E[j]
            if r[6]-r[1]>med*(1+1e-9): continue
            e=r[6] if D>0 else r[1]; Q=(e-st)*D
            if Q<=0 or ((r[1] if D>0 else r[6])-st)*D<=0: continue
            tg=e+2*D*Q; fim=f//86400*86400+(75300 if at[0]=='X' else 86100); g=False
            for n in range(j,len(E)):
                r=E[n]; op,ru,bo=(r[1],r[3],r[2]) if D>0 else (r[6],r[7],r[8])
                if n>j and r[0]>=fim: x=op; break
                if (ru-st)*D<=0: x=op if n>j and (op-st)*D<0 else st; break
                if (bo-tg)*D>=0: x=tg; g=True; break
            else: x=E[-1][4]+(0 if D>0 else E[-1][5])
            out.append((int(E[j][0]),int(E[n][0]),((x-e)*D-(1 if g else 2)*5e-5*e)/Q))
        y=X[(X.ativo==at)&(X.p=='d')&(X.tf==5)&(X.ctx=='sem')&(X.custo=='epoca')&(X.hip==hp)]; a=[(int(t),int(x),r) for t,x,r in zip(y.t,y.x,y.R)]
        ig=len(a)==len(out) and all(p[:2]==q[:2] and abs(p[2]-q[2])<1e-6 for p,q in zip(a,out)); print(at,hp,len(a),len(out),'IGUAL' if ig else 'DIFERENTE')
