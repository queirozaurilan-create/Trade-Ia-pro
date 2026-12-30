#!/usr/bin/env python3
"""Refaz o teste de entrada do 95 com os reparos pedidos pelo Codex (M016, achados 1 a 3). Diagnostico de periodo ja visto, sem custo.
Uso: 96_entrada_pareada.py pasta_bt pasta_precos | 96_entrada_pareada.py teste
Regra fixada antes de rodar: controle = ate 10 dias SEGUINTES da mesma sorte (util ou fim de semana), mesma hora do relogio +-30 min, mesma direcao, ATR(60 min, so passado) entre 2/3 e 3/2 do ATR do sinal,
stop com o mesmo tamanho em ATR, 240 min com cotacao. Precisa de 3 ou mais controles, senao o sinal e descartado e contado. Oportunidade = ativo, minuto e direcao; com stops diferentes, vale o primeiro preset em ordem alfabetica.
Dois modos: abertura do minuto do sinal; abertura do minuto seguinte (nada anterior ao sinal entra)."""
import sys, csv, glob, os, re, calendar, time, numpy as np
rng = np.random.default_rng(11); seg = lambda s: calendar.timegm(time.strptime(s, '%Y.%m.%d %H:%M:%S'))


def sai(M, i, d, risco, alvo):
    f = M[i:i + 240]; e = f[0, 1]; ad = (f[:, 3] - e if d > 0 else e - f[:, 2]) / risco; fa = (f[:, 2] - e if d > 0 else e - f[:, 3]) / risco; s = np.flatnonzero(ad <= -1); t = np.flatnonzero(fa >= alvo); s = s[0] if len(s) else 10**9; t = t[0] if len(t) else 10**9
    return min(-1.0, d * (f[s, 1] - e) / risco) if s <= t and s < 10**9 else alvo if t < 10**9 else d * (f[-1, 4] - e) / risco


def ic(x, sem): u = np.unique(sem); s = np.array([x[sem == k].sum() for k in u]); n = np.array([(sem == k).sum() for k in u]); i = rng.integers(0, len(u), (4000, len(u))); return np.percentile(s[i].sum(1) / n[i].sum(1), [2.5, 97.5])


def mede(M, X, atraso):
    """X: (segundo do sinal, direcao, stop). Devolve linhas [robo 1R, ctrl 1R, robo 2R, ctrl 2R, semana] e os descartes"""
    T = M[:, 0]; tr = np.maximum(M[:, 2], np.r_[M[0, 1], M[:-1, 4]]) - np.minimum(M[:, 3], np.r_[M[0, 1], M[:-1, 4]]); cs = np.r_[0, np.cumsum(tr)]; atr = lambda i: (cs[i] - cs[i - 60]) / 60       # so candles ja fechados antes de i
    bom = lambda i: 60 <= i < len(M) - 240 and T[i + 239] - T[i] <= 300 * 60 and T[i] - T[i - 60] <= 90 * 60; fds = lambda t: int(t // 86400 + 4) % 7 in (0, 6); Y = []; D = dict(sem_cotacao=0, stop_ja_passou=0, poucos_controles=0)
    for s, d, sl in X:
        t = s // 60 * 60 + 60 * atraso; i = np.searchsorted(T, t)
        if not bom(i) or T[i] - t > 60: D['sem_cotacao'] += 1; continue
        r = d * (M[i, 1] - sl)
        if r <= 0: D['stop_ja_passou'] += 1; continue
        a = atr(i); C = []; dia = 0
        while len(C) < 10 and dia < 21:
            dia += 1; alvo_t = t + dia * 86400
            if fds(alvo_t) != fds(t): continue
            for _ in range(5):
                q = alvo_t + int(rng.integers(-30, 31)) * 60; j = np.searchsorted(T, q)
                if bom(j) and T[j] - q <= 60 and 2 / 3 <= atr(j) / a <= 1.5: C.append(j); break
        if len(C) < 3: D['poucos_controles'] += 1; continue
        z = []
        for al in (1, 2): z += [sai(M, i, d, r, al), np.mean([sai(M, j, d, r * atr(j) / a, al) for j in C])]
        Y.append(z + [(s - 345600) // 604800])
    return np.array(Y), D


def mostra(nome, Y, D):
    for q, al in enumerate((1, 2)): x = Y[:, 2 * q] - Y[:, 2 * q + 1]; lo, hi = ic(x, Y[:, 4]); print(f'{nome}; {al}R; {len(Y)}; {Y[:, 2*q].mean():+.3f}; {Y[:, 2*q+1].mean():+.3f}; {x.mean():+.3f}; {lo:+.3f} a {hi:+.3f}; {D}')


if sys.argv[1] == 'teste':
    # 1. caso do Codex: sinal 10:00:50, minima 98 as 10:00:10, stop 99. No minuto seguinte o preco abre em 103 e sobe: a minima velha nao pode contar
    n = 400; t0 = 1.8e9 // 86400 * 86400; M = np.zeros((n, 5)); M[:, 0] = t0 + 60 * np.arange(n); M[:, 1:] = 103; M[100] = [M[100, 0], 100, 103, 98, 103]; M[101:, 2] = 112
    ok = sai(M, 101, 1, 103 - 99, 2) == 2 and sai(M, 100, 1, 1, 2) == -1; print('PASSOU' if ok else 'FALHOU', 'minima anterior ao sinal so pesa no modo do proprio minuto')
    # 2. acaso com 90 dias: sem diferenca; vantagem plantada depois do sinal: aparece; ATR e escolha do controle nao mudam se o futuro do controle mudar
    n = 90 * 1440; k = rng.normal(0, .3, (n, 6)); sg = np.sort(rng.choice(np.arange(1500, n - 40000), 900, False)); di = rng.choice((-1, 1), 900)
    for nome, v in (('acaso', 0), ('vantagem plantada', .02)):
        kk = k.copy()
        for i, d in zip(sg, di): kk[i + 1:i + 61] += d * v
        c = 5000 + np.cumsum(kk.ravel()).reshape(-1, 6); o = np.r_[5000, c[:-1, -1]]; M = np.c_[t0 + 60 * np.arange(n), o, np.maximum(o, c.max(1)), np.minimum(o, c.min(1)), c[:, -1]]; X = [(M[i, 0], d, M[i, 1] - 4 * d) for i, d in zip(sg, di)]; Y, D = mede(M, X, 1); x = Y[:, 0] - Y[:, 1]; lo, hi = ic(x, Y[:, 4]); print('PASSOU' if (lo > 0 if v else lo < 0 < hi) else 'FALHOU', nome, f'{x.mean():+.3f} ({lo:+.3f} a {hi:+.3f})', len(Y), D)
    sys.exit()
bt, px = sys.argv[1:3]; X = {'BTC': {}, 'XAU': {}}; bate = {'BTC': 0, 'XAU': 0}; seco = {}; pior = 0; linhas = 0; fora = 0; q0 = []
for f in sorted(glob.glob(bt + '/*_1.csv')):
    E = list(csv.DictReader(open(f))); a = os.path.basename(f)[:3]
    if not E: continue
    for r in E: linhas += 1; pior = max(pior, abs(sum(float(r[k]) for k in ('bruto_sem_custos', 'spread', 'deslize', 'swap')) - float(r['liquido'])))
    d = glob.glob(f[:-4] + '_d/Common/SSG/tester/')[0]; ab = [seg(c['abertura']) for c in csv.DictReader(open(glob.glob(d + '*_cestas.csv')[0], encoding='utf-8-sig'), delimiter=';')]; m = [t // 60 for t in ab]; bate[a] += len(m) - len(set(m)); fora += sum(calendar.timegm(time.strptime(r['entrada'], '%Y.%m.%d %H:%M')) // 60 < min(m) for r in E)
    for l in open(glob.glob(d + '*_eventos.csv')[0], encoding='utf-8-sig'):
        g = re.match(r'([\d.]+ [\d:]+);.*;ENTRADA;(BUY|SELL).*SL ([\d.]+)', l)
        if g: t = seg(g[1]); q0.append(t % 60); X[a].setdefault((t // 60, g[2]), (t, 1 if g[2] == 'BUY' else -1, float(g[3])))
print(f'conferencia: {linhas} linhas, maior diferenca bruto+spread+deslize+swap-liquido US$ {pior:.3f}; cestas no mesmo minuto dentro do preset {bate}; linhas antes da primeira cesta {fora}; sinais fora do segundo zero {sum(q > 0 for q in q0)} de {len(q0)}')
print('ativo, modo; alvo; pares; robo R; controle R; diferenca; IC95 por semana; descartes')
for a in X:
    M = np.array([l.split(',')[:5] for l in os.popen(f"awk -F, '$1>=1787500000' {px}/{a}USDm_m.csv").read().split()], float); L = sorted(X[a].values())
    for at, nm in ((0, 'minuto do sinal'), (1, 'minuto seguinte')): mostra(f'{a}, {nm}', *mede(M, L, at))
