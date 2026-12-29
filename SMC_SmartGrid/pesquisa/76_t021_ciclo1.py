#!/usr/bin/env python3
"""T021: H12, H13 e H14. Registro em colaboracao/tarefas/T021_ciclo1_tres_hipoteses.md. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/76_t021_ciclo1.py [testa]"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
ts = lambda x: int(pd.Timestamp(x).timestamp()); PER = {'v': ('2018-01-01', '2023-01-01'), 'm': ('2023-01-01', '2026-12-01')}; SL = 5e-5
@njit(cache=True)
def opera(E, J, d, q, fim):
    """Entra na abertura do minuto J (compra no ask, venda no bid); stop a q, conferido em cada minuto; sai na abertura do primeiro minuto com hora >= fim. Devolve R sem deslize, saida e se bateu o stop."""
    n = len(J); R = np.full(n, np.nan); X = np.zeros(n, np.int64); T = np.zeros(n)
    for i in range(n):
        j = J[i]; en = E[j, 6] if d[i] > 0 else E[j, 1]; st = en - d[i] * q[i]
        for k in range(j, len(E)):
            if E[k, 0] >= fim[i]: R[i] = ((E[k, 1] - en) if d[i] > 0 else (en - E[k, 6])) / q[i]; X[i] = k; break
            if d[i] > 0 and E[k, 3] <= st: R[i] = (min(st, E[k, 1]) - en) / q[i] if k > j else -1.; X[i] = k; T[i] = 1; break
            if d[i] < 0 and E[k, 7] >= st: R[i] = (en - max(st, E[k, 6])) / q[i] if k > j else -1.; X[i] = k; T[i] = 1; break
    return R, X, T
def atr_em(E, mn, t):
    """ATR 14 da ultima vela de mn minutos FECHADA ate o instante t"""
    b = C.velas(E, mn); k = np.searchsorted(b['t'] + mn * 60, t, side='right') - 1; return np.where(k >= 20, b['atr'][np.maximum(k, 0)], np.nan)
def minuto(E, t, tol=120):
    """primeiro minuto com hora >= t; -1 se passar da tolerancia"""
    j = np.searchsorted(E[:, 0], t); g = j < len(E); g[g] = E[j[g], 0] - t[g] <= tol; return np.where(g, j, -1)
def ny(t0, t1, hhmm, uteis=True):
    d = pd.date_range(pd.Timestamp(t0, unit='s').normalize(), pd.Timestamp(t1, unit='s').normalize()); d = d[d.dayofweek < 5] if uteis else d; h = pd.Timedelta(hours=hhmm // 100, minutes=hhmm % 100); return ((d + h).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None) - pd.Timestamp(0)).total_seconds().values.astype(np.int64)
def h12(E, t0, t1): d = np.arange(t0 // 86400, t1 // 86400) * 86400 + 75600; return d, np.ones(len(d)), atr_em(E, 60, d), d + 7200
def h14(E, t0, t1, ini, fim, ant):
    a, f, c = ny(t0, t1, ini), ny(t0, t1, fim), ny(t0 - 10 * 86400, t1, ant); k = np.searchsorted(c, a) - 1; base = np.where(k >= 0, c[np.maximum(k, 0)], 0); p0, p1 = np.searchsorted(E[:, 0], base, side='left') - 1, np.searchsorted(E[:, 0], a, side='left') - 1; ok = (p0 >= 0) & (p1 > p0) & (base - E[np.maximum(p0, 0), 0] <= 3600)      # ultimo fechamento antes de cada instante
    return a, np.where(ok, np.sign(E[np.maximum(p1, 0), 4] - E[np.maximum(p0, 0), 4]), 0), atr_em(E, 30, a), f
def h13(Eb, Ee, t0, t1):
    g = np.arange(int(Eb[0, 0]) // 60, int(Eb[-1, 0]) // 60 + 1); s = lambda E: pd.Series(E[:, 4], (E[:, 0] // 60).astype(np.int64)).pipe(lambda x: x[~x.index.duplicated()]).reindex(g).ffill(limit=2); rb, re = np.log(s(Eb)).diff(5), np.log(s(Ee)).diff(5)
    w = dict(window=1440, min_periods=1200); sd = rb.rolling(**w).std().shift(1); be = (rb.rolling(**w).cov(re) / rb.rolling(**w).var()).shift(1); e = be * rb; k = ((rb.abs() > 2.5 * sd) & (e.abs() > 0) & (re * np.sign(e) >= 0) & (re.abs() < .5 * e.abs()) & (be > 0)).fillna(False).values; t = (g[k] + 1) * 60; d = np.sign(rb.values[k]); u = (t >= t0) & (t < t1); return t[u], d[u], atr_em(Ee, 5, t[u]), t[u] + 900
def conta(E, z, f=1.):
    t, d, A, fim = z; j = minuto(E, t); k = (j >= 0) & (d != 0) & np.isfinite(A) & (A > 0); t, d, A, fim, j = t[k], d[k], A[k], fim[k], j[k]; q = 2 * A
    if f != 1: s = E[:, 6] - E[:, 1]; E = E.copy(); E[:, 6:9] += ((f - 1) * s)[:, None]
    R, X, T = opera(E, j.astype(np.int64), d.astype(float), q, fim.astype(float)); m = np.isfinite(R); y = pd.DataFrame(dict(t=t, d=d, R=R - 2 * SL * f * E[j, 1] / q, sai=E[X, 0], stop=T))[m]; u = []; liv = 0
    for i, (a, b) in enumerate(zip(y.t.values, y.sai.values)):                                 # uma posicao por vez
        if a >= liv: u.append(i); liv = b + 60
    return y.iloc[u]
def um(z):
    nm, p = z; t0, t1 = ts(PER[p][0]), ts(PER[p][1]); at = dict(H12='BTCUSDm', H13='ETHUSDm').get(nm, nm[4:]); L = []
    for cst, c, f in (('zero', 1e-9, 0.), ('hoje', C.HOJE[at], 1.), ('epoca', None, 1.), ('epoca x1.5', None, 1.5), ('epoca x2', None, 2.)):
        E = C.carrega(at, p, c); s = h12(E, t0, t1) if nm == 'H12' else h13(C.carrega('BTCUSDm', p, c), E, t0, t1) if nm == 'H13' else h14(E, t0, t1, *((1300, 1330, 1330) if at[0] == 'X' else (1530, 1600, 1600)))
        L.append(conta(E, s, f).assign(teste=nm, p=p, custo=cst))
    return pd.concat(L)
def resumo(y, al=.01):
    w = y.groupby((y.t // 86400 + 3) // 7).R.agg(['sum', 'size']).values; m = w[np.random.default_rng(1).integers(0, len(w), (8000, len(w)))].sum(1); m = m[:, 0] / m[:, 1]; r = y.R; return pd.Series(dict(n=len(y), R=r.mean(), desvio=r.std(), ic0=np.quantile(m, al / 2), ic1=np.quantile(m, 1 - al / 2), PF=r[r > 0].sum() / -r[r < 0].sum(), acerto=100 * (r > 0).mean(), stop=100 * y.stop.mean(), n_poder=(2.486 * r.std() / .05) ** 2))
def testa():
    ok = lambda nm, v, e: print('PASSOU' if v == e else 'FALHOU', nm, v); L = lambda *v: np.array([[60. * i, o, h, l, c, .1, o + .1, h + .1, l + .1, 9] for i, (o, h, l, c) in enumerate(v)]); o = lambda E, d, fim, q=1.: tuple(np.round([x[0] for x in opera(E, np.array([0]), np.array([float(d)]), np.array([q]), np.array([float(fim)]))], 3))
    P = [(100, 100.2, 99.9, 100), (100, 100.5, 99.8, 100.4), (100.4, 100.6, 100.3, 100.5)]; ok('compra: ask na entrada, bid na saida', o(L(*P), 1, 120), (.3, 2, 0)); ok('venda: bid na entrada, ask na saida', o(L(*P), -1, 120), (-.5, 2, 0)); ok('stop da compra', o(L(P[0], (100, 100, 98.5, 99), P[2]), 1, 120), (-1, 1, 1)); ok('salto passa do stop', o(L(P[0], (98, 98.1, 97, 98), P[2]), 1, 120)[0], -2.1)
    ok('15h30 de Nova York em janeiro e julho', [int(x % 86400 // 60) for x in (ny(ts('2024-01-08'), ts('2024-01-08'), 1530)[0], ny(ts('2024-07-08'), ts('2024-07-08'), 1530)[0])], [1230, 1170])
    E = C.carrega('ETHUSDm', 'm', 1e-9)[:300000]; Eb = C.carrega('BTCUSDm', 'm', 1e-9)[:300000]; c = E[200000, 0]; c = c - c % 60
    for nm, f in (('H12', lambda a, b: h12(a, ts('2023-01-05'), int(c))), ('H13', lambda a, b: h13(b, a, ts('2023-01-05'), int(c))), ('H14', lambda a, b: h14(a, ts('2023-01-05'), int(c) - 86400, 1530, 1600, 1600))):
        x, y = f(E, Eb), f(E[E[:, 0] < c], Eb[Eb[:, 0] < c]); k = x[0] < c - 7200; k2 = y[0] < c - 7200; ok(nm + ': cortar o futuro nao muda sinal, lado nem ATR; sinais ' + str(int((x[1][k] != 0).sum())), all(np.array_equal(np.nan_to_num(a[k]), np.nan_to_num(b[k2])) for a, b in zip(x, y)), True)
if __name__ == '__main__':
    if sys.argv[1:] == ['testa']: testa(); sys.exit()
    T = ('H12', 'H13', 'H14 BTCUSDm', 'H14 ETHUSDm', 'H14 XAUUSDm')
    with PP(2) as ex: Y = pd.concat(list(ex.map(um, [(a, p) for a in T for p in 'vm'])), ignore_index=True)
    Y.to_pickle(os.environ['B'] + '/t21.pkl'); G = Y.groupby(['teste', 'p', 'custo'])[['t', 'R', 'stop']].apply(resumo).round(3); pd.set_option('display.width', 220); print('intervalo de 99%\n' + G.to_string()); G.to_csv('../colaboracao/resultados/T021_tabela.csv'); Y['ano'] = pd.to_datetime(Y.t, unit='s').dt.year; print('\nPor ano, spread da epoca\n' + Y[Y.custo == 'epoca'].pivot_table(index='teste', columns='ano', values='R').round(3).to_string())
    for t in T: g = G.loc[t]; k = [bool(g.loc[('m', 'epoca')].R >= .05), bool(g.loc[('m', 'epoca')].ic0 > 0), bool(g.loc[('m', 'epoca x1.5')].R > 0), bool(g.loc[('v', 'epoca')].R > 0)]; print(t, k, 'PASSOU' if all(k) else 'NAO PASSOU')
