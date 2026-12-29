#!/usr/bin/env python3
"""T005 rodada 2 / G001. (a) Filtro do Grok, regra escrita pelo Codex em b80b965: nos sinais do ETH (21 modulos, M1, M5, M15), compra so com o ultimo fechamento do BTC acima da EMA20 no mesmo tempo, venda so abaixo; barra ausente = indisponivel. Mesmo conjunto de sinais com e sem filtro.
(b) H3 da Meta AI (eb7fbc3): uma reentrada ate 4 h depois de operacao do Impulso H1 fechada com >= +1R, filtro EMA 50 do H4 intacto, vela M5 que toca a EMA20 do M15, volta para o lado certo e tem corpo >= 0,8 ATR a favor; mesmo stop e trailing; maximo 2 por ativo por dia; reentrada e sinal novo disputam a mesma vaga. Sem filtro de noticia (nao ha calendario historico)."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd; from concurrent.futures import ProcessPoolExecutor as PP
PER = {'v': ('2018-22', '2018-01-01', '2023-01-01'), 'm': ('2023-26', '2023-01-02', '2026-12-01')}; tt = lambda s: s.mean() / s.std(ddof=1) * len(s) ** .5
def sem(t, R, p): a, z = (int(pd.Timestamp(x).timestamp()) for x in PER[p][1:]); m = (t >= a) & (t < z); return np.bincount(((t[m] - a) // 604800).astype(int), R[m], (z - a - 1) // 604800 + 1)
def filtro(z):
    p, c, mn = z; ld = lambda a: C.carrega(a, p, C.HOJE[a] if c == 'hoje' else None); E = ld('ETHUSDm'); b = C.velas(E, mn); w = C.velas(ld('BTCUSDm'), mn); e = C.ema(w['c'], 20); k = np.minimum(np.searchsorted(w['t'], b['t']), len(w['t']) - 1); lado = np.where(w['t'][k] == b['t'], np.sign(w['c'] - e)[k], np.nan); X = C.sinais(b)[0]; z0 = [np.zeros(len(E), np.int8)] * 3; o = []
    for fam, s in X.items():
        P = Q.prepara(E, b, s, b['atr'], Q.estrut(b, s), np.zeros(len(s))); i, d, J = P[:3]
        if len(i) < 60: continue
        g = lado[i]; ok = ~np.isnan(g); fav = ok & (g == d); fds = ((E[J, 0] // 86400 + 3) % 7) >= 5
        for nm in ('ATR2 2R', 'ATR3 5R'):
            R, Xs, fr = Q.roda(E, P, z0, nm); v = ~np.isnan(R); q0 = C.fila(J, Xs, R, ok, 9., fr); q1 = C.fila(J, Xs, R, fav, 9., fr); a, b_ = sem(E[J[v & fav], 0], R[v & fav], p), sem(E[J[v & ok & ~fav], 0], R[v & ok & ~fav], p)
            o.append(dict(periodo=PER[p][0], custo=c, tempo=f'M{mn}', modulo=fam, saida=nm, sinais=int((v & ok).sum()), sem_barra_btc=int((~ok).sum()), aceitos=int((v & fav).sum()), soma_todos=R[v & ok].sum(), soma_aceitos=R[v & fav].sum(), soma_recusados=R[v & ok & ~fav].sum(), soma_ac_fds=R[v & fav & fds].sum(), n_ac_fds=int((v & fav & fds).sum()), t_aceitos=tt(a), n_fila_sem=len(q0), R_fila_sem=R[q0].sum(), n_fila_com=len(q1), R_fila_com=R[q1].sum()))
    return o
def h3(z):
    p, c, at = z; P31 = importlib.import_module('31_mais_retorno'); T8, X13 = P31.T8, P31.X13; E = C.carrega(at, p, C.HOJE[at] if c == 'hoje' else None); G = P31.G; orig = G.K.ex; G.K.ex = lambda a: E; a = X13.m1ex(E); h, s = T8.imp(a, 60, True); G.K.ex = orig; H4, M5, M15 = (C.velas(E, m) for m in (240, 5, 15)); g4 = np.sign(H4['c'] - C.ema(H4['c'], 50)); e20 = C.maior(M5, M15, C.ema(M15['c'], 20)); f4 = C.maior(M5, H4, g4); A1 = C.velas(E, 60); q5 = 2 * C.maior(M5, A1, A1['atr']); corpo = M5['c'] - M5['o']; at5 = C.desl(M5['atr']); fr = {d: (corpo * d >= .8 * at5) & (f4 == d) & ((M5['l'] <= e20) & (M5['c'] > e20) if d > 0 else (M5['h'] >= e20) & (M5['c'] < e20)) for d in (1, -1)}
    def um(j, d, q): r, cu, k = X13.um(E, j, float(d), q, 0., 1.5 * q, 10 ** 9, C.SWAP); return r - 1e-4 * E[j, 1] / q, k
    J = h['prox']; idx = [i for i in np.flatnonzero(s) if J[i] < len(E)]; base, com, re = [], [], []; livre = -1
    for i in idx:
        if J[i] >= livre and h['atr'][i] > 0: r, k = um(J[i], s[i], 2 * h['atr'][i]); base.append((E[J[i], 0], r)); livre = k + 1
    livre = -1; dia = {}
    for i in idx:
        if J[i] < livre or not h['atr'][i] > 0: continue
        r, k = um(J[i], s[i], 2 * h['atr'][i]); com.append((E[J[i], 0], r)); livre = k + 1; prox = next((J[x] for x in idx[np.searchsorted(idx, i) + 1:] if J[x] >= livre), len(E))
        if r < 1 or k >= len(E) - 1: continue
        fim = E[k, 0]; m0 = np.searchsorted(M5['t'], fim); m1 = np.searchsorted(M5['t'], fim + 14400 - 300, side='right')
        for m in np.flatnonzero(fr[int(s[i])][m0:m1]) + m0:
            j = M5['J'][m]
            if j >= len(E) or j >= prox: break
            if dia.get(E[j, 0] // 86400, 0) >= 2 or not q5[m] > 0: continue
            r2, k2 = um(j, s[i], q5[m]); re.append((E[j, 0], r2)); com.append((E[j, 0], r2)); dia[E[j, 0] // 86400] = dia.get(E[j, 0] // 86400, 0) + 1; livre = k2 + 1; break
    return p, c, at, *(np.array(x) if x else np.zeros((0, 2)) for x in (base, com, re))
if __name__ == '__main__':
    with PP(4) as ex: fb = ex.map(h3, [(p, c, a) for p in 'vm' for c in ('hoje', 'real') for a in ('BTCUSDm', 'ETHUSDm')]); fa = ex.map(filtro, [(p, c, m) for m in (1, 5, 15) for p in 'vm' for c in ('hoje', 'real')]); HB = list(fb); FA = pd.DataFrame([y for x in fa for y in x])
    FA.round(4).to_csv('../colaboracao/resultados/T005_filtro_btc_eth.csv', index=False); print('(a) filtro BTC nos sinais do ETH; media R por sinal')
    for (s, t, p, c), g in FA.groupby(['saida', 'tempo', 'periodo', 'custo'], sort=False):
        d = (pd.Timestamp(PER['v' if p == '2018-22' else 'm'][2]) - pd.Timestamp('2018-03-04' if p == '2018-22' else '2023-01-02')).days; r = g.sinais - g.aceitos; print(f"  {s} {t:<4}{p} {c:<5} sinais {g.sinais.sum():>7} todos {g.soma_todos.sum() / g.sinais.sum():+.3f} | aceitos {g.aceitos.sum() / g.sinais.sum():.0%} {g.soma_aceitos.sum() / g.aceitos.sum():+.3f} recusados {g.soma_recusados.sum() / r.sum():+.3f} | fim de semana {g.soma_ac_fds.sum() / g.n_ac_fds.sum():+.3f} | modulos > 0 com filtro {(g.soma_aceitos > 0).sum()}/{len(g)}, maior t {g.t_aceitos.max():+.2f} | por dia, soma dos modulos {g.n_fila_sem.sum() / d:.0f} -> {g.n_fila_com.sum() / d:.0f}")
    q = FA.pivot_table(index=['saida', 'tempo', 'modulo'], columns=['periodo', 'custo'], values='soma_aceitos'); print('  positivos com filtro nos dois periodos: spread de hoje', int((q.xs('hoje', axis=1, level=1) > 0).all(axis=1).sum()), '| nos dois custos', int((q > 0).all(axis=1).sum()), 'de', len(q)); print(q[(q.xs('hoje', axis=1, level=1) > 0).all(axis=1)].round(0).to_string())
    print('(b) H3 reentrada'); O = []
    for c in ('hoje', 'real'):
        T = []
        for p in 'vm':
            g = [x for x in HB if x[0] == p and x[1] == c]; ba, co, re = (np.vstack([x[k] for x in g]) for k in (3, 4, 5)); T.append(sem(re[:, 0], re[:, 1], p)); dd = lambda x: (lambda e: (np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e]).max())(np.cumsum(x[np.argsort(x[:, 0], kind='stable'), 1])); n = sum(((E1 - E0).days) for E0, E1 in [(pd.Timestamp(PER[p][1]), pd.Timestamp(PER[p][2]))])
            O.append(dict(periodo=PER[p][0], custo=c, reentradas=len(re), por_dia=len(re) / n, R_reentrada=re[:, 1].mean(), t=tt(T[-1]), base_n=len(ba), base_R=ba[:, 1].sum(), base_queda=dd(ba), com_n=len(co), com_R=co[:, 1].sum(), com_queda=dd(co)))
        print('  t dos dois periodos juntos, spread', c, round(tt(np.concatenate(T)), 2))
    O = pd.DataFrame(O).round(3); print(O.to_string(index=False)); O.to_csv('../colaboracao/resultados/T005_reentrada_h3.csv', index=False)
