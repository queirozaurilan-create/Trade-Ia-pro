#!/usr/bin/env python3
"""T007/H5: mesmas regras (Impulso H1 com filtro H4 e Pontuacao H4 nota maxima) em 18 ativos novos. Criterio em colaboracao/tarefas/T007_hipotese_H5_mais_ativos.md.
Uso: B=<pasta com ex/m> 57_h5_mais_ativos.py confere | roda <pasta dos ativos novos> <pasta de dezembro de BTC/ETH/XAU>"""
import sys, os, glob, importlib, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; M = importlib.import_module('21_pontuacao_pine'); I, X13 = M.I, M.X13; T8 = importlib.import_module('8_tempos_e_score'); um = X13.um
from concurrent.futures import ProcessPoolExecutor as PP
FX = 'EURUSDm GBPUSDm USDJPYm AUDUSDm USDCADm USDCHFm NZDUSDm EURJPYm GBPJPYm AUDJPYm EURAUDm EURGBPm'.split(); CR = 'LTCUSDm BCHUSDm SOLUSDm XRPUSDm BNBUSDm'.split(); NOVOS = FX + ['XAGUSDm'] + CR; TRES = ['BTCUSDm', 'ETHUSDm', 'XAUUSDm']
ts = lambda s: pd.Timestamp(s).timestamp(); PER = {'2018-22': (ts('2018-01-01'), ts('2023-01-01')), '2023-nov/26': (ts('2023-01-01'), ts('2026-12-01')), 'dez/26': (ts('2026-12-01'), ts('2027-01-01'))}
@njit(cache=True)
def roda(E, J, s, A, H50, L50, H20, L20, modo, sw, sl, corte):
    """modo 0 = Impulso (stop 2 ATR, movel 3 ATR); 1 = Pontuacao (stop em suporte/resistencia, alvo final). Saida: t entrada, R liquido, spread em R, preco/stop, t saida, distancia do stop."""
    out = []; livre = -1; N = len(E)
    for i in range(len(s)):
        d = float(s[i]); j = J[i]; a = A[i]
        if d == 0 or j >= N or j < livre or not a > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]
        if modo == 0: q = 2 * a; tp = 0.; tr = 3 * a
        else:
            sup = L20[i] - .2 * a if d > 0 else H20[i] + .2 * a; q = min(max((e - sup) * d, .5 * a), a); lv = H50[i] if d > 0 else L50[i]; t2 = lv + d * a if (lv + d * a - e) * d > 0 else e + d * 2.5 * a; tp = abs(t2 - e); tr = 0.
        if corte > 0 and E[j, 6] - E[j, 1] > corte * q: continue
        r, c, k = um(E, j, d, q, tp, tr, 10 ** 9, sw); out.append((E[j, 0], r - 2 * sl * e / q, c, e / q, E[k, 0], q)); livre = k + 1
    return np.array(out) if len(out) else np.zeros((0, 6))
def ler(at, pastas):
    x = np.vstack([np.load(f) for p in pastas for f in sorted(glob.glob(f'{p}/ex/[mv]/{at}_*.npy')) if os.path.getsize(f) > 200]); x = x[np.argsort(x[:, 0], kind='stable')]; x = x[np.r_[True, np.diff(x[:, 0]) > 0]]
    if at == 'ETHUSDm': m = (x[:, 0] >= 1520673240) & (x[:, 0] < 1562889600); x[m, 1:9] *= 10
    return x
def modulos(E, tab=True):
    a = X13.m1ex(E); o = {}
    for nome, mn in (('Impulso H1', 60), ('Pontuacao H4', 240)):
        b = I.prep(barras(a, mn)); fim = b['t'] + mn * 60; J = b['prox'].copy()
        if tab: ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J, len(E))
        s = T8.imp(a, 60, True)[1] if mn == 60 else M.transicao(M.pontos(b)[0], 12)[1].astype(np.int64)
        o[nome] = (J.astype(np.int64), s, b['atr'], desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)), mx(b['h'], 20) * 1., mn_(b['l'], 20) * 1.)
    return o
def ops(E, fx, corte=.1):
    """Buraco de mais de 10 dias no arquivo publico separa os trechos: indicadores recomecam e nenhuma operacao atravessa."""
    c = np.r_[0, np.flatnonzero(np.diff(E[:, 0]) > 10 * 86400) + 1, len(E)]; o = {}
    for i, f in zip(c[:-1], c[1:]):
        if f - i < 100000: continue
        T = E[i:f].copy()
        for k, v in modulos(T).items(): o.setdefault(k, []).append(roda(T, *v, 0 if k[0] == 'I' else 1, 5e-5 if fx else 2e-4, 1e-5 if fx else 5e-5, corte))
    return {k: np.vstack(v) for k, v in o.items()}
def um_ativo(z):
    at, pastas = z; E = ler(at, pastas); fx = at in FX; nov = (E[:, 0] >= ts('2026-11-01')) & (E[:, 0] < ts('2026-12-01')); f = float(np.median(E[nov, 5] / E[nov, 1])); H = E.copy(); s = H[:, 1] * f; H[:, 5] = s
    for c, b in ((6, 1), (7, 2), (8, 3)): H[:, c] = H[:, b] + s
    L = []
    for sp, X in (('epoca', E), ('nov/26', H)):
        for k, x in ops(X, fx).items(): L.append(pd.DataFrame(x, columns=['t', 'R', 'spread_R', 'pq', 'sai', 'stop']).assign(ativo=at, modulo=k, spread=sp))
    vaz = np.diff(E[:, 0]); return pd.concat(L), (at, len(E), f, pd.Timestamp(E[0, 0], unit='s'), pd.Timestamp(E[-1, 0], unit='s'), int((vaz > 5 * 86400).sum()), float(np.abs(np.diff(np.log(E[:, 4]))).max()))
def tsem(x):
    if len(x) < 10: return np.nan
    w = x.groupby((x.t // 86400 + 3) // 7).R.sum(); w = w.reindex(np.arange(w.index.min(), w.index.max() + 1), fill_value=0); return w.mean() / w.std() * len(w) ** .5
def dentro(x, p): return x[(x.t >= PER[p][0]) & (x.t < PER[p][1])]
def linha(x):
    o = []
    for p, (a, b) in PER.items(): y = dentro(x, p); u = np.busday_count(pd.Timestamp(a, unit='s').date(), pd.Timestamp(min(b, x.t.max() if len(x) else b), unit='s').date()) or 1; o.append(f'{p}: {len(y):6d} ({len(y) / u:5.2f}/dia util) {y.R.mean():+.3f}R soma {y.R.sum():+7.0f} t {tsem(y):+.1f}')
    y = pd.concat([dentro(x, p) for p in list(PER)[:2]]); return ' | '.join(o) + f' | juntos {y.R.mean():+.3f}R t {tsem(y):+.2f}'
def teto(x, n):
    """No maximo n operacoes ao mesmo tempo; as que nao cabem sao recusadas (ordem de chegada)."""
    x = x.sort_values(['t', 'ativo', 'modulo']); ab = []; ok = []
    for t, s in zip(x.t.values, x.sai.values):
        ab = [q for q in ab if q > t]; c = len(ab) < n; ok.append(c)
        if c: ab.append(s)
    return x[np.array(ok)]
if __name__ == '__main__':
    B = os.environ['B']
    if sys.argv[1] == 'confere':
        for at in TRES[:2]:
            E = ler(at, [B]); a = X13.m1ex(E); S_ = modulos(E, False); J, s, A, H, L, hi, lo = S_['Impulso H1']; r = X13.seq(E, J, s, 2 * A, 0., 1.5, 10 ** 9, 2e-4); n = roda(E, *S_['Impulso H1'], 0, 2e-4, 0., 0.); print(at, 'Impulso', len(r), len(n), abs(r[:, 1] - n[:, 1]).max())
            J, s, A, H, L, hi, lo = S_['Pontuacao H4']; r = M.opera(E, J, s, A, H, L, hi, lo, 1, 2e-4); n = roda(E, *S_['Pontuacao H4'], 1, 2e-4, 0., 0.); print(at, 'Pontuacao', len(r), len(n), abs(r[:, 1] - n[:, 1]).max())
        sys.exit()
    Z = [(a, [sys.argv[2]]) for a in NOVOS] + [(a, [B] + sys.argv[3:]) for a in TRES]
    with PP(4) as ex: R = list(ex.map(um_ativo, Z))
    X = pd.concat([r[0] for r in R], ignore_index=True); X.to_pickle(sys.argv[2] + '/h5.pkl')
    print('DADOS'); [print(f'  {a:<9}{n:9d} min, {i:%d/%m/%Y} a {f:%d/%m/%Y}, spread nov/26 {100 * s:.4f}%, buracos >5 dias {v}, maior salto {100 * q:.1f}%') for _, (a, n, s, i, f, v, q) in R]
    for sp in ('epoca', 'nov/26'):
        x = X[X.spread == sp]; n = x[x.ativo.isin(NOVOS)]; print(f'\n===== spread {sp}'); print('PRINCIPAL 18 novos ', linha(n)); print('com BTC, ETH, ouro ', linha(x)); print('so BTC, ETH, ouro  ', linha(x[x.ativo.isin(TRES)]))
        for k in ('Impulso H1', 'Pontuacao H4'):
            for g, l in (('moedas', FX), ('prata', ['XAGUSDm']), ('cripto', CR), ('atuais', TRES)): print(f'  {k:<13}{g:<8}', linha(n[(n.modulo == k) & n.ativo.isin(l)] if g != 'atuais' else x[(x.modulo == k) & x.ativo.isin(l)]))
        e = X[X.spread == 'epoca']; g = dentro(e[e.ativo.isin(NOVOS)], '2018-22').groupby(['ativo', 'modulo']).R.mean(); bons = g[g > 0].index; y = n[pd.MultiIndex.from_frame(n[['ativo', 'modulo']]).isin(bons)]; print(f'SECUNDARIO {len(bons)} pares positivos em 2018-22', linha(y)); print('  +', linha(pd.concat([y, x[x.ativo.isin(TRES)]])))
        t = teto(x, 6); print('teto de 6 abertas   ', linha(t))
    r = X[X.spread == 'epoca'].groupby(['ativo', 'modulo']).apply(lambda q: pd.Series({p: dentro(q, p).R.mean() for p in PER} | {'n': len(q), 'spread_R': q.spread_R.mean()})); print('\n', r.round(3).to_string()); r.round(4).to_csv(sys.argv[2] + '/h5.csv')
