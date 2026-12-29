#!/usr/bin/env python3
"""M001 (Meta AI), itens 2 e 3. (a) SMC: movimento a favor do sinal depois de 8 e 24 velas, em ATR, sem custo e sem saida; o sinal contrario e exatamente o oposto do numero. t por semana.
(b) V1.30: custo de hoje x1, x1,5 e x2 (spread e deslize) e retirada das melhores operacoes."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('38_conferencias'); C, np, pd = K.C, K.np, K.pd; from concurrent.futures import ProcessPoolExecutor as PP
SMC = ['BOS', 'CHoCH', 'FVG', 'Order Block', 'Varredura de liquidez', 'SMC completo (varredura + deslocamento)']; BASE = dict(C.HOJE)
def sm(z):
    at, p = z; E = C.carrega(at, p, C.HOJE[at]); o = []
    for mn in (15, 60, 240):
        b = C.velas(E, mn); X = C.sinais(b)[0]; c, A = b['c'], b['atr']; t = np.arange(len(c)) * mn * 60 // 604800
        for f in SMC:
            i = np.flatnonzero(X[f] != 0)
            for h in (8, 24): j = i[(i + h < len(c)) & (A[i] > 0)]; o += [(mn, f, h, p, at + str(w), v) for w, v in zip(t[j], X[f][j] * (c[j + h] - c[j]) / A[j])]
    return pd.DataFrame(o, columns=['mn', 'f', 'h', 'p', 'w', 'v'])
def cu(z):
    at, p, m = z; C.HOJE[at] = BASE[at] * m; _, o = K.v130((at, p, 'hoje')); C.HOJE[at] = BASE[at]; E = None
    return [(k, p, m, x[x[:, 1] > -20][:, 1]) for k, x in o.items()]
if __name__ == '__main__':
    with PP(4) as ex:
        a = ex.map(sm, [(a, p) for a in C.ATIVOS for p in 'mv']); q = list(ex.map(cu, [(a, p, m) for a in C.ATIVOS for p in 'mv' for m in (1, 1.5, 2)])); D = pd.concat(a)
    def f(g): s = g.groupby('w').v.sum(); return pd.Series(dict(n=len(g), media=g.v.mean(), t=s.sum() / np.sqrt((s ** 2).sum())))
    r = D.groupby(['mn', 'f', 'h', 'p'])[['w', 'v']].apply(f).unstack('p'); print(r.round(3).to_string()); print()
    for mod in ('Pontuacao H4', 'Impulso H1'):
        for p, nome in (('m', '2023-26'), ('v', '2018-22')):
            for m in (1, 1.5, 2):
                x = np.sort(np.concatenate([l[3] for y in q for l in y if l[0] == mod and l[1] == p and l[2] == m])); n = len(x); print(f'{mod} {nome} spread x{m}: n {n}, media {x.mean():+.3f}R | sem as 1% melhores {x[:n - n // 100].mean():+.3f} | sem as 5% melhores {x[:n - n // 20].mean():+.3f} | sem 5% melhores e 5% piores {x[n // 20:n - n // 20].mean():+.3f}')
