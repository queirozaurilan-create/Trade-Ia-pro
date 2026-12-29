#!/usr/bin/env python3
"""V1.40: prova unica dos finalistas em ticks da Exness de 2018 a 2022, nunca usados. Mesmas regras, sem ajuste. Spread de hoje (favoravel) e spread real da epoca.
Aprovacao fixada antes: media das 18 saidas > 0 nos dois custos e t semanal acima de 2,9 (5% dividido por ~25 hipoteses). Guarda as operacoes em cur/prova.pkl"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd
from concurrent.futures import ProcessPoolExecutor as PP
def f(z):
    at, pasta, cus = z; F = pd.read_pickle(f'{Q.OUT}/finalistas.pkl'); F['at'] = F['at'].fillna(''); F = F[(F['at'] == '') | (F['at'] == at)]; E = C.carrega(at, pasta, C.HOJE[at] if cus == 'hoje' else None); V, S_, K, o = {}, {}, {}, []
    v = lambda m: V.setdefault(m, None) or V.__setitem__(m, C.velas(E, m)) or V[m]
    def s_(m): S_[m] = S_.get(m) or C.sinais(v(m)); return S_[m]
    def k_(m): K[m] = K.get(m) or C.contexto(v(m)); return K[m]
    for ix, r in F.iterrows():
        if r.parte == 'A':
            b = v(r['T']); s = s_(r['T'])[0][r.fam]; P = Q.prepara(E, b, s, b['atr'], Q.estrut(b, s), np.where(s > 0, C.mx(b['h'], 50), C.mi(b['l'], 50))); bx, x = b, s_(r['T'])[1]; h = lambda n, t: C.maior(b, v(n), k_(n)[t])
            c = None if r.ctx == '-' else np.where(h(60, 'media') == h(240, 'media'), h(240, 'media'), 0) if r.ctx == 'H4+H1 media' else (-h(60, 'media') if r['T'] < 60 else -h(240, 'media')) if r.ctx == 'contra H1' else h({'M15': 15, 'H1': 60, 'H4': 240, 'D1': 1440}[r.ctx.split()[0]], r.ctx.split()[1])
        else:
            b, g, t = v(r.L), v(r.M), v(r['T']); s = Q.sinalB(b, g, s_(r.M)[0][r.fam], s_(r.L)[0][r.gat]); P = Q.prepara(E, b, s, C.maior(b, g, g['atr']), Q.estrut(b, s, 15), np.where(s > 0, C.maior(b, g, C.mx(g['h'], 20)), C.maior(b, g, C.mi(g['l'], 20)))); bx, x = g, s_(r.M)[1]; c = None if r.ctx == '-' else C.maior(b, t, k_(r['T'])[r.ctx])
        i, d, J = P[:3]; m = np.ones(len(i), bool) if c is None else c[i] == d; hr = (E[J, 0] % 86400) // 3600; m &= (hr >= 7) & (hr < 20) if r.hora != 'dia todo' else True; fl = [np.zeros(len(E), np.int8), Q.saida_por_minuto(E, bx, x, 0), Q.saida_por_minuto(E, bx, x, 1)]
        for nm in C.SAIDAS: R, X_, fr = Q.roda(E, P, fl, nm); k = C.fila(J, X_, R, m, 9., fr); o.append((ix, at, pasta, cus, nm, E[J[k], 0], R[k]))
    return o
if __name__ == '__main__':
    with PP(4) as ex: Z = [y for x in ex.map(f, [(a, p, c) for c in ('hoje', 'real') for p in ('v', 'm') for a in C.ATIVOS]) for y in x]
    D = pd.DataFrame(Z, columns=['ix', 'at', 'pasta', 'custo', 'saida', 't', 'R']); D.to_pickle(f'{Q.OUT}/prova.pkl'); F = pd.read_pickle(f'{Q.OUT}/finalistas.pkl'); L = []
    LARGAS = ['ATR3 2R', 'ATR3 5R', 'ATR2 3R', 'ATR2 mudanca de estrutura']
    for ix, r in F.iterrows():
        w = dict(at=r['at'] if isinstance(r['at'], str) else '3', tempo=r.tempo, modulo=f'{r.fam} {r.gat}'[:52], ctx=r.ctx, hora=r.hora[:4])
        for p, c, n in (('m', 'hoje', '23-26'), ('v', 'hoje', '18-22'), ('v', 'real', '18-22 real')):
            g = D[(D.ix == ix) & (D.pasta == p) & (D.custo == c)]; t = np.concatenate(g.t.values); R = np.concatenate(g.R.values); w[n] = R.mean()
            if n == '18-22': s = pd.Series(R).groupby((t // 604800).astype(int)).sum(); s = s.reindex(range(s.index.min(), s.index.max() + 1), fill_value=0); w['t'] = s.mean() / s.std() * len(s) ** .5; w['saidas+'] = f"{sum(v > 0 for v in g.groupby('saida').R.apply(lambda x: np.concatenate(x.values).mean()))}/18"; w['n'] = len(R) // 18; w['largas'] = np.concatenate(g[g.saida.isin(LARGAS)].R.values).mean(); y = pd.to_datetime(t, unit='s').year; w['anos+'] = sum(R[y == q].mean() > 0 for q in range(2018, 2023) if (y == q).any())
        L.append(w)
    L = pd.DataFrame(L); print(L.round(3).to_string()); print('positivos em 18-22, custo de hoje:', (L['18-22'] > 0).sum(), '| custo real:', (L['18-22 real'] > 0).sum(), '| aprovados:', ((L['18-22'] > 0) & (L['18-22 real'] > 0) & (L.t > 2.9)).sum(), '| media', L[['23-26', '18-22', '18-22 real']].mean().round(3).to_dict()); L.round(4).to_csv('../colaboracao/resultados/V142_prova_2018_2022_eth_corrigido.csv', index=False)
