#!/usr/bin/env python3
"""T005, hipotese H4: regra e criterio em colaboracao/tarefas/T005_hipotese_H4.md, publicados antes do teste. Uso: 52_hipotese_h4.py (ex/v = 2018-22, ex/m = 2023 a nov/2026, ex/d = dez/2026 com out e nov para aquecer)"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
MOD = ['Impulso e continuacao', 'Continuacao apos correcao', 'SMC completo (varredura + deslocamento)', 'BOS', 'CHoCH', 'Tendencia (EMA 9/20/50)', 'Rompimento de sessao', 'Rompimento de consolidacao']; TF = (1, 2, 5, 15)
PER = {'v': ('2018-22', '2018-01-01', '2023-01-01'), 'm': ('2023-26', '2023-01-02', '2026-12-01'), 'd': ('dez/2026', '2026-12-01', '2026-12-29')}
@njit(cache=True)
def opera(E, J, d, A, c, val, lim, sl, sw):
    """lim: 1 = ordem limite no recuo, 0 = mercado. Devolve R, minuto de entrada e de saida; -1 sem entrada; motivo: 0 entrou, 1 ocupado, 2 spread, 3 nao executou"""
    n = len(E); m = len(J); R = np.full(m, np.nan); I = np.full(m, -1); X = np.full(m, -1); W = np.zeros(m, np.int8); livre = -1
    for k in range(m):
        j = J[k]; D = d[k]; Q = 3 * A[k]
        if j >= n: W[k] = 3; continue
        if j <= livre: W[k] = 1; continue
        if not Q > 0 or E[j, 5] > .1 * Q: W[k] = 2; continue
        if lim:
            L = c[k] - D * .5 * A[k]; i = j; ok = False; fim = E[j, 0] + val * 60
            while i < n and E[i, 0] < fim:
                if (E[i, 8] <= L) if D > 0 else (E[i, 2] >= L): ok = True; break
                i += 1
            if not ok: W[k] = 3; livre = i - 1; continue
            e = min(L, E[i, 6]) if D > 0 else max(L, E[i, 1]); e0 = e
        else: i = j; e0 = E[j, 6] if D > 0 else E[j, 1]; e = e0 + D * sl * e0
        st = e0 - D * Q; tg = e0 + D * 5 * Q; a = i; x = np.nan
        while i < n:
            ab = E[i, 1] if D > 0 else E[i, 6]; pior = E[i, 3] if D > 0 else E[i, 7]; bom = E[i, 2] if D > 0 else E[i, 8]
            if i > a and E[i, 0] - E[a, 0] >= 86400: x = ab * (1 - D * sl); break
            if (pior - st) * D <= 0: x = (ab if i > a and (ab - st) * D < 0 else st) * (1 - D * sl); break
            if (bom - tg) * D >= 0 and (i > a or not lim): x = tg; break
            i += 1
        if i >= n: break
        livre = i; I[k] = a; X[k] = i; R[k] = ((x - e) * D - sw * e0 * (E[i, 0] - E[a, 0]) / 86400) / Q
    return R, I, X, W
def tarefa(z):
    at, p, c = z; E = C.carrega(at, p, C.HOJE[at] if c == 'hoje' else None); K = {m: C.velas(E, m) for m in (60, 240)}; ct = {m: C.contexto(K[m])['media'] for m in K}; o = []; t0, t1 = (int(pd.Timestamp(x).timestamp()) for x in PER[p][1:])
    for mn in TF:
        b = C.velas(E, mn); S = C.sinais(b)[0]; s = np.sum([S[k] for k in MOD], 0); al = np.any([S[k] > 0 for k in MOD], 0).astype(int) - np.any([S[k] < 0 for k in MOD], 0).astype(int); g1, g4 = (C.maior(b, K[m], ct[m]) for m in (60, 240)); f = b['t'] + mn * 60; hr = f % 86400 // 3600; ds = (f // 86400 + 3) % 7; w = (f >= t0) & (f < t1); u = w & (hr >= 7) & (hr < 20) & (ds < 5); bruto = u & (al != 0); i = np.flatnonzero(bruto & (g1 == al) & (g4 == al))
        for lim in (1, 0):
            R, I, X, W = opera(E, b['J'][i], al[i].astype(float), b['atr'][i], b['c'][i], 3 * mn, lim, .5e-4, C.SWAP); k = ~np.isnan(R)
            o.append(dict(at=at, p=p, c=c, tf=mn, lim=lim, velas=int(w.sum()), sinais=int(bruto.sum()), contexto=len(i), ocupado=int((W == 1).sum()), spread=int((W == 2).sum()), nao_exec=int((W == 3).sum()), t=E[I[k], 0], x=E[X[k], 0], d=al[i][k], R=R[k]))
    return o
tt = lambda s: s.mean() / s.std(ddof=1) * len(s) ** .5
def cesta(Z, tfs, lim, p, c, ats=C.ATIVOS):
    g = [z for z in Z if z['p'] == p and z['c'] == c and z['lim'] == lim and z['tf'] in tfs and z['at'] in ats]; D = pd.DataFrame(dict(a=np.repeat([z['at'] for z in g], [len(z['t']) for z in g]), **{k: np.concatenate([z[k] for z in g]) for k in 'txdR'})).sort_values('t'); a, z1 = (int(pd.Timestamp(x).timestamp()) for x in PER[p][1:]); nd = (z1 - a) // 86400; dia = np.bincount(((D.t.values - a) // 86400).astype(int), minlength=nd)[:nd]; ut = ((a // 86400 + np.arange(nd) + 3) % 7) < 5; sm = np.bincount(((D.t.values - a) // 604800).astype(int), D.R.values, (nd + 6) // 7); e = np.cumsum(D.sort_values('x').R.values); jun = D.sort_values(['a', 'd', 't']); novo = ~((jun.a == jun.a.shift()) & (jun.d == jun.d.shift()) & (jun.t - jun.t.shift() < 1800))
    return dict(entradas=len(D), R=D.R.mean(), acerto=100 * (D.R > 0).mean(), total=D.R.sum(), queda=(np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e]).max(), t=tt(sm), min=dia.min(), mediana=np.median(dia), media=dia.mean(), media_util=dia[ut].mean(), pct0=100 * (dia == 0).mean(), pct10=100 * (dia >= 10).mean(), pct15=100 * (dia >= 15).mean(), util10=100 * (dia[ut] >= 10).mean(), no_dia=100 * (D.t // 86400 == D.x // 86400).mean(), distintas_30min=100 * novo.mean()), sm
if __name__ == '__main__':
    with PP(4) as ex: Z = [y for x in ex.map(tarefa, [(a, p, c) for p in 'vmd' for a in C.ATIVOS for c in ('hoje', 'real')]) for y in x]
    L = []
    for nome, tfs, lim in (('M5+M15 limite (PRINCIPAL)', (5, 15), 1), ('M5+M15 mercado', (5, 15), 0), ('M1+M2+M5+M15 limite', TF, 1), ('M1+M2+M5+M15 mercado', TF, 0), *((f'M{m} {n}', (m,), l) for m in TF for l, n in ((1, 'limite'), (0, 'mercado')))):
        for c in ('hoje', 'real'):
            s = []
            for p in 'vmd': r, sm = cesta(Z, tfs, lim, p, c); s.append(sm); L.append(dict(cesta=nome, custo=c, periodo=PER[p][0], **r))
            L[-3]['t_juntos'] = L[-2]['t_juntos'] = tt(np.concatenate(s[:2]))
    L = pd.DataFrame(L).round(3); L.to_csv('../colaboracao/resultados/T005_H4_cestas.csv', index=False); pd.set_option('display.width', 250); print(L.to_string(index=False))
    F = pd.DataFrame([dict(ativo=z['at'], periodo=PER[z['p']][0], custo=z['c'], tempo=f"M{z['tf']}", entrada='limite' if z['lim'] else 'mercado', velas=z['velas'], sinais_no_horario=z['sinais'], com_contexto=z['contexto'], vaga_ocupada=z['ocupado'], spread_alto=z['spread'], nao_executou=z['nao_exec'], entradas=len(z['t']), media_R=z['R'].mean() if len(z['R']) else np.nan) for z in Z]).round(4); F.to_csv('../colaboracao/resultados/T005_H4_por_ativo.csv', index=False); print(F[(F.entrada == 'limite') & (F.custo == 'hoje')].to_string(index=False))
