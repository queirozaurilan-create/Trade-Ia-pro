#!/usr/bin/env python3
"""Segunda leva do Codex (3d29bf2 a 8321fc6). (a) T002: gatilho na fronteira do M15 e t dos finalistas pelos dois calendarios, em CSV; (b) M002: inicios mensais com o ultimo incluido, datas da trava agrupadas e anos sem sobreposicao;
(c) M001: Impulso H1 com perda aleatoria de sinais e com dias inteiros fora do ar, para todos os ativos juntos. Lista de operacoes: colaboracao/resultados/V130_operacoes_laboratorio.csv"""
import sys, importlib; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); S43 = importlib.import_module('43_sorteio_com_trava'); C, np, pd = Q.C, Q.np, Q.pd; from collections import Counter
g = dict(mn=15, t=np.array([0, 15, 30]) * 60, prox=np.array([15, 30, 45])); b = dict(mn=5, t=np.arange(9) * 300, prox=np.arange(1, 10) * 5); st = np.array([0, 0, 0, 0, 0, 1, 1, 0, 0])      # M5 fecha as :30 e :35
um, dois = Q.sinalB(b, g, np.array([1, 0, 0]), st), Q.sinalB(b, g, np.array([1, 1, 0]), st); print('(a) gatilhos M5 que fecham as :30 e :35. So impulso das :15 ->', um.tolist(), '| com novo impulso fechando as :30 ->', dois.tolist()); assert um[5] == 1 and um[6] == 0 and dois[5] == 0 and dois[6] == 1
D = pd.read_pickle(f'{Q.OUT}/prova.pkl'); F = pd.read_pickle(f'{Q.OUT}/finalistas.pkl'); a, z = (int(pd.Timestamp(x).timestamp()) for x in ('2018-01-01', '2023-01-01')); n = (z - a) // 604800 + 1; o = []; tt = lambda s: s.mean() / s.std(ddof=1) * len(s) ** .5
for ix in F.index:
    for c in ('hoje', 'real'):
        G = D[(D.ix == ix) & (D.pasta == 'v') & (D.custo == c)]; t, R = np.concatenate(G.t.values), np.concatenate(G.R.values); w = (t // 604800).astype(int); s1 = np.bincount(w - w.min(), R); k = ((t - a) // 604800).astype(int); s2 = np.bincount(k, R, n); o.append((ix, c, R.mean(), len(R) // 18, str(pd.Timestamp(t.min(), unit='s').date()), len(s1), tt(s1), n, int((np.bincount(k, None, n) == 0).sum()), tt(s2)))
o = pd.DataFrame(o, columns=['finalista', 'custo', 'media_R', 'operacoes', 'primeira', 'semanas_script37', 't_script37', 'semanas_calendario', 'semanas_vazias', 't_calendario']).round(4); o.to_csv('../colaboracao/resultados/V143_t_finalistas.csv', index=False); print(o.sort_values('t_calendario', ascending=False).groupby('custo').head(2).to_string(index=False)); print('    t > 2,9 em qualquer calculo:', int(((o.t_script37 > 2.9) | (o.t_calendario > 2.9)).sum()))
T = pd.read_csv('../colaboracao/resultados/V130_operacoes_laboratorio.csv', parse_dates=['entrada']); N = 3256; d0 = pd.date_range('2018-01-01', periods=N); T['d'] = (T.entrada - d0[0]).dt.days
for c in ('hoje', 'real'):
    s = np.bincount(T[T.custo == c].d, T[T.custo == c].R, N) * .25; ini = [i for i in range(N - 365 + 1) if d0[i].day == 1]; q = [];
    for i in ini:
        r = np.cumprod(1 + s[i:i + 365] / 100); dd = 1 - r / np.maximum.accumulate(np.r_[1, r])[1:]; h = np.flatnonzero(dd >= .15); q.append(str(d0[i + h[0]].date()) if len(h) else None)
    print(f'(b) custo {c}: {len(ini)} inicios (ultimo {d0[ini[-1]].date()}), travas {sum(x is not None for x in q)}, datas distintas da trava', dict(Counter(x for x in q if x))); an = []
    for y in range(2018, 2027): m = s[d0.year == y][None]; _, h, l, f = S43.trava(m); an.append(f'{y} {100 * f[0] - 100:+.0f}%' + (' TRAVOU' if h[0] else ''))
    print('    anos separados:', ', '.join(an))
rg = np.random.default_rng(17)
for p in ('2023-26', '2018-22'):
    X = T[(T.modulo == 'Impulso H1') & (T.custo == 'hoje') & (T.periodo == p)]; R, u = X.R.values, pd.factorize(X.d)[0]; print(f'(c) Impulso H1 {p}: {len(R)} operacoes, media {R.mean():+.3f}R')
    for nome, f in (('10% dos sinais perdidos', lambda: rg.random(len(R)) > .1), ('30% dos sinais perdidos', lambda: rg.random(len(R)) > .3), ('10% dos dias fora do ar', lambda: (rg.random(u.max() + 1) > .1)[u]), ('30% dos dias fora do ar', lambda: (rg.random(u.max() + 1) > .3)[u])): m = np.array([(lambda k: (R[k].mean(), R[k].sum()))(f()) for _ in range(4000)]); print(f'    {nome}: media {m[:, 0].mean():+.3f}R (95% de {np.quantile(m[:, 0], .025):+.3f} a {np.quantile(m[:, 0], .975):+.3f}), total mediano {np.median(m[:, 1]):+.0f}R, total negativo em {100 * (m[:, 1] < 0).mean():.1f}%')
