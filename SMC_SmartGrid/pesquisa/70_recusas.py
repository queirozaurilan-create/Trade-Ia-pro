#!/usr/bin/env python3
"""Recusas e banca minima. 1) resultado HIPOTETICO dos sinais recusados da T012, por motivo; 2) banca necessaria para o lote minimo caber em 0,25% por ativo e tempo.
Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/70_recusas.py"""
import sys, importlib; sys.path.insert(0, 'pesquisa'); import numpy as np, pandas as pd; D = importlib.import_module('63_h9_h10_day_trade'); M = importlib.import_module('67_t014_triagem'); C = M.C
e = pd.read_csv('../colaboracao/resultados/T012_extrato_conta_M5.csv')
def res(x): return pd.Series(dict(n=len(x), acerto=100 * (x > 0).mean(), R=x.mean(), erro=x.std() / len(x) ** .5, PF=x[x > 0].sum() / max(-x[x < 0].sum(), 1e-9)))
print('T012, M5, hipotetico por decisao: NAO executavel nos recusados\n' + e.groupby('decisao').R.apply(res).unstack().round(3).to_string()); print('\nPor ativo\n' + e.groupby(['ativo', 'decisao']).R.apply(res).unstack().round(3).to_string())
MIN = dict(BTCUSDm=.01, ETHUSDm=.1, XAUUSDm=1.)   # unidades do ativo no lote minimo (0,01 BTC; 0,1 ETH; 1 onca)
L = []
for a in C.ATIVOS:
    E = C.carrega(a, 'm', C.HOJE[a])
    for mn in (1, 5, 15, 30, 60, 240):
        b = C.velas(E, mn); k = (b['t'] >= M.ts('2026-06-01')) & np.isfinite(b['atr']); d = 2 * b['atr'][k] * MIN[a]
        L.append(dict(ativo=a, tf=mn, risco_US_mediano=np.median(d), banca_metade=np.median(d) / .0025, banca_80=np.quantile(d, .8) / .0025, risco_pct_10=100 * np.median(d) / 10, risco_pct_100=100 * np.median(d) / 100, risco_pct_500=100 * np.median(d) / 500))
print('\nBanca para o lote minimo caber em 0,25%, stop de 2 ATR, jun a nov/2026\n' + pd.DataFrame(L).round(2).to_string(index=False)); pd.DataFrame(L).round(2).to_csv('../colaboracao/resultados/T015_banca_minima.csv', index=False)
