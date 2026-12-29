#!/usr/bin/env python3
"""V1.40: tenta derrubar o quase aprovado (BTC, impulso no M15 e gatilho de impulso no M5, EMA 50 do H1 a favor, 7-20h UTC). Vizinhos de cada parametro, custo, atraso, lado, horario e saidas; 2018-22 e 2023-26."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd; from concurrent.futures import ProcessPoolExecutor as PP
C.SAIDAS.update({'ATR3 3R': (3, 3, 0, 0, 0, 0), 'ATR2,5 4R': (2.5, 4, 0, 0, 0, 0), 'ATR3 sem alvo': (3, 0, 0, 0, 0, 0), 'ATR4 2R': (4, 2, 0, 0, 0, 0)}); L4 = ['ATR3 2R', 'ATR3 5R', 'ATR2 3R', 'ATR2 mudanca de estrutura']
BASE = dict(cm=1.2, cl=1.2, jan=3, ema=50, inc=3, h0=7, h1=20, lado=0, atraso=0, cus=1., des=.5, so15=False, sai=L4)
VAR = {'base': {}, 'corpo M15 1,0': dict(cm=1.), 'corpo M15 1,5': dict(cm=1.5), 'corpo M5 1,0': dict(cl=1.), 'corpo M5 1,5': dict(cl=1.5), 'espera 1 vela': dict(jan=1), 'espera 2 velas': dict(jan=2), 'espera 5 velas': dict(jan=5), 'EMA 20': dict(ema=20), 'EMA 100': dict(ema=100), 'sem inclinacao': dict(inc=0), 'sem H1': dict(ema=0), 'dia todo': dict(h0=0, h1=24), 'fora de 7-20h': dict(h0=20, h1=7), '7-13h': dict(h1=13), '13-20h': dict(h0=13), 'so compra': dict(lado=1), 'so venda': dict(lado=-1), 'atraso 1 min': dict(atraso=1), 'atraso 5 min': dict(atraso=5), 'custo 2x': dict(cus=2.), 'deslize = spread inteiro': dict(des=1.), 'sem gatilho M5': dict(so15=True), **{s: dict(sai=[s]) for s in C.SAIDAS if s[:4] not in ('ATR1',)}}
def f(z):
    at, pasta = z; E = C.carrega(at, pasta, C.HOJE[at]); E2 = None; b, g, t = (C.velas(E, m) for m in (5, 15, 60)); xg = C.sinais(g)[1]; o = {}; imp = lambda v, k: (lambda s: np.where(np.arange(len(s)) < 300, 0, s))(C.par(v['c'] - v['o'] > k * C.desl(v['atr']), v['c'] - v['o'] < -k * C.desl(v['atr']))); A = C.maior(b, g, g['atr']); fl = [np.zeros(len(E), np.int8), Q.saida_por_minuto(E, g, xg, 0), Q.saida_por_minuto(E, g, xg, 1)]
    for nm, v in VAR.items():
        p = {**BASE, **v}; EE = E
        if p['cus'] != 1: EE = C.carrega(at, pasta, C.HOJE[at] * p['cus'])
        sg, sl = imp(g, p['cm']), imp(b, p['cl'])
        if p['so15']: bb, s, AA, n = g, sg, g['atr'], 5
        else:
            bb, AA, n = b, A, 15; w = np.flatnonzero(sg); k = np.searchsorted(g['prox'][w], b['prox'], side='right') - 1; ok = k >= 0; k = np.maximum(k, 0); q = b['t'] + 300 - g['t'][w][k] - 900; s = np.where(ok & (q > 0) & (q <= p['jan'] * 900) & (sl == sg[w][k]), sl, 0); i = np.flatnonzero(s); s[i[~np.r_[True, k[i][1:] != k[i][:-1]]]] = 0
        P = list(Q.prepara(EE, bb, s, AA, Q.estrut(bb, s, n), np.zeros(len(s)))); i, d, J = P[:3]; m = np.ones(len(i), bool)
        if p['ema']: e = C.ema(t['c'], p['ema']); x = C.par((t['c'] > e) & ((e > C.desl(e, p['inc'])) if p['inc'] else True), (t['c'] < e) & ((e < C.desl(e, p['inc'])) if p['inc'] else True)); m = C.maior(bb, t, x)[i] == d
        hr = (EE[J, 0] % 86400) // 3600; m = m & (((hr >= p['h0']) & (hr < p['h1'])) if p['h0'] < p['h1'] else ((hr >= p['h0']) | (hr < p['h1']))); m = m & (d == p['lado']) if p['lado'] else m
        if p['atraso']: P[2] = J = np.minimum(J + p['atraso'], len(EE) - 1)
        r = []; 
        for sn in p['sai']: R, X, fr = Q.roda(EE, P, fl, sn, p['des']); k = C.fila(J, X, R, m, 9., fr); r.append(np.column_stack([EE[J[k], 0], R[k], X[k] - J[k]]))
        x = np.vstack(r); y = pd.to_datetime(x[:, 0], unit='s').year; s_ = pd.Series(x[:, 1]).groupby((x[:, 0] // 604800).astype(int)).sum(); s_ = s_.reindex(range(s_.index.min(), s_.index.max() + 1), fill_value=0); top = np.sort(x[:, 1])[::-1]; o[nm] = f"{len(x) / len(r) / ((x[:, 0].max() - x[:, 0].min()) / 86400):.2f}/d {x[:, 1].mean():+.3f}R t{s_.mean() / s_.std() * len(s_) ** .5:+.1f} anos+ {sum(x[y == q, 1].mean() > 0 for q in set(y))}/{len(set(y))} sem 1% melhores {top[len(top) // 100:].mean():+.3f}", np.median(x[:, 2])
    return z, o
if __name__ == '__main__':
    with PP(4) as ex: Z = dict(ex.map(f, [('BTCUSDm', 'v'), ('BTCUSDm', 'm')]))
    for n in VAR: print(f'{n:<27} 18-22: {Z["BTCUSDm", "v"][n][0]} | 23-26: {Z["BTCUSDm", "m"][n][0]}')
    print('duracao mediana (min):', Z['BTCUSDm', 'm']['base'][1])
