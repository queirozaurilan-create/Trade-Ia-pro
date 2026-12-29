#!/usr/bin/env python3
"""Pedidos do Codex na T002, M001 e M002. (a) lista de operacoes da V1.30 em colaboracao/resultados; (b) intervalo de 95% da media, sorteando semanas inteiras com todos os ativos juntos; (c) sorteio da trava com blocos de 10 e 40 dias;
(d) t semanal dos 35 finalistas tambem com o spread da epoca (semana sem operacao vale zero) e comparacao de finalistas.pkl com o CSV registrado antes da prova."""
import sys, importlib; sys.path.insert(0, 'pesquisa'); K = importlib.import_module('38_conferencias'); S43 = importlib.import_module('43_sorteio_com_trava'); Q = K.Q; C, np, pd = K.C, K.np, K.pd; from concurrent.futures import ProcessPoolExecutor as PP
PER = {'v': ('2018-01-01', '2023-01-01'), 'm': ('2023-01-01', '2026-12-01')}; seg = lambda x: int(pd.Timestamp(x).timestamp())
if __name__ == '__main__':
    with PP(4) as ex: V = dict(ex.map(K.v130, [(a, p, c) for c in ('hoje', 'real') for a in C.ATIVOS for p in 'vm']))
    T = pd.concat([pd.DataFrame(dict(entrada=pd.to_datetime(x[:, 0], unit='s'), ativo=k[0][:6], modulo=m, custo=k[2], periodo=k[1], R=x[:, 1].round(4))) for k, o in V.items() for m, x in o.items()]).sort_values('entrada'); T.assign(periodo=T.periodo.map(dict(v='2018-22', m='2023-26'))).to_csv('../colaboracao/resultados/V130_operacoes_laboratorio.csv', index=False); print('(a) linhas', len(T)); rg = np.random.default_rng(13)
    for (m, p, c), g in T.groupby(['modulo', 'periodo', 'custo']):
        a, b = map(seg, PER[p]); w = (g.entrada.astype('int64').values // (10 ** 9 if g.entrada.dtype == 'datetime64[ns]' else {'s': 1, 'ms': 10 ** 3, 'us': 10 ** 6}[np.datetime_data(g.entrada.dtype)[0]]) - a) // 604800; n = (b - a) // 604800 + 1; s = np.bincount(w, g.R, n); k = np.bincount(w, None, n); I = rg.integers(0, n, (4000, n)); z = s[I].sum(1) / k[I].sum(1); r = np.sort(g.R.values)[::-1]; q = len(r) // 20
        print(f'(b) {m} {PER[p][0][:4]}+ custo {c}: n {len(r)} media {r.mean():+.3f}R, 95% de {np.quantile(z, .025):+.3f} a {np.quantile(z, .975):+.3f} | soma {r.sum():+.0f}R, as 5% melhores ({q}) somam {r[:q].sum():+.0f}R')
    for c in ('hoje', 'real'):
        g = T[T.custo == c]; d = (g.entrada - pd.Timestamp('2018-01-01')).dt.days.values; s = np.bincount(d, g.R, 3256); 
        for nome, z in (('2023-26', s[1826:]), ('2018-26', s)): print(f'(c) custo {c} {nome} 0,25%: ' + ', '.join(f'bloco {b} trava {100 * S43.trava(z[S43.indices(len(z), 365, 4000, rg, b)] * .25)[1].mean():.0f}%' for b in (10, 20, 40, 60)))
    D = pd.read_pickle(f'{Q.OUT}/prova.pkl'); F = pd.read_pickle(f'{Q.OUT}/finalistas.pkl'); R = pd.read_csv('../colaboracao/resultados/V140_finalistas_antes_da_prova.csv'); ch = ['parte', 'tempo', 'fam', 'gat', 'ctx', 'hora', 'at']; f = lambda x: x.reset_index()[ch].fillna('').astype(str).values.tolist(); print('(d) finalistas.pkl igual ao CSV registrado, na mesma ordem:', f(F) == f(R), len(F)); a, b = map(seg, PER['v']); n = (b - a) // 604800 + 1; o = []
    for ix in F.index:
        for c in ('hoje', 'real'): g = D[(D.ix == ix) & (D.pasta == 'v') & (D.custo == c)]; s = np.bincount(((np.concatenate(g.t.values) - a) // 604800).astype(int), np.concatenate(g.R.values), n); o.append((ix, c, s.mean() / s.std(ddof=1) * n ** .5))
    o = pd.DataFrame(o, columns=['ix', 'c', 't']).pivot(index='ix', columns='c', values='t'); print('    maiores t: custo de hoje', o.hoje.nlargest(3).round(2).to_dict(), '| custo da epoca', o.real.nlargest(3).round(2).to_dict(), '| t > 2,9:', int((o.hoje > 2.9).sum()), int((o.real > 2.9).sum()))
