#!/usr/bin/env python3
"""5o parecer: candidata M15 (reentrada em pullback, H1+H4 alinhados, spread < 10% ATR) comparada e somada a referencia G H4 (forca 12, reentrada, TP2)."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); P = importlib.import_module('29_prova_g'); from lab import *
from concurrent.futures import ProcessPoolExecutor as PP
M, G = P.M, P.G; G3 = M.TODOS[:3]
def h4(at):
    E, a, b, p, al, J, h, (LO, HI), sp = G.dados(at, 240); s = M.transicao(p, 12)[1].astype(np.int64); return M.opera(E, J, s, b['atr'], desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)), HI, LO, 1, SWAP)[:, :2]
def rel(n, x):
    x = x[np.argsort(x[:, 0])]; r = x[:, 1]; w = x[:, 0] >= M.CORTE; an = pd.to_datetime(x[:, 0], unit='s').year; d = np.bincount((x[:, 0] // 86400).astype(int) - M.D0, r, M.ND); s = d[:M.ND // 7 * 7].reshape(-1, 7).sum(1)
    print(f"\n{n}: {len(r) / M.ND:.2f}/dia ac {100 * (r > 0).mean():.0f}% {r.mean():+.3f}R PF {r[r > 0].sum() / -r[r < 0].sum():.2f} t semanal {s.mean() / s.std() * len(s) ** .5:+.1f} | " + ' '.join(f'{y} {r[an == y].mean():+.3f}' for y in range(2023, 2027)) + f' | per1 {r[~w].mean():+.3f} per2 {r[w].mean():+.3f}')
    for k in (.5, 1.): e = np.cumprod(1 + k * d / 100); v = [np.array([np.prod(1 + k * d[i:i + z] / 100) for i in range(0, len(d) - z + 1, 7)]) for z in (30, 60, 90, 180, 365)]; print(f'   risco {k}%: {100 * (e[-1] ** (365 / len(d)) - 1):+.0f}%/ano queda {100 * (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max():.0f}% por dia {100 * (e[-1] ** (1 / len(d)) - 1):.3f}% dias >= 2%: {100 * (k * d >= 2).mean():.1f}% janelas + ' + '/'.join(f'{100 * (q > 1).mean():.0f}%' for q in v))
    return s
if __name__ == '__main__':
    with PP(3) as ex: H = np.vstack(list(ex.map(h4, G3))); Z = list(ex.map(P.um, [(a, 15, 'reentrada em pullback', .1) for a in G3]))
    sh = rel('REFERENCIA G H4', H)
    for k in ((2., 3.), (2.5, 3.), (3., 3.), (2., 'TP2'), (1., 'TP2')): x = np.vstack([o[k][:, :2] for _, o in Z]); s = rel(f'M15 pullback stop {k[0]} ATR alvo {k[1]}', x); print(f'   correlacao semanal com G H4 {np.corrcoef(s, sh)[0, 1]:.2f}')
    x = np.vstack([o[2., 3.][:, :2] for _, o in Z]); rel('SOMA G H4 + M15 (2 ATR, 3R)', np.vstack([H, x]))
