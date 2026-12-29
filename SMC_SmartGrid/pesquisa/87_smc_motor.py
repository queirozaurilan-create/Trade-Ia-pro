"""T027/T028: motor independente de SMC com ordem limitada. So velas fechadas; venda = preco espelhado, um codigo so.
Velas M1 em BID (t,o,h,l,c,volume,spread). Regra em colaboracao/tarefas/T027 e T028. Nao usa codigo do robo."""
import os, numpy as np
from numba import njit
ZONAS, ALVOS = ('FVG', 'OB', 'FIB'), ('LIQ', 'F180')
MAPA = {1: (5, 15), 2: (10, 30), 5: (15, 60), 15: (60, 240)}      # entrada -> (liquidez, contexto), em minutos
TICK = {'BTC': .01, 'ETH': .01, 'XAU': .001}; SLIP = 1e-4

def carrega(a, per, de=None, ate=None):
    d = np.loadtxt(f"{os.environ['B']}/exr/{a}USDm_{per}.csv", delimiter=',') if not os.path.exists(f := f"{os.environ['B']}/exr/{a}_{per}.npy") else np.load(f)
    if not os.path.exists(f): np.save(f, d)
    return d
def velas(d, m):
    k = d[:, 0].astype(np.int64) // (60 * m); i = np.r_[0, np.flatnonzero(np.diff(k)) + 1]; f = np.r_[i[1:], len(d)] - 1
    return dict(ab=k[i] * 60 * m, fe=(k[i] + 1) * 60 * m, o=d[i, 1], h=np.maximum.reduceat(d[:, 2], i), l=np.minimum.reduceat(d[:, 3], i), c=d[f, 4])
def espelha(b): return dict(ab=b['ab'], fe=b['fe'], o=-b['o'], h=-b['l'], l=-b['h'], c=-b['c'])
@njit(cache=True)
def wilder(h, l, c, p=14):
    a = np.empty(len(h)); a[0] = h[0] - l[0]
    for i in range(1, len(h)): tr = max(h[i], c[i - 1]) - min(l[i], c[i - 1]); a[i] = a[i - 1] + (tr - a[i - 1]) / min(i + 1, p)
    return a
@njit(cache=True)
def topos(x, L):    # indice p de topo: maior que os L da esquerda, maior ou igual aos L da direita; existe so no fechamento de p+L
    r = []
    for p in range(L, len(x) - L):
        ok = True
        for j in range(1, L + 1):
            if x[p - j] >= x[p] or x[p + j] > x[p]: ok = False; break
        if ok: r.append(p)
    return np.array(r, dtype=np.int64)
@njit(cache=True)
def morte(niv, ini, c, alto):   # primeira vela, a partir da confirmacao, que FECHA alem do nivel
    r = np.empty(len(niv), dtype=np.int64)
    for k in range(len(niv)):
        j = ini[k]
        while j < len(c) and not (c[j] > niv[k] if alto else c[j] < niv[k]): j += 1
        r[k] = j
    return r
def niveis(b, L=5):
    H, W = topos(b['h'], L), topos(-b['l'], L); s = []
    for p, x, alto in ((H, b['h'], True), (W, b['l'], False)):
        m = morte(x[p], p + 1, b['c'], alto); fe = np.r_[b['fe'], 1 << 60]; s.append((x[p], b['fe'][p + L], fe[m], p))
    return s        # topos e fundos: nivel, hora em que passa a existir, hora em que rompe, vela
@njit(cache=True)
def contexto(h, l, c, a, L, vale):   # +1/-1 no fechamento de cada vela; 0 sem rompimento nas ultimas `vale` velas
    n = len(h); d = np.zeros(n, np.int64); tp = fu = np.nan; q = 0; qi = -10**9
    for i in range(n):
        p = i - L
        if p >= L:
            A = B = True
            for j in range(1, L + 1):
                if h[p - j] >= h[p] or h[p + j] > h[p]: A = False
                if l[p - j] <= l[p] or l[p + j] < l[p]: B = False
            if A: tp = h[p]
            if B: fu = l[p]
        if c[i] > tp + .1 * a[i]: q = 1; qi = i; tp = np.nan
        elif c[i] < fu - .1 * a[i]: q = -1; qi = i; fu = np.nan
        d[i] = q if i - qi <= vale else 0
    return d
@njit(cache=True)
def acha(ab, fe, o, h, l, c, a, ctx, ti, fn, fc, fm, fid, tn, tc, tm, idade, zona, alvo):
    """compra. fn/fc/fm: fundos (nivel, existe desde, rompido em); tn/tc/tm: topos. ti: vela do ultimo topo interno confirmado ate i.
    Devolve S, limite, stop, alvo, id do fundo, vela S; e contagem de descartes."""
    r = []; cont = np.zeros(6, np.int64); n = len(c); nf = 0; nt = 0
    for i in range(20, n - 14):
        while nf < len(fc) and fc[nf] <= ab[i]: nf += 1
        best = -1; vist = 0; k = nf - 1
        while k >= 0 and vist < 20 and fe[i] - fc[k] <= idade:
            if fm[k] > ab[i]:
                vist += 1
                if l[i] < fn[k] and c[i] > fn[k] and (best < 0 or fn[k] < fn[best]): best = k
            k -= 1
        if best < 0 or ti[i] < 0: continue
        cont[0] += 1; K = h[ti[i]]
        if K <= c[i]: continue
        j = i + 1; ach = -1
        while j <= i + 12:
            if l[j] < l[i]: break
            if c[j] > K + .1 * a[j]:
                if c[j] - o[j] > 1.2 * a[j]: ach = j
                break
            j += 1
        if ach < 0: continue
        cont[1] += 1; s = j; lim = np.nan
        if zona == 0:
            for q in range(j - 1, i - 1, -1):
                if l[q + 1] - h[q - 1] >= .2 * a[j]: lim = l[q + 1]; break
            if np.isnan(lim) and l[j + 1] - h[j - 1] >= .2 * a[j + 1]: lim = l[j + 1]; s = j + 1
        elif zona == 1:
            for q in range(j - 1, i - 6, -1):
                if c[q] < o[q]: lim = h[q]; break
        topo = h[i]
        for q in range(i, s + 1): topo = max(topo, h[q])
        if zona == 2: lim = topo - .618 * (topo - l[i])
        if np.isnan(lim): continue
        cont[2] += 1
        if ctx[s] != 1: continue
        cont[3] += 1; st = l[i] - .1 * a[s]
        if not (st < lim < c[s]): continue
        if alvo == 1: tp = l[i] + 1.8 * (topo - l[i])
        else:
            tp = np.inf
            while nt < len(tc) and tc[nt] <= fe[s]: nt += 1
            q = nt - 1
            while q >= 0 and tc[q] > fe[s]: q -= 1
            while q >= 0 and fe[s] - tc[q] <= idade:
                if tm[q] > fe[s] and tn[q] > c[s] and tn[q] < tp: tp = tn[q]
                q -= 1
        if not np.isfinite(tp) or tp <= c[s] or tp - lim < 1.5 * (lim - st): continue
        cont[4] += 1; r.append((float(fe[s]), lim, st, tp, float(fid[best]), float(s)))
    return r, cont
@njit(cache=True)
def executa(t, o, h, l, c, sp, sg, S, lim, st, tp, valid, tick, slip, custo, fim):
    """Minuto pessimista. sg=+1 compra, -1 venda (precos reais). Devolve minuto do preenchimento (-1 nao), minuto da saida, R liquido, motivo.
    motivo: 1 alvo 2 stop 3 fim do dia 0 sem preencher 4 custo 5 horario 6 preco ja alem"""
    n = len(S); m = len(t); R = np.zeros((n, 4)); R[:, 0] = -1
    for k in range(n):
        i = np.searchsorted(t, S[k]); g = sg[k]; R[k, 1] = i
        if i >= m: R[k, 3] = 0; continue
        e0 = sp[max(i - 1, 0)] if custo else 0.; risco = (lim[k] - st[k]) * g
        if fim and (S[k] % 86400) >= 72000: R[k, 3] = 5; continue
        if custo and e0 + slip * lim[k] > .2 * risco: R[k, 3] = 4; continue
        px = o[i] + (e0 if g > 0 else 0.)
        if (px - lim[k]) * g <= 0 or (o[i] - st[k]) * g <= 0: R[k, 3] = 6; continue
        plano = risco + (slip * lim[k] if custo else 0.); on = False; dia = S[k] // 86400 * 86400 + 75300; sai = 0.; j = i
        while j < m:
            e = sp[j] if custo else 0.
            if fim and t[j] >= dia:
                if on: sai = o[j] + (e if g < 0 else 0.); R[k, 3] = 3
                break
            if not on and t[j] >= S[k] + valid: break      # minutos que faltam nos dados nao ressuscitam ordem vencida
            if g > 0: pior, mel, ab = l[j], h[j], o[j]; ent = l[j] + e <= lim[k] - max(.1 * e, tick)
            else: pior, mel, ab = h[j] + e, l[j] + e, o[j] + e; ent = h[j] >= lim[k] + max(.1 * e, tick)
            if not on:
                if not ent:
                    alv = h[j] >= tp[k] if g > 0 else l[j] <= tp[k]
                    if alv or t[j] + 60 >= S[k] + valid: break
                    j += 1; continue
                on = True; R[k, 0] = j
                if (pior - st[k]) * g <= 0: sai = st[k] if (ab - st[k]) * g > 0 else ab; R[k, 3] = 2; break
            else:
                if (pior - st[k]) * g <= 0: sai = st[k] if (ab - st[k]) * g > 0 else ab; R[k, 3] = 2; break
                if (mel - tp[k]) * g > 0: sai = tp[k]; R[k, 3] = 1; break
            j += 1
        R[k, 1] = min(j, m - 1)
        if on and R[k, 3] == 0: sai = c[m - 1]; R[k, 3] = 3
        if on: R[k, 2] = ((sai - lim[k]) * g - (slip * lim[k] if custo and R[k, 3] != 1 else 0.)) / plano
    return R
def sinais(d, T, zona, alvo, tick):
    """Todos os sinais elegiveis: S, direcao, limite, stop, alvo, id do fundo, ATR; e contagens."""
    P, Q = MAPA[T]; b0, p0, q0 = velas(d, T), velas(d, P), velas(d, Q); sai = []; ct = np.zeros(6, np.int64)
    for sg in (1, -1):
        b, p, q = (b0, p0, q0) if sg > 0 else (espelha(b0), espelha(p0), espelha(q0)); a = wilder(b['h'], b['l'], b['c'])
        cx = contexto(q['h'], q['l'], q['c'], wilder(q['h'], q['l'], q['c']), 5, 120); w = np.searchsorted(q['fe'], b['fe'], 'right') - 1; ctx = np.where(w >= 0, cx[np.maximum(w, 0)], 0)
        it = topos(b['h'], 2); w = np.searchsorted(it + 2, np.arange(len(a)), 'right') - 1; ti = np.where(w >= 0, it[np.maximum(w, 0)], -1) if len(it) else np.full(len(a), -1)
        (tn, tc, tm, _), (fn, fc, fm, fp) = niveis(p); r, k = acha(b['ab'], b['fe'], b['o'], b['h'], b['l'], b['c'], a, ctx, ti, fn, fc, fm, fp, tn, tc, tm, 480 * P * 60, zona, alvo); ct += k
        for S, L, st, tp, fi, s in r:
            if sg < 0: L, st, tp = -L, -st, -tp
            R = np.floor if sg > 0 else np.ceil; L = R(L / tick + 1e-9 * -sg) * tick; st = R(st / tick) * tick; tp = (np.ceil if sg > 0 else np.floor)(tp / tick) * tick
            sai.append((S, sg, L, st, tp, sg * (fi + 1), a[int(s)], abs(b['c'][int(s)])))
    x = np.array(sorted(sai)) if sai else np.zeros((0, 8)); return x, ct
def roda(d, x, T, tick, custo=True, fim=True): 
    return executa(d[:, 0], d[:, 1], d[:, 2], d[:, 3], d[:, 4], d[:, 6], x[:, 1], x[:, 0], x[:, 2], x[:, 3], x[:, 4], 12. * T * 60, tick, SLIP, custo, fim)
def fila(d, x, R):
    """Uma ordem ou posicao por vez; fundo gasto quando a ordem e enviada. Devolve indices das ordens enviadas."""
    livre = -1.; usado = set(); ok = []
    for k in range(len(x)):
        if R[k, 3] in (4, 5, 6) or x[k, 0] < livre or x[k, 5] in usado: continue
        usado.add(x[k, 5]); ok.append(k); livre = d[int(R[k, 1]), 0] + 60
    return np.array(ok, dtype=np.int64)
