#!/usr/bin/env python3
"""T014, passo 4 do registro e diagnostico: sensibilidade das combinacoes que passaram e quadro da expansao (C1) no M30 e H1. O quadro da C1 e EXPLORATORIO: foi escolhido depois do resultado.
Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/68_t014_aprofunda.py"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('67_t014_triagem'); C, np, pd, S = M.C, M.np, M.pd, M.S; from concurrent.futures import ProcessPoolExecutor as PP
ALVO = [('BTCUSDm', 240, 'A0', 'tr'), ('BTCUSDm', 240, 'C0', 'tr'), ('ETHUSDm', 240, 'A0', '2R')] + [(a, mn, 'C1', s) for a in C.ATIVOS for mn in (30, 60) for s in ('2R', 'tr')]
def roda(z):
    at, p = z; t0, t1 = M.ts(M.PER[p][0]), M.ts(M.PER[p][1]); L = []; fd = 75300 if at[0] == 'X' else 86100
    for cst, f in (('hoje', 1.), ('epoca', 1.), ('epoca', 1.25), ('epoca', 1.5), ('epoca', 2.)):
        E = C.carrega(at, p, C.HOJE[at] if cst == 'hoje' else None)
        if f != 1: s = E[:, 6] - E[:, 1]; E = E.copy(); E[:, 6] += (f - 1) * s; E[:, 7] += (f - 1) * E[:, 5]; E[:, 8] += (f - 1) * E[:, 5]; E[:, 5] *= f
        hr = E[:, 0] % 86400; dia = E[:, 0] // 86400; fl = np.where((hr >= fd) | (np.r_[dia[0], dia[:-1]] != dia), 2, 0).astype(np.int64); nada = np.zeros(len(E), np.int64)
        for a, mn, rg, sa in ALVO:
            if a != at: continue
            b = C.velas(E, mn); X, _ = M.regras(b); fe = b['t'] + mn * 60; s = np.where((b['t'] >= t0) & (fe < t1) & ((mn >= 60) | (fe % 86400 < fd - 3600)), X[rg], 0); q = 2 * b['atr']; J = b['J']; e0 = np.where(J < len(E), E[np.minimum(J, len(E) - 1), 1], np.nan)
            R, x = C.opera(E, J, s, q, np.zeros(len(s)), 2. if sa == '2R' else 0., 0., 0. if sa == '2R' else 1.5, 0., fl if mn < 60 else nada, 0., 1440 if mn < 60 else 7200); R = R - 2 * M.SL * f * e0 / q; u = C.fila(J, x, R, s != 0, 1e9, np.zeros(len(s)))
            L.append(pd.DataFrame(dict(t=E[J[u], 0], x=E[x[u], 0], R=R[u], lado=s[u], q=q[u] + 2 * M.SL * e0[u])).assign(ativo=a, tf=mn, regra=rg, saida=sa, p=p, custo=cst + (f' x{f}' if f != 1 else '')))
    return pd.concat(L)
def resumo(y):
    rg = np.random.default_rng(1); w = y.groupby((y.t // 86400 + 3) // 7).R.agg(['sum', 'size']).values; q = rg.integers(0, len(w), (3000, len(w))); m = w[q].sum(1); m = m[:, 0] / m[:, 1]; c = np.cumsum(y.sort_values('x').R.values); return pd.Series(dict(n=len(y), R=y.R.mean(), ic0=np.quantile(m, .025), ic1=np.quantile(m, .975), PF=y.R[y.R > 0].sum() / -y.R[y.R < 0].sum(), queda_R=(np.maximum.accumulate(np.r_[0, c]) - np.r_[0, c]).max()))
if __name__ == '__main__':
    with PP(2) as ex: Y = pd.concat(list(ex.map(roda, [(a, p) for a in C.ATIVOS for p in 'vm'])), ignore_index=True)
    Y.to_pickle(os.environ['B'] + '/t14b.pkl'); pd.set_option('display.width', 250); pd.set_option('display.max_rows', 300); K = ['regra', 'ativo', 'tf', 'saida']; Y['ano'] = pd.to_datetime(Y.t, unit='s').dt.year
    print('Spread da epoca e de hoje, com intervalo por blocos semanais\n' + Y[Y.custo.isin(['epoca', 'hoje'])].groupby(K + ['p', 'custo'])[['t', 'x', 'R']].apply(resumo).round(3).to_string())
    print('\n2023-nov/26, custo aumentado: media em R\n' + Y[(Y.p == 'm') & (Y.custo != 'hoje')].pivot_table(index=K, columns='custo', values='R').round(3).to_string()); print('\nPor ano, spread da epoca\n' + Y[Y.custo == 'epoca'].pivot_table(index=K, columns='ano', values='R').round(3).to_string())
    c = Y[(Y.regra == 'C1')]; print('\nC1 nos tres ativos juntos (EXPLORATORIO)\n' + c[c.custo.isin(['epoca', 'hoje'])].groupby(['tf', 'saida', 'p', 'custo'])[['t', 'x', 'R']].apply(resumo).round(3).to_string())
