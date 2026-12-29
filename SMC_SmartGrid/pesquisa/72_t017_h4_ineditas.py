#!/usr/bin/env python3
"""T017: as tres regras de H4 da T014, sem mudanca, nas oito moedas da T016. Registro em colaboracao/tarefas/T017_h4_em_moedas_ineditas.md.
Uso, dentro de SMC_SmartGrid, depois de 71 baixa: B=<pasta> python pesquisa/72_t017_h4_ineditas.py"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); G = importlib.import_module('71_t016_c1_ineditas'); M, C, np, pd, P, MESES, MOEDAS, PP = G.M, G.C, G.np, G.pd, G.P, G.MESES, G.MOEDAS, G.PP
def roda(c):
    X = np.vstack([np.load(f'{P}/{c}_{m}.npy') for m in MESES if os.path.exists(f'{P}/{c}_{m}.npy')]); L = []; rg = np.random.default_rng(list(MOEDAS).index(c) + 16)
    for cst, s in (('zero', 1e-9), ('hoje', 4.5e-4), ('dobro', 9e-4)):
        E = np.column_stack([X[:, 0], X[:, 1:5], X[:, 1] * s, X[:, 1] + X[:, 1] * s, X[:, 2] + X[:, 1] * s, X[:, 3] + X[:, 1] * s, X[:, 5]]); dia = E[:, 0] // 86400; fl = np.where((E[:, 0] % 86400 >= 86100) | (np.r_[dia[0], dia[:-1]] != dia), 2, 0).astype(np.int64)
        for mn in (240,):
            b = C.velas(E, mn); r, _ = M.regras(b); fe = b['t'] + mn * 60; ok = np.arange(len(fe)) > 300; q = 2 * b['atr']; J = b['J']; e0 = np.where(J < len(E), E[np.minimum(J, len(E) - 1), 1], np.nan)
            for regra, sa in (('A0', 'tr'), ('C0', 'tr'), ('A0', '2R')):
                s0 = np.where(ok, r[regra], 0)
                for nome, sg in (('real', s0), ('sorteio', np.where(s0 != 0, rg.choice([-1, 1], len(s0)), 0))):
                    R, x = C.opera(E, J, sg, q, np.zeros(len(sg)), 0. if sa == 'tr' else 2., 0., 1.5 if sa == 'tr' else 0., 0., fl if mn < 60 else np.zeros(len(E), np.int64), 0., 1440 if mn < 60 else 7200); R = R - 2 * M.SL * e0 / q; u = C.fila(J, x, R, sg != 0, 1e9, np.zeros(len(sg)))
                    L.append(pd.DataFrame(dict(t=E[J[u], 0], R=R[u], dias=(E[x[u], 0] - E[J[u], 0]) / 86400)).assign(moeda=c, regra=regra, saida=sa, custo=cst, tipo=nome))
    return pd.concat(L)
def bloco(y, n=6000):
    w = y.groupby((y.t // 86400 + 3) // 7).R.agg(['sum', 'size']).values; q = np.random.default_rng(1).integers(0, len(w), (n, len(w))); m = w[q].sum(1); m = m[:, 0] / m[:, 1]
    return pd.Series(dict(n=len(y), R=y.R.mean(), ic0=np.quantile(m, .025), ic1=np.quantile(m, .975), b0=np.quantile(m, .025 / 3), PF=y.R[y.R > 0].sum() / -y.R[y.R < 0].sum(), dias=y.dias.mean(), moedas_pos=(y.groupby('moeda').R.mean() > 0).sum()))
if __name__ == '__main__':
    with PP(3) as ex: Y = pd.concat(list(ex.map(roda, MOEDAS)), ignore_index=True)
    Y['p'] = np.where(Y.t >= M.ts('2023-01-01'), '2023-nov/26', '2020-22'); Y['ano'] = pd.to_datetime(Y.t, unit='s').dt.year; T = Y.groupby(['regra', 'saida', 'p', 'tipo', 'custo'])[['t', 'R', 'dias', 'moeda']].apply(bloco).round(3); pd.set_option('display.width', 220); pd.set_option('display.max_rows', 200)
    print(T.to_string()); T.to_csv('../colaboracao/resultados/T017_tabela.csv'); a = Y[(Y.custo == 'hoje') & (Y.tipo == 'real')]; print('\nPor moeda e ano\n' + a.pivot_table(index=['regra', 'saida', 'moeda'], columns='ano', values='R', margins=True).round(3).to_string())
    for r, s in (('A0', 'tr'), ('C0', 'tr'), ('A0', '2R')): z = T.loc[(r, s, '2023-nov/26', 'real', 'hoje')]; c = [bool(z.R > .05), bool(z.ic0 > 0), bool(z.moedas_pos >= 6)]; print(r, s, c, 'PASSOU' if all(c) else 'NAO PASSOU', '| Bonferroni', bool(z.b0 > 0))
