#!/usr/bin/env python3
"""T034, rascunho 5: segundo programa, escrito por outro caminho (cada pernada resolvida sozinha, por busca nos vetores), para conferir o motor 74.
Uso: 75_t034_conferencia.py motor [sementes]. So precos inventados. Compara operacoes e fins, testa prefixo, casos montados e espelho."""
import sys, subprocess, tempfile, os, numpy as np
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
NYZ = ZoneInfo('America/New_York'); AT = 200; INF = 1 << 62


def fuso(ms):                                   # deslocamento de Nova York pela base de fusos do sistema, hora a hora
    h = ms // 3600000; u, inv = np.unique(h, return_inverse=True); o = np.array([int(datetime.fromtimestamp(int(x) * 3600, NYZ).utcoffset().total_seconds()) for x in u]); return ms + o[inv] * 1000


class Velas:
    def __init__(s, T, c, m):
        k = T // (m * 60000); ini = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); s.ini = ini; s.fim = np.r_[ini[1:], len(c)]; s.k = k[ini]; s.m = m
        s.h = np.maximum.reduceat(c, ini); s.l = np.minimum.reduceat(c, ini); s.o = c[ini]; s.c = c[s.fim - 1]; s.n = len(ini) - 1       # a ultima ainda esta aberta
        h, l = s.h, s.l; I = np.arange(2, max(2, s.n - 2))
        s.pt = np.array([i for i in I if h[i] >= max(h[i - 1], h[i - 2]) and h[i] > max(h[i + 1], h[i + 2])], int); s.pf = np.array([i for i in I if l[i] <= min(l[i - 1], l[i - 2]) and l[i] < min(l[i + 1], l[i + 2])], int)

    def ult(s, p, n): j = np.searchsorted(p, n - 2, 'right') - 1; return int(p[j]) if j >= 0 else -1        # ultimo pivo conhecido no fechamento de n


def primeiro(mask, i): j = np.flatnonzero(mask); return i + int(j[0]) if len(j) else None


def confere(T, bid, ask, est=1.0, ponto=.01):
    ask = bid + (ask - bid) * est; s = ask - bid; ny = fuso(T); mn = ny % 86400000 // 60000; wd = (ny // 86400000 + 4) % 7; N = len(T)
    sem = (wd == 6) | ((wd == 5) & (mn >= 990)) | ((wd == 0) & (mn < 1080)) | ((mn >= 990) & (mn < 1080)); sair = (wd == 6) | ((wd == 5) & (mn >= 1005)) | ((wd == 0) & (mn < 1080)) | ((mn >= 1005) & (mn < 1080)); dia = (ny + 7 * 3600000) // 86400000
    vira = np.flatnonzero(dia[1:] != dia[:-1]) + 1; R = []; F = []
    depois = lambda i: int(np.searchsorted(T, T[i] + AT))
    for d in (1, -1):
        c = d * bid; e = ask if d > 0 else -bid; x = bid if d > 0 else -ask; eo = s if d > 0 else 0 * s; xo = 0 * s if d > 0 else -s; SUB = {m: Velas(T, c, m) for m in (1, 5)}

        def filtro(i, ent, st, al):
            if sem[i]: return 'horario'
            q = ent - st
            return 'stop invalido' if not q > 0 else 'custo' if s[i] > .15 * q + 1e-9 else 'alvo curto' if al - ent < 1.5 * q - 1e-9 else ''

        def posicao(i, ent, st, al):            # i = tick da entrada. Devolve (tick, preco, motivo)
            a = i
            while a < N:
                b = min(N, a + 20000); z = (x[a:b] <= st) | sair[a:b] | ((x[a:b] >= al) & (np.arange(a, b) > i)); j = primeiro(z, a)
                if j is None: a = b; continue
                if x[j] <= st: m = 'stop'
                elif x[j] >= al and j > i: return j, al, 'alvo'
                else: m = 'tempo'
                q = depois(j); return (q, x[q], m) if q < N else None
            return None
        for tf in (1, 2, 15):
            V = Velas(T, c, tf); A = np.r_[V.h[0] - V.l[0], np.maximum(V.h[1:], V.c[:-1]) - np.minimum(V.l[1:], V.c[:-1])]; usado = -1; vivas = {}
            for t in range(16, V.n):
                p = V.ult(V.pt, t - 1)
                if p < 0 or p == usado or not (V.c[t] > V.h[p] and V.c[t - 1] <= V.h[p]): continue
                usado = p; w = V.l[p + 1:t + 1]; o = t - int(np.argmin(w[::-1])); i0 = V.fim[t]
                if vivas.get(o, -1) >= i0: continue
                O = V.l[o]; lim = [N]; j = np.searchsorted(vira, i0, 'right')
                if j < len(vira): lim.append(vira[j])
                pz = t + (30 if tf == 15 else 120)
                if pz < V.n: lim.append(V.fim[pz])
                b = min(lim); f = primeiro(c[i0:b] < O, i0); mot = 'fim do dia' if j < len(vira) and b == vira[j] else 'prazo da pernada'
                if f is not None: b, mot = f, 'furou a origem'
                # viva enquanto o fechamento usado na comparacao vier ate o tick da morte (o motor confere origem depois dos fechamentos)
                vivas[o] = b if f is not None else b - 1
                if b == N: mot = None
                a3 = 3 * A[t - 13:t + 1].sum() / 14; ident = f"{'C' if d > 0 else 'V'}{tf}-{(V.k[t] + 1) * tf * 60}"; pts = []; el = False; E = -1e300; us = [t] + [u for u in range(t + 1, min(V.n, pz + 1)) if V.fim[u] < b or (V.fim[u] == b and mot == 'furou a origem')]
                for u in us:
                    if u == t: ii = o + int(np.argmax(V.h[o:t + 1])); E = V.h[ii]; q = ii; m = True
                    else: m = V.h[u] > E; q = u if m else q; E = max(E, V.h[u])
                    era = el
                    if not el and E - O >= a3 - 1e-9: el = any(V.l[g + 1] > V.h[g - 1] for g in range(o + 1, u))
                    if el and (m or not era): pts.append((V.fim[u], E, V.ini[q] + int(np.argmax(c[V.ini[q]:V.fim[q]]))))
                if not pts: continue
                ql = V.ult(V.pf, o - 1); varreu = ql >= 0 and V.l[o] < V.l[ql] and V.c[o] > V.l[ql]; mc = us[-1]
                for de in (0, -25, -15, 10, 20):
                    z = de / 100
                    for nome, sub, bo, fu, sp in ((('A1', 0, .618, .618, .764), ('A2', 1, .5, .618, .764), ('C', 1, .5, .618, .764)) if tf < 15 else (('B5', 5, .618, .786, 1), ('B1', 1, .618, .786, 1))):
                        cn = nome + (f'{de:+d}' if de else ''); bo, fu, sp = bo + z, fu + z, sp + z; niv = lambda E, r: E - r * (E - O); fim = None; op = None
                        if nome == 'C' and not varreu: F.append((T[pts[0][0]], ident, cn, 'sem varredura')); continue
                        for g, (i, E, ip) in enumerate(pts):
                            prox = pts[g + 1][0] if g + 1 < len(pts) else b
                            if c[ip:i].min() <= niv(E, bo): fim = (i, 'tocou antes'); break
                            su = primeiro(c[i:prox] > E, i); su = prox if su is None else su
                            if nome == 'A1':
                                if i >= N: break
                                L, st, al = niv(E, bo) + eo[i], niv(E, sp) - s[i] + xo[i], E + xo[i]
                                if filtro(i, L, st, al): continue
                                can = [x_ for x_ in (su, prox if prox < N else N) if x_ < N]; h = primeiro(sem[i:b], i)
                                if h is not None: can.append(h)
                                cc = T[min(can)] + AT if can else INF; r = depois(i)
                                if r >= N or T[r] >= cc: continue
                                if e[r] <= L: fim = (r, 'preco ja passou do limite'); break
                                y = int(np.searchsorted(T, cc)) if cc < INF else N; h = primeiro(e[r + 1:y] <= L, r + 1)
                                if h is not None: op = (i, h, L, st, al); break
                                continue
                            k = primeiro(c[i:su] <= niv(E, bo), i)
                            if k is None: continue
                            vc = (T[k] // (tf * 60000) + (9 if nome[0] == 'B' else 6)) * tf * 60000; W = SUB[sub]; lim2 = [(b, mot)]
                            if nome[0] != 'B':
                                q = primeiro(c[k:b] <= niv(E, sp), k)
                                if q is not None: lim2.append((q, 'passou do stop'))
                            q = primeiro(c[k + 1:b] >= E, k + 1)
                            if q is not None: lim2.append((q, 'voltou a ponta'))
                            end, porque = min(lim2, key=lambda v: v[0]); u = int(np.searchsorted(W.fim, k, 'right')); sig = None
                            if nome == 'C':
                                lo, hi = niv(E, fu), niv(E, bo); nk = int(np.searchsorted(V.fim, k, 'right')); Z = [(V.h[y - 1], V.l[y + 1], y + 1) for y in range(o + 1, nk - 1) if V.l[y + 1] > V.h[y - 1]]; ob = [y for y in range(o, t + 1) if V.c[y] < V.o[y]]; Z += [(V.l[ob[-1]], V.h[ob[-1]], t)] if ob else []
                            while u < W.n:
                                r = W.fim[u]
                                antes = r < end or (r == end and porque != 'prazo da pernada' and porque != 'fim do dia')     # no mesmo tick o fechamento vem antes do descarte por preco
                                if not antes or r >= N: break
                                if (W.k[u] + 1) * sub * 60000 > vc: end, porque = r, 'prazo do gatilho'; break
                                if nome[0] == 'B': q = W.ult(W.pt, u - 1); ok = q >= 0 and W.k[q] * sub * 60000 >= T[ip] and W.c[u] > W.h[q]
                                else: ok = u >= 1 and W.c[u] > W.h[u - 1]
                                if ok and nome == 'C':
                                    nv = int(np.searchsorted(V.fim, r, 'right')); m = c[k:r].min(); ok = any(min(z1, hi) - max(z0, lo) >= ponto - 1e-9 and m <= min(z1, hi) and not (V.c[sb + 1:nv] < z0).any() for z0, z1, sb in Z)
                                if ok: sig = r; break
                                u += 1
                            if sig is None: fim = (end, porque) if porque else None; break
                            st = (c[k:sig].min() if nome[0] == 'B' else niv(E, sp)) - s[sig] + xo[sig]; al = E + xo[sig]; q = filtro(sig, e[sig], st, al)
                            if q: fim = (sig, q); break
                            r = depois(sig)
                            if r >= N: fim = None; op = 0; break
                            if x[r] <= st: fim = (r, 'stop ja passou no envio')
                            elif x[r] >= al: fim = (r, 'alvo ja passou no envio')
                            else: op = (sig, r, e[r], st, al)
                            break
                        else: fim = (b, mot) if mot else None
                        if op:
                            q = posicao(*op[1:])
                            if q: R.append((T[q[0]], ident, cn, d * op[2], d * op[3], d * op[4], d * q[1], q[2], (q[1] - op[2]) / (op[2] - op[3]), T[op[0]], T[op[1]]))
                        elif fim and fim[0] < N: F.append((T[fim[0]], ident, cn, fim[1]))
    return R, F


def roda(motor, T, b, a, est=1.0):
    with tempfile.TemporaryDirectory() as p:
        f = p + '/t.csv'; open(f, 'w').write('\n'.join(f'{t},{x:.2f},{y:.2f}' for t, x, y in zip(T, b, a)) + '\n'); L = subprocess.run([motor, f, str(est)], capture_output=True, text=True, check=True).stdout.splitlines()
    return L


def separa(L):
    R, F = [], []
    for l in L:
        v = l.split(';')
        if v[0] == 'T': R.append((int(v[1]), v[2], v[3], *map(float, v[4:8]), v[8], float(v[9]), int(v[10]), int(v[11])))
        elif v[4] == 'FIM': F.append((int(v[1]), v[2], v[3], v[5]))
    return R, F


def sorteio(sem, n=60000, ini='2026-03-05 12:00'):
    g = np.random.default_rng(sem); T = int(datetime.fromisoformat(ini).replace(tzinfo=timezone.utc).timestamp() * 1000) + np.cumsum(np.maximum(0, g.exponential(3500, n)).astype(np.int64)); h = np.repeat(g.normal(0, .035, n // 150 + 1), 150)[:n]; b = np.round(3500 + np.cumsum(g.normal(0, .16, n) + h), 2)
    s = np.round(np.where(g.random(n) < .02, .35, .06) + g.random(n) * .04, 2); return T, b, np.round(b + s, 2)


def iguais(X, Y, nums):
    kx = {(r[1], r[2]): r for r in X}; ky = {(r[1], r[2]): r for r in Y}; dif = [k for k in set(kx) | set(ky) if k not in kx or k not in ky or any((abs(p - q) > 2e-5) if isinstance(p, float) or isinstance(q, float) else p != q for p, q in zip(kx[k], ky[k]))]
    return dif, kx, ky


if __name__ == '__main__':
    motor = sys.argv[1]; A, B = map(int, (sys.argv[2] if len(sys.argv) > 2 else '1-4').split('-')); tot = [0, 0]; ruim = 0; mot = {}
    for sem in range(A, B + 1):
        T, b, a = sorteio(sem, ini=['2026-03-05 12:00', '2026-10-29 12:00', '2026-07-08 02:00'][sem % 3]); est = 1.5 if sem % 4 == 0 else 1.0; R, F = separa(roda(motor, T, b, a, est)); R2, F2 = confere(T, b, a, est)
        for nm, X, Y in (('operacoes', R, R2), ('fins', F, F2)):
            dif, kx, ky = iguais(X, Y, nm); assert len(kx) == len(X), 'chave repetida'
            if dif: ruim += len(dif); print(sem, nm, len(dif), 'diferentes'); [print('  motor', kx.get(k), '\n  outro', ky.get(k)) for k in dif[:3]]
        tot[0] += len(R); tot[1] += len(F)
        for r in F: mot[r[3]] = mot.get(r[3], 0) + 1
        for r in R: mot['saida ' + r[7]] = mot.get('saida ' + r[7], 0) + 1
    print('sementes', A, 'a', B, '| operacoes', tot[0], '| fins sem operacao', tot[1], '| diferentes', ruim); print(mot)
