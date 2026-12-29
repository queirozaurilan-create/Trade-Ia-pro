#!/usr/bin/env python3
"""V1.40: triagem. Uso: 33_triagem_curtos.py futuro | rodar. Preco Exness 2023 a nov/2026, spread de HOJE em todo o historico (a chance mais favoravel) e deslize de metade do spread.
Parte A: 21 modulos em cada tempo (M1 a H1). Parte B: cenario no tempo maior, preparo no do meio, gatilho no menor. Grava somas semanais de cada configuracao em cur/*.npz"""
import sys, importlib, os, time; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); from importlib import import_module; import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor as PP
B = C.B; T0 = int(pd.Timestamp('2023-01-02').timestamp()); NS = 204; OUT = f'{B}/cur'; NOMES = list(C.SAIDAS)
COMB = [(240, 60, 15), (240, 60, 5), (240, 15, 1), (60, 15, 5), (60, 5, 1), (60, 5, 2), (15, 5, 1), (15, 5, 2), (5, 2, 1)]
PREP = ['Varredura de liquidez', 'FVG', 'Order Block', 'Pullback EMA 20', 'Rompimento e reteste', 'BOS', 'CHoCH', 'Captura nas maximas da sessao', 'Falso rompimento', 'Reversao apos exaustao', 'Impulso e continuacao', 'Retorno a VWAP']; GAT = ['CHoCH', 'BOS', 'Impulso e continuacao', 'Varredura de liquidez', 'Tendencia (EMA 9/20/50)']
def saida_por_minuto(E, b, x, forca):
    """Sai na abertura do minuto seguinte ao fechamento: mudanca de estrutura contra, ou fechamento do outro lado da EMA 20."""
    f = np.zeros(len(E), np.int8); c = b['c']; z = np.where(c < x['e20'], 1, -1) if forca else np.where(x['td'] < 0, 1, np.where(x['td'] > 0, -1, 0)); m = C.novo(z.astype(np.int8)) if not forca else z
    j = b['prox']; ok = j < len(E); f[j[ok]] = m[ok]; return f
def estrut(b, s, n=10): lo, hi = C.mi(b['l'], n), C.mx(b['h'], n); return np.where(s > 0, lo - .2 * b['atr'], hi + .2 * b['atr'])
def prepara(E, b, s, A, ni, liq):
    """ordena o que cada saida precisa: distancia do stop em preco"""
    i = np.flatnonzero(s); d = s[i].astype(np.int8); J = b['J'][i]; ok = J < len(E); i, d, J = i[ok], d[ok], J[ok]; e = np.where(d > 0, E[J, 6], E[J, 1]); return i, d, J, A[i], np.maximum((e - ni[i]) * d, .5 * A[i]), liq[i]
def roda(E, P, fls, nm, desliz=.5):
    i, d, J, A, q, liq = P; st, tg, be, tr, pc, fl = C.SAIDAS[nm]; Q = q if st == 'e' else st * A; R, X = C.opera(E, J, d, Q, liq, float(tg), float(be), float(tr), float(pc), fls[fl], desliz, C.MAXMIN); return R, X, E[J, 5] / Q
def soma(E, J, R, k): w = ((E[J[k], 0] - T0) // 604800).astype(np.int64); g = (w >= 0) & (w < NS); return np.bincount(w[g], R[k][g], NS).astype(np.float32), np.bincount(w[g], minlength=NS).astype(np.int16)
def filtros(E, J, d, ctx, nomes_ctx):
    hr = (E[J, 0] % 86400) // 3600; o = {}
    for c in nomes_ctx:
        x = np.ones(len(J), bool) if c == '-' else ctx[c]
        for hn, h in (('dia todo', None), ('7-20h UTC', (hr >= 7) & (hr < 20))): o[c, hn] = x if h is None else x & h
    return o
def parteA(z):
    at, mn = z; t0 = time.time(); E = C.carrega(at, custo=C.HOJE[at]); b = C.velas(E, mn); X, x = C.sinais(b); G = {m: C.velas(E, m) for m in (15, 60, 240, 1440)}; K = {m: C.contexto(G[m]) for m in G}; al = {f'{n}{t}': C.maior(b, G[m], K[m][t]) for m, n in ((15, 'M15 '), (60, 'H1 '), (240, 'H4 '), (1440, 'D1 ')) for t in ('media', 'estrutura') if m > mn}
    al['H4+H1 media'] = np.where(al.get('H1 media', al['H4 media']) == al['H4 media'], al['H4 media'], 0); al['contra H1'] = -al['H1 media'] if 'H1 media' in al else -al['H4 media']; nc = ['-'] + [k for k in ('M15 estrutura', 'H1 media', 'H1 estrutura', 'H4 media', 'D1 media', 'H4+H1 media', 'contra H1') if k in al]
    fls = [np.zeros(len(E), np.int8), saida_por_minuto(E, b, x, 0), saida_por_minuto(E, b, x, 1)]; ID, W, Q, DIR = [], [], [], []; mid = (E[:, 1] + E[:, 6]) / 2; N = len(E)
    for fam, s in X.items():
        P = prepara(E, b, s, b['atr'], estrut(b, s), np.where(s > 0, C.mx(b['h'], 50), C.mi(b['l'], 50))); i, d, J, A = P[:4]
        if len(i) < 60: continue
        F = filtros(E, J, d, {k: al[k][i] == d for k in al}, nc)
        for h in (5, 15, 60, 240): k = np.minimum(J + h, N - 1); g = E[k, 0] - E[J, 0] < h * 90; m = (mid[k] - mid[J]) * d; DIR.append((at, mn, fam, h, g.sum(), 1e4 * (m / mid[J])[g].mean(), (m / A)[g].mean(), (E[J, 5] / A)[g].mean()))
        for nm in NOMES:
            R, X_, fr = roda(E, P, fls, nm)
            for (c, hn), m in F.items():
                for lim in (9., .1):
                    k = C.fila(J, X_, R, m, lim, fr)
                    if len(k) < 60: continue
                    r, n = soma(E, J, R, k); ID.append((at, 'A', mn, 0, 0, fam, '', c, hn, lim, nm)); W.append(r); Q.append(n)
    np.savez(f'{OUT}/A_{at}_{mn}.npz', W=np.array(W), N=np.array(Q)); pd.DataFrame(ID).to_pickle(f'{OUT}/A_{at}_{mn}.pkl'); pd.DataFrame(DIR).to_pickle(f'{OUT}/D_{at}_{mn}.pkl'); return f'A {at} M{mn}: {len(ID)} configs, {time.time() - t0:.0f}s'
def sinalB(b, g, sg, st):
    """gatilho do tempo menor ate 3 velas do meio depois do preparo, na mesma direcao; so o primeiro gatilho de cada preparo"""
    w = np.flatnonzero(sg); k = np.searchsorted(g['prox'][w], b['prox'], side='right') - 1; ok = k >= 0; k = np.maximum(k, 0); fim = b['t'] + b['mn'] * 60; ts = g['t'][w][k] + g['mn'] * 60; s = np.where(ok & (fim > ts) & (fim - ts <= 3 * g['mn'] * 60) & (st == sg[w][k]), st, 0); i = np.flatnonzero(s); p = np.r_[True, k[i][1:] != k[i][:-1]] if len(i) else np.zeros(0, bool); s[i[~p]] = 0; return s
def parteB(z):
    at, (T, M, L) = z; t0 = time.time(); E = C.carrega(at, custo=C.HOJE[at]); b, g, t = (C.velas(E, m) for m in (L, M, T)); Xl, xl = C.sinais(b); Xm, xm = C.sinais(g); K = C.contexto(t); al = {k: C.maior(b, t, K[k]) for k in K}; A = C.maior(b, g, g['atr']); hi, lo = C.maior(b, g, C.mx(g['h'], 20)), C.maior(b, g, C.mi(g['l'], 20)); fls = [np.zeros(len(E), np.int8), saida_por_minuto(E, g, xm, 0), saida_por_minuto(E, g, xm, 1)]; ID, W, Q = [], [], []
    for pr in PREP:
        for ga in GAT:
            s = sinalB(b, g, Xm[pr], Xl[ga]); P = prepara(E, b, s, A, estrut(b, s, 15), np.where(s > 0, hi, lo)); i, d, J = P[:3]
            if len(i) < 60: continue
            F = filtros(E, J, d, {k: al[k][i] == d for k in al}, ['-', 'media', 'estrutura'])
            for nm in NOMES:
                R, X_, fr = roda(E, P, fls, nm)
                for (c, hn), m in F.items():
                    for lim in (9., .1):
                        k = C.fila(J, X_, R, m, lim, fr)
                        if len(k) < 60: continue
                        r, n = soma(E, J, R, k); ID.append((at, 'B', T, M, L, pr, ga, c, hn, lim, nm)); W.append(r); Q.append(n)
    np.savez(f'{OUT}/B_{at}_{T}_{M}_{L}.npz', W=np.array(W), N=np.array(Q)); pd.DataFrame(ID).to_pickle(f'{OUT}/B_{at}_{T}_{M}_{L}.pkl'); return f'B {at} {T}/{M}/{L}: {len(ID)} configs, {time.time() - t0:.0f}s'
def vai(z):
    p = f'{OUT}/' + (f'A_{z[1]}_{z[2]}' if z[0] == 'A' else f'B_{z[1]}_{z[2][0]}_{z[2][1]}_{z[2][2]}') + '.npz'
    return 'ja existe ' + p if os.path.exists(p) else parteA(z[1:]) if z[0] == 'A' else parteB(z[1:])
def futuro(at):
    """esconde o futuro em 6 cortes: nenhum sinal, contexto ou gatilho anterior ao corte pode mudar"""
    E = C.carrega(at)[:400000]; o = 0; tot = 0
    def tudo(E):
        r = {}; V = {m: C.velas(E, m) for m in (1, 2, 3, 5, 15, 30, 60, 240)}; Y = {}
        for m in V:
            if m < 240: Y[m] = C.sinais(V[m])[0]; r.update({(m, f): (V[m]['t'] + m * 60, s) for f, s in Y[m].items()})
        for m in (15, 60, 240):
            for k, v in C.contexto(V[m]).items(): r['ctx', m, k] = (V[1]['t'] + 60, C.maior(V[1], V[m], v))
        for T, M, L in COMB:
            for p in ('FVG', 'Varredura de liquidez'): r['B', M, L, p] = (V[L]['t'] + L * 60, sinalB(V[L], V[M], Y[M][p], Y[L]['CHoCH']))
        return r
    Z = tudo(E)
    for ct in (150001, 200017, 250111, 300203, 350333, 390007):
        lim = E[ct, 0]
        for k, (t, s) in tudo(E[:ct]).items(): g = t <= lim - 60; T, Sg = Z[k]; v = np.searchsorted(T, t[g]); o += int((Sg[v] != s[g]).sum()); tot += int(g.sum())
    return at, o, tot
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with PP(3 if sys.argv[1] == 'futuro' else 4) as ex:
        if sys.argv[1] == 'futuro': [print(f'{a}: {o} valores mudaram em {t}', flush=True) for a, o, t in ex.map(futuro, C.ATIVOS)]
        else:
            Z = [('B', a, c) for c in COMB for a in C.ATIVOS] + [('A', a, m) for m in C.TF for a in C.ATIVOS]
            for r in ex.map(vai, Z): print(r, flush=True)
