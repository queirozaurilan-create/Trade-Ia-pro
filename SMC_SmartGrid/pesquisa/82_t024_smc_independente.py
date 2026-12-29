#!/usr/bin/env python3
"""T024 parte 2: BOS, CHoCH, FVG e varredura de topo/fundo reescritos do zero, a partir da definicao, contra os eventos que o motor do robo emitiu.
Uso: 82_t024_smc_independente.py velas_m1.csv eventos.txt FVG_MIN INICIO"""
import sys, numpy as np, pandas as pd
m = pd.read_csv(sys.argv[1], header=None, names='t o h l c v s'.split()); fm = float(sys.argv[3]); ini = pd.Timestamp(sys.argv[4]).timestamp()
q = m.groupby(m.t // 300 * 300).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last')); t = q.index.values; o, h, l, c = q.values.T; n = len(q)
tr = np.r_[h[0] - l[0], np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1])]; atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
def pivos(L):   # confirmado L velas depois; empate a direita e aceito, a esquerda nao
    H = pd.Series(h); W = pd.Series(l); ph = (h > H.shift(1).rolling(L).max()) & (h >= H[::-1].shift(1).rolling(L).max()[::-1]); pl = (l < W.shift(1).rolling(L).min()) & (l <= W[::-1].shift(1).rolling(L).min()[::-1]); return ph.values, pl.values
meu = set(); sw = set()
for L, ext in ((2, 0), (5, 1)):
    ph, pl = pivos(L); alvo = {1: None, -1: None}; tend = 0; liq = []
    for i in range(L, n):
        if ext:
            for z in liq:
                if (h[i] - z[0] if z[1] > 0 else z[0] - l[i]) > 0:
                    if (z[0] - c[i]) * z[1] > 0: sw.add((t[i], -z[1])); z[2] = 0
                    elif (c[i] - z[0]) * z[1] > .1 * atr[i]: z[2] = 0
            liq = [z for z in liq if z[2]]
        for d in (1, -1):
            if alvo[d] is not None and (c[i] - alvo[d]) * d > .1 * atr[i]: meu.add((t[i], 1 if tend == -d else 0, d, ext, round(alvo[d], 2))); tend = d; alvo[d] = None
        if ph[i - L]: alvo[1] = h[i - L]; liq.append([h[i - L], 1, 1])
        if pl[i - L]: alvo[-1] = l[i - L]; liq.append([l[i - L], -1, 1])
fv = {(t[i], d) for i in range(2, n) for d in (1, -1) if (g := (l[i] - h[i - 2] if d > 0 else l[i - 2] - h[i])) >= fm * atr[i] and g > 0 and (c[i - 1] - o[i - 1]) * d > 0}
R = [x.strip().split('|') for x in open(sys.argv[2])]; ev = [r for r in R if r[1] != 'Z']; zo = [r for r in R if r[1] == 'Z']; fim = max(int(r[0]) for r in R) - 600
f = lambda S: {x for x in S if ini <= x[0] <= fim}
EA = f({(int(r[1]), int(r[2]), int(r[3]), int(r[4]), round(float(r[5]), 2)) for r in ev if r[2] != '2'}); ES = f({(int(r[1]), int(r[3])) for r in ev if r[2] == '2'}); EF = f({(int(r[3]), int(r[5])) for r in zo if r[4] == '0'})
for nome, a, b in (('BOS/CHoCH', f(meu), EA), ('FVG', f(fv), EF)): print(f'{nome}: independente {len(a)}, robo {len(b)}, iguais {len(a & b)}, so independente {len(a - b)}, so robo {len(b - a)}'); print('   exemplos', sorted(a - b)[:3], sorted(b - a)[:3])
s = f(sw); print(f'Varredura de topo/fundo: independente {len(s)}, contidas no robo {len(s & ES)}; robo tem {len(ES)} (soma niveis do dia e das sessoes)')
print('Evento datado antes de existir (olhar o futuro):', sum(int(r[0]) < int(r[1]) + 300 for r in ev))
