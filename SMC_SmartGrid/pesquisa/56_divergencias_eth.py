#!/usr/bin/env python3
"""T005, pedido do Codex em d512152. (a) horario e motivo de cada divergencia minuto x tick do ETH em ago/2024; (b) lote minimo do M15 com deslize das duas pontas somado ao risco. Uso: 56_divergencias_eth.py"""
import sys, importlib, os, subprocess, zipfile; sys.path.insert(0, 'pesquisa'); X = importlib.import_module('54_ticks_m15_e_distintas'); H, np, pd = X.H, X.np, X.pd; from concurrent.futures import ProcessPoolExecutor as PP
V = {'BTCUSDm': .01, 'ETHUSDm': .1, 'XAUUSDm': 1.}; h = lambda s: str(np.datetime64(int(s), 's'))[5:] if s == s else '-'
def div(at='ETHUSDm', me='2024-08'):
    y, mo = me.split('-'); f = f'{X.B}/tk/d_{at}_{me}.zip'; subprocess.run(['curl', '-sf', '-m', '80', '--retry', '3', '-o', f, f'https://ticks.ex2archive.com/ticks/{at}/{y}/{mo}/Exness_{at}_{y}_{mo}.zip'], check=True)
    with zipfile.ZipFile(f) as Z: D = pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Timestamp', 'Bid', 'Ask'], engine='c')
    os.remove(f); T = pd.to_datetime(D['Timestamp'], format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype(np.int64) / 1000.; b, a = D['Bid'].values, D['Ask'].values
    if (np.diff(T) < 0).any(): k = np.argsort(T, kind='stable'); T, b, a = T[k], b[k], a[k]
    E, J, d, A, c = X.ordens(at, 'm'); t0, t1 = (int(pd.Timestamp(z).timestamp()) for z in ('2024-08-01', '2024-09-01')); m = J < len(E); J, d, A, c = J[m], d[m], A[m], c[m]; tj = E[J, 0]; m = (tj >= t0) & (tj < t1); J, d, A, c, tj = J[m], d[m], A[m], c[m], tj[m]; E = E[E[:, 0] < t1]
    Rm, I, S, W = H.opera(E, J, d, A, c, 45, 1, X.SL, X.SW); Rt = X.tick(T, b, a, tj, d, A, c, 45, X.SL, X.SW); u, v = ~np.isnan(Rm), ~np.isnan(Rt); L = []
    print('em comum:', (u & v).sum(), 'diferenca nas comuns', round((Rm - Rt)[u & v].sum(), 3), '| so minuto', round(Rm[u & ~v].sum(), 3), '| so tick', round(Rt[v & ~u].sum(), 3))
    for k in np.flatnonzero(u ^ v):
        i = np.searchsorted(T, tj[k]); j = J[k]; Q = 3 * A[k]; Lm = c[k] - d[k] * .5 * A[k]; w = np.searchsorted(T, tj[k] + 2700); q = (a[i:w] <= Lm) if d[k] > 0 else (b[i:w] >= Lm); pr = np.flatnonzero(u & (np.arange(len(u)) < k)); r = np.flatnonzero(v & (np.arange(len(v)) < k))
        L.append(dict(sinal=h(tj[k]), lado='compra' if d[k] > 0 else 'venda', so_em='minuto' if u[k] else 'tick', R=round(Rm[k] if u[k] else Rt[k], 3), codigo_minuto=int(W[k]), spread_medio_minuto=round(E[j, 5], 3), spread_1o_tick=round(a[i] - b[i], 3), limite_spread=round(.1 * Q, 3), ordem=round(Lm, 2), tick_toca=h(T[i + q.argmax()]) if q.any() else 'nao', saida_anterior_minuto=h(E[S[pr[-1]], 0]) if len(pr) else '-', sinal_anterior_tick=h(tj[r[-1]]) if len(r) else '-'))
    L = pd.DataFrame(L); L.to_csv('../colaboracao/resultados/T005_ETH_ago2024_divergencias.csv', index=False); return L
def cabe(z):
    at, p = z; E, J, d, A, c = X.ordens(at, p); o = dict(ativo=at, periodo=H.PER[p][0])
    for nm, s in (('sem_deslize', 0), ('com_deslize', 2 * X.SL)):
        m = (3 * A + s * c) * V[at] <= 5.855; R = H.opera(E, J[m], d[m], A[m], c[m], 45, 1, X.SL, X.SW)[0]; R = R[~np.isnan(R)]; o.update({f'n_{nm}': len(R), f'total_R_{nm}': round(R.sum(), 2)})
    return o
if __name__ == '__main__':
    pd.set_option('display.width', 300); pd.set_option('display.max_columns', 30)
    with PP(3) as ex: g = ex.submit(div); C = pd.DataFrame(ex.map(cabe, [(a, p) for p in 'vmd' for a in V])); print(g.result().to_string(index=False))
    C.to_csv('../colaboracao/resultados/T005_M15_lote_minimo_com_deslize.csv', index=False); print(C.to_string(index=False)); print(C.groupby('periodo').sum(numeric_only=True))
