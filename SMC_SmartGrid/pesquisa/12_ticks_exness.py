#!/usr/bin/env python3
"""Baixa os ticks publicos da Exness (conta Standard, sufixo m) e resume por minuto: bid OHLC, spread medio, maior ask, menor ask. Uso: B=<pasta> python3 12_ticks_exness.py SIMBOLO [processos]"""
import sys, subprocess, os, zipfile, numpy as np, pandas as pd
from multiprocessing import Pool
E = os.environ['B'] + '/ex/'
def f(z):
    s, y, m = z; o = f'{E}m/{s}_{y}{m}.npy'; p = f'{E}z/{s}_{y}_{m}.zip'
    if os.path.exists(o): return z, 'ja existe'
    r = subprocess.run(['curl', '-sf', '-m', '280', '--retry', '3', '-o', p, f'https://ticks.ex2archive.com/ticks/{s}/{y}/{m}/Exness_{s}_{y}_{m}.zip'])
    if r.returncode: return z, f'FALHOU curl {r.returncode}'
    with zipfile.ZipFile(p) as Z: d = pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Timestamp', 'Bid', 'Ask'], engine='c')
    os.remove(p); t = (pd.to_datetime(d['Timestamp'], format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[s]').astype(np.int64) // 60) * 60; b, a = d['Bid'].values, d['Ask'].values
    if (np.diff(t) < 0).any(): k = np.argsort(t, kind='stable'); t, b, a = t[k], b[k], a[k]
    i = np.flatnonzero(np.r_[True, t[1:] != t[:-1]]); j = np.r_[i[1:], len(t)]
    np.save(o, np.column_stack([t[i], b[i], np.maximum.reduceat(b, i), np.minimum.reduceat(b, i), b[j - 1], np.add.reduceat(a - b, i) / (j - i), a[i], np.maximum.reduceat(a, i), np.minimum.reduceat(a, i), j - i])); return z, len(i)
if __name__ == '__main__':
    s = sys.argv[1]; L = [(s, str(y), f'{m:02d}') for y in range(2023, 2027) for m in range(1, 13) if (y, m) < (2026, 12)]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p:
        for r in p.imap_unordered(f, L): print(*r, flush=True)
