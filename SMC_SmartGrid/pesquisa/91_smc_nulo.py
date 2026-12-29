"""T028, diagnostico (fora do criterio): as mesmas 24 regras, sem custo, em precos reais com cada minuto virado ao acaso. Mostra quanto a regra pessimista do minuto tira por combinacao.
B=<dados> python 91_smc_nulo.py SEMENTES"""
import sys, importlib, numpy as np; from multiprocessing import Pool; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('87_smc_motor')
def um(a):
    at, per, s = a; d = M.carrega(at, per).copy(); g = np.random.default_rng(s); o, h, l, c = np.log(d[:, 1:5].T); r = c - o; k = g.random(len(d)) < .5; up, dn = np.where(k, h - o, o - l), np.where(k, o - l, h - o); r = np.where(k, r, -r); C = o[0] + np.cumsum(r) - np.cumsum(r * r) / 2; O = np.r_[o[0], C[:-1]]
    d[:, 1] = np.exp(O); d[:, 4] = np.exp(C); d[:, 2] = np.maximum(np.exp(O + up), np.maximum(d[:, 1], d[:, 4])); d[:, 3] = np.minimum(np.exp(O - dn), np.minimum(d[:, 1], d[:, 4])); out = {}
    for T in M.MAPA:
        for z in range(3):
            for al in range(2): x, _ = M.sinais(d, T, z, al, M.TICK[at]); x = x[np.abs(x[:, 2] - x[:, 3]) > M.TICK[at] / 2]; R = M.roda(d, x, T, M.TICK[at], custo=False); f = M.fila(d, x, R); q = R[f]; q = q[q[:, 0] >= 0, 2]; out[T, z, al] = (len(q), q.sum(), (q * q).sum())
    return out
if __name__ == '__main__':
    with Pool(4) as p: L = p.map(um, [(a, q, s) for s in range(1, int(sys.argv[1]) + 1) for a in M.TICK for q in 'vm'], chunksize=1)
    for k in L[0]: n, s, s2 = np.sum([o[k] for o in L], 0); m = s / n; e = (s2 / n - m * m) ** .5 / n ** .5; print(f'M{k[0]:<2} {M.ZONAS[k[1]]} {M.ALVOS[k[2]]:4} nulo sem custo {m:+.3f}R (+-{1.96 * e:.3f}, n={int(n)})')
