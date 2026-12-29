#!/usr/bin/env python3
"""T014: regra e criterio em colaboracao/tarefas/T014_triagem_day_trade.md, publicados antes. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/67_t014_triagem.py [testa]"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd, S = C.np, C.pd, C.S
from numba import njit
from concurrent.futures import ProcessPoolExecutor as PP
ts = lambda x: int(pd.Timestamp(x).timestamp()); PER = {'v': ('2018-01-01', '2023-01-01'), 'm': ('2023-01-01', '2026-12-01')}; TFS = (1, 2, 3, 5, 10, 15, 30, 60, 240); CUSTO = ('zero', 'hoje', 'epoca'); SAI = ('ATR2 2R', 'EST 1,5R', 'ATR2 trailing 3'); LOTE = {'BTCUSDm': .01, 'ETHUSDm': .1, 'XAUUSDm': 1.}; SL = 5e-5; OUT = '../colaboracao/resultados/'; d1 = C.desl; par = C.par

@njit(cache=True)
def breaker(o, h, l, c, A):
    """Order Block (ultima vela contraria antes de um deslocamento de 1,2 ATR que fecha alem das 5 velas) atravessado por fechamento e retestado pelo outro lado em ate 60 velas."""
    n = len(c); s = np.zeros(n); Z = np.zeros((40, 5)); nz = 0                              # direcao original, topo, fundo, idade, estado: 0 vazio, 1 vivo, 2 virou breaker
    for i in range(30, n):
        for k in range(40):
            if Z[k, 4] == 0: continue
            Z[k, 3] += 1; d, T, F = Z[k, 0], Z[k, 1], Z[k, 2]
            if Z[k, 4] == 1:
                if Z[k, 3] > 120: Z[k, 4] = 0
                elif (c[i] < F if d > 0 else c[i] > T): Z[k, 4] = 2; Z[k, 3] = 0
            else:
                if Z[k, 3] > 60 or (c[i] > T if d > 0 else c[i] < F): Z[k, 4] = 0
                elif (h[i] >= F if d > 0 else l[i] <= T):                                   # OB de compra perdido vira venda
                    if (c[i] - o[i]) * d < 0 and (c[i] < F if d > 0 else c[i] > T): s[i] = -d; Z[k, 4] = 0
        for d in (1, -1):
            if d > 0: rom = c[i] > h[i - 5:i].max()
            else: rom = c[i] < l[i - 5:i].min()
            if not rom: continue
            for j in range(i - 1, i - 7, -1):
                if (c[j] - o[j]) * d < 0:
                    if ((c[i] - h[j]) if d > 0 else (l[j] - c[i])) >= 1.2 * A[i]: Z[nz % 40, 0] = d; Z[nz % 40, 1] = h[j]; Z[nz % 40, 2] = l[j]; Z[nz % 40, 3] = 0; Z[nz % 40, 4] = 1; nz += 1
                    break
    return s
@njit(cache=True)
def iguais(h, l, c, A, N):
    n = len(c); s = np.zeros(n); t1 = t0 = f1 = f0 = np.nan; ta = fa = np.nan
    for i in range(2 * N + 15, n):
        if not np.isnan(fa) and l[i] < fa: 
            if c[i] > fa: s[i] += 1
            fa = np.nan
        if not np.isnan(ta) and h[i] > ta:
            if c[i] < ta: s[i] -= 1
            ta = np.nan
        p = i - N; hi = lo = True
        for j in range(1, N + 1):
            if h[p - j] >= h[p] or h[p + j] > h[p]: hi = False
            if l[p - j] <= l[p] or l[p + j] < l[p]: lo = False
        if hi:
            t0 = t1; t1 = h[p]; ta = max(t0, t1) if abs(t1 - t0) <= .1 * A[i] else np.nan
        if lo:
            f0 = f1; f1 = l[p]; fa = min(f0, f1) if abs(f1 - f0) <= .1 * A[i] else np.nan
    return s

def regras(b):
    o, h, l, c, v, A = (b[k] for k in ('o', 'h', 'l', 'c', 'v', 'atr')); X = {}; e = C.ema(c, 20); ve = c / d1(c, 5) - 1; ac = (ve - d1(ve, 3)) / 3; h2, l2 = np.fmax(d1(h), d1(h, 2)), np.fmin(d1(l), d1(l, 2))
    X['A0'] = par((c > h2) & (c > e) & (ve > 0), (c < l2) & (c < e) & (ve < 0)); X['A1'] = np.where(np.sign(ac) == X['A0'], X['A0'], 0)
    H, L = d1(C.mx(h, 20)), d1(C.mi(l, 20)); lar = (H - L) / A; lt = (b['adx'] < 20) & (lar >= 2) & (lar <= 8); X['B0'] = par(lt & (l <= L + .1 * A) & (c > L) & (c < H) & (c > o), lt & (h >= H - .1 * A) & (c < H) & (c > L) & (c < o)); am = np.where(h > l, h - l, 1e-12)
    pav = np.where(X['B0'] > 0, np.fmin(o, c) - l, h - np.fmax(o, c)) / am; X['B1'] = np.where(pav >= .5, X['B0'], 0); X['B2'] = np.where(v < d1(C.sma(v, 20)), X['B1'], 0)
    X['C0'] = par(c > d1(C.mx(h, 5)), c < d1(C.mi(l, 5))); X['C1'] = np.where((A > 1.2 * C.sma(A, 50)) & (A > d1(A)), X['C0'], 0)
    N = 5 if b['mn'] < 15 else 3; bos, cho, swp, fvg, ob, td, sh, sl, rr = C.smc(o, h, l, c, A, N); X['S1'] = breaker(o, h, l, c, A); X['S2'] = iguais(h, l, c, A, 5)
    w = (b['t'] // 86400 + 3) // 7; g = pd.DataFrame(dict(w=w, h=h, l=l)).groupby('w').agg(h=('h', 'max'), l=('l', 'min')).shift(1); wh, wl = S(w).map(g.h).values, S(w).map(g.l).values; X['S3'] = par((l < wl) & (c > wl) & (d1(c) >= wl), (h > wh) & (c < wh) & (d1(c) <= wh))
    rec = lambda q: C.mx(np.where(q, 1., 0.), 10) > 0; X['S4'] = par(rec(swp > 0) & (cho > 0), rec(swp < 0) & (cho < 0)); me = (sh + sl) / 2; zo = np.where(ob != 0, ob, fvg); X['S5'] = np.where((zo == td) & (((zo > 0) & (c < me)) | ((zo < 0) & (c > me))), zo, 0)
    for k in X: X[k] = np.nan_to_num(X[k]).astype(np.int64); X[k][:300] = 0
    return X, (H + L) / 2

def tarefa(z):
    at, p = z; t0, t1 = ts(PER[p][0]), ts(PER[p][1]); L = []; rg = np.random.default_rng(7); fd = 75300 if at[0] == 'X' else 86100; T = []; M = {}
    for cst in CUSTO:
        E = C.carrega(at, p, {'zero': 1e-9, 'hoje': C.HOJE[at], 'epoca': None}[cst]); hr = E[:, 0] % 86400; dia = E[:, 0] // 86400; fl = np.where((hr >= fd) | (np.r_[dia[0], dia[:-1]] != dia), 2, 0).astype(np.int64); nada = np.zeros(len(E), np.int64)
        for mn in TFS:
            b = C.velas(E, mn)
            if cst == 'zero': X, meio = regras(b); fe = b['t'] + mn * 60; ok = (b['t'] >= t0) & (fe < t1) & ((mn >= 60) | (fe % 86400 < fd - 3600)); M[mn] = {k: np.where(ok, s, 0) for k, s in X.items()}, meio, {k: rg.choice(np.array([-1, 1]), len(s)) for k, s in X.items()}
            X, meio, so = M[mn]; A = b['atr']; mi5, mx5 = C.mi(b['l'], 5), C.mx(b['h'], 5); J = b['J']; e0 = np.where(J < len(E), E[np.minimum(J, len(E) - 1), 1], np.nan)
            for nm, s0 in X.items():
                for tp in ('real', 'sorteio'):
                    if tp == 'sorteio' and cst == 'zero': continue
                    s = s0 if tp == 'real' else np.where(s0 != 0, so[nm], 0); q2 = 2 * A; qe = np.fmax(np.where(s > 0, e0 - mi5, mx5 - e0) + .1 * A, .5 * A); alvo = np.where((meio - e0) * s > .55 * qe, meio, e0 + s * 1.5 * qe)
                    for sa, (q, al, tgt, tr) in zip(SAI, ((q2, None, 2., 0.), (qe, alvo, -1. if nm[0] == 'B' else 1.5, 0.), (q2, None, 0., 1.5))):
                        R, x = C.opera(E, J, s, q, np.zeros(len(s)) if al is None else al, tgt, 0., tr, 0., fl if mn < 60 else nada, 0., 1440 if mn < 60 else 7200); R = R - 2 * SL * e0 / q; u = C.fila(J, x, R, s != 0, 1e9, np.zeros(len(s)))
                        if not len(u): continue
                        r = R[u]; L.append(dict(ativo=at, p=p, custo=cst, tf=mn, regra=nm, saida=sa, tipo=tp, n=len(r), R=r.mean(), ep=r.std() / len(r) ** .5, PF=r[r > 0].sum() / max(-r[r < 0].sum(), 1e-9), acerto=100 * (r > 0).mean(), por_dia=len(r) / ((t1 - t0) / 86400), cabe=100 * np.nanmean((q[u] + 2 * SL * e0[u]) * LOTE[at] <= 5.855)))
    return pd.DataFrame(L)

def testa():
    ok = lambda nm, v, e: print('PASSOU' if v == e else 'FALHOU', nm, v); E = C.carrega('XAUUSDm', 'm', 1e-9)[:400000]
    for mn in (5, 60):
        b = C.velas(E, mn); X, me = regras(b); k = int(len(E) * .7); b2 = C.velas(E[:k], mn); Y, _ = regras(b2); n = len(b2['c']) - 1; ok(f'M{mn}: cortar os dados nao muda sinal passado', sum(int((X[q][:n] != Y[q][:n]).sum()) for q in X), 0); I = dict(b); m = 1e6
        I = dict(b, o=m - b['o'], h=m - b['l'], l=m - b['h'], c=m - b['c']); Z, _ = regras(I); ok(f'M{mn}: grafico de cabeca para baixo inverte os sinais (fora A, que usa percentual, e S1 e S4, em que uma vela pode ter os dois lados)', {q: int((X[q] != -Z[q]).sum()) for q in X if q not in ('A0', 'A1', 'S1', 'S4')}, {q: 0 for q in X if q not in ('A0', 'A1', 'S1', 'S4')}); print('sinais', {q: int((X[q] != 0).sum()) for q in X})

if __name__ == '__main__':
    if sys.argv[1:] == ['testa']: testa(); sys.exit()
    with PP(3) as ex: T = pd.concat(list(ex.map(tarefa, [(a, p) for a in C.ATIVOS for p in 'vm'])), ignore_index=True)
    T.round(4).to_csv(OUT + 'T014_tabela.csv', index=False); K = ['ativo', 'tf', 'regra', 'saida', 'tipo']; pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400); pd.set_option('display.max_columns', 40)
    T['bom'] = (T.n >= 300) & (T.R > .10) & (T.PF > 1.15); P = T.pivot_table(index=K, columns=['p', 'custo'], values='bom', aggfunc='first').fillna(False).astype(bool); P.columns = ['_'.join(c) for c in P.columns]; P['dev'] = P.v_hoje; P['passa'] = P.dev & P.m_hoje & P.m_epoca
    print('combinacoes, passam no desenvolvimento, passam em tudo\n' + P.groupby(level='tipo')[['dev', 'm_hoje', 'm_epoca', 'passa']].agg('sum').assign(total=P.groupby(level='tipo').size()).to_string()); print('\nPassaram no desenvolvimento'); r = P[P.dev].index; print(T.set_index(K).loc[r].reset_index().pivot_table(index=K, columns=['p', 'custo'], values='R').round(3).join(T[(T.p == 'm') & (T.custo == 'epoca')].set_index(K)[['n', 'por_dia', 'cabe']].round(2).set_axis(pd.MultiIndex.from_product([['m'], ['n', 'por_dia', 'cabe']]), axis=1)).to_string() if len(r) else 'nenhuma')
    q = T[(T.tipo == 'real')]; 
    for cst in CUSTO: print(f'\nMedia em R das 3 saidas e 3 ativos, 2023-nov/26, spread {cst}\n' + q[(q.p == 'm') & (q.custo == cst)].pivot_table(index='regra', columns='tf', values='R').round(3).to_string())
    z = q[(q.p == 'm') & (q.custo == 'zero')]; print('\nSem spread, 2023-nov/26: combinacoes com media acima de 2 erros-padrao:', int((z.R > 2 * z.ep).sum()), 'de', len(z), '; abaixo de -2:', int((z.R < -2 * z.ep).sum()))
    print('\nEntradas por dia (3 ativos somados, media das saidas), 2023-nov/26, epoca\n' + (q[(q.p == 'm') & (q.custo == 'epoca')].pivot_table(index='regra', columns='tf', values='por_dia') * 3).round(1).to_string())
