#!/usr/bin/env python3
"""T005: recuo no M15 por ativo e quantas entradas cabem em US$ 2.342 com 0,25% e lote minimo (spread da epoca). Uso: 55_m15_lote_minimo.py"""
import sys,importlib; sys.path[:0]=['pesquisa']; X=importlib.import_module('54_ticks_m15_e_distintas'); H,np,pd=X.H,X.np,X.pd
from concurrent.futures import ProcessPoolExecutor as PP
V={'BTCUSDm':.01,'ETHUSDm':.1,'XAUUSDm':1.}
def f(z):
    at,p=z; E,J,d,A,c=X.ordens(at,p); R=H.opera(E,J,d,A,c,45,1,X.SL,X.SW)[0]; r=3*A*V[at]; m=r<=5.855; k=~np.isnan(R); R2=H.opera(E,J[m],d[m],A[m],c[m],45,1,X.SL,X.SW)[0]; R2=R2[~np.isnan(R2)]
    return dict(ativo=at,periodo=H.PER[p][0],entradas=int(k.sum()),R=R[k].mean(),risco_mediano_usd=np.median(r[k]),entradas_que_cabem_2342=len(R2),R_cabem=R2.mean() if len(R2) else np.nan,total_R_cabem=R2.sum())
if __name__=='__main__':
    with PP(3) as ex: L=pd.DataFrame(ex.map(f,[(a,p) for p in 'vmd' for a in V])).round(3)
    L.to_csv('../colaboracao/resultados/T005_M15_lote_minimo.csv',index=False); print(L.to_string(index=False))
