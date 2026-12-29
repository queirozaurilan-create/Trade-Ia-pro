#!/usr/bin/env python3
"""V1.40: biblioteca dos modulos de tempo curto (M1 a H1). So sinais, contexto e saidas; nenhuma escolha e feita aqui.
Regra geral: so velas FECHADAS; topo e fundo so contam depois de confirmados; entrada no primeiro minuto depois do fechamento; stop conferido antes do alvo."""
import numpy as np, pandas as pd, os, glob, math
from numba import njit
B = os.environ['B']; TF = (1, 2, 3, 5, 15, 30, 60); ATIVOS = ('BTCUSDm', 'ETHUSDm', 'XAUUSDm'); HOJE = {'BTCUSDm': 1.2e-4, 'ETHUSDm': 4.5e-4, 'XAUUSDm': 7e-5}; SWAP = 2e-4; MAXMIN = 1440
S = pd.Series; ema = lambda x, n: S(x).ewm(span=n, adjust=False).mean().values; sma = lambda x, n: S(x).rolling(n).mean().values; mx = lambda x, n: S(x).rolling(n).max().values; mi = lambda x, n: S(x).rolling(n).min().values
def desl(x, k=1): r = np.full(len(x), np.nan); r[k:] = x[:-k]; return r
def carrega(at, pasta='m', custo=None):
    """E: t, bid o h l c, spread medio, ask abertura, ask max, ask min, ticks. custo: None = spread real; numero = spread fixo em fracao do preco."""
    x = np.vstack([np.load(f) for f in sorted(glob.glob(f'{B}/ex/{pasta}/{at}_*.npy'))]); x = x[np.argsort(x[:, 0], kind='stable')]
    if at == 'ETHUSDm': m = (x[:, 0] >= 1520673240) & (x[:, 0] < 1562889600); x[m, 1:9] *= 10      # de 10/03/2018 09:34 (nao ha registro das 07:01 as 09:33) a 11/07/2019 23:59 o arquivo publico traz o ETH dividido por 10
    if custo: s = x[:, 1] * custo; x[:, 5] = s; x[:, 6] = x[:, 1] + s; x[:, 7] = x[:, 2] + s; x[:, 8] = x[:, 3] + s
    return x
def velas(E, mn):
    k = (E[:, 0] // (mn * 60)).astype(np.int64); a = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); f = np.r_[a[1:], len(E)]; b = dict(mn=mn, t=k[a] * mn * 60, o=E[a, 1], h=np.maximum.reduceat(E[:, 2], a), l=np.minimum.reduceat(E[:, 3], a), c=E[f - 1, 4], v=np.add.reduceat(E[:, 9], a), prox=f)
    pc = desl(b['c']); W = lambda x: S(x).ewm(alpha=1 / 14, adjust=False).mean().values; tr = np.fmax(b['h'] - b['l'], np.fmax(abs(b['h'] - pc), abs(b['l'] - pc))); b['atr'] = W(tr); up = b['h'] - desl(b['h']); dn = desl(b['l']) - b['l']
    p = W(np.where((up > dn) & (up > 0), up, 0)); q = W(np.where((dn > up) & (dn > 0), dn, 0)); b['adx'] = W(100 * abs(p - q) / np.where(p + q > 0, p + q, 1)); fim = b['t'] + mn * 60
    j = f.copy(); ok = j < len(E); ok[ok] = E[j[ok], 0] - fim[ok] <= 120; b['J'] = np.where(ok, j, len(E)); return b                 # J = minuto da entrada; fora do ar = sem entrada
def maior(b, g, x): k = np.searchsorted(g['prox'], b['prox'], side='right') - 1; return np.where(k >= 0, np.nan_to_num(x)[np.maximum(k, 0)], 0)   # valor da ultima vela maior ja fechada
@njit(cache=True)
def smc(o, h, l, c, atr, N):
    """Estrutura confirmada (N velas de cada lado). bos, choch, varredura, fvg, ob: +1/-1 na vela do sinal; tend: direcao da ultima quebra; sh, sl: ultimo topo e fundo confirmados; rr: rompimento e reteste."""
    n = len(c); bos = np.zeros(n); cho = np.zeros(n); swp = np.zeros(n); fvg = np.zeros(n); ob = np.zeros(n); td = np.zeros(n); sh = np.full(n, np.nan); sl = np.full(n, np.nan); rr = np.zeros(n); Z = np.zeros((60, 6)); nz = 0; rh = rl = uh = ul = np.nan; tr = 0; rd = 0; rn = 0.; ri = -1
    for i in range(2 * N + 15, n):
        a = atr[i]
        for k in range(60):
            if Z[k, 5] == 0: continue
            Z[k, 3] += 1; d = Z[k, 0]; T = Z[k, 1]; F = Z[k, 2]
            if (c[i] < F if d > 0 else c[i] > T) or Z[k, 3] > 120: Z[k, 5] = 0
            elif (l[i] <= T if d > 0 else h[i] >= F):
                Z[k, 5] = 0
                if (c[i] - o[i]) * d > 0:
                    if Z[k, 4] == 0: fvg[i] = d
                    else: ob[i] = d
        if h[i] > uh and c[i] < uh: swp[i] = -1
        if l[i] < ul and c[i] > ul: swp[i] = 1
        if rd != 0:
            if i - ri > 24 or (c[i] - rn) * rd < -.25 * a: rd = 0
            elif ((l[i] - rn) if rd > 0 else (rn - h[i])) <= .25 * a and (c[i] - o[i]) * rd > 0 and (c[i] - rn) * rd > 0: rr[i] = rd; rd = 0
        for d in (1, -1):
            r = rh if d > 0 else rl
            if np.isnan(r) or (c[i] - r) * d <= .1 * a: continue
            if tr == -d: cho[i] = d
            else: bos[i] = d
            tr = d; rd = d; rn = r; ri = i
            if d > 0: rh = np.nan
            else: rl = np.nan
            for j in range(i - 1, max(0, i - 25), -1):
                if (c[j] - o[j]) * d < 0:
                    if ((c[i] - h[j]) if d > 0 else (l[j] - c[i])) >= 1.2 * a: Z[nz % 60, 0] = d; Z[nz % 60, 1] = h[j]; Z[nz % 60, 2] = l[j]; Z[nz % 60, 3] = 0; Z[nz % 60, 4] = 1; Z[nz % 60, 5] = 1; nz += 1
                    break
        g = 1. if l[i] - h[i - 2] > .2 * a else -1. if l[i - 2] - h[i] > .2 * a else 0.
        if g != 0: Z[nz % 60, 0] = g; Z[nz % 60, 1] = l[i] if g > 0 else l[i - 2]; Z[nz % 60, 2] = h[i - 2] if g > 0 else h[i]; Z[nz % 60, 3] = 0; Z[nz % 60, 4] = 0; Z[nz % 60, 5] = 1; nz += 1
        p = i - N; hi = lo = True
        for j in range(1, N + 1):
            if h[p - j] >= h[p] or h[p + j] > h[p]: hi = False
            if l[p - j] <= l[p] or l[p + j] < l[p]: lo = False
        if hi: rh = uh = h[p]
        if lo: rl = ul = l[p]
        td[i] = tr; sh[i] = uh; sl[i] = ul
    return bos, cho, swp, fvg, ob, td, sh, sl, rr
par = lambda u, d: np.where(u, 1, 0) - np.where(d, 1, 0)
def novo(s, k=1): r = s.copy(); r[k:][s[k:] == s[:-k]] = 0; return r
def rsi(c, n=14): d = np.diff(c, prepend=c[0]); W = lambda x: S(x).ewm(alpha=1 / n, adjust=False).mean().values; g, p = W(np.where(d > 0, d, 0)), W(np.where(d < 0, -d, 0)); return 100 - 100 / (1 + g / np.where(p > 0, p, 1e-12))
def sessoes(b):
    """Maxima e minima ja FORMADAS: Asia 0-7h, Londres 7-13h (UTC) e dia anterior. Valem so depois do fim da sessao."""
    d = b['t'] // 86400; hr = (b['t'] % 86400) / 3600; o = {}; D = pd.DataFrame(dict(d=d, h=b['h'], l=b['l'], hr=hr))
    for nm, a0, a1, f in (('asia', 0, 7, 13), ('londres', 7, 13, 20)): g = D[(D.hr >= a0) & (D.hr < a1)].groupby('d').agg(H=('h', 'max'), L=('l', 'min')); w = (hr >= a1) & (hr < f); o[nm] = np.where(w, S(d).map(g.H).values, np.nan), np.where(w, S(d).map(g.L).values, np.nan)
    g = D.groupby('d').agg(H=('h', 'max'), L=('l', 'min')); u = S(np.arange(len(g)), g.index); k = S(d).map(u).values.astype(int) - 1; o['ontem'] = np.where(k >= 0, g.H.values[np.maximum(k, 0)], np.nan), np.where(k >= 0, g.L.values[np.maximum(k, 0)], np.nan); return o
def sinais(b):
    """21 familias. Devolve {nome: vetor -1/0/+1} e o dicionario da estrutura."""
    o, h, l, c, v, A = (b[k] for k in ('o', 'h', 'l', 'c', 'v', 'atr')); n = len(c); X = {}; corpo = c - o; am = np.where(h - l > 0, h - l, 1e-12); e9, e20, e50 = ema(c, 9), ema(c, 20), ema(c, 50); bos, cho, swp, fvg, ob, td, sh, sl, rr = smc(o, h, l, c, A, 5 if b['mn'] < 15 else 3); d = b['t'] // 86400; ph, pl = desl(h), desl(l)
    X['BOS'], X['CHoCH'], X['Varredura de liquidez'], X['FVG'], X['Order Block'], X['Rompimento e reteste'] = bos, cho, swp, fvg, ob, rr
    disp = par(corpo > 1.2 * desl(A), corpo < -1.2 * desl(A)); X['Impulso e continuacao'] = disp
    r3 = np.max([np.nan_to_num(desl(np.where(swp > 0, 1, 0), k)) for k in (1, 2, 3)], 0) > 0, np.max([np.nan_to_num(desl(np.where(swp < 0, 1, 0), k)) for k in (1, 2, 3)], 0) > 0; X['SMC completo (varredura + deslocamento)'] = par(r3[0] & (disp > 0), r3[1] & (disp < 0))
    tl = td; X['Tendencia (EMA 9/20/50)'] = novo(par((e9 > e20) & (e20 > e50) & (c > ph) & (corpo > 0), (e9 < e20) & (e20 < e50) & (c < pl) & (corpo < 0)))
    X['Pullback EMA 20'] = novo(par((e20 > e50) & (e50 > desl(e50, 5)) & (l <= e20) & (c > e20) & (corpo > 0), (e20 < e50) & (e50 < desl(e50, 5)) & (h >= e20) & (c < e20) & (corpo < 0)))
    H20, L20 = desl(mx(h, 20)), desl(mi(l, 20)); X['Falso rompimento'] = par((mi(l, 3) < desl(L20, 2)) & (c > desl(L20, 2)) & (desl(c) <= desl(L20, 2)), (mx(h, 3) > desl(H20, 2)) & (c < desl(H20, 2)) & (desl(c) >= desl(H20, 2)))
    R = rsi(c); ext = (e20 - c) / A; X['Reversao apos exaustao'] = par((desl(mi(R, 3)) < 25) & (desl(mx(ext, 3)) > 2) & (corpo > 0) & (c > ph), (desl(mx(R, 3)) > 75) & (desl(mi(ext, 3)) < -2) & (corpo < 0) & (c < pl))
    lar = (H20 - L20) / A; X['Rompimento de consolidacao'] = novo(par((lar < 4) & (c > H20), (lar < 4) & (c < L20)))
    m, sd = sma(c, 20), S(c).rolling(20).std().values; q = desl(S(sd / m).rolling(200).rank(pct=True).values); X['Compressao e expansao'] = novo(par((q < .15) & (c > m + 2 * sd), (q < .15) & (c < m - 2 * sd)))
    big = mx(np.where(am > 2.5 * desl(A), 1, 0), 6); amp = mx(h, 8) - mi(l, 8); X['Retracao apos expansao'] = novo(par((big > 0) & (corpo > 0) & (c < mi(l, 8) + .5 * amp) & (c > ph) & (desl(c) < desl(o)) & (c < e20), (big > 0) & (corpo < 0) & (c > mi(l, 8) + .5 * amp) & (c < pl) & (desl(c) > desl(o)) & (c > e20)))
    k5 = desl(mx(h, 8)) - l; j5 = h - desl(mi(l, 8)); X['Continuacao apos correcao'] = novo(par((td > 0) & (mx(k5, 5) > 1.5 * A) & (c > ph) & (desl(c) < desl(o)), (td < 0) & (mx(j5, 5) > 1.5 * A) & (c < pl) & (desl(c) > desl(o))))
    X['Suporte e resistencia'] = par((abs(l - sl) < .25 * A) & (c > sl + .25 * A) & (corpo > .3 * am), (abs(h - sh) < .25 * A) & (c < sh - .25 * A) & (corpo < -.3 * am))
    tp = (h + l + c) / 3; cv = S(v).groupby(d).cumsum().values; vw = S(tp * v).groupby(d).cumsum().values / np.where(cv > 0, cv, 1); vz = np.sqrt(np.maximum(S(tp * tp * v).groupby(d).cumsum().values / np.where(cv > 0, cv, 1) - vw * vw, 0)); X['Retorno a VWAP'] = par((desl(l) < desl(vw - 2 * vz)) & (corpo > 0) & (c > ph) & (c < vw - vz), (desl(h) > desl(vw + 2 * vz)) & (corpo < 0) & (c < pl) & (c > vw + vz)); X['VWAP a favor (toque e volta)'] = novo(par((vw > desl(vw, 20)) & (l <= vw) & (c > vw) & (corpo > 0) & (desl(c) > desl(vw)), (vw < desl(vw, 20)) & (h >= vw) & (c < vw) & (corpo < 0) & (desl(c) < desl(vw))))
    ro = np.zeros(n); fa = np.zeros(n)
    for nm, (H, L) in sessoes(b).items(): z = par((c > H) & (desl(c) <= H), (c < L) & (desl(c) >= L)); ro = np.where(ro == 0, z, ro); w = par((l < L) & (c > L), (h > H) & (c < H)); fa = np.where(fa == 0, w, fa)
    X['Rompimento de sessao'], X['Captura nas maximas da sessao'] = ro, fa
    for k in X: X[k] = np.nan_to_num(X[k]).astype(np.int8); X[k][:300] = 0
    return X, dict(td=td, sh=sh, sl=sl, e20=e20, e50=e50, vw=vw)
def contexto(b): """Direcao de um tempo maior: media (EMA 50 e inclinacao) e estrutura (ultima quebra)."""; e = ema(b['c'], 50); _, _, _, _, _, td, _, _, _ = smc(b['o'], b['h'], b['l'], b['c'], b['atr'], 3); return {'media': par((b['c'] > e) & (e > desl(e, 3)), (b['c'] < e) & (e < desl(e, 3))), 'estrutura': td}
# saidas: stop, alvo e gestao. q = distancia do stop em preco (calculada fora). alvo: R fixo (>0), 0 = sem alvo, -1 = nivel de liquidez
SAIDAS = {'ATR1 1R': (1, 1, 0, 0, 0, 0), 'ATR1 2R': (1, 2, 0, 0, 0, 0), 'ATR2 1R': (2, 1, 0, 0, 0, 0), 'ATR2 1,5R': (2, 1.5, 0, 0, 0, 0), 'ATR2 2R': (2, 2, 0, 0, 0, 0), 'ATR2 3R': (2, 3, 0, 0, 0, 0), 'ATR3 1R': (3, 1, 0, 0, 0, 0), 'ATR3 2R': (3, 2, 0, 0, 0, 0), 'ATR3 5R': (3, 5, 0, 0, 0, 0),
 'EST 1R': ('e', 1, 0, 0, 0, 0), 'EST 2R': ('e', 2, 0, 0, 0, 0), 'EST 3R': ('e', 3, 0, 0, 0, 0), 'EST liquidez': ('e', -1, 0, 0, 0, 0), 'ATR2 trailing': (2, 0, 0, 1.5, 0, 0), 'ATR2 2R breakeven': (2, 2, 1, 0, 0, 0), 'ATR2 3R parcial': (2, 3, 1, 0, .5, 0), 'ATR2 mudanca de estrutura': (2, 0, 0, 0, 0, 1), 'ATR2 perda de forca': (2, 0, 0, 0, 0, 2)}
@njit(cache=True, nogil=True)
def opera(E, J, s, q, al, tgt, be, tr, pc, fl, desliz, maxmin):
    """Cada sinal isolado. fl: vetor por minuto (+1 sai da compra, -1 sai da venda, 2 os dois) na ABERTURA do minuto. be: em 1R o stop vai para a entrada + custo. tr: trailing de tr x q. pc: parcial em 1R.
    desliz: fracao do spread perdida a mais por operacao. Devolve R e minuto de saida."""
    n = len(s); R = np.full(n, np.nan); X = np.zeros(n, np.int64); N = len(E)
    for i in range(n):
        d = s[i]; j = J[i]; Q = q[i]
        if d == 0 or j >= N or not Q > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]; st = e - d * Q; tp = e + d * tgt * Q if tgt > 0 else al[i]; tem = tgt > 0
        if tgt < 0: tem = (tp - e) * d > .5 * Q; tp = tp if tem else e + d * 2 * Q; tem = True
        k = j; vol = 1.; g = 0.; pico = 0.; cu = E[j, 5]
        while True:
            if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
            else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
            if k > j and fl[k] != 0 and (fl[k] == 2 or fl[k] == d): px = op; break
            if (adv - st) * d <= 0: px = op if (op - st) * d < 0 and k > j else st; break
            if tem and (fav - tp) * d >= 0: px = tp; break
            f = (fav - e) * d; pico = max(pico, f)
            if pc > 0 and vol == 1. and f >= Q: g = pc * Q; vol = 1 - pc
            if be > 0 and pico >= be * Q and (e + d * cu - st) * d > 0: st = e + d * cu
            if tr > 0 and (e + d * (pico - tr * Q) - st) * d > 0: st = e + d * (pico - tr * Q)
            k += 1
            if k >= N: k = N - 1; px = E[k, 4]; break
            if k - j >= maxmin or E[k, 0] - E[k - 1, 0] > 14400: px = E[k, 1] if d > 0 else E[k, 6]; break
        R[i] = (g + vol * (px - e) * d - desliz * cu - SWAP * (E[k, 0] - E[j, 0]) / 86400 * e) / Q; X[i] = k
    return R, X
@njit(cache=True, nogil=True)
def fila(J, X, R, m, lim, frac):
    """Uma operacao por vez no modulo. m: mascara; frac: spread/stop de cada sinal (barra acima de lim). Devolve indices usados."""
    o = []; livre = -1
    for i in range(len(J)):
        if m[i] and R[i] == R[i] and J[i] > livre and frac[i] <= lim: o.append(i); livre = X[i]
    return np.array(o, np.int64) if len(o) else np.zeros(0, np.int64)
