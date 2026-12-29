#!/usr/bin/env python3
"""3o parecer: fluxo de ordens, absorcao, reversao estatistica e modelo probabilistico (walk-forward), BTC e ETH, 2021 a nov/2026.
Uso: B=<pasta> python3 pesquisa/10_fluxo_e_modelo.py [ideias|modelo]"""
import sys, os, glob, zipfile, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *
from multiprocessing import Pool
Z = os.environ['B'] + '/data/'; C0 = {'BTC': 3e-4, 'ETH': 5e-4}; DIR = {'BTC': 'BTCUSDT', 'ETH': 'ETH'}
def le(f):
    with zipfile.ZipFile(f) as z: x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 5, 8, 9], low_memory=False)
    x = x[pd.to_numeric(x[0], errors='coerce').notna()].astype(float); x[0] = np.where(x[0] > 1e14, x[0] // 1e6, x[0] // 1e3); return x[x[5] > 0].values
def carrega(at):
    c = Z + f'fluxo_{at}.npy'
    if not os.path.exists(c):
        with Pool(4) as p: np.save(c, np.vstack(p.map(le, [f for f in sorted(glob.glob(Z + f'z/{DIR[at]}/*.zip')) if f[-11:-4] >= '2021-01'])))
    return np.load(c)
def velas(a, mn):
    b = barras(a, mn); ini = np.r_[0, b['prox'][:-1]]; b['n'] = np.add.reduceat(a[:, 6], ini); b['b'] = np.add.reduceat(a[:, 7], ini)
    o, h, l, c = b['o'], b['h'], b['l'], b['c']; pc = desl(c); b['atr'] = S(np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc)))).ewm(alpha=1 / 14, adjust=False).mean().values; return b
def tr_(x, n): return S(x).rolling(n).mean().values
def zs(x, n): s = S(x); return ((s - s.rolling(n).mean()) / s.rolling(n).std()).values
# ------------------------------------------------ ideias simples: movimento medio seguinte, sem stop nem alvo, em % do preco
PER = (('2021-22', '2021-02', '2023'), ('2023-jun25', '2023', '2025-07'), ('jul25-nov26', '2025-07', '2026-12'))
def ideias():
    A = {k: carrega(k) for k in C0}; print('Ganho BRUTO medio por operacao, em % do preco (t). Precisa passar do custo: BTC 0,030%  ETH 0,050%')
    for mn, hold in ((1, 5), (1, 15), (5, 3), (5, 12), (15, 4), (15, 16)):
        V = {k: velas(a, mn) for k, a in A.items()}; r1 = S(np.r_[0, np.diff(np.log(V['BTC']['c']))], index=V['BTC']['t'])
        for at in C0:
            b = V[at]; c = b['c']; n = len(c); r = np.r_[0, np.diff(np.log(c))]; f = 2 * b['b'] / b['v'] - 1; f3 = 2 * S(b['b']).rolling(3).sum().values / S(b['v']).rolling(3).sum().values - 1
            zr, zf, zv = zs(r, 200), zs(f3, 200), zs(np.log(b['v']), 200); r3 = zs(S(r).rolling(3).sum().values, 200); e = ema(c, 50); vw = S(c * b['v']).rolling(96).sum().values / S(b['v']).rolling(96).sum().values
            X = {'fluxo comprador/vendedor segue': np.sign(zf) * (abs(zf) > 2), 'absorcao (fluxo forte, preco parado)': -np.sign(zf) * ((abs(zf) > 2) & (abs(r3) < .3)), 'reversao apos choque 3 desvios': -np.sign(r3) * (abs(r3) > 3),
                 'choque com volume segue': np.sign(zr) * ((abs(zr) > 3) & (zv > 2)), 'pullback rapido na tendencia': np.sign(c - e) * ((np.sign(c - e) != np.sign(r3)) & (abs(r3) > 1.5)), 'reversao a media (VWAP)': -np.sign(c - vw) * (abs(c - vw) > 5 * b['atr'])}
            if at == 'ETH': q = r1.reindex(b['t']).fillna(0).values; zb = zs(q, 200); X['BTC anda, ETH segue'] = np.sign(zb) * ((abs(zb) > 2.5) & (abs(zr) < 1))
            j = b['prox']; ok = np.arange(n) < n - hold - 1; ent = np.full(n, np.nan); sai = ent.copy(); a = A[at]; ent[ok] = a[j[ok], 1]; sai[ok] = a[np.minimum(j[ok] + hold * mn, len(a) - 1), 1]; g = 100 * (sai / ent - 1)
            for nome, s in X.items():
                s = np.nan_to_num(s); u = np.flatnonzero(s); k = []; ult = -1
                for i in u:
                    if i >= ult and i > 250: k.append(i); ult = i + hold
                k = np.array(k); x = g[k] * s[k]; o = f'{at} M{mn:<2} sai em {hold * mn:3d} min {nome:<38}'
                for _, d, f_ in PER:
                    m = (b['t'][k] >= pd.Timestamp(d).timestamp()) & (b['t'][k] < pd.Timestamp(f_).timestamp()) & np.isfinite(x); y = x[m]; o += f' {y.mean():+.3f}({tst(y)[2]:+5.1f}) {len(y) / ((pd.Timestamp(f_) - pd.Timestamp(d)).days):4.1f}/d |'
                print(o + ('  <-- passa do custo nos 3' if all(np.nanmean(x[(b['t'][k] >= pd.Timestamp(d).timestamp()) & (b['t'][k] < pd.Timestamp(f_).timestamp())]) > 100 * C0[at] for _, d, f_ in PER) else ''))
# ------------------------------------------------ modelo probabilistico
@njit(cache=True)
def rotulo(M, prox, atr, d, st, tp, mx_):
    """Resultado bruto em R de entrar na abertura do minuto seguinte a cada vela; stop antes do alvo."""
    n = len(prox); R = np.full(n, np.nan); F = np.zeros(n, np.int64); N = len(M)
    for i in range(n):
        j = prox[i]
        if j + mx_ >= N or not atr[i] > 0: continue
        e = M[j, 1]; q = st * atr[i]; sl = e - d * q; al = e + d * tp * atr[i]; k = j
        while True:
            op = M[k, 1]; adv = M[k, 3] if d > 0 else M[k, 2]; fav = M[k, 2] if d > 0 else M[k, 3]
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 else sl; break
            if (fav - al) * d >= 0: px = al; break
            k += 1
            if k - j >= mx_: px = M[k, 1]; break
        R[i] = (px - e) * d / q; F[i] = k + 1
    return R, F
def feats(a, mn, btc=None):
    b = velas(a, mn); c, v, t = b['c'], b['v'], b['t']; A = b['atr']; X = {}; f = 2 * b['b'] / v - 1; r = np.r_[0, np.diff(np.log(c))]; vol = S(r).rolling(200).std().values
    for n in (1, 2, 3, 6, 12, 24, 48, 96, 288): X[f'r{n}'] = (np.log(c) - desl(np.log(c), n)) / vol / n ** .5
    for n in (1, 3, 6, 12, 48): X[f'f{n}'] = 2 * S(b['b']).rolling(n).sum().values / S(v).rolling(n).sum().values - 1
    for n in (20, 50, 200, 800): X[f'e{n}'] = (c - ema(c, n)) / A
    for n in (20, 100): H, L = mx(b['h'], n), mn_(b['l'], n); X[f'p{n}'] = (c - L) / np.where(H > L, H - L, 1)
    X.update(corpo=(c - b['o']) / A, sup=(b['h'] - np.fmax(c, b['o'])) / A, inf=(np.fmin(c, b['o']) - b['l']) / A, v1=np.log(v / tr_(v, 48)), v2=np.log(tr_(v, 6) / tr_(v, 288)), tam=np.log(v / b['n'] / tr_(v / b['n'], 200)),
             va=np.log(A / tr_(A, 200)), vp=np.log(A / c), abso=f - X['r1'] * .1, hora=(t % 86400) / 3600, dia=(t // 86400) % 7)
    if btc is not None: X.update({'b_' + k: S(x, index=btc[1]).reindex(t).values for k, x in btc[0].items()})
    return b, X
def modelo():
    import lightgbm as lgb
    A = {k: carrega(k) for k in C0}; hp = dict(objective='l2', learning_rate=.03, num_leaves=31, min_data_in_leaf=1500, feature_fraction=.6, bagging_fraction=.6, bagging_freq=1, lambda_l2=10, max_bin=63, num_threads=4, verbose=-1, seed=1)
    cortes = [pd.Timestamp(x).timestamp() for x in ('2023-01', '2023-07', '2024-01', '2024-07', '2025-01', '2025-07', '2026-01', '2026-07', '2026-12')]; SAI = {}
    for mn, st, tp, hold in ((5, 3, 3, 240), (5, 3, 6, 480), (15, 2, 2, 480), (15, 2, 4, 960)):
        bb, xb = feats(A['BTC'], mn); peq = {k: xb[k] for k in ('r1', 'r3', 'r12', 'r48', 'f1', 'f6', 'f48', 'e50')}; D = []
        for at in C0:
            b, X = feats(A[at], mn, (peq, bb['t'])); X['ativo'] = np.full(len(b['t']), float(at == 'ETH')); M = np.column_stack(list(X.values())).astype(np.float32); cR = C0[at] * b['c'] / (st * b['atr'])
            RL, FL = rotulo(A[at], b['prox'], b['atr'], 1., st, tp, hold); RS, FS = rotulo(A[at], b['prox'], b['atr'], -1., st, tp, hold); D.append(dict(at=at, t=b['t'], prox=b['prox'], M=M, cR=cR, R=(RL, RS), F=(FL, FS), dist=st * b['atr']))
        res = {q: [] for q in (30, 15, 5, 2)}; cor = []
        for i0, i1 in zip(cortes[:-1], cortes[1:]):
            pega = lambda x, y: [np.flatnonzero((d['t'] >= x) & (d['t'] < y) & np.isfinite(d['R'][0]) & np.isfinite(d['R'][1])) for d in D]
            val = i0 - 86400 * 90; emb = hold * 60 + 3600; I = pega(i0 - 86400 * 730, val - emb); V = pega(val, i0 - emb); T = pega(i0, i1); P = {}
            for s in (0, 1):
                m = lgb.train(hp, lgb.Dataset(np.vstack([d['M'][i] for d, i in zip(D, I)]), np.concatenate([d['R'][s][i] for d, i in zip(D, I)])), 150)
                for nm, J in (('V', V), ('T', T)): P[nm, s] = [m.predict(d['M'][j]) - d['cR'][j] for d, j in zip(D, J)]        # previsto ja sem o custo
                cor.append(np.corrcoef(np.concatenate(P['T', s]) + np.concatenate([d['cR'][j] for d, j in zip(D, T)]), np.concatenate([d['R'][s][j] for d, j in zip(D, T)]))[0, 1])
            def opera(nm, J, lim):
                o = []
                for z, (d, j) in enumerate(zip(D, J)):
                    pl, ps = P[nm, 0][z], P[nm, 1][z]; lado = (ps > pl).astype(int); p = np.fmax(pl, ps); livre = -1
                    for k in np.flatnonzero(p >= lim):
                        i = j[k]
                        if d['prox'][i] < livre: continue
                        s = lado[k]; o.append((d['t'][i] + mn * 60, d['R'][s][i], d['cR'][i], z, d['dist'][i], A[d['at']][min(d['F'][s][i], len(A[d['at']]) - 1), 0])); livre = d['F'][s][i]
                return o
            dv = 90 - emb / 86400; todos = np.sort(np.concatenate([np.fmax(a, b) for a, b in zip(P['V', 0], P['V', 1])]))[::-1]
            for q in res:                                             # corte escolhido so na validacao, para dar q operacoes por dia
                lo, hi = 0, len(todos) - 1
                for _ in range(14):
                    md = (lo + hi) // 2; lo, hi = (md, hi) if len(opera('V', V, todos[md])) < q * dv else (lo, md)
                res[q] += opera('T', T, todos[hi])
        dias = (cortes[-1] - cortes[0]) / 86400; print(f'\nM{mn} stop {st} ATR alvo {tp} ATR | custo medio BTC {np.nanmean(D[0]["cR"]):.3f}R ETH {np.nanmean(D[1]["cR"]):.3f}R | correlacao prevista x real fora da amostra {np.mean(cor):+.3f} (pior {min(cor):+.3f})')
        for q, o in res.items():
            o = np.array(sorted(o)); g, c = o[:, 1], o[:, 2]; x = g - c; an = pd.to_datetime(o[:, 0], unit='s').year; print(f'  meta {q:2d}/dia -> {len(x) / dias:4.1f}/dia acerto {100 * (x > 0).mean():.0f}% bruto {g.mean():+.3f}R liquido {x.mean():+.3f}R (t {tst(x)[2]:+.1f}) custo2x {(g - 2 * c).mean():+.3f} PF {x[x > 0].sum() / -x[x < 0].sum():.2f} | ano ' + ' '.join(f'{y}:{x[an == y].mean():+.3f}' for y in range(2023, 2027)))
            SAI[mn, st, tp, q] = o
    import pickle; pickle.dump(SAI, open(os.environ['B'] + '/r10.pkl', 'wb'))
if __name__ == '__main__':
    w = sys.argv[1:] or ['ideias', 'modelo']
    if 'ideias' in w: ideias()
    if 'modelo' in w: modelo()
