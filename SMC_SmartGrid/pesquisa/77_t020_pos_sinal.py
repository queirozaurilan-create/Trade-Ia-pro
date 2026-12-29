#!/usr/bin/env python3
"""T020b: o que o preco faz depois do sinal, contra velas comparaveis. Registro em colaboracao/tarefas/T019_T020_custos_ablacao_pos_sinal.md. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/77_t020_pos_sinal.py"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('67_t014_triagem'); C, np, pd = M.C, M.np, M.pd; from concurrent.futures import ProcessPoolExecutor as PP; from math import erfc
HZ = (1, 3, 5, 10, 20, 50); TF = (1, 5, 15, 30, 60, 240)
def base_limpa(v, cel, mes):
    """media das velas comparaveis (mesmo ano, faixa de 4 h e terco de ATR) dos OUTROS meses. A media do proprio mes, prevista no registro, inclui as vizinhas que contem o movimento do sinal e puxa tudo para baixo (ver 'testa')."""
    d = pd.DataFrame(dict(v=v, c=cel, m=mes)); g = d.groupby('c').v.agg(['sum', 'count']); h = d.groupby(['c', 'm']).v.agg(['sum', 'count']); i = pd.MultiIndex.from_arrays([cel, mes]); return (g['sum'].reindex(cel).values - h['sum'].reindex(i).values) / (g['count'].reindex(cel).values - h['count'].reindex(i).values)
def passeio(p):
    """precos de passeio aleatorio com a volatilidade real de cada minuto: nenhum sinal pode ter vantagem"""
    E = C.carrega('BTCUSDm', p, 1e-9); r = np.log(E[:, 4] / E[:, 1]); s = pd.Series(np.abs(r)).ewm(span=240).mean().values * 1.25; g = np.random.default_rng(5); n = len(E); x = np.cumsum(g.normal(0, s)); c = 100 * np.exp(x); o = np.r_[100, c[:-1]]; a = np.abs(g.normal(0, .5, n)) * s; b = np.abs(g.normal(0, .5, n)) * s; F = E.copy(); F[:, 1] = o; F[:, 4] = c; F[:, 2] = np.maximum(o, c) * (1 + a); F[:, 3] = np.minimum(o, c) * (1 - b); F[:, 6:9] = F[:, 1:4]; return F
def um(z):
    at, p = z[:2]; mesmo = len(z) > 2 and z[2] == 'mes'; E = passeio(p) if at == 'PASSEIO' else C.carrega(at, p, 1e-9); L = []; t0, t1 = M.ts(M.PER[p][0]), M.ts(M.PER[p][1])
    for mn in TF:
        b = C.velas(E, mn); X, _ = M.regras(b); n = len(b['c']); A = b['atr']; c = b['c']; corpo = c - b['o']; X['Impulso'] = np.where(abs(corpo) > 1.2 * A, np.sign(corpo), 0).astype(np.int64); X['Impulso'][:300] = 0; pct = pd.Series(A / c).rolling(500, min_periods=100).rank(pct=True).fillna(.5).values; dt = pd.to_datetime(b['t'], unit='s'); mes = (dt.year * 12 + dt.month).values; cel = ((mes if mesmo else dt.year.values) * 100 + (b['t'] % 86400 // 14400) * 10 + np.minimum((pct * 3).astype(int), 2)).astype(np.int64); w = (b['t'] // 86400 + 3) // 7; ok = (b['t'] >= t0) & (b['t'] < t1) & np.isfinite(A) & (A > 0); ok[:300] = False
        F = {}
        for h in HZ: f = np.full(n, np.nan); f[:-h] = (c[h:] - c[:-h]) / A[:-h]; f[:-h][b['t'][h:] - b['t'][:-h] > (h + 2) * mn * 60 * 1.5] = np.nan; F[h] = f
        mx = pd.Series(b['h'][::-1]).rolling(20).max().values[::-1]; mi = pd.Series(b['l'][::-1]).rolling(20).min().values[::-1]; up, dn = np.full(n, np.nan), np.full(n, np.nan); up[:-20] = (mx[1:-19] - c[:-20]) / A[:-20]; dn[:-20] = (c[:-20] - mi[1:-19]) / A[:-20]
        base = {k: pd.Series(np.where(ok, v, np.nan)).groupby(cel).transform('mean').values if mesmo else base_limpa(np.where(ok, v, np.nan), cel, mes) for k, v in list(F.items()) + [('up', up), ('dn', dn)]}; pb = 1e4 * A / c
        for nm, s in X.items():
            k = ok & (s != 0)
            if k.sum() < 100: continue
            d = s[k]; r = dict(ativo=at, p=p, tf=mn, regra=nm, n=int(k.sum())); fv = np.where(d > 0, up[k], dn[k]); ct = np.where(d > 0, dn[k], up[k]); fb = np.where(d > 0, base['up'][k], base['dn'][k]); cb = np.where(d > 0, base['dn'][k], base['up'][k]); r['favor'] = np.nanmean(fv - fb); r['contra'] = np.nanmean(ct - cb)
            for h in HZ:
                x = d * (F[h][k] - base[h][k]); g = np.isfinite(x); a = pd.Series(x[g]).groupby(w[k][g]).agg(['sum', 'size']); m = x[g].mean(); se = np.sqrt(((a['sum'] - m * a['size']) ** 2).sum()) / g.sum(); r[f'a{h}'] = m; r[f't{h}'] = m / se; r[f'pb{h}'] = np.mean(x[g] * pb[k][g])
            L.append(r)
    return pd.DataFrame(L)
if __name__ == '__main__':
    if sys.argv[1:] == ['testa']:
        with PP(2) as ex: a, b = ex.map(um, [('PASSEIO', 'v', 'mes'), ('PASSEIO', 'v')])
        for nm, T in (('mesmo mes (registro)', a), ('outros meses do ano (usado)', b)): t = T[[f't{h}' for h in HZ]].values.ravel(); print(f'passeio aleatorio, controle {nm}: {len(t)} medidas, t medio {np.nanmean(t):+.2f}, |t| > 1,96 em {100*np.nanmean(abs(t) > 1.96):.0f}% (certo: 0 e 5%)')
        sys.exit()
    with PP(2) as ex: T = pd.concat(list(ex.map(um, [(a, p) for a in C.ATIVOS for p in 'vm'])), ignore_index=True)
    T.round(4).to_csv('../colaboracao/resultados/T020_pos_sinal.csv', index=False); pd.set_option('display.width', 220); pd.set_option('display.max_rows', 300); K = ['ativo', 'tf', 'regra']
    Z = pd.concat([T[K + ['p', 'n', f'a{h}', f't{h}', f'pb{h}']].set_axis(K + ['p', 'n', 'a', 't', 'pb'], axis=1).assign(h=h) for h in HZ]); V, m = Z[Z.p == 'v'].copy(), Z[Z.p == 'm'].set_index(K + ['h']); V['pv'] = V.t.abs().map(lambda x: erfc(x / 2 ** .5)); V = V.sort_values('pv'); q = V.pv.values * len(V) / np.arange(1, len(V) + 1); V['fdr'] = np.minimum.accumulate(q[::-1])[::-1]; cus = pd.read_csv('../colaboracao/resultados/T019_custos.csv').set_index(['ativo', 'tf']).custo_pb
    S_ = V[V.fdr < .05].set_index(K + ['h']).join(m[['n', 'a', 't', 'pb']], rsuffix='_m'); S_['conf'] = (np.sign(S_.a) == np.sign(S_.a_m)) & (S_.t_m.abs() > 1.96); S_['custo'] = [cus[(i[0], i[1])] for i in S_.index]; S_['paga'] = S_.conf & (S_.pb_m.abs() > S_.custo)
    print(f'{len(V)} medidas em 2018-22; {len(S_)} passam na FDR de 5%, {int((S_.a > 0).sum())} a favor e {int((S_.a < 0).sum())} contra o sinal; {int(S_.conf.sum())} confirmam em 2023-26 (t > 1,96 e mesmo lado); {int(S_.paga.sum())} dessas andam mais que o custo de hoje')
    print('\nPassam, confirmam e andam mais que o custo (pb = 0,01%; a = ATR)\n' + S_[S_.paga].reset_index()[K + ['h', 'n', 'pb', 't', 'n_m', 'pb_m', 't_m', 'custo']].sort_values(K + ['h']).round(2).to_string(index=False))
    for h in (5, 20): print(f'\nAlem da vela comparavel apos {h} velas, em pb, media dos 3 ativos, 2023-nov/26\n' + T[T.p == 'm'].pivot_table(index='regra', columns='tf', values=f'pb{h}').round(2).to_string())
    print('\nIda a favor menos ida contra em 20 velas, em ATR, 2023-nov/26\n' + T[T.p == 'm'].assign(x=T.favor - T.contra).pivot_table(index='regra', columns='tf', values='x').round(3).to_string())
