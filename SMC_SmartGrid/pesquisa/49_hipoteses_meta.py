#!/usr/bin/env python3
"""Hipoteses H1 e H2 da Meta AI (T004_meta.md, 879db14), regras e reprovacao escritas por ela antes do teste. H1: BTC lidera, ETH atrasa (H4). H2: climax de volume com rejeicao (M15).
Entrada no 1o minuto apos o fechamento; compra no ask e venda no bid; stop conferido antes do alvo; deslize 0,005% por ponta, menos no alvo; swap 0,02% ao dia; 1 operacao por dia por ativo e uma posicao por vez.
Pontos em que o texto da H2 aceita duas leituras (ATR com ou sem a propria vela; sentido da vela pelo corpo ou pelo maior avanco) foram testados nas duas."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
@njit(cache=True)
def opera(E, J, d, q, alvo, tempo, lim, sl, sw):
    n = len(E); R = np.full(len(J), np.nan); livre = -1; dia = -1
    for k in range(len(J)):
        j = J[k]
        if j >= n or j <= livre or E[j, 0] // 86400 == dia: continue
        D = d[k]; e = E[j, 6] if D > 0 else E[j, 1]; Q = q[k] if q[k] > 0 else (e + q[k]) * D      # q > 0: distancia; q < 0: preco do stop com sinal trocado
        if Q <= 0 or E[j, 5] > lim * Q: continue
        dia = E[j, 0] // 86400; e0 = e; e += D * sl * e0; st = e0 - D * Q; tg = e0 + D * alvo * Q; x = np.nan; i = j
        while i < n:
            ab = E[i, 1] if D > 0 else E[i, 6]; pior = E[i, 3] if D > 0 else E[i, 7]; melhor = E[i, 2] if D > 0 else E[i, 8]
            if i > j and E[i, 0] - E[j, 0] >= tempo * 60: x = ab * (1 - D * sl); break
            if (pior - st) * D <= 0: x = (ab if (ab - st) * D < 0 and i > j else st) * (1 - D * sl); break
            if (melhor - tg) * D >= 0: x = tg; break
            i += 1
        if i >= n: break
        livre = i; R[k] = ((x - e) * D - sw * e0 * (E[i, 0] - E[j, 0]) / 86400) / Q
    return R
def h1(p, c):
    X = {a: C.carrega(a, p, C.HOJE[a] if c == 'hoje' else 1e-12 if c == 'zero' else None) for a in ('BTCUSDm', 'ETHUSDm')}; V = {}
    for a, E in X.items(): b, h = C.velas(E, 240), C.velas(E, 60); V[a] = b, C.maior(b, h, h['atr']), (b['c'] - C.desl(b['c']))
    (b, Ab, rb), (e, Ae, re) = V['BTCUSDm'], V['ETHUSDm']; k = np.searchsorted(b['t'], e['t']); k = np.minimum(k, len(b['t']) - 1); ig = b['t'][k] == e['t']; cont = np.r_[False, np.diff(e['t']) == 14400] & np.r_[False, np.diff(b['t']) == 14400][k]
    with np.errstate(all='ignore'): zb, ze = rb[k] / Ab[k], re / Ae
    s = np.flatnonzero(ig & cont & (abs(zb) >= 1.5) & (zb * ze > 0) & (abs(ze) <= .4 * abs(zb)) & (Ae > 0)); s = s[s > 30]; z = c == 'zero'; J = e['J'][s]; R = opera(X['ETHUSDm'], J, np.sign(zb[s]), Ae[s], 1.5, 720, 9., 0. if z else .5e-4, 0. if z else 2e-4); ok = ~np.isnan(R); return [('H1 BTC lidera ETH', 'ETHUSDm', p, c, X['ETHUSDm'][J[ok], 0], R[ok])]
def h2(a, p, c):
    E = C.carrega(a, p, C.HOJE[a] if c == 'hoje' else 1e-12 if c == 'zero' else None); b = C.velas(E, 15); o, h, l, cl, v = (b[x] for x in 'ohlcv'); med = C.desl(C.S(v).rolling(96).median().values); am = np.where(h > l, h - l, 1e-12); pos = (cl - l) / am; Z = []; z = c == 'zero'
    for na, A in (('ATR anterior', C.desl(b['atr'])), ('ATR com a vela', b['atr'])):
        for ns, u in (('corpo', np.sign(cl - o)), ('maior avanco', np.sign((h - o) - (o - l)))):
            s = np.flatnonzero((v >= 3 * med) & (h - l >= 2 * A) & (((u > 0) & (pos <= 1 / 3)) | ((u < 0) & (pos >= 2 / 3)))); s = s[s > 100]; D = -u[s]; st = np.where(D > 0, l[s] - .25 * A[s], h[s] + .25 * A[s]); J = b['J'][s]; R = opera(E, J, D, -st, 1., 240, .1, 0. if z else .5e-4, 0. if z else 2e-4); ok = ~np.isnan(R); Z.append((f'H2 {na}, {ns}', a, p, c, E[J[ok], 0], R[ok]))
    return Z
def tarefa(z): return h1(*z[1:]) if z[0] == 1 else h2(*z[1:])
if __name__ == '__main__':
    with PP(4) as ex: Z = [y for x in ex.map(tarefa, [(1, p, c) for p in 'vm' for c in ('zero', 'hoje', 'real')] + [(2, a, p, c) for a in ('BTCUSDm', 'ETHUSDm') for p in 'vm' for c in ('zero', 'hoje', 'real')]) for y in x]
    L = []
    for h in dict.fromkeys(z[0] for z in Z):
        for a in (['ETHUSDm'] if h[:2] == 'H1' else ['BTCUSDm', 'ETHUSDm', 'conjunto']):
            for p, i0, i1 in (('v', '2018-01-01', '2023-01-01'), ('m', '2023-01-02', '2026-12-01')):
                w = dict(hipotese=h, ativo=a, periodo='2018-22' if p == 'v' else '2023-26')
                for c in ('zero', 'hoje', 'real'):
                    g = [z for z in Z if z[0] == h and z[2] == p and z[3] == c and a in (z[1], 'conjunto')]; t, R = np.concatenate([z[4] for z in g]), np.concatenate([z[5] for z in g]); t0, t1 = (int(pd.Timestamp(x).timestamp()) for x in (i0, i1)); m = (t >= t0) & (t < t1); t, R = t[m], R[m]; s = np.bincount(((t - t0) // 604800).astype(int), R, (t1 - t0 - 1) // 604800 + 1); w.update({f'n_{c}': len(R), f'R_{c}': R.mean(), f't_{c}': s.mean() / s.std(ddof=1) * len(s) ** .5 if len(R) > 1 else np.nan})
                L.append(w)
    L = pd.DataFrame(L).round(3); L.to_csv('../colaboracao/resultados/V144_hipoteses_meta.csv', index=False); print(L.to_string(index=False))
