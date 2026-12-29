#!/usr/bin/env python3
"""Reteste com bid/ask reais da Exness (BTCUSDm, ETHUSDm, 2023 a nov/2026). Uso: 13_reteste_exness.py regras | modelo <A|B> <minutos> <stop> <alvo> <maxmin>
Compra entra no ask e sai no bid; venda entra no bid e sai no ask. Stop sempre antes do alvo no mesmo minuto."""
import sys, os, glob, importlib, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; T = importlib.import_module('10_fluxo_e_modelo'); I = importlib.import_module('7_intradiario'); T8 = importlib.import_module('8_tempos_e_score')
SY = {'BTC': 'BTCUSDm', 'ETH': 'ETHUSDm'}
def ex(at): x = np.vstack([np.load(f) for f in sorted(glob.glob(os.environ['B'] + f'/ex/m/{SY[at]}_*.npy'))]); return x[np.argsort(x[:, 0], kind='stable')]
@njit(cache=True)
def um(E, j, d, dist, tp, tr, mx_, sw):
    """Uma operacao. tp e tr em preco (0 = desligado). Devolve R liquido, spread em R, indice de saida."""
    N = len(E); e = E[j, 6] if d > 0 else E[j, 1]; sl = e - d * dist; al = e + d * tp; k = j; pico = 0.
    while True:
        if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
        else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
        if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 else sl; break
        if tp > 0 and (fav - al) * d >= 0: px = al; break
        pico = max(pico, (fav - e) * d)
        if tr > 0: sl = max(sl * d, (e + d * pico) * d - tr) * d
        k += 1
        if k >= N: k = N - 1; px = E[k, 4]; break
        if k - j >= mx_: px = E[k, 1] if d > 0 else E[k, 6]; break
    return (px - e) * d / dist - sw * (E[k, 0] - E[j, 0]) / 86400 * e / dist, E[j, 5] / dist, k
@njit(cache=True)
def seq(E, J, s, dist, tp, tr, mx_, sw):
    o = []; livre = -1
    for i in range(len(s)):
        j = J[i]
        if s[i] == 0 or j >= len(E) or j < livre or not dist[i] > 0: continue
        r, c, k = um(E, j, float(s[i]), dist[i], tp * dist[i], tr * dist[i], mx_, sw); o.append((E[j, 0], r, c, E[j, 1] / dist[i])); livre = k + 1
    return np.array(o) if len(o) else np.zeros((0, 4))
def m1ex(E): return np.column_stack([E[:, 0], E[:, 1], E[:, 2], E[:, 3], E[:, 4], E[:, 9], E[:, 9], E[:, 9] / 2])
def linha(o):
    if len(o) < 5: return 'poucas'
    x = o[:, 1]; an = pd.to_datetime(o[:, 0], unit='s').year; d = (o[-1, 0] - o[0, 0]) / 86400
    return f'{len(x) / d:5.2f}/d acerto {100 * (x > 0).mean():.0f}% liquido {x.mean():+.3f}R (t {tst(x)[2]:+.1f}) spread {o[:, 2].mean():.3f}R +0,01% slip {(x - 1e-4 * o[:, 3]).mean():+.3f} PF {x[x > 0].sum() / -x[x < 0].sum():.2f} | ' + ' '.join(f'{y}:{x[an == y].mean():+.3f}' for y in range(2023, 2027) if (an == y).any())
def regras():
    for at in SY:
        E = ex(at); a = m1ex(E); sp = pd.DataFrame(dict(q=pd.to_datetime(E[:, 0], unit='s').to_period('Q').astype(str), s=100 * E[:, 5] / E[:, 1], u=E[:, 5])).groupby('q').mean(); print(at, 'spread medio % por trimestre:', ' '.join(f'{k}:{v.s:.3f}(${v.u:.1f})' for k, v in sp.iterrows()))
        for n, mn, e, tr in (('Impulso H4 (robo atual)', 240, False, 1), ('Impulso H1 + EMA H4', 60, True, 1), ('Impulso M30 + EMA', 30, True, 1), ('Impulso M15 + EMA', 15, True, 1)):
            b, s = T8.imp(a, mn, e); print(f'{at} {n:<34}', linha(seq(E, b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, SWAP)))
        m5, m15, h1 = (I.prep(barras(a, m)) for m in (5, 15, 60)); s, r = I.sA(m15, h1); print(f"{at} {'analista A impulso M15 2R':<34}", linha(seq(E, m15['prox'], s, 1.5 * r, 2., 0., 10 ** 9, SWAP))); s, r = I.sB(m5, m15, h1); print(f"{at} {'analista B continuacao M5 2R':<34}", linha(seq(E, m5['prox'], s, r, 2., 0., 10 ** 9, SWAP)))
        s, r = I.sC(m15, vol=False); print(f"{at} {'analista C rompimento M15 2,5R':<34}", linha(seq(E, m15['prox'], s, 1.5 * r, 2.5, 0., 10 ** 9, SWAP)))
@njit(cache=True)
def rot(E, J, dist, d, tp, mx_):
    n = len(J); R = np.full(n, np.nan); C = np.full(n, np.nan); F = np.zeros(n, np.int64)
    for i in range(n):
        if J[i] + mx_ >= len(E) or not dist[i] > 0: continue
        R[i], C[i], F[i] = um(E, J[i], d, dist[i], tp * dist[i], 0., mx_, 0.)
    return R, C, F
def modelo(v, mn, st, tp, hold):
    """A = treino e sinais com Binance (fluxo real), execucao na Exness. B = somente dados que o MT5 da Exness tem."""
    import lightgbm as lgb, pickle
    hp = dict(objective='l2', learning_rate=.03, num_leaves=31, min_data_in_leaf=1500, feature_fraction=.6, bagging_fraction=.6, bagging_freq=1, lambda_l2=10, max_bin=63, num_threads=1, verbose=-1, seed=1)
    ini = ('2023-07', '2024-01', '2024-07', '2025-01', '2025-07', '2026-01', '2026-07', '2026-12') if v == 'A' else ('2024-01', '2024-07', '2025-01', '2025-07', '2026-01', '2026-07', '2026-12'); cortes = [pd.Timestamp(x).timestamp() for x in ini]
    X_ = {at: ex(at) for at in SY}; A = {at: T.carrega(at) if v == 'A' else m1ex(X_[at]) for at in SY}; bb, xb = T.feats(A['BTC'], mn); peq = {k: xb[k] for k in ('r1', 'r3', 'r12', 'r48', 'f1', 'f6', 'f48', 'e50')}; D = []
    for at in SY:
        b, X = T.feats(A[at], mn, (peq, bb['t'])); X['ativo'] = np.full(len(b['t']), float(at == 'ETH')); E = X_[at]; dist = st * b['atr']; fim = b['t'] + mn * 60; J = np.searchsorted(E[:, 0], fim); perto = (J < len(E)); perto[perto] = E[J[perto], 0] - fim[perto] <= 120; J = np.where(perto, J, len(E))
        ta = tp / st; d = dict(at=at, t=b['t'], J=J, dist=dist, M=np.column_stack(list(X.values())).astype(np.float32)); d['L'] = [rot(E, J, dist, x, ta, hold) for x in (1., -1.)]; ant = np.full(len(J), np.nan); ok = (J > 0) & (J < len(E)); ant[ok] = E[J[ok] - 1, 5] / dist[ok]; d['cv'] = ant                      # spread visto ANTES de entrar
        d['G'] = [T.rotulo(A[at], b['prox'], b['atr'], x, st, tp, hold)[0] if v == 'A' else l[0] + l[1] for x, l in zip((1., -1.), d['L'])]; D.append(d)
    metas = (30, 15, 10, 5, 2); res = {q: [] for q in metas}; cor = []
    for i0, i1 in zip(cortes[:-1], cortes[1:]):
        fil = lambda x, y, tr: [np.flatnonzero((d['t'] >= x) & (d['t'] < y) & ((np.isfinite(d['G'][0]) & np.isfinite(d['G'][1])) if tr else (np.isfinite(d['L'][0][0]) & np.isfinite(d['L'][1][0]) & np.isfinite(d['cv'])))) for d in D]
        val = i0 - 86400 * 90; emb = hold * 60 + 3600; It, V, Te = fil(i0 - 86400 * 730, val - emb, True), fil(val, i0 - emb, False), fil(i0, i1, False); P = {}
        for s in (0, 1):
            m = lgb.train(hp, lgb.Dataset(np.vstack([d['M'][i] for d, i in zip(D, It)]), np.concatenate([d['G'][s][i] for d, i in zip(D, It)])), 150)
            for nm, Q in (('V', V), ('T', Te)): P[nm, s] = [m.predict(d['M'][j]) - d['cv'][j] for d, j in zip(D, Q)]
            cor.append(np.corrcoef(np.concatenate([p + d['cv'][j] for p, d, j in zip(P['T', s], D, Te)]), np.concatenate([d['L'][s][0][j] + d['L'][s][1][j] for d, j in zip(D, Te)]))[0, 1])
        def opera(nm, Q, lim):
            o = []
            for z, (d, j) in enumerate(zip(D, Q)):
                pl, ps = P[nm, 0][z], P[nm, 1][z]; lado = (ps > pl).astype(int); p = np.fmax(pl, ps); livre = -1; E = X_[d['at']]
                for k in np.flatnonzero(p >= lim):
                    i = j[k]
                    if d['J'][i] < livre: continue
                    R, C, F = d['L'][lado[k]]; o.append((E[d['J'][i], 0], R[i], C[i], E[d['J'][i], 1] / d['dist'][i], z, d['dist'][i], E[F[i], 0])); livre = F[i] + 1
            return o
        dv = 90 - emb / 86400; todos = np.sort(np.concatenate([np.fmax(a, b) for a, b in zip(P['V', 0], P['V', 1])]))[::-1]
        for q in metas:
            lo, hi = 0, len(todos) - 1
            for _ in range(14): md = (lo + hi) // 2; lo, hi = (md, hi) if len(opera('V', V, todos[md])) < q * dv else (lo, md)
            res[q] += opera('T', Te, todos[hi])
    print(f'\nModelo {v} M{mn} stop {st} alvo {tp} ATR | correlacao fora da amostra {np.mean(cor):+.3f} (pior {min(cor):+.3f})')
    for q in metas: o = np.array(sorted(res[q])); res[q] = o; print(f'  meta {q:2d}', linha(o), '| BTC %+.3f ETH %+.3f' % tuple(o[o[:, 4] == z, 1].mean() for z in (0, 1)))
    pickle.dump(res, open(os.environ['B'] + f'/r13_{v}_{mn}_{st}_{tp}.pkl', 'wb'))
if __name__ == '__main__':
    if sys.argv[1] == 'regras': regras()
    else: modelo(sys.argv[2], *map(int, sys.argv[3:7]))
