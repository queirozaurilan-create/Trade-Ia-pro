#!/usr/bin/env python3
"""Sinal esperando o MT5: em cada sinal aceito, leva o preco ate um ponto e volta em 1 s (241 pontos). So pode sobreviver
se a pernada, o lado do M15 e o stop continuam valendo. So precos inventados. Uso: 103_t043_espera.py pasta_do_build sementes..."""
import sys, os, subprocess, tempfile, numpy as np
B, SE = sys.argv[1], [int(x) for x in sys.argv[2:]]
def passeio(se):
    """dias de ticks com tendencia que muda, arrancadas e buracos; preco com 2 casas para gerar empates"""
    r = np.random.default_rng(se); n = 260000; dt = r.integers(200, 9000, n); dt[r.random(n) < 2e-5] += r.integers(6e5, 2e7)
    t = 1772409600000 + 86400000 * int(r.integers(0, 200)) + np.cumsum(dt); reg = np.repeat(r.normal(0, .0045, n // 900 + 1), 900)[:n]
    forca = np.where(np.repeat(r.random(n // 25 + 1) < .06, 25)[:n], np.repeat(r.normal(0, .05, n // 25 + 1), 25)[:n], 0)
    b = np.round(1000 + np.cumsum(r.normal(0, .035, n) * r.choice([.5, 1, 2], n) + reg + forca), 2); return t, b, np.round(b + r.choice([.02, .05, .12], n, p=[.7, .25, .05]), 2)
ruim, c = 0, np.zeros(5, int)
for se in SE:
    with tempfile.TemporaryDirectory() as d:
        T, b, a = passeio(se); f = d + '/t.csv'; np.savetxt(f, np.c_[T, b, a], fmt=['%d', '%.2f', '%.2f'], delimiter=',')
        o = subprocess.run([B + '/sim', B + '/ea.so', 'video', d + '/sb', f, d + '/o.txt'], env={**os.environ, 'ESPERA': '1'}, capture_output=True, text=True, check=True).stdout.split('\n')[-2].split()
        ruim += int(o[0]); c += np.array([int(x) for x in o[1:]])
print(dict(zip(['sinais', 'caiu pelo stop', 'caiu so pela pernada', 'caiu so pelo M15', 'sobreviveu'], c.tolist()))); print('PASSOU' if not ruim and c[0] else 'FALHOU', 'erros', ruim); sys.exit(ruim > 0)
