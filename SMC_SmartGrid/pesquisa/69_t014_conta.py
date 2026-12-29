#!/usr/bin/env python3
"""T014, passo 4: as tres combinacoes de H4 que passaram, em conta simulada (0,25%, lote minimo, travas) e semelhanca com o robo atual.
Uso, dentro de SMC_SmartGrid, depois do script 68: B=<pasta> python pesquisa/69_t014_conta.py [entradas do robo.csv]"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); import numpy as np, pandas as pd; D = importlib.import_module('63_h9_h10_day_trade'); ts = D.ts
Y = pd.read_pickle(os.environ['B'] + '/t14b.pkl'); P = [('BTCUSDm', 'A0', 'tr'), ('BTCUSDm', 'C0', 'tr'), ('ETHUSDm', 'A0', '2R')]; L = []
for a, rg, sa in P:
    for cst in ('hoje', 'epoca'):
        for sal in (2342, 5000, 10000, 25000):
            z = Y[(Y.ativo == a) & (Y.regra == rg) & (Y.saida == sa) & (Y.tf == 240) & (Y.p == 'm') & (Y.custo == cst)].copy(); z['hip'] = rg; z['pior'] = np.minimum(z.R, 0); z['livre'] = z.x + 60; z['tarde'] = 0.; z['dist'] = z.q
            u, _ = D.conta(z, ts('2023-01-01'), ts('2026-12-01'), float(sal)); L.append(dict(ativo=a, regra=rg, custo=cst, saldo0=sal, **{k: u[k] for k in ('sinais', 'lote', 'trava', 'entradas', 'R', 'PF', 'saldo', 'queda')}, ano=100 * ((u['saldo'] / sal) ** (1 / 3.92) - 1)))
T = pd.DataFrame(L).round(2); print(T.to_string(index=False)); T.to_csv('../colaboracao/resultados/T014_conta_H4.csv', index=False)
if len(sys.argv) > 1:
    r = pd.read_csv(sys.argv[1]); r['t'] = [int(x.timestamp()) for x in pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M').dt.tz_localize('UTC')]; r['d'] = np.where(r.direcao == 'compra', 1, -1); print()
    for a, rg, sa, tf in [(x, y, w, 240) for x, y, w in P] + [('BTCUSDm', 'C1', 'tr', 60), ('ETHUSDm', 'C1', 'tr', 60)]:
        z = Y[(Y.ativo == a) & (Y.regra == rg) & (Y.saida == sa) & (Y.tf == tf) & (Y.p == 'm') & (Y.custo == 'epoca')]; q = r[r.ativo == a]
        f = np.array([((q.d == k.lado) & (abs(q.t - k.t) <= 14400)).any() for k in z.itertuples()]); s1 = z.groupby((z.t // 86400 + 3) // 7).R.sum(); s2 = q.groupby((q.t // 86400 + 3) // 7).liquido.sum(); i = s1.index.union(s2.index)
        print(f'{a} {rg} {tf} min: {len(z)} entradas, {100*f.mean():.0f}% a ate 4 h de entrada do robo no mesmo lado; media junto {z.R[f].mean():.3f}R, sozinha {z.R[~f].mean():.3f}R; correlacao semanal {np.corrcoef(s1.reindex(i, fill_value=0), s2.reindex(i, fill_value=0))[0,1]:.2f}')
