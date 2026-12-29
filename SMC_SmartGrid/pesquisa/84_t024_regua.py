#!/usr/bin/env python3
"""T024 parte 1: series sem vantagem para testar o simulador. O volume e o relogio sao os reais; o preco e sorteado.
Uso: B=<pasta com exr/> python pesquisa/84_t024_regua.py ATIVO SEMENTE puro|espelho|vantagem saida.csv [passos por minuto, 60]
puro: passeio aleatorio com 60 ou mais passos por minuto e a volatilidade real. espelho: cada minuto real virado ao acaso. vantagem: 53% dos minutos seguem as ultimas 4 h.
Depois: sim ea.so conta DIR 100000 from=2023.03.10 to=2026.12.01 swap=0 slip=0 real=0 InpPresetId=BTC_TESTE [travas soltas] BTCUSDm:saida.csv:Presets/Estudo/BTC_Scalping_M5.set:0.0000001"""
import os, sys, numpy as np
a, seed, modo, arq = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; d = np.loadtxt(f"{os.environ['B']}/exr/{a}USDm_m.csv", delimiter=','); rg = np.random.default_rng(seed); n = len(d); p0 = np.log(d[0, 1])
if modo == 'puro':
    s = np.maximum(np.convolve(np.log(d[:, 2] / d[:, 3]) / 1.665, np.ones(15) / 15, 'same'), 1e-6); K = int(sys.argv[5]) if len(sys.argv) > 5 else 60; r, up, dn = (np.empty(n) for _ in range(3))
    for i in range(0, n, 12000000 // K): v = s[i:i + 12000000 // K, None] / K ** .5; x = np.cumsum(rg.standard_normal((len(v), K)) * v - v * v / 2, 1); f = slice(i, i + len(v)); r[f] = x[:, -1]; up[f] = np.maximum(x.max(1), 0); dn[f] = -np.minimum(x.min(1), 0)
    C = p0 + np.cumsum(r)
else:
    o, h, l, c = (np.log(d[:, k]) for k in range(1, 5)); r = c - o; s = rg.choice([-1, 1], n)
    if modo == 'vantagem':
        ac = np.zeros(n + 1); q = rg.random(n) < .53
        for i in range(n): m = 1 if ac[i] >= ac[max(0, i - 240)] else -1; s[i] = (m if q[i] else -m) * (1 if r[i] >= 0 else -1); ac[i + 1] = ac[i] + s[i] * r[i]
    up, dn = np.where(s > 0, h - o, o - l), np.where(s > 0, o - l, h - o); C = p0 + np.cumsum(s * r) - np.cumsum(r * r) / 2
O = np.r_[p0, C[:-1]]; d[:, 1] = np.exp(O); d[:, 4] = np.exp(C); d[:, 2] = np.maximum(np.exp(O + up), np.maximum(d[:, 1], d[:, 4])); d[:, 3] = np.minimum(np.exp(O - dn), np.minimum(d[:, 1], d[:, 4])); d[:, 6] = 0
np.savetxt(arq, d, fmt='%d,%.5f,%.5f,%.5f,%.5f,%d,%.5f')
