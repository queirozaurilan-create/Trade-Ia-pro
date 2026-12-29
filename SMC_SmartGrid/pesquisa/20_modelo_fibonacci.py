#!/usr/bin/env python3
"""Modelo de 15_previsoes.py com a pontuacao de Fibonacci/OTE/SMC como informacao extra (mesmos treinos e periodos). Mesmos argumentos."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('15_previsoes'); F = importlib.import_module('19_fibonacci'); from lab import *
base = K.T.feats
def feats(a, mn, btc=None):
    b, X = base(a, mn, btc); sc = np.zeros(len(b['t'])); c, h, l, A = b['c'], b['h'], b['l'], b['atr']
    for nome, m in (('', mn), ('g', mn * 4)):
        g = b if m == mn else F.I.prep(barras(a, m)); D = F.pernas(g['h'], g['l'], g['atr'], 5); k = np.arange(len(c)) if m == mn else np.searchsorted(g['prox'], b['prox'], side='right') - 1; D = np.where((k >= 0)[:, None], D[np.maximum(k, 0)], 0)
        ret = np.where(D[:, 0] != 0, (D[:, 2] - c) / np.where(D[:, 2] != D[:, 1], D[:, 2] - D[:, 1], 1), np.nan); ote = (ret >= .618) & (ret <= .786); X[f'fib{nome}_dir'] = D[:, 0]; X[f'fib{nome}_ret'] = ret * 1.; X[f'fib{nome}_retd'] = np.clip(ret, -2, 2) * D[:, 0]; X[f'fib{nome}_tam'] = abs(D[:, 2] - D[:, 1]) / A
        X[f'fib{nome}_perto'] = np.nanmin(np.stack([abs(np.nan_to_num(ret, nan=9) - q) for q in (.382, .5, .618, .705, .786, -.272, -.618, -1., -1.618)]), 0); X[f'fib{nome}_ote'] = ote * D[:, 0]; sc += ote * D[:, 0]
    for nome, s in zip(('bos', 'cho', 'swp', 'fvg', 'ob'), estrutura(b['o'], h, l, c, A, 5)): r = S(s).rolling(12).sum().fillna(0).values; X['smc_' + nome] = r; sc += np.sign(r)
    X['fib_score'] = sc; return b, X
K.T.feats = feats
if __name__ == '__main__': a = sys.argv; K.main(a[1], a[2].split(','), *map(int, a[3:9]))
