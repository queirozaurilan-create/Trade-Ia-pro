#!/usr/bin/env python3
"""1) M004: a T013 lida como a Meta pediu (mesmos rompimentos, por terco de spread e de ATR). 2) Qualidade dos minutos usados em toda a pesquisa.
Uso, dentro de SMC_SmartGrid: B=<pasta com ex/> H11=<pasta com os pkl da T013> python pesquisa/79_m004_e_dados.py"""
import os, sys, glob, pickle, importlib, numpy as np, pandas as pd; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); pd.set_option('display.width', 220)
L = []
for f in sorted(glob.glob(os.environ['H11'] + '/*.pkl')): d = pickle.load(open(f, 'rb')); L.append(d['R'][5][0].assign(ativo=d['ativo']))
X = pd.concat(L); X['w'] = X.t // (7 * 86400000); X['sr'] = X.spr / X.q; rg = np.random.default_rng(1); O = []
for a, g in list(X.groupby('ativo')) + [('os tres', X)]:
    for k in 'BC':
        for v in ('R', 'bruto'):
            m = g[k].astype(bool); h = pd.DataFrame(dict(w=g.w, a=g[v].where(m, 0), na=m, b=g[v].where(~m, 0), nb=~m)).groupby('w').sum().values.astype(float); s = h[rg.integers(0, len(h), (4000, len(h)))].sum(1); q = s[:, 0] / s[:, 1] - s[:, 2] / s[:, 3]; O.append(dict(ativo=a, regra=k, medida='liquido' if v == 'R' else 'antes do spread', n=int(m.sum()), dentro=g[v][m].mean(), fora=g[v][~m].mean(), dif=g[v][m].mean() - g[v][~m].mean(), ic0=np.quantile(q, .025), ic1=np.quantile(q, .975)))
print('T013, M5: rompimentos que B ou C aceitam contra os que recusam, em R, 95% por semanas\n' + pd.DataFrame(O).round(3).to_string(index=False))
for nm, c in (('spread/stop', 'sr'), ('stop (2 ATR)', 'q')):
    X['terco'] = X.groupby('ativo')[c].transform(lambda x: pd.qcut(x.rank(method='first'), 3, labels=False)); r = X.assign(B=X.B.astype(bool)).groupby(['ativo', 'terco', 'B'])[['R', 'bruto']].mean().unstack('B'); print(f'\nPor terco de {nm} (0 = menor), B recusa (False) e aceita (True)\n' + r.round(3).to_string())
print('\nQualidade dos minutos'); O = []
for at in C.ATIVOS:
    for p in 'vm':
        E = C.carrega(at, p); t = E[:, 0]; d = np.diff(t); r = np.abs(np.diff(np.log(E[:, 4]))); wk = pd.to_datetime(t[:-1], unit='s').dayofweek.values; s = E[:, 6] - E[:, 1]
        O.append(dict(ativo=at, periodo=p, minutos=len(t), de=str(pd.to_datetime(t[0], unit='s'))[:10], ate=str(pd.to_datetime(t[-1], unit='s'))[:10], repetidos=int((d == 0).sum()), fora_de_ordem=int((d < 0).sum()), vela_impossivel=int(((E[:, 2] < E[:, [1, 4]].max(1) - 1e-9) | (E[:, 3] > E[:, [1, 4]].min(1) + 1e-9)).sum()), spread_neg_ou_zero=int((s <= 0).sum()), buracos_5min_1h=int(((d > 300) & (d <= 3600)).sum()), buracos_1h_26h=int(((d > 3600) & (d <= 93600)).sum()), buracos_mais_26h=int((d > 93600).sum()), maior_buraco_h=d.max() / 3600, saltos_3pct_1min=int(((r > .03) & (d <= 120)).sum())))
print(pd.DataFrame(O).round(1).to_string(index=False))
