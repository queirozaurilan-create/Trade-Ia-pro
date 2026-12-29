#!/usr/bin/env python3
"""Hipoteses intradiarias do 2o parecer (A impulso M15, B continuacao M5, C rompimento de volatilidade M15). Uso: B=<pasta> python3 pesquisa/7_intradiario.py"""
import sys; sys.path.insert(0, 'pesquisa')
from lab import *
from multiprocessing import Pool
import pickle
def prep(b):
    o, h, l, c = b['o'], b['h'], b['l'], b['c']; pc = desl(c); tr = np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc))); W = lambda x: S(x).ewm(alpha=1 / 14, adjust=False).mean().values
    b['atr'] = W(tr); up = h - desl(h); dn = desl(l) - l; p = W(np.nan_to_num(np.where((up > dn) & (up > 0), up, 0))); q = W(np.nan_to_num(np.where((dn > up) & (dn > 0), dn, 0)))
    b['adx'] = W(100 * abs(p - q) / np.where(p + q > 0, p + q, 1)); return b
def maior(b, g, x):                       # valor da ultima vela do tempo maior ja FECHADA quando b fecha
    k = np.searchsorted(g['prox'], b['prox'], side='right') - 1; return np.where(k >= 0, np.nan_to_num(x)[np.maximum(k, 0)], 0)
def sA(b, h1, ema_on=True, corpo=True):
    a = desl(b['atr']); d = np.sign(b['c'] - b['o']); cp = abs(b['c'] - b['o']); s = np.where((cp > 1.2 * a) & ((cp >= .7 * (b['h'] - b['l'])) | (not corpo)), d, 0)
    if ema_on: s = np.where(s == maior(b, h1, np.sign(h1['c'] - ema(h1['c'], 50))), s, 0)
    s[:300] = 0; return s.astype(np.int64), np.nan_to_num(a)
@njit(cache=True)
def _B(o, h, l, c, atr, ten):
    n = len(c); s = np.zeros(n, np.int64); R = np.zeros(n); d = 0; ini = ext = cor = 0.; ate = 0
    for i in range(300, n):
        if d != 0:
            if (h[i] - ext) * d > 0 and d > 0: ext = h[i]; cor = l[i]
            elif d < 0 and l[i] < ext: ext = l[i]; cor = h[i]
            cor = min(cor, l[i]) if d > 0 else max(cor, h[i]); f = (ext - cor) * d / max((ext - ini) * d, 1e-9)
            if i > ate or f > .6: d = 0
            elif f >= .3 and ten[i] == d and (c[i] - o[i]) * d > 0 and ((c[i] > h[i - 1]) if d > 0 else (c[i] < l[i - 1])):
                s[i] = d; R[i] = max((c[i] - cor) * d + .1 * atr[i], atr[i]); d = 0
        k = c[i] - o[i]
        if abs(k) > 1.5 * atr[i - 1] and ten[i] == (1 if k > 0 else -1): d = 1 if k > 0 else -1; ini = l[i] if d > 0 else h[i]; ext = h[i] if d > 0 else l[i]; cor = c[i]; ate = i + 10
    return s, R
def sB(b, m15, h1, adx=25, h1_on=True):
    e = np.sign(ema(m15['c'], 20) - ema(m15['c'], 50)); t = maior(b, m15, np.where(m15['adx'] > adx, e, 0))
    if h1_on: t = np.where(t == maior(b, h1, np.sign(h1['c'] - ema(h1['c'], 50))), t, 0)
    return _B(b['o'], b['h'], b['l'], b['c'], b['atr'], t.astype(np.int64))
def sC(b, vol=True, comp=True):
    a = desl(b['atr']); med = S(b['atr']).rolling(50).median().values; q = S((b['atr'] < .8 * med).astype(float)).shift(1).rolling(10).max().values > 0
    H = desl(mx(b['h'], 20)); L = desl(mn_(b['l'], 20)); k = b['c'] - b['o']; s = np.where((b['c'] > H) & (k > a), 1, 0) - np.where((b['c'] < L) & (-k > a), 1, 0)
    if comp: s = np.where(q, s, 0)
    if vol: s = np.where(b['v'] > 1.5 * S(b['v']).shift(1).rolling(20).median().values, s, 0)
    s[:300] = 0; return s.astype(np.int64), np.nan_to_num(a)
C0 = {'BTC': 3e-4, 'ETH': 5e-4, 'XAU': 1e-4}; ARQ = {'BTC': ('BTCOLD', 'BTCUSDT'), 'ETH': ('ETH', 'ETH'), 'XAU': (None, 'PAXGUSDT')}
PER = {'2017-20': ('2017', '2021', 0), '2021-jun25': ('2021', '2025-07-01', 1), 'jul25-nov26': ('2025-06-15', '2026-12-01', 1)}
def lista(a, at):
    m5, m15, h1 = (prep(barras(a, m)) for m in (5, 15, 60)); cr = at != 'XAU'; T2 = (1., 2., 0., 0., 0., 0.); out = []; f15 = lambda st, tp, tr: (st, tp, 0., 1e-9 if tr else 0., tr, 0.)
    if cr:
        for n, kw in (('A impulso M15', {}), ('A sem EMA H1', dict(ema_on=False)), ('A sem corpo 70%', dict(corpo=False))):
            s, r = sA(m15, h1, **kw); out += [(n, 'alvo 2R', m15, s, r, f15(1.5, 2., 0.)), (n, 'trailing 3 ATR', m15, s, r, f15(1.5, 0., 3.))]
        for n, kw in (('B continuacao M5', {}), ('B sem ADX', dict(adx=0)), ('B sem H1', dict(h1_on=False))): s, r = sB(m5, m15, h1, **kw); out.append((n, 'alvo 2R', m5, s, r, T2))
    for n, kw in (('C rompimento M15', dict(vol=cr)), ('C sem compressao', dict(vol=cr, comp=False)), ('C sem volume', dict(vol=False))):
        s, r = sC(m15, **kw); out += [(n, 'alvo 2,5R', m15, s, r, f15(1.5, 2.5, 0.)), (n, 'trailing 3 ATR', m15, s, r, f15(1.5, 0., 3.))]
    return out
def tarefa(z):
    at, p = z; de, ate, i = PER[p]; q = ARQ[at][i]
    if not q: return []
    a = m1(q, de, ate); dias = (a[-1, 0] - a[0, 0]) / 86400
    return [(at, p, n, e, c, dias, simular(a, b['prox'], s, r, C0[at] * c, SWAP if c else 0., *x, 10 ** 9)) for n, e, b, s, r, x in lista(a, at) for c in (0, 1, 2)]
if __name__ == '__main__':
    a = m1('BTCUSDT', '2023', '2024'); mut = 0                                         # futuro truncado
    X = lista(a, 'BTC'); Y = lista(a[:300001], 'BTC')
    for x, y in zip(X, Y): m = len(y[3]) - 1; mut += int((x[3][:m] != y[3][:m]).sum())
    print('sinais que mudam ao esconder o futuro:', mut)
    with Pool(3) as p: R = sum(p.map(tarefa, [(x, y) for x in ARQ for y in PER], chunksize=1), [])
    pickle.dump(R, open(os.environ['B'] + '/r7.pkl', 'wb')); print(f"{'':<42}" + ''.join(f'{p:^52}' for p in PER)); print(f"{'':<42}" + '  s/custo  normal(t)   2x    /dia acerto  PF         ' * 3)
    for k in dict.fromkeys((r[0], r[2], r[3]) for r in R):
        t = f'{k[0]} {k[1]} {k[2]}'; o = f'{t:<42}'
        for p in PER:
            v = {r[4]: r for r in R if (r[0], r[2], r[3], r[1]) == (*k, p)}
            if not v: o += ' ' * 52; continue
            x = v[1][6][:, 2]; g = x[x > 0].sum() / -x[x < 0].sum(); o += f"  {v[0][6][:, 2].mean():+.3f} {x.mean():+.3f}({tst(x)[2]:+5.1f}) {v[2][6][:, 2].mean():+.3f} {len(x) / v[1][5]:5.2f} {100 * (x > 0).mean():4.0f}% {g:.2f}    "
        print(o)
