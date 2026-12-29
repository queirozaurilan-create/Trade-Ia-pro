#!/usr/bin/env python3
"""T007: entradas de segunda a sexta e de fim de semana (UTC), com dias zerados. Uso: 60_frequencia_dias_uteis.py <h5.pkl gerado pelo script 57>"""
import pandas as pd,numpy as np,sys
X=pd.read_pickle(sys.argv[1]); T=['BTCUSDm','ETHUSDm','XAUUSDm']; ts=lambda s:pd.Timestamp(s).timestamp()
for sp in ('epoca','nov/26'):
    x=X[X.spread==sp]
    for nome,y in (('18 novos',x[~x.ativo.isin(T)]),('todos 21',x),('BTC ETH XAU',x[x.ativo.isin(T)])):
        for p,a,b in (('2018-22','2018-01-01','2023-01-01'),('2023-nov/26','2023-01-01','2026-12-01'),('dez ate 28','2026-12-01','2026-12-29')):
            z=y[(y.t>=ts(a))&(y.t<ts(b))]; d=pd.to_datetime(z.t,unit='s').dt.normalize(); c=d.value_counts().reindex(pd.date_range(a,b,inclusive='left'),fill_value=0); u=c[c.index.dayofweek<5]; f=c[c.index.dayofweek>4]
            print(f'{sp:7}{nome:12}{p:12} util {u.sum():6d}/{len(u):4d}={u.mean():5.2f} fds {f.sum():5d}/{len(f):3d}={f.mean():5.2f} corrido {c.mean():5.2f} | dias uteis zerados {100*(u==0).mean():.0f}% >=10 {100*(u>=10).mean():.0f}% >=15 {100*(u>=15).mean():.0f}% | R util {z.R[d.dt.dayofweek.values<5].mean():+.3f} fds {z.R[d.dt.dayofweek.values>4].mean():+.3f}')
