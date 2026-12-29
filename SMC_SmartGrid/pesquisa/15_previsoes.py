#!/usr/bin/env python3
"""Gera previsoes fora da amostra do modelo (so dados que o MT5 da Exness tem) e guarda por vela. Uso: 15_previsoes.py NOME ATIVOS mn stop alvo maxmin passo_meses janela_meses"""
import sys, os, glob, importlib, pickle, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; T = importlib.import_module('10_fluxo_e_modelo'); X13 = importlib.import_module('13_reteste_exness')
def ex(s): x = np.vstack([np.load(f) for f in sorted(glob.glob(os.environ['B'] + f'/ex/m/{s}_*.npy'))]); return x[np.argsort(x[:, 0], kind='stable')]
def monta(E, mn, st):
    a = X13.m1ex(E); b = T.velas(a, mn); fim = b['t'] + mn * 60; J = np.searchsorted(E[:, 0], fim); p = J < len(E); p[p] = E[J[p], 0] - fim[p] <= 120; J = np.where(p, J, len(E)); dist = st * b['atr']; cv = np.full(len(J), np.nan); ok = (J > 0) & (J < len(E)); cv[ok] = E[J[ok] - 1, 5] / dist[ok]
    return a, b, J, dist, cv
def main(nome, ativos, mn, st, tp, hold, passo, janela):
    import lightgbm as lgb
    hp = dict(objective='l2', learning_rate=.03, num_leaves=31, min_data_in_leaf=1500, feature_fraction=.6, bagging_fraction=.6, bagging_freq=1, lambda_l2=10, max_bin=63, num_threads=1, verbose=-1, seed=1); D = []; ref = None
    for n, s in enumerate(ativos):
        E = ex(s); a, b, J, dist, cv = monta(E, mn, st); _, X = T.feats(a, mn, ref)
        if n == 0: ref = ({k: X[k] for k in ('r1', 'r3', 'r12', 'r48', 'f1', 'f6', 'f48', 'e50')}, b['t']); _, X = T.feats(a, mn, ref)
        X['ativo'] = np.full(len(J), float(n)); L = [X13.rot(E, J, dist, x, tp / st, hold) for x in (1., -1.)]; D.append(dict(s=s, t=b['t'], J=J, dist=dist, cv=cv, M=np.column_stack(list(X.values())).astype(np.float32), L=L, G=[l[0] + l[1] for l in L], P=np.full((2, len(J)), np.nan), lim={}, E=E))
    c = pd.date_range('2024-01-01', '2026-12-01', freq=f'{passo}MS'); c = [x.timestamp() for x in c]; c = c if c[-1] >= pd.Timestamp('2026-12-01').timestamp() else c + [pd.Timestamp('2026-12-01').timestamp()]; metas = (30, 15, 10, 5, 2, 1); LIM = []
    ok = [np.isfinite(d['G'][0]) & np.isfinite(d['G'][1]) & np.isfinite(d['cv']) for d in D]; emb = hold * 60 + 3600
    for i0, i1 in zip(c[:-1], c[1:]):
        val = i0 - 86400 * 90; ps = []
        I = [np.flatnonzero(o & (d['t'] >= i0 - 86400 * 30.4 * janela) & (d['t'] < val - emb)) for d, o in zip(D, ok)]; V = [np.flatnonzero(o & (d['t'] >= val) & (d['t'] < i0 - emb)) for d, o in zip(D, ok)]
        for s in (0, 1):
            m = lgb.train(hp, lgb.Dataset(np.vstack([d['M'][i] for d, i in zip(D, I)]), np.concatenate([d['G'][s][i] for d, i in zip(D, I)])), 150); ps.append([m.predict(d['M'][v]) - d['cv'][v] for d, v in zip(D, V)])
            for d in D: q = np.flatnonzero((d['t'] >= i0) & (d['t'] < i1)); d['P'][s, q] = m.predict(d['M'][q]) - d['cv'][q]
        def n_op(lim):
            n = 0
            for z, (d, v) in enumerate(zip(D, V)):
                a, b_ = ps[0][z], ps[1][z]; livre = -1
                for k in np.flatnonzero(np.fmax(a, b_) >= lim):
                    i = v[k]
                    if d['J'][i] < livre: continue
                    n += 1; livre = d['L'][int(b_[k] > a[k])][2][i] + 1
            return n
        todos = np.sort(np.concatenate([np.fmax(a, b_) for a, b_ in zip(*ps)]))[::-1]; lm = {}
        for q in metas:
            lo, hi = 0, len(todos) - 1
            for _ in range(13): md = (lo + hi) // 2; lo, hi = (md, hi) if n_op(todos[md]) < q * (90 - emb / 86400) else (lo, md)
            lm[q] = todos[hi]
        LIM.append((i0, i1, lm))
    for d in D: d.pop('M')
    pickle.dump(dict(D=D, LIM=LIM, par=(mn, st, tp, hold)), open(os.environ['B'] + f'/p_{nome}.pkl', 'wb')); tr = operacoes(D, LIM, metas)
    print(f'\n{nome} {",".join(ativos)} M{mn} stop {st} alvo {tp} passo {passo}m janela {janela}m'); [print(f'  meta {q:2d}', X13.linha(tr[q]), '|', ' '.join('%s %+.3f' % (d['s'], tr[q][tr[q][:, 4] == z, 1].mean()) for z, d in enumerate(D))) for q in metas]
def operacoes(D, LIM, metas):
    """colunas: t, R liquido, spread R, preco/dist, ativo, dist, t saida, lado, indice da vela"""
    R = {q: [] for q in metas}
    for q in metas:
        for z, d in enumerate(D):
            lim = np.full(len(d['t']), np.inf)
            for i0, i1, lm in LIM: lim[(d['t'] >= i0) & (d['t'] < i1)] = lm[q]
            p = np.fmax(d['P'][0], d['P'][1]); livre = -1; E = d['E']
            for i in np.flatnonzero(np.nan_to_num(p, nan=-9) >= lim):
                s = int(d['P'][1][i] > d['P'][0][i]); r, c, f = d['L'][s]
                if d['J'][i] < livre or not np.isfinite(r[i]): continue
                R[q].append((E[d['J'][i], 0], r[i], c[i], E[d['J'][i], 1] / d['dist'][i], z, d['dist'][i], E[f[i], 0], 1 - 2 * s, i)); livre = f[i] + 1
        R[q] = np.array(sorted(R[q]))
    return R
if __name__ == '__main__': a = sys.argv; main(a[1], a[2].split(','), *map(int, a[3:9]))
