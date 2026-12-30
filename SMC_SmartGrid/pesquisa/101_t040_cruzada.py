#!/usr/bin/env python3
"""Regra do video: o motor do robo (VideoRule.mqh) contra o segundo programa (100_t040_motor.cpp). So precos inventados.
Uso: 101_t040_cruzada.py motor pasta_do_build sementes..."""
import sys, os, subprocess, tempfile, collections, numpy as np
M, B, SE = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
VER = {'A': [], 'B': ['InpVideoRegion=true'], 'C': ['InpVideoZone=true'], 'D': ['InpVideoRegion=true', 'InpVideoZone=true']}
def passeio(se):
    """dias de ticks com tendencia que muda, arrancadas e buracos; preco com 2 casas para gerar empates"""
    r = np.random.default_rng(se); n = 260000; dt = r.integers(200, 9000, n); dt[r.random(n) < 2e-5] += r.integers(6e5, 2e7)
    t = 1772409600000 + 86400000 * int(r.integers(0, 200)) + np.cumsum(dt); reg = np.repeat(r.normal(0, .0045, n // 900 + 1), 900)[:n]
    forca = np.where(np.repeat(r.random(n // 25 + 1) < .06, 25)[:n], np.repeat(r.normal(0, .05, n // 25 + 1), 25)[:n], 0)
    b = np.round(1000 + np.cumsum(r.normal(0, .035, n) * r.choice([.5, 1, 2], n) + reg + forca), 2); return t, b, np.round(b + r.choice([.02, .05, .12], n, p=[.7, .25, .05]), 2)
tot, dif = collections.Counter(), 0
for se in SE:
    with tempfile.TemporaryDirectory() as d:
        T, b, a = passeio(se); f = d + '/t.csv'; np.savetxt(f, np.c_[T, b, a], fmt=['%d', '%.2f', '%.2f'], delimiter=',')
        L = [l.split(';') for l in subprocess.run([M, f, 'conta'], capture_output=True, text=True, check=True).stdout.split('\n') if l]
        for v, op in VER.items():
            R = {(x[1][0], int(x[3])): ('ok' if x[4] == 'ok' else 'recusado') for x in L if x[0] == 'S' and x[2] == v}
            N = {(x[1][0], int(x[3])): (float(x[6]), float(x[7])) for x in L if x[0] == 'N' and x[2] == v}
            subprocess.run([B + '/sim', B + '/ea.so', 'video', d + '/sb', f, d + '/o.txt', *op], check=True, stdout=subprocess.DEVNULL)
            Q = [l.rstrip('\n').split(';') for l in open(d + '/o.txt')]; E = {(x[0], int(x[1])): x[2] for x in Q}; P = {(x[0], int(x[1])): (float(x[3]), float(x[4])) for x in Q}
            e = [k for k in R.keys() | E.keys() if R.get(k) != E.get(k)] + [k for k in N if k not in P or max(abs(N[k][0] - P[k][0]), abs(N[k][1] - P[k][1])) > 1e-4]
            tot[v, 'aceitos'] += sum(x == 'ok' for x in R.values()); tot[v, 'recusados'] += sum(x != 'ok' for x in R.values()); dif += len(e)
            if e: print('DIFERE', se, v, len(e), sorted(e, key=lambda k: k[1])[:3], [(R.get(k), E.get(k)) for k in e[:3]])
print(dict((' '.join(k), n) for k, n in tot.items())); print('PASSOU' if not dif else 'FALHOU', 'diferencas', dif, 'sementes', len(SE)); sys.exit(dif > 0)
