#!/usr/bin/env python3
"""V1.40, conferencias finais. (a) V1.30 nos ticks trancados de 2018-22; (b) os 2 modulos que chegaram perto: outros ativos, spread real, correlacao e efeito na carteira V1.30; (c) limite otimista: e se o alvo viesse sempre antes do stop no mesmo minuto?"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd; P31 = importlib.import_module('31_mais_retorno'); from concurrent.futures import ProcessPoolExecutor as PP
LARG = ['ATR3 2R', 'ATR3 5R', 'ATR2 3R', 'ATR2 mudanca de estrutura']; M, G, T8, X13 = P31.M, P31.G, P31.T8, P31.X13
def v130(z):
    at, pasta, cus = z; E = C.carrega(at, pasta, C.HOJE[at] if cus == 'hoje' else None); orig = G.K.ex; G.K.ex = lambda a: E; o = {}
    E_, a, b, p, al, J, h, (LO, HI), sp = G.dados(at, 240); A = b['atr']; H, L = P31.desl(P31.mx(b['h'], 50)), P31.desl(P31.mn_(b['l'], 50)); x = M.opera(E, J, M.transicao(p, 12)[1].astype(np.int64), A, H, L, HI, LO, 1, C.SWAP); o['Pontuacao H4'] = np.column_stack([x[:, 0], x[:, 1] - 1e-4 * x[:, 3]])
    if at != 'XAUUSDm': b, s = T8.imp(a, 60, True); x = X13.seq(E, b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, C.SWAP); o['Impulso H1'] = np.column_stack([x[:, 0], x[:, 1] - 1e-4 * x[:, 3]])
    G.K.ex = orig; return z, o
def perto(z):
    """19 = BTC H1+M15+M5 impulso no M15 e no M5, media do H1 a favor, 7-20h UTC; 29 = falso rompimento M30, media do H1 a favor"""
    at, pasta, cus = z; E = C.carrega(at, pasta, C.HOJE.get(at) if cus == 'hoje' else None); b5, g, t = (C.velas(E, m) for m in (5, 15, 60)); b30 = C.velas(E, 30); K = C.contexto(t)['media']; o = {}; z0 = np.zeros(len(E), np.int8)
    s = Q.sinalB(b5, g, C.sinais(g)[0]['Impulso e continuacao'], C.sinais(b5)[0]['Impulso e continuacao']); xg = C.sinais(g)[1]
    for nm, b, s, A, bx, x, n, hs in (('Impulso M15/M5', b5, s, C.maior(b5, g, g['atr']), g, xg, 15, True), ('Falso rompimento M30', b30, C.sinais(b30)[0]['Falso rompimento'], b30['atr'], b30, C.sinais(b30)[1], 10, False)):
        P = Q.prepara(E, b, s, A, Q.estrut(b, s, n), np.zeros(len(s))); i, d, J = P[:3]; m = C.maior(b, t, K)[i] == d; hr = (E[J, 0] % 86400) // 3600; m = m & (hr >= 7) & (hr < 20) if hs else m; fl = [z0, Q.saida_por_minuto(E, bx, x, 0), z0]
        for sn in LARG: R, X, fr = Q.roda(E, P, fl, sn); k = C.fila(J, X, R, m, 9., fr); o[nm, sn] = np.column_stack([E[J[k], 0], R[k]])
    return z, o
def otimista(z):
    at, mn = z; E = C.carrega(at, custo=C.HOJE[at]); b = C.velas(E, mn); X, x = C.sinais(b); z0 = [np.zeros(len(E), np.int8)] * 3; r = {}
    for nm in ('ATR1 2R', 'ATR2 1R', 'ATR2 2R', 'ATR3 1R'):
        st, tg = C.SAIDAS[nm][:2]; a = [0., 0., 0]
        for fam, s in X.items():
            P = Q.prepara(E, b, s, b['atr'], Q.estrut(b, s), np.zeros(len(s))); i, d, J, A = P[:4]
            if len(i) < 60: continue
            R, Xs, fr = Q.roda(E, P, z0, nm); k = C.fila(J, Xs, R, np.ones(len(i), bool), 9., fr); q = st * A[k]; e = np.where(d[k] > 0, E[J[k], 6], E[J[k], 1]); f = np.where(d[k] > 0, E[Xs[k], 2], E[Xs[k], 8]); hit = ((f - e) * d[k] >= tg * q) & (R[k] < 0); Ro = np.where(hit, tg - .5 * E[J[k], 5] / q, R[k]); a[0] += R[k].sum(); a[1] += Ro.sum(); a[2] += len(k)
        r[nm] = a
    return z, r
def lin(x): y = pd.to_datetime(x[:, 0], unit='s').year; s = pd.Series(x[:, 1]).groupby((x[:, 0] // 604800).astype(int)).sum(); s = s.reindex(range(s.index.min(), s.index.max() + 1), fill_value=0); return f'n {len(x)} {x[:, 1].mean():+.3f}R t {s.mean() / s.std() * len(s) ** .5:+.1f} | ' + ' '.join(f'{q}:{x[y == q, 1].mean():+.2f}' for q in sorted(set(y)))
if __name__ == '__main__':
    with PP(4) as ex:
        fa = ex.map(v130, [(a, p, c) for a in C.ATIVOS for p in ('v', 'm') for c in ('hoje', 'real')]); fb = ex.map(perto, [(a, p, c) for a in C.ATIVOS for p in ('v', 'm') for c in ('hoje', 'real')] + [(a, 'm', 'real') for a in ('US30m', 'US500m', 'USTECm', 'DE30m', 'USOILm')]); fc = ex.map(otimista, [(a, m) for m in (1, 2, 3, 5) for a in C.ATIVOS]); ZA, ZB, ZC = dict(fa), dict(fb), dict(fc)
    print('(a) V1.30'); [print(f'  {k[0]:<8}{"2018-22" if k[1] == "v" else "2023-26"} spread {k[2]} {n}: {lin(x)}') for k, o in ZA.items() for n, x in o.items()]
    print('(b) quase aprovados, media de 4 saidas largas'); jun = lambda o, nm: (lambda x: x[np.argsort(x[:, 0])])(np.vstack([o[nm, s] for s in LARG])); [print(f'  {nm:<21}{k[0]:<8}{"2018-22" if k[1] == "v" else "2023-26"} spread {k[2]}: {lin(jun(o, nm))}') for nm in ('Impulso M15/M5', 'Falso rompimento M30') for k, o in ZB.items()]
    DI = lambda x, w=1: pd.Series(x[:, 1] * w).groupby((x[:, 0] // 86400).astype(int)).sum()
    for per, a0, a1 in (('v', '2018-01-01', '2023-01-01'), ('m', '2023-01-01', '2026-12-01')):
        ix = range(int(pd.Timestamp(a0).timestamp() // 86400), int(pd.Timestamp(a1).timestamp() // 86400)); V = sum(DI(x).reindex(ix, fill_value=0) for k, o in ZA.items() if k[1] == per and k[2] == 'hoje' for x in o.values()); S = {nm: DI(jun(ZB['BTCUSDm', per, 'hoje'], nm), .25).reindex(ix, fill_value=0) for nm in ('Impulso M15/M5', 'Falso rompimento M30')}
        for n, y in (('V1.30', V), *((f'V1.30 + {k}', V + s) for k, s in S.items())):
            z = np.cumprod(1 + .005 * y.values); print(f"   {a0[:4]}: {n:<34} ano {100 * (z[-1] ** (365 / len(z)) - 1):+.0f}% queda {100 * (1 - z / np.maximum.accumulate(np.r_[1, z])[1:]).max():.0f}%")
        for k, s in S.items(): w = lambda q: q.values[:len(q) // 7 * 7].reshape(-1, 7).sum(1); print(f'   correlacao semanal com a V1.30, {k}: {np.corrcoef(w(V), w(s))[0, 1]:+.2f}')
    print('(c) stop primeiro -> alvo primeiro (limite otimista), todos os modulos, R medio')
    for m in (1, 2, 3, 5): print(f'  M{m}:', ' | '.join(f'{s}: {sum(ZC[a, m][s][0] for a in C.ATIVOS) / sum(ZC[a, m][s][2] for a in C.ATIVOS):+.3f} -> {sum(ZC[a, m][s][1] for a in C.ATIVOS) / sum(ZC[a, m][s][2] for a in C.ATIVOS):+.3f}' for s in ('ATR1 2R', 'ATR2 1R', 'ATR2 2R', 'ATR3 1R')))
