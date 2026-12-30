#!/usr/bin/env python3
"""SO DIAGNOSTICO: imprime a ponta FINAL da pernada, que nao era conhecida na hora. Nao serve para medir; o motor causal e o 74.
T034: so a definicao da pernada (sem entrada, sem resultado). Uso: 73_t034_pernada.py ticks.zip inicio fim minutos [fuso UTC].
A pernada morre se furar a origem ou apos o prazo (120 candles em M1 e M2, 30 em M15); o toque na faixa, que congela a ponta, nao entra aqui.
Imprime cada pernada do trecho pedido. Le apenas o trecho pedido e as horas anteriores do mesmo dia para aquecer."""
import sys, numpy as np, pandas as pd


def velas(t, bid, m):
    k = t // (60 * m); g = pd.DataFrame({'k': k, 'b': bid}).groupby('k').b
    return pd.DataFrame({'o': g.first(), 'h': g.max(), 'l': g.min(), 'c': g.last()}).reset_index()


def espelha(V): return pd.DataFrame({'k': V.k, 'o': -V.o, 'h': -V.l, 'l': -V.h, 'c': -V.c})


def pernadas(V, prazo=120):
    """Lado da compra; a venda usa o preco espelhado. Devolve uma linha por BOS, com o candle em que ficou elegivel."""
    h, l, c = V.h.values, V.l.values, V.c.values; n = len(V)
    tr = np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1]); tr = np.r_[h[0] - l[0], tr]; atr = pd.Series(tr).rolling(14).mean().values
    piv = [i for i in range(2, n - 2) if h[i] >= h[i - 2] and h[i] >= h[i - 1] and h[i] > h[i + 1] and h[i] > h[i + 2]]
    R, usado, viva, P, j = [], -1, {}, [], 0
    for t in range(16, n):
        while j < len(piv) and piv[j] + 2 <= t - 1: P.append(piv[j]); j += 1
        if not P or P[-1] == usado or not (c[t] > h[P[-1]] and c[t - 1] <= h[P[-1]]): continue
        p = usado = P[-1]; o = max(i for i in range(p + 1, t + 1) if l[i] == l[p + 1:t + 1].min())
        if viva.get(o, -1) >= t: continue          # mesma origem de uma pernada ainda viva
        a = atr[t]; eleg = None; fim = min(n, t + prazo + 1); morte = fim
        for u in range(t, fim):
            if u > t and l[u] < l[o]: morte = u; break
            e = o + int(np.argmax(h[o:u + 1])); fvg = [i for i in range(o + 1, u) if l[i + 1] > h[i - 1]]
            if eleg is None and h[e] - l[o] >= 3 * a and fvg: eleg = (u, e, fvg[0], h[e])
            if eleg and h[u] > eleg[3]: eleg = (eleg[0], u, eleg[2], h[u])
        viva[o] = morte
        R.append((p, t, o, eleg, a, morte))
    return R


def teste():
    # pivo no candle 16 (h=110); rompe no 21. O pivo so pode ser usado depois do fechamento do 18
    b = [(100, 101, 99, 100)] * 14 + [(100, 104, 100, 103), (103, 107, 102, 106), (106, 110, 105, 108), (108, 109, 104, 105), (105, 106, 101, 102), (102, 105, 100, 104), (104, 109, 103.5, 108.5), (108.5, 116, 108, 115), (115, 121, 114, 120), (120, 124, 119, 123)]
    V = pd.DataFrame([(i, *x) for i, x in enumerate(b)], columns=list('kohlc')); R = pernadas(V); assert len(R) == 1, R
    p, t, o, e, a, m = R[0]; assert (p, t, o) == (16, 21, 19) and e and e[3] == 124, R
    W = V.copy(); W.loc[18, 'c'] = 111.; W.loc[18, 'h'] = 111.; assert all(x[0] != 16 or x[1] > 18 for x in pernadas(W))   # rompe antes de o pivo existir
    X = espelha(V); assert pernadas(espelha(X)) == R
    print('testes sinteticos: ok')


if __name__ == '__main__':
    teste()
    if len(sys.argv) > 4:
        i, f, m = pd.Timestamp(sys.argv[2]), pd.Timestamp(sys.argv[3]), int(sys.argv[4]); D = pd.read_csv(sys.argv[1], usecols=['Timestamp', 'Bid']); D = D[(D.Timestamp >= str(i.normalize())) & (D.Timestamp < str(f))]
        t = pd.to_datetime(D.Timestamp.str.slice(0, 19)).values.astype('datetime64[s]').astype(np.int64); V = velas(t, D.Bid.values, m); H = lambda j: pd.Timestamp(int(V.k[j]) * 60 * m, unit='s')
        for nome, sg, W in (('compra', 1, V), ('venda', -1, espelha(V))):
            for p, b, o, e, a, morte in pernadas(W, 30 if m == 15 else 120):
                if H(b) < i: continue
                orig = sg * W.l[o]; s = f'{nome} pivo {H(p):%H:%M} {sg * W.h[p]:.2f} | rompe {H(b):%H:%M} fecha {sg * W.c[b]:.2f} | origem {H(o):%H:%M} {orig:.2f} | 3 ATR {3 * a:.2f}'
                if e: x = sg * e[3]; q = lambda r: x - r * (x - orig); s += f' | elegivel no fechamento de {H(e[0]):%H:%M} | ponta {H(e[1]):%H:%M} {x:.2f} | 50% {q(.5):.2f} 61,8% {q(.618):.2f} 76,4% {q(.764):.2f}'
                else: s += ' | nao elegivel'
                print(s)
