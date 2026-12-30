#!/usr/bin/env python3
"""T034, rascunho 5: conta de aprovacao por semanas e testes dela, so com numeros inventados.
Entrada de `avalia`: num[semana, medida] e den[semana, medida]. Medida = soma(num)/soma(den).
Media: num = soma de R, den = operacoes. Contraste: num = soma de (R da celula - media dos 4 controles), den = pernadas elegiveis.
Uso: 77_t034_estatistica.py          testes da conta
     77_t034_estatistica.py motor N  caminho ao acaso, sem spread: a media de R do motor nao pode ser positiva"""
import sys, importlib, numpy as np
BLOCO, SORT, SEM, MIN_OP, MIN_BL = 4, 10000, 34, 400, 12


def pesos(sem, sorteios=SORT, semente=SEM):
    """quantas vezes cada semana entra em cada sorteio: blocos de 4 semanas seguidas, em circulo, os mesmos para todas as medidas"""
    g = np.random.default_rng(semente); k = -(-sem // BLOCO); W = np.zeros((sorteios, sem)); ini = g.integers(0, sem, (sorteios, k))
    for b in range(k):
        for j in range(BLOCO):
            if b * BLOCO + j < sem: np.add.at(W, (np.arange(sorteios), (ini[:, b] + j) % sem), 1)
    return W


def t_student(z, gl): return z + (z ** 3 + z) / (4 * gl) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * gl ** 2)     # o erro vem de poucos blocos: troca o quantil normal pelo de Student


def avalia(num, den, W, q=.95):
    """limite inferior simultaneo pelo maximo de t centrado. Medida sem denominador, sem variacao ou com sorteio de denominador zero fica fora e nao passa"""
    N, D = num.sum(0), den.sum(0); A, B = W @ num.astype(float), W @ den.astype(float); bom = (D > 0) & (B > 0).all(0); th = np.where(bom, N / np.where(D > 0, D, 1), np.nan); r = np.where(bom, A / np.where(B > 0, B, 1), 0); ep = r.std(0, ddof=1) * np.sqrt(len(num) / (len(num) - BLOCO)); bom &= ep > 1e-9
    if not bom.any(): return th, np.full(len(th), np.nan), np.nan, ep
    c = t_student(np.quantile(((r[:, bom] - th[bom]) / ep[bom]).max(1), q), -(-len(num) // BLOCO) - 1); return th, np.where(bom, th - c * ep, np.nan), c, ep


def blocos_ativos(den): n = len(den); return np.array([(den[i:i + BLOCO] > 0).any(0) for i in range(0, n, BLOCO)]).sum(0)


def semanas_confirmacao(th, ep, sem, celulas):
    """semanas para 80% de poder com metade do efeito da exploracao; o erro cai com a raiz do tempo"""
    z = {1: 1.645, 2: 1.960}[celulas] + .842; return int(np.ceil(sem * (z * ep / (.5 * th)) ** 2)) if th > 0 else None


def testes():
    ok = [0, 0]

    def T(q, n, d=''): ok[0 if q else 1] += 1; print('PASSOU' if q else 'FALHOU', n, '|', d)
    sem = 100; W = pesos(sem); T((W.sum(1) == sem).all(), 'todo sorteio tem 100 semanas'); g = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)

    def mundo(ef=0.0, contr=None, por=12):
        """16 celulas: BTC e ouro com sorte da semana em comum, operacoes de resultado -1 ou +1,6; 4 controles; contraste C - A2"""
        n = g.poisson(por, (sem, 16)).astype(float); com = g.normal(0, .25, (sem, 1)); p = np.clip((1 + ef) / 2.6 + com * .15, .02, .98); d = lambda m, pr: g.binomial(m.astype(int), np.broadcast_to(pr, m.shape)) * 2.6 - m
        r = d(n, p); ct = np.mean([d(n, np.clip((1 + (contr or 0)) / 2.6 + com * .15, .02, .98)) for _ in range(4)], 0); per = n * 2 + 1
        return np.c_[r, r - ct, r[:, :4] - r[:, 4:8]], np.c_[n, per, per[:, :4]]

    def passa(X, D): th, li, c, ep = avalia(X, D, W); n = D[:, :16].sum(0); b = blocos_ativos(D[:, :16]); return (li[:16] > 0) & (li[16:32] > 0) & (n >= MIN_OP) & (b >= MIN_BL), li
    N = 300; f1 = f2 = 0
    for _ in range(N): p, li = passa(*mundo()); f1 += p.any(); f2 += (np.nan_to_num(li, nan=-1) > 0).any()
    # regra dita antes de rodar: com erro verdadeiro de 5% e 300 rodadas, ate 24 e normal (binomial, 99%)
    T(f1 <= 24, 'sem vantagem nenhuma: aprova alguma celula', f'{f1} de {N}'); T(f2 <= 24, 'sem vantagem nenhuma: algum limite inferior positivo', f'{f2} de {N}')
    e = sum(passa(*mundo(.35))[0].mean() for _ in range(40)) / 40; T(e > .6, 'vantagem de 0,35R com 1.200 operacoes: aprovacao por celula', f'{e:.0%}')
    e = sum(passa(*mundo(.10))[0].mean() for _ in range(40)) / 40; T(e < .3, 'vantagem de 0,10R com 1.200 operacoes quase nunca aparece (esperado, falta amostra)', f'{e:.0%}')
    X, D = mundo(.5); X[:, 3] = D[:, 3] = 0; p, li = passa(X, D); T(not p[3] and np.isnan(li[3]) and p[0], 'celula que nunca opera nao passa e nao estraga as outras')
    X, D = mundo(.5); X[30:, 2] = D[30:, 2] = 0; D[:30, 2] = 20; X[:30, 2] = 12; T(not passa(X, D)[0][2], 'operacoes em 8 blocos: nao passa mesmo com media alta')
    X, D = mundo(.5); X[:, 1] = D[:, 1] * .3; T(not passa(X, D)[0][1], 'sem variacao: nao passa'); X, D = mundo(.4, .4); T(passa(X, D)[0].sum() == 0, 'celula e controle com a mesma vantagem: nao passa')
    T(semanas_confirmacao(.3, .05, 100, 2) == 88, 'semanas de confirmacao', str(semanas_confirmacao(.3, .05, 100, 2))); print('TOTAL:', *ok); return ok[1]


def acaso(motor, N):
    C = importlib.import_module('75_t034_conferencia'); soma = {}
    for sem in range(N):
        g = np.random.default_rng(1000 + sem); n = 170000; T = 1772406000000 + np.arange(n) * 2000 + g.integers(0, 900, n); b = np.round(3500 + np.cumsum(g.normal(0, .15, n)), 2)
        for r in C.separa(C.roda(motor, T, b, b))[0]: soma.setdefault(r[2], []).append((sem, r[8]))
    base = {k: v for k, v in soma.items()}; z = []
    for k, v in sorted(base.items()):
        x = np.array([q[1] for q in v]); s = np.array([q[0] for q in v]); m = x.mean(); u = np.bincount(s, x - m, N); ep = np.sqrt((u ** 2).sum()) / len(x); z.append(m / ep if len(x) >= 100 else np.nan)
        if k in ('A1', 'A2', 'B1', 'B5', 'C'): print(f'{k}: {len(x)} operacoes, media {m:+.3f}R, erro {ep:.3f}')
    z = np.array(z); print(f'{np.isfinite(z).sum()} celulas e controles com 100 ou mais; maior z = {np.nanmax(z):.2f} (sem vantagem escondida espera-se abaixo de 3,2)'); return int(np.nanmax(z) > 3.2)


if __name__ == '__main__': sys.exit(acaso(sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else testes() > 0)
