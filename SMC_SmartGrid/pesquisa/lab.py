#!/usr/bin/env python3
"""Laboratorio de entradas: testa cada hipotese isolada, com as mesmas saidas e custos.
Sinal: somente velas fechadas. Entrada: abertura do minuto seguinte. Saida: minuto a minuto,
com o stop SEMPRE antes do alvo quando ambos cabem no mesmo minuto; gap executa na abertura."""
import numpy as np, pandas as pd, math, os
from numba import njit
D = os.environ.get('B', '.') + '/data/'
CUSTO = {'BTC': 5e-4 * 1.0, 'XAU': 1.5e-4}   # ida e volta (spread + slippage), fracao do preco
SWAP = 2e-4                                  # por dia em posicao, fracao do preco
FREQ = {'M5': 5, 'M30': 30, 'H1': 60, 'H4': 240}

def m1(arq, de, ate):
    c = D + arq + '.npy'
    if not os.path.exists(c): np.save(c, np.loadtxt(D + arq + '.csv', delimiter=','))
    a = np.load(c); t = a[:, 0]
    return a[(t >= pd.Timestamp(de).timestamp()) & (t < pd.Timestamp(ate).timestamp())]

def barras(a, mn):
    k = (a[:, 0] // (mn * 60)).astype(np.int64); ini = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); fim = np.r_[ini[1:], len(a)]
    return dict(t=k[ini] * mn * 60, o=a[ini, 1], h=np.maximum.reduceat(a[:, 2], ini), l=np.minimum.reduceat(a[:, 3], ini), c=a[fim - 1, 4],
                v=np.add.reduceat(a[:, 5], ini), prox=fim)       # prox = 1o minuto depois do fechamento

S = pd.Series
ema = lambda x, n: S(x).ewm(span=n, adjust=False).mean().values
def desl(x, k=1): r = np.full(len(x), np.nan); r[k:] = x[:-k]; return r
mx = lambda x, n: S(x).rolling(n).max().values
mn_ = lambda x, n: S(x).rolling(n).min().values

@njit(cache=True)
def estrutura(o, h, l, c, atr, N):
    """BOS, CHoCH, varredura, FVG e Order Block nas mesmas regras do robo (swing N, folga 0,1 ATR)."""
    n = len(c); bos = np.zeros(n); cho = np.zeros(n); swp = np.zeros(n); fvg = np.zeros(n); ob = np.zeros(n)
    rh = rl = np.nan; tr = 0; Z = np.zeros((40, 6)); nz = 0      # dir, topo, fundo, idade, tipo, ativo
    for i in range(2 * N + 15, n):
        a = atr[i]
        for k in range(40):                                      # retorno a zona: 1o toque com fechamento a favor
            if Z[k, 5] == 0: continue
            Z[k, 3] += 1; d = Z[k, 0]; T = Z[k, 1]; F = Z[k, 2]
            toque = l[i] <= T if d > 0 else h[i] >= F
            quebra = c[i] < F if d > 0 else c[i] > T
            if quebra or Z[k, 3] > 120: Z[k, 5] = 0
            elif toque:
                Z[k, 5] = 0
                if (c[i] - o[i]) * d > 0:
                    if Z[k, 4] == 0: fvg[i] = d
                    else: ob[i] = d
        if not np.isnan(rh):
            if h[i] > rh and c[i] < rh: swp[i] = -1
        if not np.isnan(rl):
            if l[i] < rl and c[i] > rl: swp[i] = 1
        for d in (1, -1):
            r = rh if d > 0 else rl
            if np.isnan(r) or (c[i] - r) * d <= 0.1 * a: continue
            if tr == -d: cho[i] = d
            else: bos[i] = d
            tr = d
            if d > 0: rh = np.nan
            else: rl = np.nan
            k = i                                                # Order Block
            for j in range(i - 1, max(0, i - 25), -1):
                if (d > 0 and l[j] < l[k]) or (d < 0 and h[j] > h[k]): k = j
            for j in range(k, max(0, k - 4), -1):
                if (c[j] - o[j]) * d < 0:
                    if ((c[i] - h[j]) if d > 0 else (l[j] - c[i])) >= 1.2 * a:
                        Z[nz % 40] = np.array([d, h[j], l[j], 0, 1, 1]); nz += 1
                    break
        if l[i] - h[i - 2] > 0.2 * a: Z[nz % 40] = np.array([1., l[i], h[i - 2], 0, 0, 1]); nz += 1
        elif l[i - 2] - h[i] > 0.2 * a: Z[nz % 40] = np.array([-1., l[i - 2], h[i], 0, 0, 1]); nz += 1
        p = i - N; hi = lo = True
        for j in range(1, N + 1):
            if h[p - j] >= h[p] or h[p + j] > h[p]: hi = False
            if l[p - j] <= l[p] or l[p + j] < l[p]: lo = False
        if hi: rh = h[p]
        if lo: rl = l[p]
    return bos, cho, swp, fvg, ob

def sinais(b, mins, macro=None):
    o, h, l, c, t, v = b['o'], b['h'], b['l'], b['c'], b['t'], b['v']; n = len(c)
    pc = desl(c); tr = np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc))); atr = S(tr).ewm(alpha=1 / 14, adjust=False).mean().values
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200); X = {}
    par = lambda up, dn: np.where(up, 1, 0) - np.where(dn, 1, 0)
    H20, L20, H55, L55 = desl(mx(h, 20)), desl(mn_(l, 20)), desl(mx(h, 55)), desl(mn_(l, 55))
    def novo(s): r = s.copy(); r[1:][s[1:] == s[:-1]] = 0; return r
    don = par(c > H20, c < L20); X['Donchian 20'] = novo(don); X['Donchian 55'] = novo(par(c > H55, c < L55))
    pb = par((e20 > e50) & (l <= e20) & (c > e20) & (c > o), (e20 < e50) & (h >= e20) & (c < e20) & (c < o)); X['Pullback EMA20/50'] = pb
    m, sd = S(c).rolling(20).mean().values, S(c).rolling(20).std().values; w = sd / m; q = desl(S(w).rolling(100).rank(pct=True).values)
    X['Compressao e expansao'] = novo(par((q < .2) & (c > m + 2 * sd), (q < .2) & (c < m - 2 * sd)))
    s = np.zeros(n); niv = d0 = 0; ate = -1
    nd = novo(don)
    for i in range(60, n):
        if d0 and i <= ate:
            if (c[i] - niv) * d0 < 0: d0 = 0
            elif ((l[i] - niv) if d0 > 0 else (niv - h[i])) <= .25 * atr[i] and (c[i] - o[i]) * d0 > 0: s[i] = d0; d0 = 0
        if nd[i]: d0 = nd[i]; niv = H20[i] if d0 > 0 else L20[i]; ate = i + 12
    X['Rompimento e reteste'] = s
    k = max(24, 1440 // mins); r = c - desl(c, k); vol = S(np.diff(c, prepend=c[0])).rolling(k * 5).std().values * math.sqrt(k)
    X['Momentum (1 dia ou 24 velas)'] = novo(par(r > vol, r < -vol))
    dia = t // 86400; tp = (h + l + c) / 3; cv = S(v).groupby(dia).cumsum().values; vw = S(tp * v).groupby(dia).cumsum().values / np.where(cv > 0, cv, 1)
    X['Reversao a VWAP'] = par((vw - c > 2 * atr) & (c > o), (c - vw > 2 * atr) & (c < o))
    hr = (t % 86400) // 3600; s = np.zeros(n); df = pd.DataFrame(dict(d=dia, h=h, l=l, hr=hr))
    for a0, a1, f in ((0, 7, 12), (7, 13, 18)):
        g = df[(hr >= a0) & (hr < a1)].groupby('d').agg(H=('h', 'max'), L=('l', 'min')); HH = S(dia).map(g.H).values; LL = S(dia).map(g.L).values
        z = par((hr >= a1) & (hr < f) & (c > HH), (hr >= a1) & (hr < f) & (c < LL)); z = np.where((hr >= a1) & (hr < f), z, 0)
        prim = (S(np.where(z != 0, 1, 0)).groupby(dia).cumsum().values == 1) & (z != 0); s = np.where(prim, z, s)
    X['Rompimento de sessao'] = s
    h20, l20 = mx(h, 20), mn_(l, 20); ph, pl = desl(h), desl(l); recU = mx(h20 - l, 5) / atr; recD = mx(h - l20, 5) / atr
    X['Continuacao apos correcao ATR'] = novo(par((e50 > e200) & (recU >= 2) & (c > ph) & (c < h20 - .5 * atr), (e50 < e200) & (recD >= 2) & (c < pl) & (c > l20 + .5 * atr)))
    if macro is not None: X['Pullback com tempo maior'] = np.where(pb == macro, pb, 0)
    bos, cho, swp, fvg, ob = estrutura(o, h, l, c, atr, 5); X.update({'SMC BOS': bos, 'SMC CHoCH': cho, 'SMC Varredura': swp, 'SMC FVG': fvg, 'SMC Order Block': ob})
    disp = par(c - o > 1.2 * atr, o - c > 1.2 * atr); X['SMC Deslocamento'] = disp
    rec = np.zeros(n)
    for k in range(1, 4): rec = np.where(rec == 0, desl(swp, k), rec)
    X['Varredura + deslocamento'] = np.where((disp != 0) & (np.nan_to_num(rec) == disp), disp, 0)
    pos = (c - mn_(l, 40)) / np.where(mx(h, 40) - mn_(l, 40) > 0, mx(h, 40) - mn_(l, 40), 1); eng = par((c > o) & (c > ph), (c < o) & (c < pl))
    X['SMC Premium/Discount'] = novo(par((pos < .5) & (eng > 0) & (e50 > e200), (pos > .5) & (eng < 0) & (e50 < e200)))
    for k in X: X[k] = np.nan_to_num(X[k]).astype(np.int64); X[k][:250] = 0
    return X, atr

@njit(cache=True)
def simular(M, prox, sig, atr, custo, swap, stopA, alvo, be, trailIni, trailA, parcR, maxmin):
    """Um trade por vez. alvo/be/trailIni/parcR em R (0 = desligado). Retorna [t, dir, R, MFE, MAE, minutos]."""
    out = []; livre = -1; N = len(M)
    for i in range(len(sig)):
        d = sig[i]; j = prox[i]
        if d == 0 or j >= N or j < livre or not atr[i] > 0: continue
        e = M[j, 1]; risco = stopA * atr[i]; sl = e - d * risco; tp = e + d * alvo * risco if alvo > 0 else 0.0; mfe = mae = 0.0; vol = 1.0; ganho = 0.0; k = j; px = 0.0
        while True:
            op, hi, lo = M[k, 1], M[k, 2], M[k, 3]; adv = lo if d > 0 else hi; fav = hi if d > 0 else lo
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 else sl; mae = min(mae, (px - e) * d); break
            mae = min(mae, (adv - e) * d); mfe = max(mfe, (fav - e) * d)
            if alvo > 0 and (fav - tp) * d >= 0: px = tp; break
            if parcR > 0 and vol == 1.0 and mfe >= parcR * risco: ganho += .3 * parcR; vol = .7
            if be > 0 and mfe >= be * risco: sl = max(sl * d, e * d) * d
            if trailIni > 0 and mfe >= trailIni * risco: sl = max(sl * d, (e + d * mfe) * d - trailA * atr[i]) * d
            k += 1
            if k >= N: px = M[N - 1, 4]; break
            if k - j >= maxmin: px = M[k, 1]; break
        R = ganho + vol * (px - e) * d / risco - (custo + swap * (M[min(k, N - 1), 0] - M[j, 0]) / 86400) * e / risco
        out.append((M[j, 0], float(d), R, mfe / risco, mae / risco, float(k - j))); livre = k + 1
    return np.array(out) if len(out) else np.zeros((0, 6))

SAIDAS = {  # stopA, alvo, be, trailIni, trailA, parcR
 '1R:1R': (2, 1, 0, 0, 0, 0), '1R:2R': (2, 2, 0, 0, 0, 0), '1R:3R': (2, 3, 0, 0, 0, 0), '2R + BE em 1R': (2, 2, 1, 0, 0, 0), '2R + parcial 30% em 1R': (2, 2, 0, 0, 0, 1),
 'Trailing 3 ATR desde o inicio': (2, 0, 0, 1e-9, 3, 0), 'Trailing 2 ATR apos 1,5R': (2, 0, 0, 1.5, 2, 0), 'Completa (parcial+BE+trailing)': (2, 0, 1, 1.5, 2, 1)}
def tst(r): return (len(r), r.mean(), r.mean() / r.std(ddof=1) * len(r) ** .5) if len(r) > 2 else (len(r), 0., 0.)
def preparar(arq, de, ate, tf):
    a = m1(arq, de, ate); b = barras(a, FREQ[tf]); g = barras(a, FREQ[tf] * 4)      # tempo maior: ultima vela ja FECHADA
    e = ema(g['c'], 50); inc = np.sign(e - desl(e, 3)); k = np.searchsorted(g['prox'], b['prox'], side='right') - 1
    mac = np.where(k >= 0, inc[np.maximum(k, 0)], 0); X, atr = sinais(b, FREQ[tf], mac); return a, b, X, atr
