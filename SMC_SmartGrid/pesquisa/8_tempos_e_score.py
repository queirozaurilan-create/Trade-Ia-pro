#!/usr/bin/env python3
"""Impulso em tempos intermediarios (BTC e ETH) e teste da pontuacao de qualidade do 2o parecer."""
import sys, importlib; sys.path.insert(0, 'pesquisa')
from lab import *; I = importlib.import_module('7_intradiario'); from multiprocessing import Pool
def imp(a, mn, ema_on=False):
    b = I.prep(barras(a, mn)); k = b['c'] - b['o']; s = np.where(abs(k) > 1.2 * b['atr'], np.sign(k), 0)
    if ema_on: g = barras(a, mn * 4); s = np.where(s == I.maior(b, g, np.sign(g['c'] - ema(g['c'], 50))), s, 0)
    s[:250] = 0; return b, s.astype(np.int64)
def tf(z):
    at, p = z; de, ate, i = I.PER[p]; a = m1(I.ARQ[at][i], de, ate); d = (a[-1, 0] - a[0, 0]) / 86400; o = {}
    for mn in (15, 30, 60, 120, 240):
        for e in (False, True):
            b, s = imp(a, mn, e)
            for c in (1, 2): r = simular(a, b['prox'], s, b['atr'], I.C0[at] * c, SWAP, 2., 0., 0., 1e-9, 3., 0., 10 ** 9); o[mn, e, c] = (r[:, 2], len(r) / d)
    return at, p, o
if __name__ == '__main__':
    J = [(x, y) for x in ('BTC', 'ETH') for y in I.PER]
    with Pool(3) as p: R = p.map(tf, J, chunksize=1)
    print('IMPULSO, stop 2 ATR e trailing 3 ATR: media R (t) | custo 2x | operacoes por dia')
    for mn in (15, 30, 60, 120, 240):
        for e in (False, True): print(f"{mn:4d} min {'com' if e else 'sem'} EMA maior ", *[f"{at} {p}: {o[mn, e, 1][0].mean():+.2f}({tst(o[mn, e, 1][0])[2]:+.1f}) {o[mn, e, 2][0].mean():+.2f} {o[mn, e, 1][1]:.2f}/d |" for at, p, o in R])
    print('\nPONTUACAO DE QUALIDADE sobre o impulso M15 (pesos iguais; terco superior x inferior, custo normal)')
    for at in ('BTC', 'ETH'):
        for p in I.PER:
            de, ate, i = I.PER[p]; a = m1(I.ARQ[at][i], de, ate); b = I.prep(barras(a, 15)); h = I.prep(barras(a, 60)); s, r = I.sA(b, h, ema_on=False, corpo=False)
            tr = simular(a, b['prox'], s, r, I.C0[at], SWAP, 1.5, 2., 0., 0., 0., 0., 10 ** 9); k = np.searchsorted(b['t'] + 900, tr[:, 0], side='right') - 1; d = tr[:, 1]
            X = dict(alinhamento=(I.maior(b, h, (h['c'] - ema(h['c'], 50)) / h['atr'])[k]) * d, forca=I.maior(b, h, h['adx'])[k], impulso=(abs(b['c'] - b['o']) / r.clip(1e-9))[k], eficiencia=(abs(b['c'] - b['o']) / (b['h'] - b['l']).clip(1e-9))[k],
                     volume=(b['v'] / S(b['v']).shift(1).rolling(20).median().clip(lower=1e-9).values)[k], volatilidade=(b['atr'] / S(b['atr']).rolling(200).median().values)[k], custo_stop=(b['atr'] / b['c'])[k])
            D = pd.DataFrame(X).rank(pct=True); sc = D.mean(axis=1).values; R2 = tr[:, 2]; q = np.nanquantile(sc, [1 / 3, 2 / 3])
            print(at, p, 'correl %.3f' % np.corrcoef(np.nan_to_num(sc, nan=.5), R2)[0, 1], 'inferior %+.3f superior %+.3f' % (R2[sc <= q[0]].mean(), R2[sc >= q[1]].mean()), '|', ' '.join(f'{n} {np.corrcoef(D[n].fillna(.5), R2)[0, 1]:+.3f}' for n in X))
