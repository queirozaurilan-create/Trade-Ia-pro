#!/usr/bin/env python3
"""Banca de US$ 100 com as operacoes fora da amostra do modelo (10_fluxo_e_modelo.py). Lote fracionado (teorico) e lote minimo suposto (0,01 BTC; 0,1 ETH)."""
import pickle, os, math, numpy as np, pandas as pd
R = pickle.load(open(os.environ['B'] + '/r10.pkl', 'rb')); FIM = pd.Timestamp('2026-12-01').timestamp(); LOTE = (.01, .1)
def banca(o, d, risco, real, custo=1.):
    o = o[o[:, 0] >= FIM - d * 86400]; ev = sorted([(x[5], 0, i) for i, x in enumerate(o)] + [(x[0], 1, i) for i, x in enumerate(o)]); eq = pico = 100.; dd = 0; ab = {}; dia = {}; rec = op = 0
    for t, tp, i in ev:
        x = o[i]
        if tp:
            v = eq * risco
            if real: L = LOTE[int(x[3])]; v = math.floor(v / x[4] / L + 1e-9) * L * x[4]
            if v <= 0: rec += 1; continue
            ab[i] = v; op += 1
        elif i in ab: g = ab.pop(i) * (x[1] - custo * x[2]); k = int(t // 86400); dia.setdefault(k, [eq, 0]); dia[k][1] += g; eq += g; pico = max(pico, eq); dd = max(dd, 1 - eq / pico)
    v = np.zeros(d); w = [100 * g / e for e, g in dia.values()]; v[:min(d, len(w))] = w[:d]; return eq, 100 * dd, op / d, 100 * rec / max(1, rec + op), v
for nome, k in (('M15 alvo=stop, ~15/dia', (15, 2, 2, 15)), ('M15 alvo=stop, ~2/dia (melhor)', (15, 2, 2, 2)), ('M5 alvo=stop, ~15/dia', (5, 3, 3, 15))):
    for real in (False, True):
        for d in (30, 60, 90, 180, 365):
            e, dd, n, rec, v = banca(R[k], d, .01, real); print(f"{nome:<32}{'lote minimo' if real else 'lote livre '} {d:3d}d: US$100 -> {e:6.1f} DD {dd:4.1f}% {n:4.1f}/d recusadas {rec:3.0f}% dias +{100 * (v > 0).mean():.0f}% -{100 * (v < 0).mean():.0f}% media {v.mean():+.2f}% mediana {np.median(v):+.2f}% >2% {100 * (v > 2).mean():.0f}% >3% {100 * (v > 3).mean():.0f}% >5% {100 * (v > 5).mean():.0f}% >10% {100 * (v > 10).mean():.1f}% pior {v.min():.1f}%")
o = R[15, 2, 2, 15]; print('custo que zera (15/dia): %.0f%% do suposto' % (100 * o[:, 1].mean() / o[:, 2].mean())); print('2%% ao dia por 365 dias: US$100 viram US$ %.0f' % (100 * 1.02 ** 365)); print('R liquido necessario com 15 op/dia e 1%% de risco: %.3f' % (2 / 15))
