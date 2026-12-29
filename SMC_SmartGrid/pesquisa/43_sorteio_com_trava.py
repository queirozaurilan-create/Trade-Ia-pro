#!/usr/bin/env python3
"""Auditoria T001, itens 1 e 6: sorteio de 12 meses (blocos de 20 dias, horizonte completo, ultimo dia incluido) com a trava de 15% do robo. Mostra a chance de a trava parar a conta e o resultado com e sem ela.
Limite: usa o resultado fechado por dia; a trava real olha o patrimonio a cada tick e dispara um pouco antes. A referencia por tick e tests/conta_conjunta.sh."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('38_conferencias'); C, np, pd = K.C, K.np, K.pd; from concurrent.futures import ProcessPoolExecutor as PP
def indices(n, h, m, rg, b=20): return (rg.integers(0, n - b + 1, (m, -(-h // b)))[:, :, None] + np.arange(b)).reshape(m, -1)[:, :h]
def trava(q, lim=15.):
    c = np.cumprod(1 + q / 100, 1); dd = 100 * (1 - c / np.maximum.accumulate(np.c_[np.ones(len(c)), c], 1)[:, 1:]); hit = dd >= lim; tem = hit.any(1); i = np.where(tem, hit.argmax(1), c.shape[1] - 1); return dd.max(1), tem, c[:, -1], c[np.arange(len(c)), i]
if __name__ == '__main__':
    rg = np.random.default_rng(7); assert (indices(21, 40, 4000, rg) == 20).any(); a = trava(np.array([[-16., 10.], [-14., 10.]])); assert a[1].tolist() == [True, False] and abs(a[3][0] - .84) < 1e-9 and abs(a[2][0] - .924) < 1e-9
    with PP(4) as ex: V = dict(ex.map(K.v130, [(a, p, c) for c in ('hoje', 'real') for a in C.ATIVOS for p in 'vm']))
    o0, o1 = (int(pd.Timestamp(x).timestamp() // 86400) for x in ('2018-01-01', '2026-12-01'))
    for c in ('hoje', 'real'):
        s = sum(np.bincount((x[:, 0] // 86400).astype(int) - o0, x[:, 1], o1 - o0) for k, o in V.items() if k[2] == c for x in [y[y[:, 1] > -20] for y in o.values()])
        for nome, z in (('2023-26', s[1826:]), ('2018-26', s)):
            I = indices(len(z), 365, 4000, rg)
            for r in (.25, .35, .5): dd, t, l, f = trava(z[I] * r); print(f'custo {c} | base {nome} | risco {r}%: trava em {100 * t.mean():.0f}% dos anos | queda mediana {np.median(dd):.0f}%, 5% piores {np.quantile(dd, .95):.0f}% | retorno mediano sem trava {100 * np.median(l) - 100:+.0f}%, com trava {100 * np.median(f) - 100:+.0f}% | anos negativos com trava {100 * (f < 1).mean():.0f}%')
