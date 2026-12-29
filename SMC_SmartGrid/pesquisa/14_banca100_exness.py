#!/usr/bin/env python3
"""Banca de US$ 100, risco 1%, modelo B M15 (13_reteste_exness.py) com preco e spread reais da Exness."""
import pickle, os, sys, importlib, numpy as np; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('11_banca100')
R = pickle.load(open(os.environ['B'] + '/r13_B_15_2_2.pkl', 'rb')); print('\n==== EXNESS')
for q in (15, 2):
    o = R[q]; o = np.column_stack([o[:, 0], o[:, 1], np.zeros(len(o)), o[:, 4], o[:, 5], o[:, 6]])          # R ja liquido do spread
    for real in (False, True):
        for d in (30, 60, 90, 180, 365):
            e, dd, n, rec, v = K.banca(o, d, .01, real); m = lambda k: 100 * (np.prod(1 + v[:len(v) // k * k].reshape(-1, k) / 100, axis=1) - 1).mean()
            print(f"meta {q}/dia {'lote minimo' if real else 'lote livre '} {d:3d}d US$100 -> {e:6.1f} DD {dd:4.1f}% {n:4.1f}/d recusadas {rec:3.0f}% dias +{100 * (v > 0).mean():.0f}% -{100 * (v < 0).mean():.0f}% media/dia {v.mean():+.2f}% semana {m(7):+.1f}% mes {m(30):+.1f}% >2% {100 * (v > 2).mean():.0f}% >3% {100 * (v > 3).mean():.0f}% >5% {100 * (v > 5).mean():.0f}% pior {v.min():.1f}%")
