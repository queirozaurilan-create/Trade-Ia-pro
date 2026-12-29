#!/usr/bin/env python3
"""4o parecer: regimes, previsibilidade, troca de estrategia, saidas, protecao diaria e janelas multiplas (BTCUSDm e ETHUSDm)."""
import sys, os, importlib, pickle, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; K = importlib.import_module('15_previsoes'); X13 = K.X13; I = importlib.import_module('7_intradiario'); T8 = importlib.import_module('8_tempos_e_score'); T = K.T
rg = np.random.default_rng(7); Q = pickle.load(open(os.environ['B'] + '/p_sem.pkl', 'rb')); D, LIM = Q['D'], Q['LIM']; OPS = K.operacoes(D, LIM, (15, 10, 5, 2)); d0, d1 = int(pd.Timestamp('2024-01-01').timestamp() // 86400), int(pd.Timestamp('2026-12-01').timestamp() // 86400); DIAS = np.arange(d0, d1); data = pd.to_datetime(DIAS * 86400, unit='s')
soma = lambda t, r: np.bincount((t // 86400).astype(int) - d0, r, len(DIAS)) if len(t) else np.zeros(len(DIAS))
# ---------- regime por vela M15 (so passado) 
def regime(z):
    d = D[z]; E = d['E']; a = X13.m1ex(E); b = I.prep(barras(a, 15)); h1, h4 = I.prep(barras(a, 60)), I.prep(barras(a, 240)); c = b['c']; r = np.r_[0, np.diff(np.log(c))]; Sr = S(r); ab = Sr.abs(); sp = E[np.maximum(b['prox'] - 1, 0), 5] / c
    fl = T.carrega('BTC' if z == 0 else 'ETH'); bf = T.velas(fl, 15); f = S(2 * bf['b'] / bf['v'] - 1, index=bf['t']).reindex(b['t']).fillna(0); vb = S(bf['v'], index=bf['t']).reindex(b['t']).ffill()
    X = dict(ADX_M15=b['adx'], ADX_H1=I.maior(b, h1, h1['adx']), ADX_H4=I.maior(b, h4, h4['adx']), ATR_pct=b['atr'] / c, ATR_vs_30d=b['atr'] / S(b['atr']).rolling(2880).median().values, vol_1d=Sr.rolling(96).std().values, vol_5d=Sr.rolling(480).std().values,
             volume_vs_30d=(vb.rolling(96).mean() / vb.rolling(2880).mean()).values, ticks_vs_30d=(S(b['v']).rolling(96).mean() / S(b['v']).rolling(2880).mean()).values, spread_pct=sp, spread_ATR=sp * c / b['atr'], direcao_1d=(Sr.rolling(96).sum().abs() / ab.rolling(96).sum()).values, direcao_5d=(Sr.rolling(480).sum().abs() / ab.rolling(480).sum()).values,
             autocorr_5d=Sr.rolling(480).corr(Sr.shift(1)).values, fluxo_1d=f.rolling(96).mean().abs().values, fluxo_liquido_1d=f.rolling(96).mean().values, retorno_20d=Sr.rolling(1920).sum().values)
    return b['t'], pd.DataFrame(X, index=b['t'])
RG = [regime(z) for z in (0, 1)]; NOM = list(RG[0][1].columns); G = (RG[0][1].reindex(DIAS * 86400 - 900, method='ffill').values + RG[1][1].reindex(DIAS * 86400 - 900, method='ffill').values) / 2                         # conhecido na virada do dia
G2 = (RG[0][1].reindex((DIAS + 1) * 86400 - 900, method='ffill').values + RG[1][1].reindex((DIAS + 1) * 86400 - 900, method='ffill').values) / 2                                                                                        # durante o proprio dia (so para descrever)
o = OPS[15]; Y = soma(o[:, 0], o[:, 1]); N = soma(o[:, 0], np.ones(len(o))); BR = soma(o[:, 0], o[:, 1] + o[:, 2]); sig = Y.std()
print('1) OS 60 DIAS BONS'); m30 = np.convolve(Y, np.ones(30), 'valid'); m60 = np.convolve(Y, np.ones(60), 'valid'); print(f'melhor janela 30d {m30.max():+.1f}R termina {data[m30.argmax() + 29].date()}; ultima {m30[-1]:+.1f}R; media das janelas {m30.mean():+.1f}R; 60d melhor {m60.max():+.1f}R ultima {m60[-1]:+.1f}R')
def emb(y, b=5): k = rg.integers(0, len(y) - b, len(y) // b + 1); return np.concatenate([y[i:i + b] for i in k])[:len(y)]
for nome, y in (('com a media real (negativa)', Y), ('se a media fosse zero', Y - Y.mean())): q = [np.convolve(emb(y), np.ones(30), 'valid').max() for _ in range(3000)]; q2 = [np.convolve(emb(y), np.ones(60), 'valid').max() for _ in range(3000)]; print(f'  chance de aparecer por sorteio uma janela igual ou melhor, {nome}: 30d {100 * np.mean(np.array(q) >= m30.max()):.0f}%  60d {100 * np.mean(np.array(q2) >= m60.max()):.0f}%')
hz = (G2 - np.nanmean(G2, 0)) / np.nanstd(G2, 0); ps = [(('out-nov/26', slice(-61, None))), ('melhor 30d', slice(m30.argmax(), m30.argmax() + 30)), ('pior 60d', slice(m60.argmin(), m60.argmin() + 60))]
print('pior 60d termina', data[m60.argmin() + 59].date(), f'{m60.min():+.1f}R'); print('\n2) CONDICOES (desvios da media) e correlacao com o resultado do dia: mesmo dia | previsto na virada do dia, 2024-jun25 | jul25-nov26')
c1 = DIAS < pd.Timestamp('2025-07-01').timestamp() // 86400
def cor(x, y): k = np.isfinite(x) & np.isfinite(y); return np.corrcoef(S(x[k]).rank(), y[k])[0, 1]
for j, n in enumerate(NOM): print(f'  {n:<18}' + ' '.join(f'{p} {np.nanmean(hz[s, j]):+.2f} |' for p, s in ps) + f' mesmo dia {cor(G2[:, j], Y):+.3f} | {cor(G[c1, j], Y[c1]):+.3f} | {cor(G[~c1, j], Y[~c1]):+.3f}')
print('  (ruido: +-%.3f e +-%.3f)' % (1.96 / c1.sum() ** .5, 1.96 / (~c1).sum() ** .5)); print('  resultado de um periodo preve o seguinte? ' + ' '.join(f'{k}d: {np.corrcoef(a[:-1], a[1:])[0, 1]:+.2f} (n={len(a)})' for k in (1, 5, 10, 20, 30) for a in [Y[len(Y) % k:].reshape(-1, k).sum(1)]))
print('\n3) CLASSIFICADOR DE REGIME (treino so no passado, refeito todo mes, primeiro teste out/2024)'); import lightgbm as lgb
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import RandomForestRegressor
def resumo(n, y, nn): k = nn > 0; eq = np.cumprod(1 + y / 100); dd = 100 * (1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]).max(); print(f'  {n:<44} dias operados {100 * k.mean():3.0f}% op/dia {nn.mean():4.1f} por op {y.sum() / max(1, nn.sum()):+.3f}R (t {y.mean() / y.std() * len(y) ** .5 if y.std() > 0 else 0:+.1f}) banca 1% {100 * (eq[-1] - 1):+.0f}% DD {dd:.0f}%')
i0 = int(np.flatnonzero(data >= '2024-10-01')[0]); Hs = np.column_stack([G] + [S(Y).shift(1).rolling(k).sum().fillna(0).values for k in (5, 10, 20, 30)]); Hs = np.nan_to_num((Hs - np.nanmean(Hs[:i0], 0)) / np.nanstd(Hs[:i0], 0)).clip(-4, 4)
for q in (15, 5):
    yq = soma(OPS[q][:, 0], OPS[q][:, 1]); nq = soma(OPS[q][:, 0], np.ones(len(OPS[q]))); print(f' modelo a ~{q}/dia:'); resumo('sem filtro', yq[i0:], nq[i0:])
    for nm, M in (('regressao', lambda: RidgeCV(np.logspace(1, 5, 9))), ('floresta', lambda: RandomForestRegressor(200, max_depth=4, min_samples_leaf=20, max_features=.4, n_jobs=1, random_state=1))):
        p = np.full(len(yq), np.nan)
        for a, b_ in [(int(np.flatnonzero(data >= x)[0]), int(np.flatnonzero(data < x + pd.DateOffset(months=1))[-1]) + 1) for x in pd.date_range('2024-10-01', '2026-11-01', freq='MS')]: p[a:b_] = M().fit(Hs[:a - 1], yq[:a - 1]).predict(Hs[a:b_])
        k = np.nan_to_num(p, nan=-9) > 0; resumo(f'opera se {nm} preve ganho', (yq * k)[i0:], (nq * k)[i0:]); v = p[i0:]; tm = v >= np.nanquantile(v, .67); print(f'     correlacao prevista x real {np.corrcoef(v, yq[i0:])[0, 1]:+.3f}; terco melhor previsto {yq[i0:][tm].sum() / nq[i0:][tm].sum():+.3f}R')
    for k in (5, 10, 20, 30): m = S(yq).shift(1).rolling(k).sum().values > 0; resumo(f'opera se os ultimos {k} dias foram positivos', (yq * m)[i0:], (nq * m)[i0:])
print('\n4) TROCA DE ESTRATEGIA POR REGIME (M15; ADX H1 x volatilidade; escolha so com os 12 meses anteriores)'); L = []
for z in (0, 1):
    d = D[z]; E = d['E']; a = X13.m1ex(E); b = I.prep(barras(a, 15)); h1 = I.prep(barras(a, 60)); c = b['c']; me, sd = S(c).rolling(20).mean().values, S(c).rolling(20).std().values; rr = RG[z][1]
    sA, _ = I.sA(b, h1); rev = np.where((c < me - 2 * sd) & (c > b['o']), 1, 0) - np.where((c > me + 2 * sd) & (c < b['o']), 1, 0); rev[:300] = 0; sC, _ = I.sC(b, vol=False, comp=False)
    for n, s, st, tp, tr in (('tendencia', sA, 2., 0., 1.5), ('lateral', rev.astype(np.int64), 2., 1., 0.), ('expansao', sC, 1.5, 2.5, 0.)):
        x = X13.seq(E, b['prox'], s, st * b['atr'], tp, tr, 10 ** 9 if n == 'tendencia' else 960, SWAP); k = np.searchsorted(b['t'] + 900, x[:, 0], side='right') - 1; ad = rr['ADX_H1'].values[k]; vo = rr['ATR_vs_30d'].values[k]
        L += list(zip(x[:, 0], x[:, 1], [n] * len(x), np.digitize(ad, [20, 30]) * 2 + (vo > 1), [z] * len(x)))
L = pd.DataFrame(L, columns=['t', 'r', 'e', 'c', 'z']); L['m'] = pd.to_datetime(L.t, unit='s').dt.to_period('M'); print(L.groupby(['e', 'c']).r.agg(['size', 'mean']).unstack(0).round(3).to_string()); esc = []
for lim in (0., 1.):
    esc = []
    for m in pd.period_range('2024-01', '2026-11', freq='M'):
        h = L[(L.m < m) & (L.m >= m - 12)]; g = h.groupby(['c', 'e']).r.agg(['mean', 'std', 'size']); g['tt'] = g['mean'] / g['std'] * g['size'] ** .5; g = g[g['size'] >= 30]
        for cc in range(6):
            if cc in g.index.get_level_values(0): u = g.loc[cc].tt; esc.append(L[(L.m == m) & (L.c == cc) & (L.e == u.idxmax())] if u.max() > lim else L[:0])
    x = pd.concat(esc); print(f'  troca com t>{lim:.0f}: {len(x) / len(DIAS):.2f}/dia por op {x.r.mean():+.3f}R (t {tst(x.r.values)[2]:+.1f})')
x = L[L.m >= '2024-01']; print('  sem trocar (todas):', f'{len(x) / len(DIAS):.2f}/dia {x.r.mean():+.3f}R')
print('\n5) DETERIORACAO: bruto x spread por semestre (15/dia)'); tt = pd.to_datetime(o[:, 0], unit='s'); se = tt.year.astype(str) + 'S' + ((tt.month - 1) // 6 + 1).astype(str); print(pd.DataFrame(dict(s=se, bruto=o[:, 1] + o[:, 2], spread=o[:, 2], liquido=o[:, 1])).groupby('s').mean().round(3).T.to_string())
eq = np.cumsum(Y); pk = np.maximum.accumulate(eq); fm = (pk - eq).argmax(); im = eq[:fm + 1].argmax(); print(f'  maior queda {data[im].date()} a {data[fm].date()}: bruto {BR[im + 1:fm + 1].sum() / N[im + 1:fm + 1].sum():+.3f}R spread {(BR - Y)[im + 1:fm + 1].sum() / N[im + 1:fm + 1].sum():.3f}R; fora dela bruto {(BR.sum() - BR[im + 1:fm + 1].sum()) / (N.sum() - N[im + 1:fm + 1].sum()):+.3f}R')
print('\n6) SAIDAS (mesmos sinais; R medido no stop de cada linha; "x" = em unidades do stop)')
for q in (15, 5):
    for n, st, tp, tr, mx_ in (('stop 2 alvo 2 (base)', 2, 1., 0., 480), ('stop 3 alvo 3', 3, 1., 0., 960), ('stop 4 alvo 4', 4, 1., 0., 1440), ('stop 2 trailing 3', 2, 0., 1.5, 1440), ('stop 3 trailing 3', 3, 0., 1., 1440), ('stop 2 alvo 4', 2, 2., 0., 960), ('stop 3 alvo 1,5', 3, .5, 0., 480), ('so tempo 4h, stop 4', 4, 0., 0., 240)):
        w = []
        for z in (0, 1): d = D[z]; x = OPS[q][OPS[q][:, 4] == z]; k = x[:, 8].astype(int); w.append(X13.seq(d['E'], d['J'][k], x[:, 7].astype(np.int64), st / 2 * d['dist'][k], tp, tr, mx_, 0.))
        w = np.vstack(w); w = w[np.argsort(w[:, 0])]; print(f'  ~{q:2d}/dia {n:<22}', X13.linha(w))
print('  protecao diaria, risco 1% (conta no fechamento das operacoes)')
def diaria(o, ganho, perda, dev):
    ev = sorted([(x[6], 0, i) for i, x in enumerate(o)] + [(x[0], 1, i) for i, x in enumerate(o)]); D_ = -1; s = pk = 0.; ab = set(); y = np.zeros(len(DIAS) + 5); n = np.zeros(len(DIAS) + 5)
    for t, tp, i in ev:
        dd = int(t // 86400)
        if dd != D_: D_ = dd; s = pk = 0.
        if tp:
            if s >= ganho or s <= -perda or (pk >= dev[0] and s <= pk * dev[1]): continue
            ab.add(i); n[dd - d0] += 1
        elif i in ab: s += o[i, 1]; y[dd - d0] += o[i, 1]; pk = max(pk, s)
    return y[:len(DIAS)], n[:len(DIAS)]
for q in (15, 5):
    for n, a in (('sem protecao', (99, 99, (99, 0))), ('para com -2%', (99, 2, (99, 0))), ('para com +2%', (2, 99, (99, 0))), ('para com +3% ou -2%', (3, 2, (99, 0))), ('devolveu metade apos +2%', (99, 99, (2, .5)))): resumo(f'~{q}/dia {n}', *diaria(OPS[q], *a))
print('\n10) JANELAS MULTIPLAS, risco 1%, inicio a cada 7 dias: % de janelas positivas, mediana, pior, melhor, media ao dia'); C = {'modelo ~15/dia': Y, 'modelo ~5/dia': soma(OPS[5][:, 0], OPS[5][:, 1]), 'modelo ~2/dia': soma(OPS[2][:, 0], OPS[2][:, 1])}; H = {}
for nome, mn, e in (('Impulso H1+EMA BTC+ETH', 60, True), ('Impulso H4 BTC (robo atual)', 240, False)):
    y = 0
    for z in ((0, 1) if e else (0,)): E = D[z]['E']; b, s = T8.imp(X13.m1ex(E), mn, e); x = X13.seq(E, b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, SWAP); x = x[x[:, 0] >= d0 * 86400]; y = y + soma(x[:, 0], x[:, 1])
    C[nome] = y
for nome, y in C.items():
    print(f'  {nome:<28}', end='')
    for w in (30, 60, 90, 180, 365): r = np.array([np.prod(1 + np.maximum(y[i:i + w], -99) / 100) - 1 for i in range(0, len(y) - w + 1, 7)]) * 100; print(f' {w}d: {100 * (r > 0).mean():.0f}%+ med {np.median(r):+.0f}% pior {r.min():+.0f}% melhor {r.max():+.0f}% |', end='')
    print(f' dia {y.mean():+.3f}% dias>=2% {100 * (y >= 2).mean():.0f}%')
pickle.dump(C, open(os.environ['B'] + '/r16.pkl', 'wb'))
