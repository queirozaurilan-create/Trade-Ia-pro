#!/usr/bin/env python3
"""T022: H15, H16 e H17. Registro em colaboracao/tarefas/T022_ciclo2_tres_hipoteses.md. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/78_t022_ciclo2.py [testa]"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('76_t021_ciclo1'); C, np, pd, ts, SL = Q.C, Q.np, Q.pd, Q.ts, Q.SL; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP; CST = (('zero', 1e-9, 0.), ('hoje', 0, 1.), ('epoca', None, 1.), ('epoca x1.5', None, 1.5), ('epoca x2', None, 2.))
def custo(E, f): s = E[:, 6] - E[:, 1]; E = E.copy(); E[:, 6:9] += ((f - 1) * s)[:, None]; return E
@njit(cache=True)
def ruido(E, dia, ab, fec, sig, A, prim, n0, n1, fimdia):
    """uma passada por minuto. dia: indice do dia; ab, fec: abertura do dia e fechamento de ontem; sig[dia, meia hora]; A[dia, meia hora]: ATR conhecido ali. A decisao da meia hora m usa o ultimo fechamento antes dela e executa na abertura do minuto seguinte."""
    o = []; pos = 0; en = st = q = 0.; ti = 0.; pv = vv = 0.; da = -1; ultm = -1
    for i in range(len(E)):
        d = dia[i]; s = E[i, 0] % 86400; m = int(s // 1800)
        if d != da:
            if pos: p = E[i, 1] if pos > 0 else E[i, 6]; o.append((ti, E[i, 0], pos, (p - en) * pos / q, q, en, 0.)); pos = 0
            da = d; pv = vv = 0.; ultm = m
        if pos and s >= fimdia: p = E[i, 1] if pos > 0 else E[i, 6]; o.append((ti, E[i, 0], pos, (p - en) * pos / q, q, en, 0.)); pos = 0
        if m != ultm and i > 0 and E[i, 0] - E[i - 1, 0] <= 120 and s % 1800 < 120:
            ultm = m; c = E[i - 1, 4]; g = sig[d, m]
            if g > 0 and vv > 0 and fec[d] > 0:
                up = max(ab[d], fec[d]) * (1 + g); lo = min(ab[d], fec[d]) * (1 - g); vw = pv / vv
                if (pos > 0 and c < max(up, vw)) or (pos < 0 and c > min(lo, vw)): p = E[i, 1] if pos > 0 else E[i, 6]; o.append((ti, E[i, 0], pos, (p - en) * pos / q, q, en, 0.)); pos = 0
                if pos == 0 and n0 <= s <= n1 and A[d, m] > 0:
                    if c > up: pos = 1
                    elif c < lo: pos = -1
                    if pos: en = E[i, 6] if pos > 0 else E[i, 1]; q = 3 * A[d, m]; st = en - pos * q; ti = E[i, 0]
        elif m != ultm: ultm = m
        if pos > 0 and E[i, 3] <= st: o.append((ti, E[i, 0], pos, (min(st, E[i, 1] if E[i, 0] > ti else st) - en) / q, q, en, 1.)); pos = 0
        if pos < 0 and E[i, 7] >= st: o.append((ti, E[i, 0], pos, (en - max(st, E[i, 6] if E[i, 0] > ti else st)) / q, q, en, 1.)); pos = 0
        pv += (E[i, 2] + E[i, 3] + E[i, 4]) / 3 * E[i, 9]; vv += E[i, 9]
    return o
def h15(E, at):
    d0 = (E[:, 0] // 86400).astype(np.int64); u, dia = np.unique(d0, return_inverse=True); i0 = np.flatnonzero(np.r_[True, dia[1:] != dia[:-1]]); ab = E[i0, 1]; fec = np.r_[0., E[i0[1:] - 1, 4]]; n = len(u); P = np.full((n, 48), np.nan); m = (E[:, 0] % 86400 // 1800).astype(int); f = np.flatnonzero(np.r_[m[1:] != m[:-1], True]); k = m[f] + 1; g = k < 48; P[dia[f][g], k[g]] = E[f[g], 4]     # P[d, m] = ultimo fechamento antes da meia hora m
    sig = pd.DataFrame(abs(P / ab[:, None] - 1)).rolling(14, min_periods=10).mean().shift(1).fillna(0).values; t = (u[:, None] * 86400 + np.arange(48) * 1800).ravel(); A = np.nan_to_num(Q.atr_em(E, 30, t)).reshape(n, 48); fd = 75300 if at[0] == 'X' else 86100
    return pd.DataFrame(ruido(E, dia, ab, fec, sig, A, 0, 3600, fd - 3600, fd), columns=['t', 'sai', 'd', 'R', 'q', 'en', 'stop'])
def h17(E, t0, t1):
    t, d, A, f = Q.h12(E, t0, t1); g = pd.Series(E[:, 4]).groupby(((E[:, 0] - 75600) // 86400).astype(np.int64)).last(); ma = g.rolling(20).mean(); k = (g > ma) & ma.notna(); v = {(int(x) + 1) * 86400 + 75600: b for x, b in k.items()}; return t, np.array([1. if v.get(int(x), False) else 0. for x in t]), A, f                # barra das 21h de ontem as 21h de hoje: fecha as 21h
def impulso(at, p, f):
    E = custo(C.carrega(at, p), f) if f != 1 else C.carrega(at, p); b = C.velas(E, 60); g = C.velas(E, 240); e50 = C.ema(g['c'], 50); A, c, J = b['atr'], b['c'], b['J']; corpo = c - b['o']; k = np.searchsorted(g['t'] + 14400, b['t'] + 3600, side='right') - 1; kk = np.maximum(k, 0); em, ah = e50[kk], g['atr'][kk]; s = np.where((abs(corpo) > 1.2 * A) & (np.sign(corpo) == np.sign(c - em)) & (k > 60), np.sign(corpo), 0).astype(np.int64); s[:600] = 0; q = 2 * A
    R, x = C.opera(E, J, s, q, np.zeros(len(s)), 0., 0., 1.5, 0., np.zeros(len(E), np.int64), 0., 7200); e0 = np.where(J < len(E), E[np.minimum(J, len(E) - 1), 1], np.nan); R = R - 2 * SL * f * e0 / q; u = C.fila(J, x, R, s != 0, 1e9, np.zeros(len(s))); pc = pd.Series(A / c).rolling(500, min_periods=100).rank(pct=True).values; sp = E[np.minimum(J, len(E) - 1), 5] * f
    y = pd.DataFrame(dict(t=E[J[u], 0], sai=E[x[u], 0], d=s[u], R=R[u], custo=((sp + 2 * SL * e0) / q)[u], corpo=(abs(corpo) / A)[u], adx=b['adx'][u], pct=pc[u], dist=(abs(c - em) / ah)[u], ativo=at)); t0, t1 = map(ts, Q.PER[p]); return y[(y.t >= t0) & (y.t < t1)].dropna()
VAR = ['custo', 'corpo', 'adx', 'pct', 'dist']
def filtro(Y, rg=None):
    from sklearn.linear_model import LogisticRegression; from sklearn.preprocessing import StandardScaler; from sklearn.pipeline import make_pipeline; o = []; co = []
    for a in (2023, 2024, 2025, 2026):
        i, f = ts(f'{a}-01-01'), ts(f'{a + 1}-01-01'); tr, te = Y[Y.sai < i - 7 * 86400], Y[(Y.t >= i) & (Y.t < f)].copy(); r = (tr.R > 0).values; r = r if rg is None else rg.permutation(r); m = make_pipeline(StandardScaler(), LogisticRegression(C=1.)).fit(tr[VAR], r); te['p'] = m.predict_proba(te[VAR])[:, 1]; te['aceita'] = te.p > np.median(m.predict_proba(tr[VAR])[:, 1]); o.append(te); co.append(m[-1].coef_[0])
    return pd.concat(o), np.array(co)
def um(z):
    nm, p = z; t0, t1 = map(ts, Q.PER[p]); at = 'BTCUSDm' if nm == 'H17' else nm[4:]; L = []
    for cst, c, f in CST:
        E = C.carrega(at, p, C.HOJE[at] if c == 0 else c)
        if nm == 'H17': y = Q.conta(E, h17(E, t0, t1), f)
        else: y = h15(custo(E, f) if f != 1 else E, at); y['R'] -= 2 * SL * f * y.en / y.q; y = y[(y.t >= t0) & (y.t < t1)]
        L.append(y.assign(teste=nm, p=p, custo=cst))
    return pd.concat(L)
def testa():
    ok = lambda nm, v, e: print('PASSOU' if v == e else 'FALHOU', nm, v); E = C.carrega('BTCUSDm', 'm', C.HOJE['BTCUSDm'])[:250000]; c = E[200000, 0] // 86400 * 86400
    a, b = h15(E, 'BTCUSDm'), h15(E[E[:, 0] < c], 'BTCUSDm'); a, b = a[a.sai < c - 60], b[b.sai < c - 60]; ok(f'H15: cortar o futuro nao muda nenhuma das {len(a)} operacoes', a.reset_index(drop=True).equals(b.reset_index(drop=True)), True); F = E.copy(); K = 60000.; F[:, 1], F[:, 2], F[:, 3], F[:, 4] = K - E[:, 6], K - E[:, 8], K - E[:, 7], K - E[:, 4] - E[:, 5]; F[:, 6], F[:, 7], F[:, 8] = K - E[:, 1], K - E[:, 3], K - E[:, 2]; z = h15(F, 'BTCUSDm'); print('   espelho (aproximado, usa percentual): compras e vendas', a.d.value_counts().to_dict(), z.d.value_counts().to_dict())
    x, y = h17(E, ts('2023-01-05'), int(c)), h17(E[E[:, 0] < c], ts('2023-01-05'), int(c)); ok(f'H17: cortar o futuro nao muda; {int(x[1].sum())} noites', np.array_equal(x[1][:-1], y[1][:-1]) and x[1].sum() > 20, True); ok('H17: mudar o preco depois das 21h nao muda a decisao daquele dia', np.array_equal(h17(np.where((E[:, 0] >= c - 10800)[:, None] & (np.arange(10) > 0), E * 3, E), ts('2023-01-05'), int(c))[1], x[1]), True)
if __name__ == '__main__':
    if sys.argv[1:] == ['testa']: testa(); sys.exit()
    T = ('H15 BTCUSDm', 'H15 ETHUSDm', 'H15 XAUUSDm', 'H17')
    with PP(2) as ex: Y = pd.concat(list(ex.map(um, [(a, p) for a in T for p in 'vm'])), ignore_index=True); I = {f: r for f, r in zip((1., 1.5), [pd.concat(v) for v in [list(ex.map(impulso, ['BTCUSDm', 'BTCUSDm', 'ETHUSDm', 'ETHUSDm'], 'vmvm', [f] * 4)) for f in (1., 1.5)]])}
    G = Y.groupby(['teste', 'p', 'custo'])[['t', 'R', 'stop']].apply(Q.resumo).round(3); pd.set_option('display.width', 220); print('H15 e H17, intervalo de 99%\n' + G.to_string()); G.to_csv('../colaboracao/resultados/T022_tabela.csv'); Y['ano'] = pd.to_datetime(Y.t, unit='s').dt.year; print('\nPor ano, spread da epoca\n' + Y[Y.custo == 'epoca'].pivot_table(index='teste', columns='ano', values='R').round(3).to_string()); w = Y[(Y.custo == 'epoca') & (Y.p == 'm')]; print('\nEntradas por dia, 2023-26:', (w.groupby('teste').size() / 1430).round(2).to_dict())
    for t in T: g = G.loc[t]; k = [bool(g.loc[('m', 'epoca')].R >= .05), bool(g.loc[('m', 'epoca')].ic0 > 0), bool(g.loc[('m', 'epoca x1.5')].R > 0), bool(g.loc[('v', 'epoca')].R > 0)]; print(t, k, 'PASSOU' if all(k) else 'NAO PASSOU')
    print('\nH16'); K = {}
    for f in I:
        Z, co = filtro(I[f].sort_values('t')); a, r = Z[Z.aceita], Z[~Z.aceita]; s = Q.resumo(a.assign(stop=0)); K[f] = (Z, s); print(f'custo da epoca x{f}: todas n {len(Z)} R {Z.R.mean():+.3f} | aceitas n {len(a)} R {s.R:+.3f} (99% {s.ic0:+.3f} a {s.ic1:+.3f}) PF {s.PF:.2f} | recusadas n {len(r)} R {r.R.mean():+.3f}')
        if f == 1: print('coeficientes por ano (padronizados):\n' + pd.DataFrame(co, [2023, 2024, 2025, 2026], VAR).round(2).to_string()); print('aceitas por ano', a.groupby(pd.to_datetime(a.t, unit='s').dt.year).R.agg(['size', 'mean']).round(3).to_dict()); from sklearn.metrics import roc_auc_score; print('AUC fora da amostra', round(roc_auc_score(Z.R > 0, Z.p), 3)); print('calibracao por terco da nota: previsto', Z.groupby(pd.qcut(Z.p, 3, labels=False)).p.mean().round(3).tolist(), 'observado', Z.groupby(pd.qcut(Z.p, 3, labels=False)).R.apply(lambda x: (x > 0).mean()).round(3).tolist())
    Z = K[1.][0]; wk = ((Z.t // 86400 + 3) // 7).values; h = pd.DataFrame(dict(w=wk, a=np.where(Z.aceita, Z.R, 0), na=Z.aceita, b=np.where(Z.aceita, 0, Z.R), nb=~Z.aceita)).groupby('w').sum().values.astype(float); m = h[np.random.default_rng(1).integers(0, len(h), (8000, len(h)))].sum(1); d = m[:, 0] / m[:, 1] - m[:, 2] / m[:, 3]; rg = np.random.default_rng(3); sh = [(lambda x: x[x.aceita].R.mean())(filtro(I[1.].sort_values('t'), rg)[0]) for _ in range(200)]; s = K[1.][1]
    print(f'aceitas menos recusadas: 95% {np.quantile(d,.025):+.3f} a {np.quantile(d,.975):+.3f}; rotulos embaralhados: media {np.mean(sh):+.3f}, 95% deles abaixo de {np.quantile(sh,.95):+.3f}'); k = [bool(s.R >= .05), bool(s.ic0 > 0), bool(K[1.5][1].R > 0), bool(np.quantile(d, .025) > 0), bool(s.R > np.quantile(sh, .95))]; print('H16', k, 'PASSOU' if all(k) else 'NAO PASSOU')
