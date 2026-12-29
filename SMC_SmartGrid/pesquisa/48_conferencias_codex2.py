#!/usr/bin/env python3
"""Quarta leva do Codex (7de0252 a 6e68e24). (a) T002: t dos finalistas com a mesma ancora de semana, variando so as semanas vazias das pontas; (b) M001: Impulso H1 parado por um trecho seguido de 30 ou 90 dias, em todas as datas possiveis, com spread de hoje e da epoca."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C, np, pd = Q.C, Q.np, Q.pd
D = pd.read_pickle(f'{Q.OUT}/prova.pkl'); a = int(pd.Timestamp('2018-01-01').timestamp()); n = 261; tt = lambda s: s.mean() / s.std(ddof=1) * len(s) ** .5; o = []
for (ix, c), g in D[D.pasta == 'v'].groupby(['ix', 'custo']): t, R = np.concatenate(g.t.values), np.concatenate(g.R.values); k = ((t - a) // 604800).astype(int); s = np.bincount(k, R, n); q = (t // 604800).astype(int); o.append((ix, c, tt(np.bincount(q - q.min(), R)), tt(s[k.min():k.max() + 1]), tt(s)))
o = pd.DataFrame(o, columns=['finalista', 'custo', 'ancora_quinta_sem_pontas', 'ancora_segunda_sem_pontas', 'ancora_segunda_completa']).round(4); print(o[o.finalista == 19].to_string(index=False)); print('maior t em qualquer calculo', o.iloc[:, 2:].max().max())
T = pd.read_csv('../colaboracao/resultados/V130_operacoes_laboratorio.csv', parse_dates=['entrada']); T = T[T.modulo == 'Impulso H1']
for c in ('hoje', 'real'):
    for p, a0, a1 in (('2023-26', '2023-01-01', '2026-12-01'), ('2018-22', '2018-01-01', '2023-01-01')):
        X = T[(T.custo == c) & (T.periodo == p)].sort_values('entrada'); R, d = X.R.values, (X.entrada - pd.Timestamp(a0)).dt.days.values; N = (pd.Timestamp(a1) - pd.Timestamp(a0)).days; qd = lambda r: (np.maximum.accumulate(np.r_[0, np.cumsum(r)]) - np.r_[0, np.cumsum(r)]).max()
        l = [f'tudo {R.sum():+.0f}R queda {qd(R):.0f}R']
        for dias in (30, 90): z = [(R[(d < i) | (d >= i + dias)]) for i in range(N - dias + 1)]; s = np.array([x.sum() for x in z]); j = s.argmin(); l.append(f'{dias} dias seguidos fora: mediana {np.median(s):+.0f}R, pior {s.min():+.0f}R (fora desde {(pd.Timestamp(a0) + pd.Timedelta(days=int(j))).date()}), maior queda {max(qd(x) for x in z[::5]):.0f}R')
        print(f'Impulso H1 {p} spread {c}: ' + ' | '.join(l))
