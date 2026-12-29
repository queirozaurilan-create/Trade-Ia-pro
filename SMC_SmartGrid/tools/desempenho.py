#!/usr/bin/env python3
"""Relatorio de desempenho em Markdown a partir dos extratos do simulador (opcao extrato=) e do log do mesmo teste.
Uso: python tools/desempenho.py "Titulo" extrato.csv log.txt saldo_inicial [mais grupos de 4]"""
import sys, re, numpy as np, pandas as pd
N = {6: 'Impulso H1', 7: 'Pontuação H4'}
def seq(x):
    m = k = 0
    for v in x: k = k + 1 if v < 0 else 0; m = max(m, k)
    return m
def linha(nome, r, dias, semanas):
    x = r.liquido; g, p = x[x > 0].sum(), -x[x < 0].sum(); d = r.groupby(r.entrada.dt.normalize()).size().reindex(dias, fill_value=0); rd = r.groupby(r.saida.dt.normalize()).liquido.sum()
    w = r.groupby((r.entrada.dt.normalize() - pd.to_timedelta(r.entrada.dt.weekday, 'D'))).liquido.sum().reindex(semanas, fill_value=0).values; q = np.random.default_rng(1).choice(w, (5000, len(w))).sum(1)
    return dict(Conjunto=nome, **{'Operações': len(r), 'Por dia útil': len(r) / len(dias), 'Mediana por dia útil': np.median(d), 'Dias sem entrada %': 100 * (d == 0).mean(), 'Dias 5+ %': 100 * (d >= 5).mean(), 'Dias 10+ %': 100 * (d >= 10).mean(), 'Acerto %': 100 * (x > 0).mean(), 'Lucro bruto': g, 'Prejuízo bruto': -p, 'Líquido': x.sum(), '95% do líquido': f'{np.quantile(q,.025):.0f} a {np.quantile(q,.975):.0f}', 'PF': g / p if p else np.nan, 'Ganho médio': x[x > 0].mean(), 'Perda média': x[x < 0].mean(), 'Perdas seguidas': seq(x), 'Horas em média': (r.saida - r.entrada).dt.total_seconds().mean() / 3600, 'Dias com lucro / prejuízo': f'{(rd>0).sum()} / {(rd<0).sum()}', 'Custos': (r.spread + r.deslize + r.swap).sum()})
def fmt(v): return v if isinstance(v, str) else f'{v:.0f}' if isinstance(v, (int, np.integer)) or abs(v) >= 1000 else f'{v:.2f}'
a = sys.argv[1:]
for k in range(0, len(a), 4):
    t, f, l, s0 = a[k:k + 4]; s0 = float(s0); r = pd.read_csv(f); r['entrada'] = pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M'); r['saida'] = pd.to_datetime(r.saida, format='%Y.%m.%d %H:%M'); r = r.sort_values('saida'); r['est'] = (r.magic % 10).map(N); L = open(l).read()
    dias = pd.bdate_range(r.entrada.min().normalize(), r.saida.max().normalize()); sem = pd.date_range(dias[0] - pd.Timedelta(days=dias[0].weekday()), dias[-1], freq='7D'); print(f'\n## {t}\n\n`{re.search("RESULT.*", L).group(0)}`\n')
    T = [linha('**Carteira**', r, dias, sem)] + [linha(f'{x[0][:3]} {x[1]}', g, dias, sem) for x, g in r.groupby(['ativo', 'est'])]; T = pd.DataFrame(T).set_index('Conjunto').T
    print('| | ' + ' | '.join(T.columns) + ' |\n|---|' + '---:|' * len(T.columns)); [print(f'| {i} | ' + ' | '.join(fmt(v) for v in w) + ' |') for i, w in zip(T.index, T.values)]
    d = r.groupby(r.saida.dt.normalize()).liquido.sum().reindex(pd.date_range(r.entrada.min().normalize(), r.saida.max().normalize()), fill_value=0); c = s0 + d.cumsum(); x = d / c.shift(fill_value=s0); dd = float(re.search(r'DDpatrimonio=([\d.]+)', L).group(1)); neg = np.sqrt((np.minimum(x, 0) ** 2).mean()); q = (c.cummax() - c).max(); exp = [(n, float(e)) for n, e in re.findall(r'(\w+)\.set n=\d+ expR=(-?[\d.]+)', L)]
    print(f'\nSharpe anual {x.mean()/x.std()*365**.5:.2f}, Sortino {x.mean()/neg*365**.5:.2f} (resultado diário fechado). Fator de recuperação {d.sum()/q:.2f}. Maior queda do saldo fechado {q:.0f}; do patrimônio {dd}%.\n\nExpectativa em R: ' + '; '.join(f'{n.replace("_R025","")} {e:+.3f}' for n, e in exp) + '.\n')
    y = r.groupby(r.saida.dt.year).liquido.sum(); print('Por ano: ' + ' · '.join(f'{i} {v:+.0f}' for i, v in y.items()) + '\n'); m = r.groupby(r.saida.dt.to_period('M')).liquido.sum(); print(f'Meses: {(m>0).sum()} positivos, {(m<0).sum()} negativos; melhor {m.max():+.0f}, pior {m.min():+.0f}. Os 10 melhores negócios somam {r.liquido.nlargest(10).sum():.0f} de {r.liquido.sum():.0f} líquidos.')
    an = (len(d) / 365.25); cagr = (c.iloc[-1] / s0) ** (1 / an) - 1; sm = (d.groupby(np.arange(len(d)) // 7).sum() / c.shift(7, fill_value=s0).iloc[::7].values).values; k = max(1, int(len(sm) * .05)); b5 = r.liquido.nlargest(5).sum(); r5 = r.drop(r.liquido.nlargest(5).index).liquido; print(f'\nCalmar {100*cagr/dd:.2f} ({100*cagr:.1f}% ao ano sobre {dd}% de queda). Expected Shortfall semanal de 5%: {100*np.sort(sm)[:k].mean():.2f}% (média das {k} piores semanas). **Sem os 5 melhores negócios: {r5.sum():+.0f}, PF {r5[r5>0].sum()/-r5[r5<0].sum():.2f}**; os 5 somam {b5:.0f}. Maior perda única {r.liquido.min():.0f}.')
    z = (d.groupby((np.arange(len(d))) // 7).sum() / c.shift(7, fill_value=s0).iloc[::7].values).values; g = np.random.default_rng(2); i = (g.integers(0, len(z), (20000, 13))[:, :, None] + np.arange(4)) % len(z); v = np.cumprod(1 + z[i.reshape(20000, 52)], axis=1); v = np.c_[np.ones(20000), v]; q = (1 - v / np.maximum.accumulate(v, axis=1)).max(1)   # blocos de 4 semanas
    print(f'\nMonte Carlo de 12 meses, 20 mil sorteios de blocos de 4 semanas, saldo fechado: ano no prejuízo {100*(v[:,-1]<1).mean():.0f}%; ano mediano {100*(np.median(v[:,-1])-1):+.1f}%; 5% piores {100*(np.quantile(v[:,-1],.05)-1):+.1f}%; queda mediana {100*np.median(q):.1f}%; queda de 10% ou mais {100*(q>=.1).mean():.1f}%; de 20% ou mais {100*(q>=.2).mean():.2f}%; de 30% ou mais {100*(q>=.3).mean():.3f}%.')
