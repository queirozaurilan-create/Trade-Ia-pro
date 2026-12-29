#!/usr/bin/env python3
"""T023: Impulso com InpImpulseBodyATR=1.8 nas oito moedas da T016. Registro em colaboracao/tarefas/T023_impulso_corpo_1_8.md.
Uso, dentro de SMC_SmartGrid, depois de 73 prepara e roda: B=<pasta> SIM=<pasta com sim e ea.so> python pesquisa/80_t023_corpo.py [roda MOEDA|resultado]"""
import sys, os, re, glob, subprocess, numpy as np, pandas as pd
B = os.environ['B']; P = B + '/t18'; M = ('BNB', 'XRP', 'LTC', 'ADA', 'SOL', 'DOGE', 'LINK', 'BCH'); PR = ('ETH_Impulso_H1_R025', 'ETH_Pontuacao_H4_R025'); os.makedirs(P, exist_ok=True); a = sys.argv[1:]
p = PR[0]; le = lambda c, x: pd.read_csv(f'{P}/{x}{c}_{p}.csv')
if a[0] == 'roda':
    c = a[1]; n = f'{P}/c18_{c}_{p}'; L = os.environ['SIM']
    subprocess.run([L + '/sim', L + '/ea.so', 'conta', n + '_d', '100000', 'from=2023.03.10', 'to=2026.12.01', 'swap=0.02', 'slip=0.0001', 'real=0', f'extrato={n}.csv', 'InpEnableNewsFilter=false', 'InpMaximumLot=100000', 'InpMaxTotalLots=100000', 'InpImpulseBodyATR=1.8', f'ETHUSDm:{P}/{c}.csv:Presets/Risco_025/{p}.set:0.045'], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT, check=True)
else:
    Y = {}
    for x in ('c18_', ''):
        L = []
        for c in M: r = le(c, x); r['t'] = [int(v.timestamp()) for v in pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M').dt.tz_localize('UTC')]; r = r.sort_values('saida', kind='stable'); r['R'] = r.liquido / (.0025 * (100000 + r.liquido.cumsum().shift(fill_value=0))); r['moeda'] = c; L.append(r)
        Y[x] = pd.concat(L); y = Y[x]; print('corpo ' + ('1,8' if x else '1,2 (T018)') + f': n {len(y)} R {y.R.mean():+.3f} PF {y.R[y.R > 0].sum() / -y.R[y.R < 0].sum():.2f} por moeda {y.groupby("moeda").R.mean().round(3).to_dict()} por ano {y.groupby(pd.to_datetime(y.t, unit="s").dt.year).R.mean().round(3).to_dict()}')
    W = pd.concat([Y[x].groupby((Y[x].t // 86400 + 3) // 7).R.agg(['sum', 'size']) for x in Y], axis=1).fillna(0).values; m = W[np.random.default_rng(1).integers(0, len(W), (8000, len(W)))].sum(1); q = m[:, 0] / m[:, 1]; d = q - m[:, 2] / m[:, 3]; y = Y['c18_']; pos = int((y.groupby('moeda').R.mean() > 0).sum()); k = [bool(y.R.mean() > .05), bool(np.quantile(q, .025) > 0), pos >= 6, bool(np.quantile(d, .025) > 0)]
    print(f'95% {np.quantile(q, .025):+.3f} a {np.quantile(q, .975):+.3f}; moedas positivas {pos}/8; diferenca contra 1,2: {y.R.mean() - Y[""].R.mean():+.3f} (95% {np.quantile(d, .025):+.3f} a {np.quantile(d, .975):+.3f}); criterio {k}', 'PASSOU' if all(k) else 'NAO PASSOU')
