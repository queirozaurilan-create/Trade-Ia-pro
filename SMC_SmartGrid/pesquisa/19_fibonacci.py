#!/usr/bin/env python3
"""Fibonacci e OTE com e sem, bid/ask reais da Exness. Topos e fundos so contam depois de N velas de confirmacao (sem repaint).
Perna = fundo confirmado -> topo confirmado (ou o inverso), minimo 2 ATR. Sinal: a vela toca a retracao r e FECHA de volta a favor. Stop alem da origem da perna.
Uso: 19_fibonacci.py coleta ATIVO | relatorio | impulso"""
import sys, os, importlib, pickle, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; K = importlib.import_module('15_previsoes'); X13 = K.X13; I = importlib.import_module('7_intradiario'); T8 = importlib.import_module('8_tempos_e_score'); B = os.environ['B']
TODOS = 'BTCUSDm ETHUSDm XAUUSDm USTECm US30m US500m DE30m USOILm'.split(); TFS = (1, 5, 15, 30, 60, 240); NIV = (.25, .382, .44, .5, .56, .618, .66, .705, .745, .786, .85); EXT = (1., 1.272, 1.618, 2., 2.618)
@njit(cache=True)
def pernas(h, l, atr, N):
    """Em cada vela i devolve a ultima perna confirmada ate i: direcao, origem, extremo, indice da origem, indice do extremo, indice da confirmacao."""
    n = len(h); D = np.zeros((n, 6)); ph = pl = np.nan; ih = il = -1; at = np.zeros(6)
    for i in range(2 * N, n):
        p = i - N; hi = lo = True
        for j in range(1, N + 1):
            if h[p - j] >= h[p] or h[p + j] > h[p]: hi = False
            if l[p - j] <= l[p] or l[p + j] < l[p]: lo = False
        if hi:
            ph = h[p]; ih = p
            if il >= 0 and il < p and ph - pl >= 2 * atr[i]: at = np.array([1., pl, ph, il, ih, i])
        if lo:
            pl = l[p]; il = p
            if ih >= 0 and ih < p and ph - pl >= 2 * atr[i]: at = np.array([-1., ph, pl, ih, il, i])
        D[i] = at
    return D
@njit(cache=True)
def sinais_r(o, h, l, c, atr, D, r, val):
    """Um sinal por perna: primeiro toque na retracao r com fechamento a favor; cancela se a origem for perdida."""
    n = len(c); s = np.zeros(n, np.int64); conf = -1.; morta = False
    for i in range(1, n):
        d = D[i, 0]
        if d == 0: continue
        if D[i, 5] != conf: conf = D[i, 5]; morta = False
        if morta: continue
        A, Z = D[i, 1], D[i, 2]; niv = Z - r * (Z - A)
        if (d > 0 and l[i] < A) or (d < 0 and h[i] > A) or i - conf > val: morta = True; continue
        if ((l[i] <= niv and c[i] > niv and c[i] > o[i]) if d > 0 else (h[i] >= niv and c[i] < niv and c[i] < o[i])): s[i] = int(d); morta = True
    return s
def coleta(at):
    E = K.ex(at); a = X13.m1ex(E); out = []; BB = {mn: I.prep(barras(a, mn)) for mn in TFS}; DD = {mn: pernas(b['h'], b['l'], b['atr'], 5) for mn, b in BB.items()}; SUP = {1: 15, 5: 60, 15: 60, 30: 240, 60: 240, 240: None}
    for mn in TFS:
        b, D = BB[mn], DD[mn]; o, h, l, c, at_ = b['o'], b['h'], b['l'], b['c'], b['atr']; bos, cho, swp, fvg, ob = estrutura(o, h, l, c, at_, 5); cs = {k: np.vstack([np.r_[0, np.cumsum(x == 1)], np.r_[0, np.cumsum(x == -1)]]) for k, x in dict(bos=bos, cho=cho, swp=swp, fvg=fvg, ob=ob).items()}
        g = BB.get(SUP[mn]); 
        for r in NIV:
            s = sinais_r(o, h, l, c, at_, D, r, 60); i = np.flatnonzero(s); j = b['prox'][i]; m = (j < len(E)) & (i > 300); i, j = i[m], j[m]; d = s[i]; A, Z, i0, i1 = D[i, 1], D[i, 2], D[i, 3].astype(int), D[i, 4].astype(int); lado = (d < 0).astype(int)
            ev = lambda k, x, y: cs[k][lado, y + 1] - cs[k][lado, x] > 0; q = np.zeros((len(i), 6), bool); q[:, 0] = ev('bos', i0, i1); q[:, 1] = ev('cho', i0, i1); q[:, 2] = ev('swp', np.maximum(i0 - 3, 0), np.minimum(i0 + 3, i)); q[:, 3] = ev('fvg', np.maximum(i - 2, 0), i); q[:, 4] = ev('ob', np.maximum(i - 2, 0), i)
            if g is not None:                                                                                                             # tempo maior: perna no mesmo sentido e preco na metade favoravel (discount/premium)
                k = np.searchsorted(g['prox'], b['prox'][i], side='right') - 1; G = DD[SUP[mn]][np.maximum(k, 0)]; ret = (G[:, 2] - c[i]) / np.where(G[:, 2] != G[:, 1], G[:, 2] - G[:, 1], 1); q[:, 5] = (G[:, 0] == d) & (ret >= .5) & (ret < 1) & (k >= 0)
            ent = np.where(d > 0, E[j, 6], E[j, 1]); dist = (ent - A) * d + .1 * at_[i]; ok = dist > .5 * at_[i]
            for x, e in enumerate(EXT + (0.,)):
                alvo = (A + e * (Z - A) - ent) * d if e else np.zeros(len(i)); R = np.full(len(i), np.nan); C = R.copy(); F = np.zeros(len(i), np.int64)
                roda(E, j, d.astype(float), dist, alvo, np.zeros(len(i)) if e else 3 * at_[i], ok & ((alvo > .3 * dist) if e else True), 200 * mn, R, C, F); u = np.isfinite(R)
                livre = -1; pega = np.zeros(len(i), bool)
                for z in np.flatnonzero(u):
                    if j[z] >= livre: pega[z] = True; livre = F[z] + 1
                z = np.flatnonzero(pega); out.append(np.column_stack([np.full(len(z), mn), np.full(len(z), r), np.full(len(z), x), E[j[z], 0], R[z], C[z], ent[z] / dist[z], q[z]]))
    np.save(f'{B}/fib_{at}.npy', np.vstack(out).astype(np.float64)); print(at, sum(map(len, out)), flush=True)
@njit(cache=True)
def roda(E, J, d, dist, tp, tr, ok, mx_, R, C, F):
    for i in range(len(J)):
        if ok[i] and dist[i] > 0: R[i], C[i], F[i] = X13_um(E, J[i], d[i], dist[i], tp[i], tr[i], mx_, 2e-4)
X13_um = X13.um
def f(x): return f'{x.mean():+.3f}({tst(x)[2]:+.1f})' if len(x) > 30 else '   -       '
def relatorio():
    W = []
    for n, at in enumerate(TODOS): x = np.load(f'{B}/fib_{at}.npy'); W.append(np.column_stack([x, np.full(len(x), n)]))
    W = pd.DataFrame(np.vstack(W), columns='mn r x t R C k bos cho swp fvg ob sup at'.split()); W['new'] = W.t >= pd.Timestamp('2025-07-01').timestamp(); W['br'] = W.R + W.C; dias = (W.t.max() - W.t.min()) / 86400; W['cr'] = W['at'] < 2; S_ = list(EXT) + ['trail']
    print('Media R LIQUIDA (t). 8 ativos juntos, 2023 a nov/2026\nA) RETRACAO: niveis de Fibonacci (*) x niveis comuns, media BRUTA e liquida sobre todos os alvos fixos'); fx = W[W.x < 5]
    print('nivel   ' + ''.join(f'{"M" + str(m) if m < 60 else "H" + str(m // 60):>17}' for m in TFS)); fib = (.382, .5, .618, .705, .786)
    for r in NIV: print(f'{100 * r:5.1f}% {"*" if r in fib else " "}' + ''.join(f'  {g.br.mean():+.3f}/{g.R.mean():+.3f}' for m in TFS for g in [fx[(fx.r == r) & (fx.mn == m)]]))
    for nome, s in (('Fibonacci', fx.r.isin(fib)), ('comuns 25/44/56/66/74,5/85', ~fx.r.isin(fib))): print(f'{nome:<28}', ' '.join(f'{fx[s & (fx.mn == m)].R.mean():+.3f}' for m in TFS))
    print('\nB) ALVO na extensao (entrada OTE 61,8/70,5/78,6): liquido | acerto'); O = W[W.r.isin((.618, .705, .786))]
    for x, e in enumerate(S_): print(f'{str(e):<7}', '  '.join(f'{g.R.mean():+.3f} {100 * (g.R > 0).mean():.0f}%' for m in TFS for g in [O[(O.x == x) & (O.mn == m)]]))
    print('\nC) CONFLUENCIA (OTE 70,5%, alvo 161,8%): sem o filtro | com o filtro (operacoes por dia por ativo)'); P = W[(W.r == .705) & (W.x == 2)]
    for m in TFS:
        p = P[P.mn == m]; print(f'{"M" + str(m) if m < 60 else "H" + str(m // 60)}: todas {f(p.R.values)} {len(p) / dias / 8:.2f}/d ', end='')
        for q in ('bos', 'cho', 'swp', 'fvg', 'ob', 'sup'): print(f'| {q} sem {p[p[q] == 0].R.mean():+.3f} com {f(p[p[q] == 1].R.values)} {(p[q] == 1).sum() / dias / 8:.2f}/d ', end='')
        n = p[['bos', 'cho', 'swp', 'fvg', 'ob', 'sup']].sum(axis=1); print('| 3+ juntas ' + f(p[n >= 3].R.values))
    print('\nD) VALIDACAO: escolhe as melhores combinacoes em 2023-jun/25 e mede em jul/25-nov/26'); L = []
    for (m, r, x), g in W.groupby(['mn', 'r', 'x']):
        for q in ('todas', 'bos', 'cho', 'swp', 'fvg', 'ob', 'sup'):
            for cl, z in (('todos', slice(None)), ('cripto', g.cr), ('indices/ouro/petroleo', ~g.cr)):
                y = g[z] if cl != 'todos' else g; y = y[y[q] == 1] if q != 'todas' else y; a, b = y[~y.new].R.values, y[y.new].R.values
                if len(a) > 100 and len(b) > 50: L.append((m, r, S_[int(x)], q, cl, len(a), a.mean(), tst(a)[2], len(b), b.mean(), tst(b)[2], len(y) / dias))
    L = pd.DataFrame(L, columns='mn r alvo filtro ativos n1 R1 t1 n2 R2 t2 dia'.split()); print(len(L), 'combinacoes; positivas em 2023-jun25:', (L.R1 > 0).sum(), '; positivas nos dois:', ((L.R1 > 0) & (L.R2 > 0)).sum(), f'; correlacao entre periodos {np.corrcoef(L.R1, L.R2)[0, 1]:+.2f}'); print(L.sort_values('t1', ascending=False).head(15).round(3).to_string(index=False)); u = L.sort_values('t1', ascending=False).head(50); print('50 melhores do 1o periodo: media no 1o %+.3fR, no 2o %+.3fR, positivas no 2o %d' % (u.R1.mean(), u.R2.mean(), (u.R2 > 0).sum()))
    v = L[(L.dia >= 10) & (L.dia <= 25)]; print(f'com 10 a 25 op/dia (soma dos ativos): {len(v)} combinacoes; positivas nos dois periodos {((v.R1 > 0) & (v.R2 > 0)).sum()}; melhor no 1o:', v.sort_values('R1').tail(1).round(3).to_string(index=False, header=False)); print('   H1 e H4, combinacoes com t1>1 e R2>0:', ((L.mn >= 60) & (L.t1 > 1) & (L.R2 > 0)).sum(), 'de', ((L.mn >= 60) & (L.t1 > 1)).sum())
def impulso():
    print('E) IMPULSO entrando direto x esperando a retracao de Fibonacci da vela de impulso (ate 12 velas). R por SINAL conta 0 quando nao entrou')
    for mn, e in ((240, False), (60, True), (30, True), (15, True)):
        for gr, ats in (('BTC+ETH', TODOS[:2]), ('6 outros', TODOS[2:])):
            res = {}
            for at in ats:
                E = K.ex(at); a = X13.m1ex(E); b, s = T8.imp(a, mn, e); i = np.flatnonzero(s); i = i[b['prox'][i] + 13 * mn < len(E)]
                for r in (0., .382, .5, .618, .705, .786):
                    livre = -1; x = []; nsin = 0
                    for k in i:
                        d = float(s[k]); j = b['prox'][k]
                        if j < livre: continue
                        nsin += 1
                        if r: 
                            A, Z = (b['l'][k], b['h'][k]) if d > 0 else (b['h'][k], b['l'][k]); nv = Z - r * (Z - A); w = E[j:j + 12 * mn]; t = (w[:, 8] <= nv) if d > 0 else (w[:, 2] >= nv)
                            if not t.any(): continue
                            j = j + int(t.argmax()) + 1
                        R, C, F = X13.um(E, j, d, 2 * b['atr'][k], 0., 3 * b['atr'][k], 10 ** 9, SWAP); x.append(R); livre = F + 1
                    y = res.setdefault(r, [[], 0]); y[0] += x; y[1] += nsin
            print(f'  {"H" + str(mn // 60) if mn >= 60 else "M" + str(mn):<4}{gr:<9}', ' | '.join(f'{"direto" if not r else f"{100 * r:.1f}%"} {f(np.array(x))} por sinal {sum(x) / n:+.3f}' for r, (x, n) in res.items()))
if __name__ == '__main__': {'coleta': lambda: coleta(sys.argv[2]), 'relatorio': relatorio, 'impulso': impulso}[sys.argv[1]]()
