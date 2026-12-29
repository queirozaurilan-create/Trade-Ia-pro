#!/usr/bin/env python3
"""T005: quantas entradas por dia o robo faz e quanto custa buscar 10 a 15. Uso: 50_frequencia_t005.py [extratos.csv ...]
(a) extratos da simulacao conjunta: entradas distintas por dia UTC, com os dias zerados e parciais do mesmo ticket contadas uma vez; (b) as 505.935 configuracoes da triagem por faixa de frequencia (2023-26, spread de hoje); (c) os 35 finalistas somados, na escolha (2023-26) e na prova (2018-22)."""
import sys, os, glob, importlib; sys.path.insert(0, 'pesquisa'); import numpy as np, pandas as pd; B = os.environ['B']; L = []
def dias(t, a, z):
    n = (pd.Timestamp(z) - pd.Timestamp(a)).days; k = ((pd.DatetimeIndex(t) - pd.Timestamp(a)) // pd.Timedelta(days=1)).values; c = np.bincount(k[(k >= 0) & (k < n)], minlength=n)
    return dict(entradas=int(c.sum()), minimo=int(c.min()), mediana=float(np.median(c)), media=round(float(c.mean()), 2), maximo=int(c.max()), pct_dias_zero=round(100 * float((c == 0).mean()), 1), pct_10=round(100 * float((c >= 10).mean()), 1), pct_15=round(100 * float((c >= 15).mean()), 1))
for f in sys.argv[1:]:
    d = pd.read_csv(f, parse_dates=['entrada', 'saida']).groupby('ticket', as_index=False).agg(entrada=('entrada', 'first'), saida=('saida', 'max'), liquido=('liquido', 'sum')); L.append(dict(caso=os.path.basename(f)[:-4], **dias(d.entrada, '2023-03-10', '2026-12-01'), pct_fechadas_no_dia=round(100 * (d.entrada.dt.date == d.saida.dt.date).mean(), 1), liquido=round(d.liquido.sum(), 2), acerto=round(100 * (d.liquido > 0).mean(), 1)))
if L: L = pd.DataFrame(L); print(L.to_string(index=False)); L.to_csv('../colaboracao/resultados/T005_entradas_por_dia.csv', index=False)
w0 = pd.Timestamp('2023-01-02'); per = [slice(0, 104), slice(104, 157), slice(157, 204)]; F, R, P = [], [], []
for f in sorted(glob.glob(f'{B}/cur/[AB]_*.npz')): z = np.load(f); W, N = z['W'].astype(float), z['N']; F.append(N.sum(1) / (204 * 7)); R.append(W.sum(1) / np.maximum(N.sum(1), 1)); P.append(np.array([W[:, p].sum(1) > 0 for p in per]).all(0))
F, R, P = map(np.concatenate, (F, R, P)); print('\n(b) configuracoes', len(F)); lim = [0, .5, 1, 2, 5, 10, 15, 1e9]; O = []
for a, z in zip(lim, lim[1:]): m = (F >= a) & (F < z); O.append(dict(por_dia=f'{a:g} a {z:g}' if z < 1e9 else f'{a:g} ou mais', configuracoes=int(m.sum()), media_R=round(R[m].mean(), 4), melhor_R=round(R[m].max(), 4), R_por_dia_medio=round((F * R)[m].mean(), 3), positivas_no_total=int((R[m] > 0).sum()), positivas_nos_3_periodos=int(P[m].sum())))
O = pd.DataFrame(O); print(O.to_string(index=False)); O.to_csv('../colaboracao/resultados/T005_frequencia_x_retorno.csv', index=False)
D = pd.read_pickle(f'{B}/cur/prova.pkl'); D = D[D.saida == 'ATR2 2R']; rg = np.random.default_rng(5); print('\n(c) 35 finalistas somados, saida ATR2 2R')
for p, c, a, z in (('m', 'hoje', '2023-01-01', '2026-12-01'), ('v', 'hoje', '2018-01-01', '2023-01-01'), ('v', 'real', '2018-01-01', '2023-01-01')):
    G = D[(D.pasta == p) & (D.custo == c)]; g = pd.DataFrame(dict(at=np.repeat(G['at'].values, [len(x) for x in G.t]), t=np.concatenate(G.t.values), R=np.concatenate(G.R.values))); q = g.groupby(['at', 't'], as_index=False).R.mean(); t = pd.to_datetime(q.t, unit='s'); s = ((t - pd.Timestamp(a)).dt.days // 7).values; n = s.max() + 1; S, M = np.bincount(s, q.R, n), np.bincount(s, minlength=n); nb = int(np.ceil(n / 8)); i = (rg.integers(0, n, (4000, nb))[:, :, None] + np.arange(8)) % n; i = i.reshape(4000, -1)[:, :n]; m = S[i].sum(1) / M[i].sum(1); e = q.sort_values('t').R.cumsum().values
    print(p, c, dias(t, a, z), f'media {q.R.mean():+.4f}R (95% {np.quantile(m, .025):+.3f} a {np.quantile(m, .975):+.3f}, blocos de 8 semanas), total {q.R.sum():+.0f}R, maior queda {(np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e]).max():.0f}R')
