#!/usr/bin/env python3
"""T008/H6: regra e criterio em colaboracao/tarefas/T008_hipotese_H6_compressao_volume.md, publicados antes do teste. Uso: B=<pasta> 59_h6_compressao_volume.py (dentro de pesquisa/)"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
S = pd.Series; ts = lambda x: int(pd.Timestamp(x).timestamp()); PER = {'v': ('2018-22', '2018-01-01', '2023-01-01'), 'm': ('2023-nov/26', '2023-01-01', '2026-12-01'), 'd': ('dez/26 ate 28', '2026-12-01', '2026-12-29')}; LOTE = {'BTCUSDm': .01, 'ETHUSDm': .1, 'XAUUSDm': 1.}   # menor posicao, em unidades do ativo (US$ por US$ 1 de variacao)
@njit(cache=True)
def opera(E, J, s, A, c, H, L, f, mn, ouro, sl):
    """Saida: indice do sinal, R, minuto de entrada e de saida, falso rompimento. Uma posicao por vez."""
    o = []; livre = -1; n = len(E); fecha = 75300 if ouro else 86100
    for i in range(len(s)):
        D = float(s[i]); j = J[i]; Q = A[i]
        if D == 0 or j >= n or j <= livre or not Q > 0: continue
        h = E[j, 0] % 86400
        if (74400 <= h < 79200) if ouro else h >= 85200: continue
        if E[j, 6] - E[j, 1] > .1 * Q: continue
        e = E[j, 6] if D > 0 else E[j, 1]; st = e - D * Q; tg = e + D * 2 * Q; fim = E[j, 0] - h + fecha
        if fim <= E[j, 0]: fim += 86400
        k = j; alvo = False
        while True:
            ab = E[k, 1] if D > 0 else E[k, 6]; pior = E[k, 3] if D > 0 else E[k, 7]; bom = E[k, 2] if D > 0 else E[k, 8]
            if k > j and E[k, 0] >= fim: x = ab; break
            if (pior - st) * D <= 0: x = ab if k > j and (ab - st) * D < 0 else st; break
            if (bom - tg) * D >= 0: x = tg; alvo = True; break
            if k + 1 >= n: x = E[k, 4]; break
            k += 1
        custo = sl * e * (1 if alvo else 2); livre = k; falso = 0
        for q in range(1, 4):
            if i + q >= len(c) or (alvo and E[k, 0] < f[i + q]): break
            if (c[i + q] <= H[i]) if D > 0 else (c[i + q] >= L[i]): falso = 1; break
        o.append((float(i), ((x - e) * D - custo) / Q, float(j), float(k), float(falso), Q + 2 * sl * e))
    return np.array(o) if len(o) else np.zeros((0, 6))
def tarefa(z):
    at, p, cst = z; E = C.carrega(at, p, C.HOJE[at] if cst == 'nov/26' else None); t0, t1 = ts(PER[p][1]), ts(PER[p][2]); out = []
    for mn in (5, 15):
        b = C.velas(E, mn); h, l, c, v, A = (b[k] for k in 'h l c v atr'.split()); H, L = C.desl(C.mx(h, 20)), C.desl(C.mi(l, 20)); f = b['t'] + mn * 60
        br = np.where(c > H, 1, 0) - np.where(c < L, 1, 0); g = br.copy(); g[1:][br[1:] == br[:-1]] = 0; g[:300] = 0; g[(b['t'] < t0) | (f >= t1)] = 0
        m = S(c).rolling(20).mean(); sd = S(c).rolling(20).std(ddof=0); em = S(c).ewm(span=20, adjust=False).mean(); a = S(A); sq = ((m + 2 * sd < em + 1.5 * a) & (m - 2 * sd > em - 1.5 * a)).astype(float); lar = 4 * sd / m
        comp = (sq.rolling(3).sum().shift(1) == 3) & (lar < lar.shift(1).rolling(200).quantile(.2)).shift(1, fill_value=False); vol = S(v).values > 1.5 * C.desl(S(v).rolling(20).mean().values)
        for nm, k in (('A gatilho', True), ('B compressao', comp.values), ('C volume', vol), ('D os dois', comp.values & vol)):
            s = np.where(k, g, 0).astype(np.int64); r = opera(E, b['J'], s, A, c, H, L, f, mn, at == 'XAUUSDm', 5e-5); u = r[:, 5] * LOTE[at]
            out.append(pd.DataFrame(dict(t=E[r[:, 2].astype(int), 0], x=E[r[:, 3].astype(int), 0], R=r[:, 1], falso=r[:, 4], usd=u)).assign(ativo=at, p=p, custo=cst, tf=mn, versao=nm, sinais=int((s != 0).sum())))
    return pd.concat(out)
def sem(x, p): a, b = ts(PER[p][1]), ts(PER[p][2]); return np.bincount(((x.t.values - a) // 604800).astype(int), x.R.values, (b - a + 604799) // 604800)
tt = lambda w: w.mean() / w.std(ddof=1) * len(w) ** .5
if __name__ == '__main__':
    with PP(4) as ex: X = pd.concat(ex.map(tarefa, [(a, p, c) for p in 'vmd' for a in C.ATIVOS for c in ('epoca', 'nov/26')]), ignore_index=True)
    T = []
    for (tf, vs, cst), g in X.groupby(['tf', 'versao', 'custo']):
        w = []
        for p in 'vmd':
            y = g[g.p == p]; d = pd.to_datetime(y.t, unit='s').dt.normalize().value_counts().reindex(pd.date_range(PER[p][1], PER[p][2], inclusive='left'), fill_value=0); u = d[d.index.dayofweek < 5]; w.append(sem(y, p)); e = np.cumsum(y.sort_values('x').R.values); k = y[y.usd <= .0025 * 2342]
            T.append(dict(tf=f'M{tf}', versao=vs, custo=cst, periodo=PER[p][0], n=len(y), R=y.R.mean(), t=tt(w[-1]), acerto=100 * (y.R > 0).mean(), falsos=100 * y.falso.mean(), dia_util=u.mean(), fds=d[d.index.dayofweek > 4].mean(), util0=100 * (u == 0).mean(), util10=100 * (u >= 10).mean(), util15=100 * (u >= 15).mean(), queda_R=(np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e]).max(), cabe_2342=100 * len(k) / max(1, len(y)), R_cabe=k.R.mean(), t_juntos=tt(np.concatenate(w[:2])) if p == 'm' else np.nan))
    T = pd.DataFrame(T).round(3); pd.set_option('display.width', 250); T.to_csv('../../colaboracao/resultados/T008_h6_cestas.csv', index=False)
    G = X.groupby(['tf', 'versao', 'custo', 'p', 'ativo']).agg(n=('R', 'size'), R=('R', 'mean'), usd=('usd', 'median')).round(3).reset_index(); G.to_csv('../../colaboracao/resultados/T008_h6_por_ativo.csv', index=False)
    print(T.to_string(index=False)); print(G[(G.tf == 5) & (G.versao == 'D os dois')].to_string(index=False))
