"""Regua da T027: executor do motor 87 em preco sem tendencia (negativo) e com vantagem plantada de +0,10R (positivo). python 89_smc_regua.py"""
import sys, importlib, numpy as np; from multiprocessing import Pool; from numba import njit; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('87_smc_motor')
@njit(cache=True)
def episodio(g, lim, st, tp, K, plantar, w, mx):
    """velas de 1 minuto no sentido da compra; preenchimento e barreiras aqui so servem para plantar a vantagem"""
    v = np.empty((mx, 4)); s = 1 / np.sqrt(K); x = 0.; on = False; m = 0
    forca = np.random.random() < w and plantar; sm = 0; sk = 0; sx = 0.; so = sh = sl = 0.
    k0 = 0; o = h = l = 0.
    while m < mx:
        if k0 == 0: o = h = l = x
        k = k0; k0 = 0; volta = False
        while k < K:
            x += np.random.standard_normal() * s; h = max(h, x); l = min(l, x); k += 1
            if not on and x <= lim - .01 and m < 60: on = True; sm, sk, sx, so, sh, sl = m, k, x, o, h, l
            elif on and plantar and x <= st:
                if forca: volta = True; break
                plantar = False
            elif on and plantar and x > tp: plantar = False
        if volta: m, k0, x, o, h, l = sm, sk, sx, so, sh, sl; continue
        v[m] = (o, h, l, x); m += 1
        if (not on and m >= 61) or (on and (x <= st - 1 or x >= tp + 1) and m > sm + 1): break
    return v[:m]
@njit(cache=True)
def semente(s): np.random.seed(s)
def serie(a):
    s, K, pos = a; rg = np.random.default_rng(s); semente(s * 7 + 1); R = []
    for _ in range(4000):
        g = rg.choice([1, -1]); dl, ds, rr = rg.uniform(1, 8), rg.uniform(3, 10), rg.uniform(1.5, 4); L, st, tp = -dl, -dl - ds, -dl + rr * ds
        v = episodio(g, L, st, tp, K, pos, .1 / rr, 5000)
        if g < 0: v = np.c_[-v[:, 0], -v[:, 2], -v[:, 1], -v[:, 3]]
        r = M.executa(60. * np.arange(len(v)), *(np.ascontiguousarray(c) for c in v.T), np.zeros(len(v)), np.array([g]), np.array([0.]), np.array([L * g]), np.array([st * g]), np.array([tp * g]), 3600., .01, 0., False, False)[0]
        if r[0] >= 0: R.append(r[2])
    return np.mean(R), len(R)
if __name__ == '__main__':
    ic = lambda x: (x.mean(), x.mean() - 2.023 * x.std(ddof=1) / len(x) ** .5, x.mean() + 2.023 * x.std(ddof=1) / len(x) ** .5); tudo = True
    with Pool(4) as p:
        for K in (960, 1920):
            n, q = (np.array([r[0] for r in p.imap(serie, [(s, K, pos) for s in range(5, 45)])]) for pos in (False, True)); a, b = ic(n), ic(q - n); A = a[1] >= -.04 and a[2] <= .02; C = b[1] <= .12 and b[2] >= .08 and b[2] - b[1] < .04; tudo &= A and C
            print(f'K={K}: negativo {a[0]:+.4f}R ({a[1]:+.4f} a {a[2]:+.4f}) {"passa" if A else "FALHA"} | positivo menos negativo {b[0]:+.4f}R ({b[1]:+.4f} a {b[2]:+.4f}) {"passa" if C else "FALHA"}', flush=True)
    print('REGUA', 'PASSOU' if tudo else 'FALHOU')
