#!/usr/bin/env python3
"""Regra H1 + EMA do H4: conjunto dos 6 ativos novos e quedas da carteira BTC+ETH na Exness."""
import pickle, os, sys, numpy as np; sys.path.insert(0, 'pesquisa'); from lab import tst
B = os.environ['B']; x = [pickle.load(open(f'{B}/h1_{a}.pkl', 'rb')) for a in 'USTECm US30m XAUUSDm US500m DE30m USOILm'.split()]; print('6 ativos novos juntos: n %d media %+.3f t %+.2f' % tst(np.concatenate([y[:, 1] for y in x])))
C = pickle.load(open(B + '/r16.pkl', 'rb'))
for n, y in C.items():
    for r in (.5, 1.): e = np.cumprod(1 + r * y / 100); a = [e[366 + 0 - 1] - 1, e[730] / e[365] - 1, e[-1] / e[730] - 1]; print(f'{n:<30} risco {r}% total {100 * (e[-1] - 1):+.0f}% DD {100 * (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max():.0f}% 2024 {100 * a[0]:+.0f}% 2025 {100 * a[1]:+.0f}% 2026 {100 * a[2]:+.0f}% dia {100 * (e[-1] ** (1 / len(y)) - 1):+.3f}%')
