#!/usr/bin/env python3
"""V1.40: os mesmos 21 modulos em H4, contexto D1. Escolha pela media das 18 saidas em 2023-26, prova em 2018-22 (que ja foi aberto para outros modulos: vale menos que a prova dos 35 finalistas)."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd; from concurrent.futures import ProcessPoolExecutor as PP
C.MAXMIN = 1440 * 20
def f(z):
    at, p = z; E = C.carrega(at, p, C.HOJE[at]); b, g = C.velas(E, 240), C.velas(E, 1440); X, x = C.sinais(b); D = C.maior(b, g, C.contexto(g)['media']); fl = [np.zeros(len(E), np.int8), Q.saida_por_minuto(E, b, x, 0), Q.saida_por_minuto(E, b, x, 1)]; o = []
    for fam, s in X.items():
        P = Q.prepara(E, b, s, b['atr'], Q.estrut(b, s), np.where(s > 0, C.mx(b['h'], 50), C.mi(b['l'], 50))); i, d, J = P[:3]
        for c, m in (('-', np.ones(len(i), bool)), ('D1', D[i] == d)):
            for nm in C.SAIDAS: R, X_, fr = Q.roda(E, P, fl, nm); k = C.fila(J, X_, R, m, 9., fr); o += [(at, p, fam, c, nm, t, r) for t, r in zip(E[J[k], 0], R[k])]
    return pd.DataFrame(o, columns=['at', 'p', 'fam', 'ctx', 'saida', 't', 'R'])
if __name__ == '__main__':
    with PP(3) as ex: D = pd.concat(ex.map(f, [(a, p) for a in C.ATIVOS for p in 'mv']))
    D['w'] = D.t // 604800; r = []
    for (fam, c), g in D.groupby(['fam', 'ctx']):
        l = [f'{fam} | {c}']
        for p in 'mv': h = g[g.p == p]; s = h.groupby('w').R.sum(); n = 204 if p == 'm' else 261; l += [len(h) / 18, h.R.mean(), s.sum() / n / np.sqrt(((s ** 2).sum() - s.sum() ** 2 / n) / (n - 1)) * n ** .5]
        r.append(l)
    r = pd.DataFrame(r, columns=['modulo', 'n 23-26', 'R 23-26', 't 23-26', 'n 18-22', 'R 18-22', 't 18-22']).sort_values('t 23-26', ascending=False); print(r.round(3).to_string(index=False)); print('correlacao entre periodos', round(r['R 23-26'].corr(r['R 18-22']), 2))
