#!/usr/bin/env python3
"""T012, diagnostico feito DEPOIS do resultado: os mesmos sinais com spread e deslize zero, 2023-nov/26. Colunas: hipotese, tempo, ativo, operacoes, media em R, margem de 95% (simples)."""
import sys,importlib,os; sys.path.insert(0,'pesquisa'); M=importlib.import_module('63_h9_h10_day_trade'); C,np,pd=M.C,M.np,M.pd
def f(at):
    o=[]; E=C.carrega(at,'m',1e-9); H=C.velas(E,60); H['prox']=H['t']+3600; t0,t1=M.ts('2023-01-01'),M.ts('2026-12-01')
    for mn in (5,15):
        b=C.velas(E,mn); b['prox']=b['t']+mn*60
        for hp,(s,st) in M.sinais(b,H).items():
            v=s.astype(np.int64).copy(); v[:300]=0; v[(b['t']<t0)|(b['prox']>=t1)]=0; r,_,_=M.isolada(E,b['J'],v,st,np.zeros(len(v)),M.FECHA[at],False); u=M.fila(r[:,2],r[:,3]); r=r[u]; R=r[:,1]; d=(r[:,4]-r[:,6])/r[:,6]; k=R>1.9-d/2; R=R+np.where(R+d/2>1.999,d/2,d); o.append((hp,mn,at,len(R),round(R.mean(),3),round(1.96*R.std()/len(R)**.5,3)))
    return o
if __name__=='__main__':
    with M.PP(3) as ex:
        for z in ex.map(f,C.ATIVOS): [print(*q) for q in z]
