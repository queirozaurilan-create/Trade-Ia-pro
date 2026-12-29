#!/usr/bin/env python3
"""T001 rodada 2 e M002. Base: serie de operacoes da V1.30 por ativo, com spread de hoje ou da epoca, swap e deslize de 0,01%.
1) operacoes retiradas pelo filtro R > -20 e a causa; 2) sorteio com blocos de 20, 60 e 90 dias, com a queda da curva que para na trava; 3) todos os meses de inicio, 12 meses e ate o fim, com trava de 15%.
Usa o resultado fechado por dia: a trava real, que olha o patrimonio a cada preco, dispara um pouco antes (tests/conta_conjunta.sh)."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('38_conferencias'); S43 = importlib.import_module('43_sorteio_com_trava'); C, np, pd = K.C, K.np, K.pd; from concurrent.futures import ProcessPoolExecutor as PP
# a escala do ETH em 2018-19 e corrigida em C.carrega
def queda_parada(q, lim=15.):
    c = np.cumprod(1 + q / 100, 1); pk = np.maximum.accumulate(np.c_[np.ones(len(c)), c], 1)[:, 1:]; dd = 100 * (1 - c / pk); hit = dd >= lim; i = np.where(hit.any(1), hit.argmax(1), c.shape[1] - 1); return np.array([dd[k, :i[k] + 1].max() for k in range(len(c))])
if __name__ == '__main__':
    a = np.array([[-16., -10.]]); assert abs(S43.trava(a)[0][0] - 24.4) < 1e-9 and abs(queda_parada(a)[0] - 16) < 1e-9
    with PP(4) as ex: V = dict(ex.map(K.v130, [(a, p, c) for c in ('hoje', 'real') for a in C.ATIVOS for p in 'vm']))
    print('1) operacoes com R <= -20:'); n = 0
    for (at, p, c), o in V.items():
        for m, x in o.items():
            for t, r in x[x[:, 1] <= -20]: n += 1; print(f'   {at} {m} custo {c}: entrada {pd.Timestamp(t, unit="s")} R {r:.1f}')
    print('   total', n); o0, o1 = (int(pd.Timestamp(x).timestamp() // 86400) for x in ('2018-01-01', '2026-12-01')); d0 = pd.date_range('2018-01-01', periods=o1 - o0); rg = np.random.default_rng(11)
    def serie(c, filtro): return sum(np.bincount((x[:, 0] // 86400).astype(int) - o0, x[:, 1], o1 - o0) for k, o in V.items() if k[2] == c for x in [y[y[:, 1] > (-20 if filtro else -1e9)] for y in o.values()])
    for c in ('hoje', 'real'): s0, s1 = serie(c, False), serie(c, True); i = np.flatnonzero(s0 != s1); print(f'   custo {c}: dias alterados', [(str(d0[j].date()), round(s0[j], 1), round(s1[j], 1)) for j in i], f'| 0,25%: total sem filtro {100 * np.prod(np.maximum(1 + s0 * .0025, 0)) - 100:+.0f}%, com filtro {100 * np.prod(1 + s1 * .0025) - 100:+.0f}%')
    for c in ('hoje', 'real'):
        s = serie(c, True)
        for nome, z in (('2023-26', s[1826:]), ('2018-26', s)):
            for r in (.25, .5):
                l = []
                for b in (20, 60, 90): q = z[S43.indices(len(z), 365, 4000, rg, b)] * r; _, t, _, f = S43.trava(q); g = queda_parada(q); l.append(f'bloco {b}: trava {100 * t.mean():.0f}%, queda parada mediana {np.median(g):.0f}% e 5% piores {np.quantile(g, .95):.0f}%, retorno mediano {100 * np.median(f) - 100:+.0f}%')
                print(f'2) custo {c} | {nome} | {r}% | ' + ' | '.join(l))
        for r in (.25, .35, .5):
            ini = [i for i in range(o1 - o0 - 365 + 1) if d0[i].day == 1]; A = np.array([s[i:i + 365] for i in ini]) * r; dd, t, l, f = S43.trava(A); y = np.array([d0[i].year for i in ini]); fim = [S43.trava(s[i:][None] * r)[1][0] for i in ini]; print(f'3) custo {c} | {r}% | {len(ini)} inicios | trava em 12 meses {t.sum()} | trava ate nov/2026 {sum(fim)} | 12 meses negativos {(f < 1).sum()} | pior {100 * f.min() - 100:+.0f}% mediana {100 * np.median(f) - 100:+.0f}% | mediana por ano de inicio ' + ' '.join(f'{g}:{100 * np.median(f[y == g]) - 100:+.0f}%' for g in sorted(set(y))))
