#!/usr/bin/env python3
"""Tenta derrubar a pontuacao em H4 (BTC, ETH, ouro): vizinhos, custos, atraso, direcao, t por semana e soma com o Impulso H1."""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('21_pontuacao_pine'); from lab import *; I, X13, K, T8 = M.I, M.X13, M.K, importlib.import_module('8_tempos_e_score')
A3 = M.TODOS[:3]; EE = {a: K.ex(a) for a in A3}
def ops(at, lim=12, re=1, modo=1, mn=240, med=M.sma, atraso=0, desloc=0, sw=SWAP, lado=0):
    E = EE[at]; a = X13.m1ex(E); a = a.copy(); a[:, 0] -= desloc * 60; b = I.prep(barras(a, mn)); p, _, _ = M.pontos(b, med); fim = b['t'] + mn * 60 + desloc * 60; J = np.searchsorted(E[:, 0], fim); ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J + atraso, len(E)); h, l = b['h'], b['l']; s = M.transicao(p, lim)[re].astype(np.int64); s = np.where(s == -lado, 0, s) if lado else s
    x = M.opera(E, J, s, b['atr'], desl(mx(h, 50)), desl(mn_(l, 50)), desl(mx(h, 20)), desl(mn_(l, 20)), modo, sw); return x[np.argsort(x[:, 0])]
def tsem(x): w = np.bincount((x[:, 0] // 604800).astype(int) - int(x[:, 0].min() // 604800), x[:, 1]); return w.mean() / w.std() * len(w) ** .5
def lin(n, X, k=0.): x = np.vstack(X); r = x[:, 1] - k * x[:, 3]; c = x[:, 0] >= M.CORTE; print(f'  {n:<34} n {len(r):4d} {r.mean():+.3f}R t semanal {tsem(np.column_stack([x[:, 0], r])):+.1f} acerto {100 * (r > 0).mean():.0f}% PF {r[r > 0].sum() / -r[r < 0].sum():.2f} | 23-jun25 {r[~c].mean():+.3f} jul25-nov26 {r[c].mean():+.3f} |', ' '.join(f'{a[:3]} {y[:, 1].mean():+.3f}' for a, y in zip(A3, X)))
base = [ops(a) for a in A3]; lin('BASE forca 12, H4, TP2, reentrada', base)
for l in (6, 8, 9, 10, 11): lin(f'forca {l}', [ops(a, lim=l) for a in A3])
lin('EMA no lugar de SMA', [ops(a, med=ema) for a in A3]); lin('sem reentrada', [ops(a, re=0) for a in A3]); lin('saida TP1', [ops(a, modo=0) for a in A3]); lin('metade TP1/TP2', [ops(a, modo=2) for a in A3])
for m in (120, 180, 360, 480): lin(f'vela de {m // 60}h', [ops(a, mn=m) for a in A3])
for d in (60, 120, 180): lin(f'velas H4 deslocadas {d // 60}h', [ops(a, desloc=d) for a in A3])
for d in (5, 30): lin(f'entrada {d} min atrasada', [ops(a, atraso=d) for a in A3])
for k in (2e-4, 5e-4): lin(f'slippage extra {100 * k:.2f}%', base, k)
lin('swap 3x', [ops(a, sw=3 * SWAP) for a in A3]); lin('so compras', [ops(a, lado=1) for a in A3]); lin('so vendas', [ops(a, lado=-1) for a in A3])
bins = lambda x: np.bincount((x[:, 0] // 86400).astype(int) - M.D0, x[:, 1], M.ND); nb = lambda x: len(x); S12 = sum(bins(x) for x in base); H = []
for a in A3[:2]: b, s = T8.imp(X13.m1ex(EE[a]), 60, True); H.append(X13.seq(EE[a], b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, SWAP))
H1 = sum(bins(x) for x in H); n1, n2 = sum(map(len, base)) / M.ND, sum(map(len, H)) / M.ND; print('correlacao semanal Pontuacao H4 x Impulso H1: %.2f' % np.corrcoef(S12[:1428].reshape(-1, 7).sum(1), H1[:1428].reshape(-1, 7).sum(1))[0, 1])
an = pd.date_range('2023-01-01', periods=M.ND).year.values
for n, y, q in (('Pontuacao H4 (BTC+ETH+ouro)', S12, n1), ('Impulso H1 (BTC+ETH)', H1, n2), ('os dois juntos', S12 + H1, n1 + n2)):
    for r in (.25, .5, 1.): z = np.cumprod(1 + r * y / 100); w = [np.array([np.prod(1 + r * y[i:i + k] / 100) for i in range(0, M.ND - k + 1, 7)]) for k in (30, 60, 90, 180, 365)]; print(f'  {n:<28} {q:.1f}/dia risco {r}%: ano {100 * (z[-1] ** (365 / M.ND) - 1):+.0f}% DD {100 * (1 - z / np.maximum.accumulate(np.r_[1, z])[1:]).max():.0f}% por ano', '/'.join(f'{100 * (np.prod(1 + r * y[an == g] / 100) - 1):+.0f}%' for g in range(2023, 2027)), 'janelas +', '/'.join(f'{100 * (v > 1).mean():.0f}%' for v in w), f'media/dia {r * y.mean():+.3f}% dias>=2% {100 * (r * y >= 2).mean():.0f}%')
