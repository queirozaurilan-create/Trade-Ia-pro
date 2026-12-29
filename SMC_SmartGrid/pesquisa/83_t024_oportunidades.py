#!/usr/bin/env python3
"""T024 parte 4: pernas relevantes (zigue-zague H1 de 4 ATR, revertido por 2 ATR) contra o que o robo decidiu na hora.
Uso, em SMC_SmartGrid: B=<pasta com exr/ e t24o/> python pesquisa/83_t024_oportunidades.py [d = conta de US$ 2.342 | g = conta de US$ 100 mil]"""
import os, sys, glob, numpy as np, pandas as pd
B = os.environ['B']; INI = pd.Timestamp('2023-03-10'); FIM = pd.Timestamp('2026-12-01'); pd.set_option('display.width', 220)
W = lambda x, n: pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values; em = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean()
def barras(f, mn):
    m = pd.read_csv(f, header=None, names='t o h l c v s'.split()); g = m.t // (60 * mn) * (60 * mn); q = m.groupby(g).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), v=('v', 'sum'), s=('s', 'first')); q.index = pd.to_datetime(q.index, unit='s')
    q['atr'] = W(np.r_[q.h.iloc[0] - q.l.iloc[0], np.maximum(q.h.values[1:], q.c.values[:-1]) - np.minimum(q.l.values[1:], q.c.values[:-1])], 14); return q
def pernas(q, K=2.):
    """pivos: (indice do extremo, indice da confirmacao, tipo do extremo). Confirmado quando o preco volta K ATR (fechamento)."""
    h, l, c, a = (q[k].values for k in ('h', 'l', 'c', 'atr')); P = []; d = 1; e = 0
    for i in range(1, len(c)):
        if (h[i] >= h[e]) if d > 0 else (l[i] <= l[e]): e = i
        x = h[e] if d > 0 else l[e]
        if (x - c[i]) * d >= K * a[i] and i > e: P.append((e, i, d)); d = -d; e = e + 1 + int(np.argmax(h[e + 1:i + 1]) if d > 0 else np.argmin(l[e + 1:i + 1]))
    return P
def tabela(q):
    P = pernas(q); L = []
    for (e0, k0, d0), (e1, k1, d1) in zip(P[:-1], P[1:]):
        d = -d0; p0 = q.l.iloc[e0] if d > 0 else q.h.iloc[e0]; p1 = q.h.iloc[e1] if d > 0 else q.l.iloc[e1]
        L.append((q.index[e0], q.index[k0] + pd.Timedelta('1h'), q.index[e1] + pd.Timedelta('1h'), q.index[k1] + pd.Timedelta('1h'), d, p0, q.c.iloc[k0], p1, q.c.iloc[k1], q.atr.iloc[k0], abs(p1 - p0) / q.atr.iloc[e0]))
    return pd.DataFrame(L, columns='ini conf fim rev d p0 pconf p1 prev atr tam'.split())
def nota(q4):
    c = q4.c; s = {n: c.rolling(n).mean() for n in (9, 20, 100, 200)}; df = c.diff(); u, w = W(df.clip(lower=0).fillna(0), 14), W((-df).clip(lower=0).fillna(0), 14); r = pd.Series(100 * u / (u + w), c.index); tp = (q4.h + q4.l + c) / 3; dia = c.index.normalize(); vw = (tp * q4.v).groupby(dia).cumsum() / q4.v.groupby(dia).cumsum()
    sg = lambda a, b: np.sign(a - b); cd = sg(c, q4.o); al = ((s[9] > s[20]) & (s[20] > s[100]) & (s[100] > s[200])).astype(int) - ((s[9] < s[20]) & (s[20] < s[100]) & (s[100] < s[200])).astype(int)
    return 2 * sg(c, s[200]) + 2 * al + sg(s[9], s[20]) + sg(c, s[20]) + (r >= 55).astype(int) - (r <= 45).astype(int) + sg(r, r.shift()) + sg(c, s[20]) + sg(c, vw) + cd * (cd == sg(c, s[9])) + cd * (q4.v > q4.v.rolling(20).mean())
def le(p): return pd.concat([pd.read_csv(f, sep=';') for f in glob.glob(p)])
CT = (sys.argv + ['d'])[1]; T = f'{B}/t24o/{CT}/Common/SSG/tester'; tot = []; det = []
for at in ('BTC', 'ETH', 'XAU'):
    f = f'{B}/exr/{at}USDm_m.csv'; q = barras(f, 60); q4 = barras(f, 240); L = tabela(q); L = L[(L.ini >= INI) & (L.rev < FIM)]
    G = L[L.tam >= 4].copy(); ce = le(f'{T}/{at}USDm_*_cestas.csv'); ce['a'] = pd.to_datetime(ce.abertura); ce['z'] = pd.to_datetime(ce.fechamento); ce['d'] = np.where(ce.direcao == 'BUY', 1, -1)
    de = le(f'{T}/{at}USDm_*_decisoes.csv'); de['t'] = pd.to_datetime(de.data); de['detalhe'] = de.detalhe.fillna('')
    # sinais recalculados do zero
    S = []
    if at != 'XAU':
        e50 = (np.sign(q4.c - em(q4.c, 50))); e50.index = e50.index + pd.Timedelta('4h'); corpo = q.c - q.o; s = np.sign(corpo) * (corpo.abs() > 1.2 * q.atr); s.index = s.index + pd.Timedelta('1h'); lado = e50.reindex(s.index, method='ffill'); S += [(t, int(v), 'Impulso', 'ok' if lado[t] == v else 'H4') for t, v in s[s != 0].items()]
    n = nota(q4); n.index = n.index + pd.Timedelta('4h'); S += [(t, int(np.sign(v)), 'Pontuação', 'ok') for t, v in n[n.abs() >= 12].items()]
    S = pd.DataFrame(S, columns='t d est f'.split()); S = S[(S.t >= INI) & (S.t < FIM)]
    A = ce[['a', 'd', 'estrategia']].assign(t=ce.a.dt.floor('h')); x = A.merge(S[S.f == 'ok'], on=['t', 'd'], how='left'); print(f'{at}: {len(ce)} operacoes do robo; {x.est.notna().mean():.1%} batem com o sinal recalculado do zero')
    for r in G.itertuples():
        dur = r.fim - r.ini; tm = abs(r.p1 - r.p0); w = ce[(ce.a >= r.ini) & (ce.a < r.fim)]; fav = w[w.d == r.d]; ja = ce[(ce.a < r.ini) & (ce.z > r.ini)]; ab = ce[(ce.a < r.fim) & (ce.z > r.ini)]
        si = S[(S.t > r.ini) & (S.t < r.fim) & (S.d == r.d)]; ok = si[si.f == 'ok']
        if len(fav):
            px = q.o.reindex([fav.a.min().floor('h')], method='ffill').iloc[0]; fr = (px - r.p0) * r.d / tm; cl = 'entrou cedo (ate metade)' if fr <= .5 else 'entrou tarde (passou da metade)'; res = fav.resultado_R.sum()
        elif (ja.d == r.d).any(): cl, fr, res = 'ja estava dentro', np.nan, ja[ja.d == r.d].resultado_R.sum()
        else:
            fr = res = np.nan
            if len(ok):
                dd = de[(de.t >= ok.t.min()) & (de.t < r.fim)]; dd = dd[dd.t.dt.floor('h').isin(ok.t)]; k = dd[~dd.codigo.isin(['OK', 'BLOCK_NO_SETUP'])].codigo; preso = any(((ce.a <= t) & (ce.z > t)).any() for t in ok.t)
                cl = k.mode().iloc[0] if len(k) else ('ocupado em outra operacao' if preso else 'conferir')
            elif len(si): cl = 'filtro da EMA 50 do H4'
            else: cl = 'sem sinal na regra'
        det.append((at, r.ini, r.fim, r.d, r.tam, cl, fr, res, dur.total_seconds() / 3600))
    # o que se sabia na hora: apos 2 ATR confirmados, quantas chegam a 4? e quanto rende seguir ate a reversao?
    g = L[L.conf < L.rev]; cu = {'BTC': .00012, 'ETH': .00045, 'XAU': .00007}[at] + 1e-4; R = ((g.prev - g.pconf) * g.d - cu * g.pconf) / (2 * g.atr); se = R.groupby(g.conf.dt.to_period('W')).sum(); m = g.conf.dt.to_period('W').value_counts().reindex(se.index).values
    rg = np.random.default_rng(1); ix = rg.integers(0, len(se), (4000, len(se))); bs = se.values[ix].sum(1) / m[ix].sum(1)
    tot.append((at, len(L), len(G), len(G) / ((FIM - INI).days / 7), (g.tam >= 4).mean(), R.mean(), *np.percentile(bs, [2.5, 97.5]), ((g.p1 - g.pconf) * g.d / (g.p1 - g.p0).abs())[g.tam >= 4].mean()))
D = pd.DataFrame(det, columns='ativo ini fim d tam classe fracao R horas'.split()); D.to_csv('../colaboracao/resultados/T024_oportunidades' + ('' if CT == 'd' else '_100mil') + '.csv', index=False, float_format='%.3f')
print('\nPernas >= 4 ATR por classe'); t = pd.crosstab(D.classe, D.ativo, margins=True); print(t.sort_values('All', ascending=False).to_string()); print((t / t.loc['All']).round(3).sort_values('All', ascending=False).to_string())
print('\nQuando entrou: fracao ja andada e R'); print(D[D.R.notna()].groupby(['ativo', 'classe']).agg(n=('R', 'size'), fracao=('fracao', 'mean'), R_soma=('R', 'mean')).round(3).to_string())
print('\nO que dava para saber: comprar/vender na confirmacao de 2 ATR e segurar ate a reversao de 2 ATR (R de 2 ATR, com custo de hoje)'); print(pd.DataFrame(tot, columns='ativo pernas grandes grandes_semana P(4|2) R_medio lo hi parte_restante'.split()).round(3).to_string(index=False)); print('Mesma conta em tres passeios aleatorios sem custo: P(4|2) 0,517 / 0,525 / 0,532 e R -0,035 / -0,014 / -0,013. Serie com vantagem plantada: 0,687 e +1,016R')
