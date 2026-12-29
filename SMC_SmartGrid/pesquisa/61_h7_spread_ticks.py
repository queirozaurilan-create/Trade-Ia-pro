#!/usr/bin/env python3
"""T009/H7: regra em colaboracao/tarefas/T009_hipotese_H7_spread.md, publicada antes. Uso: 61_h7_spread_ticks.py baixa <pasta> [ATIVO-AAAA-MM ...] | conta <pasta> | resultado <pasta>"""
import sys, os, glob, subprocess, zipfile, numpy as np, pandas as pd; from numba import njit; from multiprocessing import Pool
AT = ('BTCUSDm', 'ETHUSDm', 'XAUUSDm'); LOTE = {'BTCUSDm': .01, 'ETHUSDm': .1, 'XAUUSDm': 1.}; SL = 5e-5; COL = 'tf t d ok_dec ok_ent motivo A B ret_ms R usd lac x med spr desl'.split()
@njit(cache=True)
def varre(t, b, a, atr, sg, lac, out):
    """t em ms; atr por tick (ultima barra fechada); lac = indice do ultimo tick que vem depois de lacuna > 5 s. motivo: 0 operado, 1 indeterminado, 2 spread nao normalizado, 3 stop invalido, 4 fim dos dados. cob: ticks na sessao, com referencia valida"""
    n = len(t); k = 0; livre = 0; j = 0; c0 = 0; c1 = 0; ses = 0; val = 0
    for i in range(1, n):
        while j + 1 < i and t[j + 1] <= t[i] - 20000: j += 1
        if not sg[i]: continue
        dt = min(t[i] - t[i - 1], 60000); ses += dt
        if t[j] > t[i] - 20000 or j < 299 or lac[i] > j - 299 or not atr[i] > 0: continue
        val += dt; c1 += 1
        if t[i] < livre: continue
        m = (a[i] + b[i]) / 2; de = m - (a[j] + b[j]) / 2
        if abs(de) <= 1.5 * atr[i]: continue
        c0 += 1; s = a[i] - b[i]; rf = a[j - 299:j + 1] - b[j - 299:j + 1]; md = np.median(rf)
        if s <= 1.8 * md or s <= np.quantile(rf, .9): continue
        livre = t[i] + 660000; D = -1. if de > 0 else 1.; o = out[k]; k += 1; o[:] = np.nan; o[1] = t[i]; o[2] = D; o[3] = 0; o[4] = 0; o[6] = 0; o[7] = 0; o[13] = md; o[14] = s; o[15] = abs(de) / atr[i]
        ex = b[j:i + 1].min() if D > 0 else a[j:i + 1].max(); q = i; ret = -1.
        while q < n and t[q] < t[i] + 20000:
            if ret < 0 and q > i and a[q] - b[q] <= 1.2 * md: ret = t[q] - t[i]
            q += 1
        if q + 1 >= n: o[5] = 4; continue
        if ret < 0 and a[q] - b[q] <= 1.2 * md: ret = t[q] - t[i]
        if lac[q + 1] > i: o[5] = 1; continue
        o[3] = 1; o[8] = ret
        if a[q] - b[q] > 1.2 * md: o[5] = 2; continue
        o[6] = 1; o[7] = 1 if ret <= 5000 else 0; e = a[q + 1] if D > 0 else b[q + 1]; st = ex - D * atr[i]; Q = (e - st) * D
        if Q <= 0: o[5] = 3; continue
        o[4] = 1; o[5] = 0; tg = e + D * 1.5 * atr[i]; z = q + 2; f = 2
        while z < n:
            p = b[z] if D > 0 else a[z]
            if t[z] >= t[q + 1] + 600000 or (p - st) * D <= 0: break
            if (p - tg) * D >= 0: p = tg; f = 1; break
            z += 1
        if z >= n: o[5] = 4; o[4] = 0; continue
        o[9] = ((p - e) * D - f * SL * e) / Q; o[10] = Q + 2 * SL * e; o[11] = 1 if lac[z] > q + 1 else 0; o[12] = t[z]
    return k, ses, val, c1, c0
def um(z):
    at, y, m, P = z; o = f'{P}/{at}_{y}{m}.pkl'; zp = f'{P}/{at}_{y}_{m}.zip'
    if os.path.exists(o): return z[:3], 'ja existe'
    r = subprocess.run(['curl', '-sf', '-m', '280', '--retry', '3', '-o', zp, f'https://ticks.ex2archive.com/ticks/{at}/{y}/{m}/Exness_{at}_{y}_{m}.zip'])
    if r.returncode: return z[:3], f'FALHOU curl {r.returncode}'
    with zipfile.ZipFile(zp) as Z: d = pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Timestamp', 'Bid', 'Ask'], engine='c')
    os.remove(zp); t = pd.to_datetime(d['Timestamp'], format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype(np.int64); b, a = d['Bid'].values, d['Ask'].values; fora = int((np.diff(t) < 0).sum())
    if fora: k = np.argsort(t, kind='stable'); t, b, a = t[k], b[k], a[k]
    g = np.r_[False, np.diff(t) > 5000]; lac = np.maximum.accumulate(np.where(g, np.arange(len(t)), 0)); h = t % 86400000; dia = (t // 86400000 + 3) % 7; sg = (dia < 5) & (h >= 28800000) & (h < 56940000); R = []; C = {}
    for tf in (1, 2, 5):
        k = t // (tf * 60000); i = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); H, L, c = np.maximum.reduceat(b, i), np.minimum.reduceat(b, i), b[np.r_[i[1:], len(b)] - 1]; pc = np.r_[c[0], c[:-1]]
        A = pd.Series(np.maximum(H - L, np.maximum(abs(H - pc), abs(L - pc)))).ewm(alpha=1 / 14, adjust=False).mean().values.copy(); A[:50] = np.nan; n = np.searchsorted(i, np.arange(len(t)), side='right') - 1; at_ = np.where(n > 0, A[np.maximum(n - 1, 0)], np.nan)
        out = np.empty((20000, len(COL))); q, ses, val, c1, c0 = varre(t, b, a, at_, sg, lac, out); out = out[:q].copy(); out[:, 0] = tf; R.append(out); C[tf] = (ses / 3.6e6, val / 3.6e6, c1, c0)
    pd.to_pickle(dict(ev=pd.DataFrame(np.vstack(R), columns=COL).assign(ativo=at, mes=f'{y}-{m}'), cob=C, ativo=at, mes=f'{y}-{m}', ticks=len(t), fora=fora, fim=int(t[-1])), o); return z[:3], len(t)
def ler(P): F = [pd.read_pickle(f) for f in sorted(glob.glob(P + '/*.pkl'))]; return F, pd.concat([f['ev'] for f in F], ignore_index=True)
if __name__ == '__main__':
    P = sys.argv[2]
    if sys.argv[1] == 'baixa':
        os.makedirs(P, exist_ok=True); L = [(a, y, m, P) for a, y, m in (x.split('-') for x in sys.argv[3:])] or [(a, str(y), f'{m:02d}', P) for y in range(2026, 2022, -1) for m in range(1, 13) for a in AT]
        with Pool(4) as p:
            for r in p.imap_unordered(um, L): print(*r, flush=True)
        print('FIM')
    elif sys.argv[1] == 'conta':                              # nenhum retorno aqui
        F, E = ler(P); T = []
        for tf in (1, 2, 5):
            for at in AT:
                f = [x for x in F if x['ativo'] == at]; c = np.array([x['cob'][tf] for x in f]); e = E[(E.ativo == at) & (E.tf == tf)]
                T.append(dict(tf=f'M{tf}', ativo=at, meses=len(f), ticks_mi=round(sum(x['ticks'] for x in f) / 1e6, 1), horas=round(c[:, 0].sum()), cobertura=round(100 * c[:, 1].sum() / c[:, 0].sum(), 1), so_desloc=int(c[:, 3].sum()), eventos=len(e), indeterminado=int((e.motivo == 1).sum()), nao_normalizou=int((e.motivo == 2).sum()), stop_invalido=int((e.motivo == 3).sum()), fim=int((e.motivo == 4).sum()), A=int((e.ok_ent == 1).sum()), B=int(((e.ok_ent == 1) & (e.B == 1)).sum()), **{f'ev_{y}': int(e.mes.str.startswith(str(y)).sum()) for y in range(2023, 2027)}))
        print(pd.DataFrame(T).to_string(index=False))
    elif sys.argv[1] == 'resultado':
        F, E = ler(P); E['sem'] = ((E.t // 86400000 + 3) // 7).astype(int); rg = np.random.default_rng(1); L = []
        for tf in (1, 2, 5):
            for at in ('todos',) + AT:
                e = E[(E.tf == tf) & ((E.ativo == at) | (at == 'todos'))]; ok = e.ok_ent == 1; G = {'A': ok, 'B': ok & (e.B == 1), 'A tardio': ok & (e.B == 0)}
                dif = e[(e.motivo != 1) & (e.motivo != 4)]; x = np.where((dif.ok_ent == 1) & (dif.B == 0), -dif.R, 0.); w = pd.DataFrame(dict(s=dif['sem'].values, x=x, n=1)).groupby('s').sum(); q = rg.integers(0, len(w), (5000, len(w))); bs = w.x.values[q].sum(1) / w.n.values[q].sum(1)
                for g, m in G.items():
                    y = e[m]; c = np.cumsum(y.sort_values('t').R.values); k = y.usd <= .0025 * 2342 if at != 'todos' else pd.Series([u * LOTE[a] <= 5.855 for u, a in zip(y.usd, y.ativo)], index=y.index)
                    if at != 'todos': k = y.usd * LOTE[at] <= 5.855
                    ws = y.groupby('sem').R.agg(['sum', 'size']); q2 = rg.integers(0, len(ws), (5000, len(ws))); b2 = ws['sum'].values[q2].sum(1) / ws['size'].values[q2].sum(1)
                    L.append(dict(tf=f'M{tf}', ativo=at, grupo=g, n=len(y), R=y.R.mean(), ic_min=np.quantile(b2, .025), ic_max=np.quantile(b2, .975), acerto=100 * (y.R > 0).mean(), total=y.R.sum(), queda_R=(np.maximum.accumulate(np.r_[0, c]) - np.r_[0, c]).max(), spread_R=(y.med / y.usd).mean(), lacuna=100 * y.lac.mean(), cabe=100 * k.mean(), R_cabe=y.R[k].mean(), BmenosA_evento=x.mean() if g == 'B' else np.nan, dmin=np.quantile(bs, .025) if g == 'B' else np.nan, dmax=np.quantile(bs, .975) if g == 'B' else np.nan))
        T = pd.DataFrame(L).round(3); pd.set_option('display.width', 260); print(T.to_string(index=False)); e = E[(E.tf == 1) & (E.ok_ent == 1)]; print(e.assign(ano=e.mes.str[:4], g=np.where(e.B == 1, 'B', 'tardio')).groupby(['ativo', 'ano', 'g']).R.agg(['size', 'mean']).round(3).unstack().to_string())
