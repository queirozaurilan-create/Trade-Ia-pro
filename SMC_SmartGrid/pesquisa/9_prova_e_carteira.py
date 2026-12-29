#!/usr/bin/env python3
"""Prova da regra congelada (impulso H1 + EMA50 do H4) em XRP e BNB, ativos nunca usados; depois carteira e bancas pequenas."""
import sys, importlib; sys.path.insert(0, 'pesquisa')
from lab import *; I = importlib.import_module('7_intradiario'); T8 = importlib.import_module('8_tempos_e_score')
P = {'2018-20': ('2018', '2021'), '2021-jun25': ('2021', '2025-07-01'), 'jul25-nov26': ('2025-06-01', '2026-12-01')}
print('PROVA (custo 0,08% e 0,16% ida e volta)'); tot = []
for at in ('XRP', 'BNB'):
    for p, (d, f) in P.items():
        a = m1(at, d, f); o = []
        for mn, e in ((60, True), (60, False), (240, False)):
            for c in (8e-4, 16e-4):
                b, s = T8.imp(a, mn, e); r = simular(a, b['prox'], s, b['atr'], c, SWAP, 2., 0., 0., 1e-9, 3., 0., 10 ** 9); x = r[:, 2]; o.append(f'{x.mean():+.3f}({tst(x)[2]:+.1f})')
                if mn == 60 and e and c == 8e-4: tot.append(x)
        print(f'{at} {p:<12} H1+EMA {o[0]} 2x {o[1]} | H1 sem EMA {o[2]} 2x {o[3]} | H4 {o[4]} 2x {o[5]}')
x = np.concatenate(tot); print('H1+EMA junto: n %d media %+.3f t %.2f' % tst(x))
# ---- carteira BTC+ETH de 2021 a nov/2026
def trades(at, mn, e, d='2020-10-01', f='2026-12-01'):
    a = m1('BTCUSDT' if at == 'BTC' else 'ETH', d if at == 'ETH' else '2021', f); b, s = T8.imp(a, mn, e); r = simular(a, b['prox'], s, b['atr'], I.C0[at], SWAP, 2., 0., 0., 1e-9, 3., 0., 10 ** 9)
    j = np.searchsorted(a[:, 0], r[:, 0]); k = np.searchsorted(b['t'] + mn * 60, r[:, 0], side='right') - 1; r = r[r[:, 0] >= pd.Timestamp('2021-03-01').timestamp()]; m = len(j) - len(r)
    return [(x[0], x[0] + x[5] * 60, x[2], 2 * b['atr'][q], at) for x, q in zip(r, k[m:])]
def banca(L, ini, risco, limite, lote={'BTC': .01, 'ETH': .1}):
    """Lote multiplo do minimo, sempre para baixo; resultado contado no fechamento; dia para ao atingir o limite de perda."""
    ev = sorted([(t[0], 1, i) for i, t in enumerate(L)] + [(t[1], 0, i) for i, t in enumerate(L)]); eq = pico = ini; dd = 0; ab = {}; dia = {}; rej = op = 0; base = ini; D = None; bloq = False
    for t, tipo, i in ev:
        q = int(t // 86400)
        if q != D: D = q; base = eq; bloq = False
        e, s, R, dist, at = L[i]
        if tipo:
            if bloq or eq <= 0: continue
            n = math.floor(eq * risco / 100 / dist / lote[at] + 1e-9) * lote[at]
            if n <= 0: rej += 1; continue
            ab[i] = n * dist; op += 1
        elif i in ab:
            g = R * ab.pop(i); eq += g; dia[q] = dia.get(q, 0) + g / base * 100; pico = max(pico, eq); dd = max(dd, 100 * (1 - eq / pico)); bloq = bloq or dia[q] <= -limite
    n = int((L_FIM - L_INI) / 86400); v = np.zeros(n); v[:len(dia)] = list(dia.values()); return dict(fim=eq, dd=dd, op=op, rej=rej, v=v, n=n, com=len(dia))
L_INI, L_FIM = pd.Timestamp('2021-03-01').timestamp(), pd.Timestamp('2026-12-01').timestamp()
A = trades('BTC', 60, True); C = trades('ETH', 60, True); H = trades('BTC', 240, False); G = trades('ETH', 240, False)
print('\nCARTEIRA mar/2021-nov/2026: retorno, queda, por ano, op/dia, dias + / - / sem fechamento, dias >2% >3% >5% >10%, pior dia')
def mostra(n, L, ini, r, lim):
    z = banca(L, ini, r, lim); v = z['v']; an = (max(z['fim'], .01) / ini) ** (365 / z['n']) - 1; print(f"{n:<26} US${ini:>6} risco {r}%: {100 * (z['fim'] / ini - 1):+7.1f}% DD {z['dd']:4.1f}% ano {100 * an:+5.1f}% op/dia {z['op'] / z['n']:.2f} recusadas {100 * z['rej'] / max(1, z['rej'] + z['op']):3.0f}% dias {100 * (v > 0).mean():.0f}/{100 * (v < 0).mean():.0f}/{100 * (v == 0).mean():.0f}% " + ' '.join(f'{100 * (v > k).mean():.1f}%' for k in (2, 3, 5, 10)) + f' pior {v.min():.1f}%')
for r, lim in ((.25, 1), (.5, 2), (1., 3)):
    for n, L in (('BTC H4 (atual)', H), ('BTC H1+EMA', A), ('BTC+ETH H1+EMA', A + C), ('BTC+ETH H4', H + G)): mostra(n, L, 100000, r, lim)
print()
for ini in (50, 100, 200, 500, 1000, 2342, 5000, 10000):
    for r, lim in ((.5, 2), (1., 3)): mostra('BTC+ETH H1+EMA', A + C, ini, r, lim)
print('\nPOR ANO, media R (BTC+ETH H1+EMA):'); Y = pd.DataFrame(A + C); y = pd.to_datetime(Y[0], unit='s').dt.year; print(Y.groupby(y)[2].agg(['size', 'mean', 'sum']).round(3).to_string())
r = Y[2].values; print('acerto %.1f%% PF %.2f n %d media %+.3f t %.2f' % (100 * (r > 0).mean(), r[r > 0].sum() / -r[r < 0].sum(), *tst(r)))
