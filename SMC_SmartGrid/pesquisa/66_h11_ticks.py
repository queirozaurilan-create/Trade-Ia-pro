#!/usr/bin/env python3
"""T013/H11: regra em colaboracao/tarefas/T013_G006_intensidade_de_cotacoes.md, publicada antes. Uso: 66_h11_ticks.py testa | baixa <pasta> [ATIVO-AAAA-MM ...] | resultado <pasta>"""
import sys, os, glob, subprocess, zipfile, numpy as np, pandas as pd
from numba import njit
from multiprocessing import Pool
AT = ('BTCUSDm', 'ETHUSDm', 'XAUUSDm'); LOTE = {'BTCUSDm': .01, 'ETHUSDm': .1, 'XAUUSDm': 1.}; SL = 5e-5; FIM = 57300000; COL = 't x d R bruto q spr B C motivo med'.split()

@njit(cache=True)
def sai(t, b, a, j, D, st, tg, fim, lim, i1, i2):
    """i1, i2: indice do primeiro tick depois de cada uma das duas velas seguintes que fechou de volta na faixa (-1 = nao fechou). Devolve indice e motivo: 0 stop, 1 alvo, 2 volta a faixa, 3 horario, 4 fim dos dados."""
    n = len(t)
    for k in range(j + 1, n):
        p = b[k] if D > 0 else a[k]
        if t[k] >= fim: return k, 3
        if k == i1 or k == i2: return k, 2
        if (p - st) * D <= 0: return k, 0
        if (p - tg) * D >= 0: return k, 1
    return n - 1, 4

def mes(t, b, a, mn):
    """t em ms, crescente. Devolve um registro por rompimento valido e a contagem [rompimentos na sessao, com lacuna, sem tick em 5 s]."""
    T = mn * 60000; k = t // T; i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); f = np.r_[i[1:], len(t)]; kb = k[i]; H = np.maximum.reduceat(b, i); L = np.minimum.reduceat(b, i); c = b[f - 1]; pc = np.r_[c[0], c[:-1]]
    A = pd.Series(np.maximum(H - L, np.maximum(abs(H - pc), abs(L - pc)))).ewm(alpha=1 / 14, adjust=False).mean().values; h10 = pd.Series(H).rolling(10).max().shift(1).values; l10 = pd.Series(L).rolling(10).min().shift(1).values
    mud = np.r_[0, np.cumsum(np.r_[0, (np.diff(b) != 0) | (np.diff(a) != 0)])]; nm = lambda u, v: mud[np.searchsorted(t, v)] - mud[np.searchsorted(t, u)]          # mudancas com horario em [u, v)
    lac = np.flatnonzero(np.diff(t) > 60000); ini, fi = t[lac], t[lac + 1]; fe = (kb + 1) * T; ses = fe % 86400000; D = np.where(c > h10, 1, np.where(c < l10, -1, 0)); D[(ses < 25200000) | (ses >= 57600000)] = 0; D[:50] = 0
    out = []; z = [0, 0, 0]
    for q in np.flatnonzero(D):
        z[0] += 1; e = fe[q]; u = e - 21 * T; w = np.searchsorted(fi, u)
        if (w < len(ini) and ini[w] < e) or e - t[f[q] - 1] > 60000: z[1] += 1; continue
        j = f[q]; d = int(D[q])
        if j >= len(t) or t[j] - e > 5000: z[2] += 1; continue
        if t[j] % 86400000 >= FIM: continue
        x = np.array([nm(e - 30000 * (r + 1), e - 30000 * r) for r in range(21)], float); y = np.array([nm(e - T * (r + 1), e - T * r) for r in range(21)], float); B = x[0] > x[1:].mean() + x[1:].std(); C = y[0] > y[1:].mean() + y[1:].std()
        en = a[j] if d > 0 else b[j]; st = l10[q] - .8 * A[q] if d > 0 else h10[q] + .8 * A[q]; Q = (en - st) * d
        if not Q > 0: continue
        tg = en + d * 1.5 * Q; v = [-1, -1]
        for r in (1, 2):
            if q + r < len(kb) and kb[q + r] <= kb[q] + 2 and (c[q + r] <= h10[q] if d > 0 else c[q + r] >= l10[q]) and v[0] < 0: v[r - 1] = int(f[q + r])
        s, mo = sai(t, b, a, j, d, st, tg, e - e % 86400000 + FIM, 0, v[0], v[1]); p = tg if mo == 1 else (b[s] if d > 0 else a[s])
        out.append((t[j], t[s], d, ((p - en) * d - (1 if mo == 1 else 2) * SL * en) / Q, ((b[s] + a[s]) / 2 - (b[j] + a[j]) / 2) * d / Q, Q + 2 * SL * en, a[j] - b[j], B, C, mo, 0.))
    return pd.DataFrame(out, columns=COL), z

def le(zp):
    with zipfile.ZipFile(zp) as Z: d = pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Timestamp', 'Bid', 'Ask'], engine='c')
    t = pd.to_datetime(d['Timestamp'], format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype(np.int64); b, a = d['Bid'].values, d['Ask'].values
    if (np.diff(t) < 0).any(): k = np.argsort(t, kind='stable'); t, b, a = t[k], b[k], a[k]
    return t, b, a
def um(x):
    at, y, m, P = x; o = f'{P}/{at}_{y}{m}.pkl'; zp = f'{P}/{at}_{y}_{m}.zip'
    if os.path.exists(o): return x[:3], 'ja existe'
    r = subprocess.run(['curl', '-sf', '-m', '280', '--retry', '3', '-o', zp, f'https://ticks.ex2archive.com/ticks/{at}/{y}/{m}/Exness_{at}_{y}_{m}.zip'])
    if r.returncode: return x[:3], f'FALHOU curl {r.returncode}'
    t, b, a = le(zp); os.remove(zp); R = {mn: mes(t, b, a, mn) for mn in (5, 2)}; pd.to_pickle(dict(ativo=at, mes=f'{y}-{m}', ticks=len(t), R=R), o); return x[:3], len(t)

def testa():
    ok = lambda nm, v, e: print('PASSOU' if v == e else 'FALHOU', nm, v)
    def monta(alta=True, rapido=True, volta=False, lacuna=False, atraso=0):
        d0 = 1767571200000; t = np.arange(d0, d0 + 12 * 3600000, 2000); p = 100 + .05 * np.sin(np.arange(len(t)) / 40.); R = d0 + 9 * 3600000; s = 1 if alta else -1                              # vela que fecha as 09h rompe
        w = t >= R - 40000; p[w] = 100 + s * .5; mv = np.arange(len(t)) % 2 * .001
        if rapido: x = np.arange(R - 30000, R, 200); t2 = np.r_[t, x + 1]; p2 = np.r_[p, 100 + s * .5 + (np.arange(len(x)) % 2) * .001]; k = np.argsort(t2, kind='stable'); t, p = t2[k], p2[k]
        if volta: p[t >= R + 200000] = 100.
        else: p[t >= R + 400000] = 100 + s * 3.
        m = np.ones(len(t), bool)
        if lacuna: m &= ~((t > R - 3600000) & (t < R - 3600000 + 70000))
        if atraso: m &= ~((t >= R) & (t < R + atraso))
        t, p = t[m], p[m]; r, z = mes(t, p, p + .01, 5); r = r[(r.t >= R) & (r.t < R + 6000)]; return r, R
    r, R = monta(); ok('rompe e bate o alvo; ritmo alto', (len(r), int(r.d.iloc[0]), int(r.motivo.iloc[0]), bool(r.B.iloc[0])), (1, 1, 1, True)); ok('R no alvo = 1,5 menos o deslize', round(r.R.iloc[0], 2) in (1.49, 1.48), True)
    r, R = monta(alta=False); ok('venda', (int(r.d.iloc[0]), int(r.motivo.iloc[0])), (-1, 1)); r, R = monta(rapido=False); ok('sem ritmo no fim: B falso', bool(r.B.iloc[0]), False)
    r, R = monta(volta=True); ok('vela seguinte volta a faixa: sai no primeiro tick depois dela', (int(r.motivo.iloc[0]), int(r.x.iloc[0] - R)), (2, 300000)); r, R = monta(lacuna=True); ok('lacuna de 70 s na comparacao: sem sinal', len(r), 0); r, R = monta(atraso=6000); ok('primeiro tick depois de 5 s: sem entrada', len(r), 0)

def fila(y):
    y = y.sort_values('t'); u = []; l = -1
    for t, x in zip(y.t, y.x): u.append(t > l); l = x if u[-1] else l
    return y[np.array(u, bool)] if len(y) else y
def resultado(P):
    F = [pd.read_pickle(f) for f in sorted(glob.glob(P + '/*.pkl'))]; rg = np.random.default_rng(1); L = []; pd.set_option('display.width', 280); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 200); print('meses', {a: sum(f['ativo'] == a for f in F) for a in AT}, 'ticks (milhoes)', round(sum(f['ticks'] for f in F) / 1e6)); dias = pd.date_range('2023-01-01', '2026-12-01', inclusive='left'); du = dias[dias.dayofweek < 5]; tudo = []
    for mn in (5, 2):
        X = pd.concat([f['R'][mn][0].assign(ativo=f['ativo'], mes=f['mes']) for f in F if f['mes'] < '2026-12'], ignore_index=True); X['sem'] = (X.t // 86400000 + 3) // 7
        print(f'M{mn} rompimentos na sessao, com lacuna, sem tick em 5 s:', {a: np.sum([f['R'][mn][1] for f in F if f['ativo'] == a and f['mes'] < '2026-12'], 0).tolist() for a in AT})
        for at in AT:
            G = {v: fila(X[(X.ativo == at) & m]) for v, m in (('A', X.t > 0), ('B', X.B), ('C', X.C))}
            for v, y in G.items():
                sm = np.union1d(G['A']['sem'], y['sem']); q = rg.integers(0, len(sm), (4000, len(sm))); sq = lambda z: z.groupby('sem').R.agg(['sum', 'size']).reindex(sm, fill_value=0).values; w = sq(y); med = lambda z: z[q][:, :, 0].sum(1) / np.maximum(z[q][:, :, 1].sum(1), 1); bm = med(w); cu = np.cumsum(y.R.values); r = dict(tf=f'M{mn}', ativo=at, versao=v, n=len(y), R=y.R.mean(), ic0=np.quantile(bm, .025), ic1=np.quantile(bm, .975), PF=y.R[y.R > 0].sum() / -y.R[y.R < 0].sum(), acerto=100 * (y.R > 0).mean(), bruto=y.bruto.mean(), custo=(y.bruto - y.R).mean(), queda_R=(np.maximum.accumulate(np.r_[0, cu]) - np.r_[0, cu]).max(), dia_util=pd.to_datetime(y.t, unit='ms').dt.normalize().isin(du).sum() / len(du), cabe=100 * (y.q * LOTE[at] <= 5.855).mean(), min=((y.x - y.t).median() / 60000))
                for o in ('A', 'C'):
                    if v == 'B': z = bm - med(sq(G[o])); r['B-' + o] = y.R.mean() - G[o].R.mean(); r[f'B-{o} ic0'] = np.quantile(z, .025); r[f'B-{o} ic1'] = np.quantile(z, .975)
                L.append(r); tudo.append(y.assign(tf=mn, versao=v))
    T = pd.DataFrame(L).round(3); print(T.to_string(index=False)); T.to_csv('../colaboracao/resultados/T013_tabela.csv', index=False); Y = pd.concat(tudo); Y['ano'] = Y.mes.str[:4]; print('\nM5, media em R por ano\n' + Y[Y.tf == 5].pivot_table(index=['ativo', 'versao'], columns='ano', values='R').round(3).to_string()); print('\nM5, saidas (0 stop, 1 alvo, 2 volta a faixa, 3 horario)\n' + Y[Y.tf == 5].groupby(['versao', 'motivo']).R.agg(['size', 'mean']).round(3).to_string()); pd.to_pickle(Y, P + '/../h11.pickle')
if __name__ == '__main__':
    if sys.argv[1] == 'testa': testa()
    elif sys.argv[1] == 'baixa':
        P = sys.argv[2]; os.makedirs(P, exist_ok=True); L = [tuple(x.split('-')) + (P,) for x in sys.argv[3:]] or [(a, str(y), f'{m:02d}', P) for y in range(2026, 2022, -1) for m in range(12, 0, -1) for a in AT]
        with Pool(3) as p:
            for r in p.imap_unordered(um, L): print(*r, flush=True)
        print('FIM')
    else: resultado(sys.argv[2])
