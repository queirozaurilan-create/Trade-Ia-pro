#!/usr/bin/env python3
"""Mesmas regras, sem nenhum ajuste, em outros ativos com ticks da Exness. Uso: 17_outros_ativos.py ATIVO..."""
import sys, os, importlib, warnings, pickle; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; K = importlib.import_module('15_previsoes'); X13 = K.X13; I = importlib.import_module('7_intradiario'); T8 = importlib.import_module('8_tempos_e_score')
for at in sys.argv[1:]:
    E = K.ex(at); a = X13.m1ex(E); y = pd.to_datetime(E[:, 0], unit='s').year; print(f'\n{at} minutos {len(E)} spread % por ano ' + ' '.join(f'{k}:{100 * (E[y == k, 5] / E[y == k, 1]).mean():.4f}' for k in range(2023, 2027)))
    for n, mn, e in (('Impulso H4', 240, False), ('Impulso H1 + EMA', 60, True), ('Impulso M30 + EMA', 30, True), ('Impulso M15 + EMA', 15, True), ('Impulso M5 + EMA', 5, True)):
        b, s = T8.imp(a, mn, e); x = X13.seq(E, b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, SWAP); print(f'  {n:<28}', X13.linha(x))
        if mn == 60: pickle.dump(x, open(os.environ['B'] + f'/h1_{at}.pkl', 'wb'))
    m5, m15, h1 = (I.prep(barras(a, m)) for m in (5, 15, 60)); s, r = I.sA(m15, h1); print(f"  {'analista A impulso M15 2R':<28}", X13.linha(X13.seq(E, m15['prox'], s, 1.5 * r, 2., 0., 10 ** 9, SWAP))); s, r = I.sB(m5, m15, h1); print(f"  {'analista B continuacao M5':<28}", X13.linha(X13.seq(E, m5['prox'], s, r, 2., 0., 10 ** 9, SWAP)))
    s, r = I.sC(m15, vol=False); print(f"  {'analista C rompimento M15':<28}", X13.linha(X13.seq(E, m15['prox'], s, 1.5 * r, 2.5, 0., 10 ** 9, SWAP)))
