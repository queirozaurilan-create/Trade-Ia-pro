"""Provas do motor 87 em casos montados, antes de qualquer resultado: python 88_smc_provas.py"""
import importlib, sys, numpy as np; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('87_smc_motor')
f = 0
def ok(c, n):
    global f; f += not c; print('PASSOU' if c else 'FALHOU', n)
def caso(vel, g=1, lim=100., st=98., tp=106., sp=0., val=600, S=0., custo=False, fim=True, t0=0):
    v = np.array(vel, float); t = t0 + 60. * np.arange(len(v)); s = np.full(len(v), sp) if np.isscalar(sp) else np.array(sp, float)
    if g < 0: v = np.c_[200 - v[:, 0], 200 - v[:, 2], 200 - v[:, 1], 200 - v[:, 3]]; lim, st, tp = 200 - lim, 200 - st, 200 - tp
    return M.executa(t, *v.T, s, np.array([g]), np.array([float(S)]), np.array([lim]), np.array([st]), np.array([tp]), float(val), .01, 0. if not custo else M.SLIP, custo, fim)[0]
A = (103, 104, 102, 103); F = (103, 103, 99, 100); N = (100, 101, 99, 100)
for g, n in ((1, 'compra'), (-1, 'venda')):
    r = caso([A, F, (100, 107, 100, 106)], g); ok(r[0] == 1 and r[3] == 1 and abs(r[2] - 3) < 1e-9, f'{n}: preenche e alvo no minuto seguinte = +3R')
    r = caso([A, (103, 103, 97, 99), (99, 107, 99, 106)], g); ok(r[3] == 2 and abs(r[2] + 1) < 1e-9, f'{n}: entrada e stop no mesmo minuto = perda cheia')
    r = caso([A, (103, 107, 99, 105), (105, 105, 97, 98)], g); ok(r[3] == 2, f'{n}: alvo no minuto da entrada nao conta; segue aberta')
    r = caso([A, F, (100, 107, 97, 100)], g); ok(r[3] == 2, f'{n}: alvo e stop no mesmo minuto = perda')
    r = caso([A, (103, 103, 100, 101), A], g); ok(r[0] < 0, f'{n}: toque exato nao preenche')
    r = caso([A, (103, 107, 102, 106), F], g); ok(r[0] < 0, f'{n}: alvo antes da entrada cancela')
    r = caso([A] * 10 + [F, N], g); ok(r[0] < 0, f'{n}: cruzamento no minuto seguinte a validade nao preenche'); r = caso([A] * 9 + [F, (100, 107, 100, 106)], g); ok(r[0] == 9, f'{n}: ultimo minuto valido preenche')
    r = caso([A, (96, 97, 95, 96), N], g); ok(r[3] == 2 and abs(r[2] + 2) < 1e-9, f'{n}: salto atravessa limite e stop: preenche no limite e sai no preco do salto')
    r = caso([A, F, (95, 96, 94, 95)], g); ok(abs(r[2] + 2.5) < 1e-9, f'{n}: salto atravessa o stop: perda maior que 1R')
    r = caso([F, A], g, S=60); ok(r[0] < 0, f'{n}: cruzamento antes do sinal nao vale')
    r = caso([(99, 100, 99, 99), N], g); ok(r[3] == 6, f'{n}: preco ja alem do limite no envio: descarta')
r = caso([A, (103, 103, 99.95, 101), A], sp=[.1, .1, .1], custo=True); ok(r[0] < 0, 'compra usa o ask: bid abaixo do limite, ask nao')
r = caso([A, (103, 103, 99, 101), (101, 101, 98.5, 99)], g=-1, sp=[.1, .1, .6], custo=True); ok(r[3] == 2, 'venda sai pelo ask: spread que abre aciona o stop')
r = caso([A, F], sp=.5, custo=True); ok(r[3] == 4, 'custo acima de 20% do stop: recusa')
r = caso([A, F, N], sp=.1, custo=True, S=72000, t0=72000); ok(r[3] == 5, 'sem ordem nova a partir das 20h UTC')
r = caso([A, F, N, N, (101, 101, 101, 101)], S=75060, t0=75060, fim=False); k = M.executa(75060 + 60. * np.arange(5), *np.array([A, F, N, N, (101, 101, 101, 101)], float).T, np.zeros(5), np.array([1]), np.array([71940.]), np.array([100.]), np.array([98.]), np.array([106.]), 6000., .01, 0., False, True)[0]; ok(k[3] == 3 and k[1] == 4 and abs(k[2] - .5) < 1e-9, 'fecha as 20h55 UTC, no preco de abertura do minuto')
for g, n in ((1, 'compra'), (-1, 'venda')):
    v = np.array([A, F, N], float); L = np.array([100., 98., 106.])
    if g < 0: v = np.c_[200 - v[:, 0], 200 - v[:, 2], 200 - v[:, 1], 200 - v[:, 3]]; L = 200 - L
    k = M.executa(np.array([0., 7200, 7260]), *(np.ascontiguousarray(c) for c in v.T), np.zeros(3), np.array([g]), np.array([0.]), L[:1], L[1:2], L[2:], 3600., .01, 0., False, False)[0]; ok(k[0] < 0, f'{n}: falha nos dados maior que a validade nao preenche ordem vencida')
rg = np.random.default_rng(3); n = 60 * 24 * 60; x = 20000 * np.exp(np.cumsum(rg.standard_t(4, (n, 8)) * 1.6e-4, 0)[:, 0] * 0 + np.cumsum(rg.standard_t(4, n) * 5e-4)); o = np.r_[20000, x[:-1]]; w = np.abs(rg.standard_normal((n, 2))) * 3e-4 * x[:, None]
d = np.c_[1.6e9 // 86400 * 86400 + 60. * np.arange(n), o, np.maximum(o, x) + w[:, 0], np.minimum(o, x) - w[:, 1], x, np.ones(n), np.full(n, 2.)]; tot = 0
e = d.copy(); C = 40000; e[:, 1] = C - d[:, 1]; e[:, 2] = C - d[:, 3]; e[:, 3] = C - d[:, 2]; e[:, 4] = C - d[:, 4]
for T in M.MAPA:
    for z in range(3):
        for al in range(2):
            a, _ = M.sinais(d, T, z, al, .01); m, _ = M.sinais(e, T, z, al, .01); tot += len(a); q = lambda y, s: np.array(sorted(map(tuple, np.round(np.c_[y[:, 0], y[:, 1] * s, (y[:, 2:5] if s > 0 else C - y[:, 2:5])], 1))))
            u, v = q(a, 1), q(m, -1); bom = len(u) == len(v) and (len(u) == 0 or np.abs(u - v).max() < .11); cor = d[int(n * .6) // 240 * 240:][0, 0]; b, _ = M.sinais(d[d[:, 0] < cor], T, z, al, .01); P = 15 * T * 60; aa = a[a[:, 0] < cor - P]; bb = b[b[:, 0] < cor - P]
            if not (bom and aa.shape == bb.shape and np.allclose(aa, bb)): ok(False, f'M{T} {M.ZONAS[z]} {M.ALVOS[al]}: espelho {bom}, corte do futuro {aa.shape} {bb.shape}')
            if len(a): bom = np.all((a[:, 2] - a[:, 3]) * a[:, 1] > 0) and np.all((a[:, 4] - a[:, 2]) * a[:, 1] >= 1.499 * (a[:, 2] - a[:, 3]) * a[:, 1] - .05); f += not bom
ok(f == 0, f'24 combinacoes: espelho compra/venda igual e corte do futuro nao muda sinal passado ({tot} sinais em 60 dias sorteados)'); sys.exit(f > 0)
