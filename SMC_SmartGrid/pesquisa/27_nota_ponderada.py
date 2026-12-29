#!/usr/bin/env python3
"""5o parecer: pesos estatisticos no lugar dos pesos fixos. Regressao linear reajustada a cada trimestre so com o passado (2024 em diante e sempre teste).
Variantes: pesos iguais para os 3 ativos ou proprios de cada um; compra e venda juntas ou modelos separados. Uso: 27_nota_ponderada.py MINUTOS"""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); G = importlib.import_module('25_diagnostico_g'); Q = importlib.import_module('26_qualidade_sinal'); from lab import *
M, B = G.M, os.environ['B']; mn = int(sys.argv[1]); HB = 12; DD = {}
for at in M.TODOS[:3]:
    E, a, b, p, al, J, h, (LO, HI), sp = G.dados(at, mn); A = b['atr']; n = len(p); X = np.delete(Q.partes(b), 6, 1).astype(float); mid = (E[:, 1] + E[:, 6]) / 2; ok = (J < len(E)) & (A > 0) & (np.arange(n) > 300); m0 = np.where(J < len(E), mid[np.minimum(J, len(E) - 1)], np.nan); y = np.clip((np.r_[m0[HB:], np.full(HB, np.nan)] - m0) / A, -10, 10)
    DD[at] = dict(E=E, J=J, A=A, X=X, X2=np.column_stack([np.maximum(X, 0), np.minimum(X, 0)]), y=y, ok=ok, t=b['t'], sp=sp / A, nivel=(LO, HI), c=b['c'], h=b['h'], l=b['l'])
tri = [pd.Timestamp(x).timestamp() for x in pd.date_range('2024-01-01', '2027-01-01', freq='QS')]; PR = {}
def aj(ds, k, te):
    xs = [(D[k][w], D['y'][w]) for D in ds for w in [D['ok'] & np.isfinite(D['y']) & (D['t'] < te - mn * 60 * (HB + 1))]]; x = np.vstack([q[0] for q in xs]); x = np.column_stack([x, np.ones(len(x))]) if k == 'X2' else x; y = np.concatenate([q[1] for q in xs]); return np.linalg.solve(x.T @ x + 50 * np.eye(x.shape[1]), x.T @ y)
for var, k, por in (('pesos comuns', 'X', 0), ('pesos por ativo', 'X', 1), ('compra e venda separadas, por ativo', 'X2', 1)):
    for at, D in DD.items(): PR[var, at] = np.zeros((len(tri) - 1, 2), object)
    for q in range(len(tri) - 1):
        com = None if por else aj(DD.values(), k, tri[q])
        for at, D in DD.items():
            w = aj([D], k, tri[q]) if por else com; x = np.column_stack([D[k], np.ones(len(D['t']))]) if k == 'X2' else D[k]; f = x @ w; tr = D['ok'] & (D['t'] < tri[q]); te = D['ok'] & (D['t'] >= tri[q]) & (D['t'] < tri[q + 1]); PR[var, at][q] = (f, (tr, te))
res = {}
for var in dict.fromkeys(k[0] for k in PR):
    for regra in ('3/dia', '6/dia', '12/dia', 'previsao > spread', 'previsao > 2x spread'):
        for nst, nal in (('original', 'TP2'), (1., 1.), (2., 1.), (2., 1.5), (2., 3.), (3., 1.), (3., 2.)):
            o = np.zeros((2, 2, 7)); corr = []
            for at, D in DD.items():
                n = len(D['t']); s = np.zeros(n, np.int64)
                for f, (tr, te) in PR[var, at]:
                    if '/dia' in regra: lim = np.quantile(abs(f[tr]), max(0, 1 - int(regra.split('/')[0]) * tr.sum() ** 0 * (D['t'][tr][-1] - D['t'][tr][0]) / 86400 / tr.sum())); g = abs(f) >= lim
                    else: g = abs(f) > (2 if '2x' in regra else 1) * D['sp']
                    s[te & g] = np.sign(f[te & g])
                A = D['A']; sem = np.full(n, np.nan); nv = np.where(s > 0, D['nivel'][0] - .2 * A, D['nivel'][1] + .2 * A); q0 = np.column_stack([np.clip((D['c'] - nv) * s, .5 * A, A) if nst == 'original' else nst * A, sem]); H, L = desl(mx(D['h'], 50)), desl(mn_(D['l'], 50)); o += G.sim(D['E'], D['J'], D['J'], s, A, q0, int(nal == 'TP2'), 0. if nal == 'TP2' else nal, np.where(s > 0, H + A, L - A), sem, SWAP, M.CORTE)
            res[var, regra, nst, nal] = o
cor = {(var, at): np.corrcoef(np.concatenate([f[te] for f, (tr, te) in PR[var, at]]), np.concatenate([D['y'][te] for f, (tr, te) in PR[var, at]]).__array__() if False else np.nan_to_num(np.concatenate([D['y'][te] for f, (tr, te) in PR[var, at]])))[0, 1] for (var, at) in PR for D in [DD[at]]}
pickle.dump((res, cor), open(f'{B}/g27_{mn}.pkl', 'wb')); print(mn, {k: round(v, 4) for k, v in cor.items()}, flush=True)
