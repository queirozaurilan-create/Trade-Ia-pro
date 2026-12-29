#!/usr/bin/env python3
"""Exame do unico tempo positivo do sistema de pontuacao (H4): ativos, anos, periodos independentes, historico anterior e quedas."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('21_pontuacao_pine'); from lab import *
I, X13, K = M.I, M.X13, M.K; CFG = {'original (6, transicao)': (6, 0, None), 'forca 6, reentrada': (6, 1, None), 'forca 12, reentrada': (12, 1, None), 'forca 6, reentrada + rompimento 20 + EMA 50/200': (6, 1, ('Rompimento 20', 'EMA 50/200'))}
def ops(at, E, modo=1):
    a = X13.m1ex(E); b = I.prep(barras(a, 240)); p, al, r = M.pontos(b); fim = b['t'] + 14400; J = np.searchsorted(E[:, 0], fim); ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J, len(E)); h, l, c = b['h'], b['l'], b['c']; hi, lo = desl(mx(h, 20)), desl(mn_(l, 20)); mod = {'Rompimento 20': np.where(c > hi, 1, 0) - np.where(c < lo, 1, 0), 'EMA 50/200': np.sign(ema(c, 50) - ema(c, 200))}; o = {}
    for n, (lim, re, ms) in CFG.items():
        s = M.transicao(p, lim)[re]
        for m in ms or (): s = s * (mod[m] == s)
        o[n] = M.opera(E, J, s.astype(np.int64), b['atr'], desl(mx(h, 50)), desl(mn_(l, 50)), hi, lo, modo, SWAP)
    return o
def bin_(arq, de, ate, custo):                                     # Binance 1 min: bid = preco, ask = preco + custo
    a = m1(arq, de, ate); s = a[:, 1] * custo; return np.column_stack([a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], s, a[:, 1] + s, a[:, 2] + s, a[:, 3] + s, a[:, 5]])
G = {at: ops(at, K.ex(at)) for at in M.TODOS}; V = {'BTC 2017-20': ops('x', bin_('BTCOLD', '2017', '2021', 3e-4)), 'BTC 2021-22': ops('x', bin_('BTCUSDT', '2021', '2023', 3e-4)), 'ETH 2017-20': ops('x', bin_('ETH', '2017', '2021', 5e-4)), 'ETH 2021-22': ops('x', bin_('ETH', '2021', '2023', 5e-4)), 'Ouro (PAXG) 2021-22': ops('x', bin_('PAXGUSDT', '2021', '2023', 1e-4))}
for n in CFG:
    print('\n' + n)
    for g, ats in (('BTC+ETH+XAU', M.TODOS[:3]), ('5 outros', M.TODOS[3:])): x = np.vstack([G[a][n] for a in ats]); x = x[np.argsort(x[:, 0])]; print(f'  {g:<12}', X13.linha(np.column_stack([x[:, 0], x[:, 1], x[:, 2], x[:, 3]])))
    print('  por ativo:', ' '.join(f'{a[:-1]} {G[a][n][:, 1].mean():+.3f}' for a in M.TODOS)); y = [V[k][n][:, 1] for k in V]; print('  ANTES de 2023:', ' | '.join(f'{k} {v.mean():+.3f} (t {tst(v)[2]:+.1f})' for k, v in zip(V, y)), '| juntos n %d %+.3f t %+.1f' % tst(np.concatenate(y)))
    x = np.vstack([G[a][n] for a in M.TODOS[:3]]); d = np.bincount((x[:, 0] // 86400).astype(int) - M.D0, x[:, 1], M.ND)
    for r in (.5, 1.): e = np.cumprod(1 + r * d / 100); w = [np.array([np.prod(1 + r * d[i:i + k] / 100) for i in range(0, len(d) - k + 1, 7)]) for k in (30, 60, 90, 180, 365)]; print(f'  banca risco {r}%: total {100 * (e[-1] - 1):+.0f}% por ano {100 * (e[-1] ** (365 / len(d)) - 1):+.1f}% DD {100 * (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max():.0f}% | janelas positivas 30/60/90/180/365d ' + '/'.join(f'{100 * (z > 1).mean():.0f}%' for z in w))
