#!/usr/bin/env python3
"""T005, auditoria do Codex em 45a679d. (a) entradas por dia bruta e distinta; (b) minutos ambiguos do recuo M15 na simulacao por minuto; (c) as mesmas ordens M15 refeitas tick a tick nos meses MESES, fixados antes de rodar. Uso: 54_ticks_m15_e_distintas.py"""
import sys, importlib, os, subprocess, zipfile; sys.path.insert(0, 'pesquisa'); H = importlib.import_module('52_hipotese_h4'); C, np, pd = H.C, H.np, H.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
MESES = ('2024-08', '2025-04', '2026-10', '2026-11', '2026-12'); B = os.environ['B']; SW = C.SWAP; SL = .5e-4
def distintas(a, d, t, modo):
    """Mesmo ativo e direcao. cadeia: so conta se passaram 30 min desde a entrada anterior; janela: 30 min desde a ultima contada. Devolve mascara na ordem recebida"""
    k = np.lexsort((t, d, a)); m = np.zeros(len(t), bool); p = None
    for i in k:
        g = (a[i], d[i])
        if p is None or p[0] != g or t[i] - p[1] >= 1800: m[i] = True; p = (g, t[i])
        elif modo == 'cadeia': p = (g, t[i])
    return m
assert distintas(np.array([0] * 10), np.array([1] * 10), np.r_[np.arange(8) * 7200 + 40000, 32400, 32700], 'cadeia').sum() == 9  # teste manual do Codex
def ordens(at, p, mn=15):
    E = C.carrega(at, p, None); K = {m: C.velas(E, m) for m in (60, 240)}; b = C.velas(E, mn); S = C.sinais(b)[0]; s = [S[k] for k in H.MOD]; al = np.any([x > 0 for x in s], 0).astype(int) - np.any([x < 0 for x in s], 0).astype(int); g = [C.maior(b, K[m], C.contexto(K[m])['media']) for m in K]; f = b['t'] + mn * 60; hr = f % 86400 // 3600; t0, t1 = (int(pd.Timestamp(x).timestamp()) for x in H.PER[p][1:])
    i = np.flatnonzero((f >= t0) & (f < t1) & (hr >= 7) & (hr < 20) & ((f // 86400 + 3) % 7 < 5) & (al != 0) & (g[0] == al) & (g[1] == al)); return E, b['J'][i], al[i].astype(float), b['atr'][i], b['c'][i]
def ambiguo(z):
    at, p = z; E, J, d, A, c = ordens(at, p); R, I, X, W = H.opera(E, J, d, A, c, 45, 1, SL, SW); k = np.flatnonzero(~np.isnan(R)); n = np.zeros(3, int); ot = R[k].copy()
    for q, j in enumerate(k):
        D = d[j]; Q = 3 * A[j]; L = c[j] - D * .5 * A[j]; a = I[j]; e = min(L, E[a, 6]) if D > 0 else max(L, E[a, 1]); st, tg = e - D * Q, e + D * 5 * Q; pior = lambda i: E[i, 3] if D > 0 else E[i, 7]; bom = lambda i: E[i, 2] if D > 0 else E[i, 8]; x = X[j]
        n[0] += (pior(a) - st) * D <= 0; al = (bom(a) - tg) * D >= 0; n[1] += al; am = x > a and (pior(x) - st) * D <= 0 and (bom(x) - tg) * D >= 0; n[2] += am
        if al or am: ot[q] = 5
    return dict(ativo=at, periodo=H.PER[p][0], entradas=len(k), stop_no_minuto_da_entrada=n[0], alvo_no_minuto_da_entrada=n[1], stop_e_alvo_no_mesmo_minuto=n[2], R_publicado=R[k].mean(), R_melhor_caso=ot.mean())
@njit(cache=True)
def tick(T, b, a, tj, d, A, c, val, sl, sw):
    n = len(T); m = len(tj); R = np.full(m, np.nan); livre = -1.
    for k in range(m):
        i = np.searchsorted(T, tj[k]); D = d[k]; Q = 3 * A[k]
        if i >= n or tj[k] <= livre or a[i] - b[i] > .1 * Q: continue
        L = c[k] - D * .5 * A[k]; ok = False
        while i < n and T[i] < tj[k] + val * 60:
            if (a[i] <= L) if D > 0 else (b[i] >= L): ok = True; break
            i += 1
        if not ok: livre = tj[k] + val * 60 - 60; continue
        e = a[i] if D > 0 else b[i]; t0 = T[i]; st = e - D * Q; tg = e + D * 5 * Q; i += 1; x = np.nan
        while i < n:
            p = b[i] if D > 0 else a[i]
            if (p - st) * D <= 0: x = p * (1 - D * sl); break
            if (p - tg) * D >= 0: x = tg; break
            if T[i] - t0 >= 86400: x = p * (1 - D * sl); break
            i += 1
        if i >= n: break
        livre = T[i]; R[k] = ((x - e) * D - sw * e * (T[i] - t0) / 86400) / Q
    return R
def refaz(z):
    at, me = z; y, mo = me.split('-'); p = 'd' if me == '2026-12' else 'm'; f = f'{B}/tk/{at}_{me}.zip'
    if subprocess.run(['curl', '-sf', '-m', '100', '--retry', '3', '-o', f, f'https://ticks.ex2archive.com/ticks/{at}/{y}/{mo}/Exness_{at}_{y}_{mo}.zip']).returncode: return dict(ativo=at, mes=me, erro='download')
    with zipfile.ZipFile(f) as Z: D = pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Timestamp', 'Bid', 'Ask'], engine='c')
    os.remove(f); T = pd.to_datetime(D['Timestamp'], format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype(np.int64) / 1000.; b, a = D['Bid'].values, D['Ask'].values
    if (np.diff(T) < 0).any(): k = np.argsort(T, kind='stable'); T, b, a = T[k], b[k], a[k]
    E, J, d, A, c = ordens(at, p); t0 = int(pd.Timestamp(me + '-01').timestamp()); t1 = int((pd.Timestamp(me + '-01') + pd.offsets.MonthBegin(1)).timestamp()); m = J < len(E); J, d, A, c = J[m], d[m], A[m], c[m]; tj = E[J, 0]; m = (tj >= t0) & (tj < t1); J, d, A, c, tj = J[m], d[m], A[m], c[m], tj[m]
    E = E[E[:, 0] < t1]; Rm = H.opera(E, J, d, A, c, 45, 1, SL, SW)[0]; Rt = tick(T, b, a, tj, d, A, c, 45, SL, SW); u, v = ~np.isnan(Rm), ~np.isnan(Rt); w = u & v
    return dict(ativo=at, mes=me, ticks=len(T), n_minuto=int(u.sum()), n_tick=int(v.sum()), iguais=int(w.sum()), so_minuto=int((u & ~v).sum()), so_tick=int((v & ~u).sum()), trocou_ganho_por_perda=int((np.sign(Rm[w]) != np.sign(Rt[w])).sum()), total_minuto=np.nansum(Rm), total_tick=np.nansum(Rt), maior_dif=np.abs(Rm[w] - Rt[w]).max() if w.any() else np.nan)
def dia(z): return H.tarefa(z)
if __name__ == '__main__':
    pd.set_option('display.width', 260); parte = sys.argv[1]
    if parte == 'ab':
        with PP(3) as ex: am = pd.DataFrame(ex.map(ambiguo, [(a, p) for p in 'vmd' for a in C.ATIVOS])).round(4); Z = [y for x in ex.map(dia, [(a, p, c) for a in C.ATIVOS for p in 'vmd' for c in ('hoje', 'real')]) for y in x]
        am.to_csv('../colaboracao/resultados/T005_M15_ambiguos.csv', index=False); print(am.to_string(index=False)); L = []
        for nome, tf in (('M5+M15', (5, 15)), ('M1+M2+M5+M15', H.TF)):
            for p in 'vmd':
                for cu in ('hoje', 'real'):
                    g = [z for z in Z if z['p'] == p and z['c'] == cu and z['lim'] == 1 and z['tf'] in tf]; a = np.concatenate([np.full(len(z['t']), C.ATIVOS.index(z['at'])) for z in g]); t, d = (np.concatenate([z[k] for z in g]) for k in 'td'); x0, x1 = (int(pd.Timestamp(x).timestamp()) for x in H.PER[p][1:]); nd = (x1 - x0) // 86400
                    for modo in ('bruta', 'cadeia', 'janela'):
                        q = np.ones(len(t), bool) if modo == 'bruta' else distintas(a, d, t, modo); n = np.bincount(((t[q] - x0) // 86400).astype(int), minlength=nd)[:nd]; L.append(dict(cesta=nome, periodo=H.PER[p][0], custo=cu, contagem=modo, entradas=int(q.sum()), minimo=n.min(), mediana=np.median(n), media=n.mean(), pct_zero=100 * (n == 0).mean(), pct_10=100 * (n >= 10).mean(), pct_15=100 * (n >= 15).mean()))
        L = pd.DataFrame(L).round(2); L.to_csv('../colaboracao/resultados/T005_H4_distintas.csv', index=False); print(L.to_string(index=False))
    else:
        with PP(3) as ex: r = pd.DataFrame(ex.map(refaz, [(a, m) for m in MESES for a in C.ATIVOS])).round(3)
        r.to_csv('../colaboracao/resultados/T005_M15_ticks.csv', index=False); print(r.to_string(index=False)); print(r.select_dtypes('number').sum())
