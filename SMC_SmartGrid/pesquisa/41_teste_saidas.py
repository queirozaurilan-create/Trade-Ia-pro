#!/usr/bin/env python3
"""Auditoria do Codex, T001 itens 4 e 5: casos feitos a mao para as duas rotinas usadas nas pesquisas 31 e 40 (M.opera e X13.seq) e para C.opera dos modulos curtos."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); import numpy as np; M = importlib.import_module('21_pontuacao_pine'); X = importlib.import_module('13_reteste_exness'); C = importlib.import_module('32_modulos_curtos'); C1 = np.array([1.]); I1 = np.array([1], np.int64); J0 = np.array([0], np.int64)
def E(*v, sp=0.): return np.array([[60. * i, o, h, l, c, sp, o + sp, h + sp, l + sp, 9.] for i, (o, h, l, c) in enumerate(v)])
def seq(e, dist=1., tp=2., tr=0.): return X.seq(e, J0, I1, np.array([dist]), tp, tr, 10 ** 9, 0.)[0, 1]
def pine(e): return M.opera(e, J0, I1, C1, np.array([101.]), np.array([90.]), np.array([110.]), np.array([90.]), 1, 0.)[0, 1]      # stop 99 (1 ATR), TP2 = 101 + 1 = 102
def cur(e): return C.opera(e, J0, np.array([1], np.int8), C1, np.array([np.nan]), 2., 0., 0., 0., np.zeros(len(e), np.int8), 0., 10 ** 6)[0][0]
def ok(n, v, q): r = abs(v - q) < 1e-4; print('PASSOU' if r else 'FALHOU', n, round(float(v), 4), 'esperado', q); return r
F = (100, 100.2, 99.8, 100); r = []
for nome, f in (('X13.seq', seq), ('M.opera', pine), ('C.opera', cur)):
    r += [ok(f'{nome}: stop e alvo no mesmo minuto conta stop', f(E(F, (100, 103, 98, 101), F)), -1.), ok(f'{nome}: mesmo caso no minuto da entrada', f(E((100, 103, 98, 101), F)), -1.), ok(f'{nome}: abertura abaixo do stop sai na abertura', f(E(F, (98, 98.5, 97, 98), F)), -2.), ok(f'{nome}: so o alvo', f(E(F, (100, 103, 99.5, 102), F)), 2.)]
r += [ok('X13.seq: trailing do minuto so vale no minuto seguinte', seq(E(F, (100, 101.4, 99.5, 101), (101, 101, 100, 100.2), F), tp=0., tr=1.), .4)]
for sp in (.01, .04): x = X.seq(E(F, (100, 103, 99.5, 102), F, sp=sp), J0, I1, C1, 2., 0., 10 ** 9, 0.)[0]; r += [ok(f'deslize de 0,01% com spread {sp}: R perdido', 1e-4 * x[3], .01)]
sys.exit(not all(r))
