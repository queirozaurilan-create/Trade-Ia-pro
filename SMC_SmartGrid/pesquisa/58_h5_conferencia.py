#!/usr/bin/env python3
"""T007/H5, conferencia depois do teste (nao muda o criterio): perdas fora do comum, escala dos dados e resultado sem custo nenhum. Uso: 58_h5_conferencia.py <pasta dos ativos novos>"""
import sys, importlib; sys.path.insert(0, 'pesquisa'); H = importlib.import_module('57_h5_mais_ativos'); from lab import *
from concurrent.futures import ProcessPoolExecutor as PP
P = sys.argv[1]
def f(at):
    E = H.ler(at, [P]); r = np.diff(np.log(E[:, 4])); i = np.flatnonzero(abs(r) > .3); sal = [(str(pd.Timestamp(E[k, 0], unit='s')), round(E[k, 4], 5), round(E[k + 1, 4], 5)) for k in i[:6]]
    G = E.copy(); G[:, 5] = 0
    for c, b in ((6, 1), (7, 2), (8, 3)): G[:, c] = G[:, b]
    L = [pd.DataFrame(H.roda(G, *v, 0 if k[0] == 'I' else 1, 0., 0., 0.), columns=['t', 'R', 'spread_R', 'pq', 'sai', 'stop']).assign(ativo=at, modulo=k) for k, v in H.modulos(G).items()] if at in H.FX else []
    return at, len(i), sal, L
if __name__ == '__main__':
    X = pd.read_pickle(P + '/h5.pkl'); e = X[X.spread == 'epoca']; n = e[e.ativo.isin(H.NOVOS)]; w = n.nsmallest(12, 'R')[['ativo', 'modulo', 't', 'sai', 'R', 'spread_R', 'pq', 'stop']].copy(); w['t'] = pd.to_datetime(w.t, unit='s'); w['sai'] = pd.to_datetime(w.sai, unit='s'); print(w.to_string())
    for sp in ('epoca', 'nov/26'):
        x = X[(X.spread == sp) & X.ativo.isin(H.NOVOS)]; print(sp, 'perda limitada a -1,5R:', H.linha(x.assign(R=x.R.clip(lower=-1.5)))); y = x[~x.ativo.isin(H.CR)]; print(sp, 'sem cripto, idem     :', H.linha(y.assign(R=y.R.clip(lower=-1.5))))
    with PP(4) as ex: Z = list(ex.map(f, H.NOVOS))
    [print(a, n_, s) for a, n_, s, _ in Z if n_]
    g = pd.concat([d for z in Z for d in z[3]]); print('MOEDAS SEM CUSTO NENHUM')
    for k in ('Impulso H1', 'Pontuacao H4'): q = g[g.modulo == k]; print(' ', k, H.linha(q)); print('   limitada a -1,5R', H.linha(q.assign(R=q.R.clip(lower=-1.5))))
