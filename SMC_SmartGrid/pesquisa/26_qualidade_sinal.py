#!/usr/bin/env python3
"""5o parecer: o sinal acerta a direcao? Retorno futuro sem stop, MFE/MAE, stops prematuros, notas duplicadas e nota ponderada.
Uso: 26_qualidade_sinal.py ATIVO MINUTOS"""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); G = importlib.import_module('25_diagnostico_g'); from lab import *
M, B, SWAP_ = G.M, os.environ['B'], SWAP; HZ = (1, 3, 6, 12, 24, 48)
NOMES = ['preco x SMA200', 'alinhamento', 'SMA9 x SMA20', 'preco x SMA20', 'RSI 55/45', 'RSI subindo', 'preco x Bollinger', 'preco x VWAP', 'candle + SMA9', 'volume forte']; PESO = np.array([2, 2, 1, 1, 1, 1, 1, 1, 1, 1.])
def partes(b):
    o, h, l, c, v = b['o'], b['h'], b['l'], b['c'], b['v']; s = M.sma; m9, m20, m1, m2 = (s(c, n) for n in (9, 20, 100, 200)); r = M.rsi(c); dia = b['t'] // 86400; tp = (h + l + c) / 3; vw = S(tp * v).groupby(dia).cumsum().values / S(v).groupby(dia).cumsum().values; g = lambda x, y: np.sign(x - y); cd = np.sign(c - o)
    X = [g(c, m2), np.where((m9 > m20) & (m20 > m1) & (m1 > m2), 1, 0) - np.where((m9 < m20) & (m20 < m1) & (m1 < m2), 1, 0), g(m9, m20), g(c, m20), (r >= 55) * 1 - (r <= 45) * 1, g(r, desl(r)), g(c, m20), g(c, vw), np.where(cd == g(c, m9), cd, 0), (v > s(v, 20)) * cd]
    X = np.nan_to_num(np.column_stack(X)); X[:250] = 0; return X
@njit(cache=True)
def exc(E, J, s, atr, H50, L50, H20, L20, nb):
    """Operacao com stop/TP2 originais: MFE, MAE em ATR ate nb minutos SEM encerrar; e, se estopada, se depois tocou o alvo antes de mais 1, 2 ATR contra."""
    out = []; N = len(E)
    for i in range(len(s)):
        d = s[i]; j = J[i]
        if d == 0 or j + nb >= N or not atr[i] > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]; a = atr[i]; m0 = (E[j, 6] + E[j, 1]) / 2; sup = L20[i] - .2 * a if d > 0 else H20[i] + .2 * a; q = min(max((e - sup) * d, .5 * a), a); lv = H50[i] if d > 0 else L50[i]; T = (lv - e) * d + a
        if T <= 0: T = 2.5 * a
        mf = ma = 0.; est = 0; v1 = v2 = 0; nt = 0
        for k in range(j, j + nb):
            if d > 0: adv, fav = E[k, 3], E[k, 2]
            else: adv, fav = E[k, 7], E[k, 8]
            x = (adv - e) * d; y = (fav - e) * d; ma = min(ma, x); mf = max(mf, y)
            if est == 0:
                if x <= -q: est = 1; nt = k - j
                elif y >= T: est = 2
            elif est == 1:
                if v1 == 0: v1 = -1 if x <= -q - a else (1 if y >= T else 0)
                if v2 == 0: v2 = -1 if x <= -q - 2 * a else (1 if y >= T else 0)
        out.append((mf / a, -ma / a, est, v1, v2, nt, (e - m0) * d / a * 2, T / q))
    return np.array(out)
if __name__ == '__main__':
    at, mn = sys.argv[1], int(sys.argv[2]); E, a, b, p, al, J, h1h4, (LO, HI), sp = G.dados(at, mn); A = b['atr']; n = len(p); mid = (E[:, 1] + E[:, 6]) / 2; X = partes(b); assert (X @ PESO == p)[250:].mean() > .999
    ok = (J < len(E)) & (A > 0) & (np.arange(n) > 300) & (np.arange(n) < n - 50); m0 = np.where(J < len(E), mid[np.minimum(J, len(E) - 1)], np.nan); F = {h: (np.r_[m0[h:], np.full(h, np.nan)] - m0) / A for h in HZ}; per = b['t'] >= M.CORTE; R = dict(custo=[(np.nanmean((sp / A)[ok & (per == z)]), np.nanmedian((sp / A)[ok & (per == z)])) for z in (0, 1)], anos=n)
    SG = G.sinais(b, p, al); SG['forca 6 + H1+H4'] = np.where(h1h4 == SG['forca 6 transicao'], h1h4, 0); SG['forca 12 + H1+H4'] = np.where(h1h4 == SG['forca 12 reentrada'], h1h4, 0); q = {}
    for k, s in SG.items():
        for z in (0, 1):
            for d in (1, -1): i = np.flatnonzero(ok & (s == d) & (per == z)); q[k, z, d] = {h: (len(i), np.nansum(F[h][i] * d), np.nansum(F[h][i] ** 2), np.nansum((sp / A)[i])) for h in HZ}
    R['retorno'] = q; rg = np.random.default_rng(5); i = np.flatnonzero(ok); H50, L50 = desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)); e = {}
    for k in ('forca 6 transicao', 'forca 12 reentrada'):
        s = np.where(ok, SG[k], 0).astype(np.int64); z = np.zeros(n, np.int64); u = rg.choice(i, (s != 0).sum(), replace=False); z[u] = rg.choice([-1, 1], len(u))
        e[k] = exc(E, J, s, A, H50, L50, HI, LO, mn * 48); e[k + ' SORTEIO'] = exc(E, J, z, A, H50, L50, HI, LO, mn * 48)
    R['exc'] = e; y = F[12]; g = ok & np.isfinite(y); R['corr'] = np.corrcoef(X[g].T); R['XtX'] = {z: X[g & (per == z)].T @ X[g & (per == z)] for z in (0, 1)}
    # contribuicao isolada e conjunta (erro padrao por blocos de 1 dia)
    dia = b['t'] // 86400; con = {}
    for z in (0, 1):
        w = g & (per == z); Y = np.clip(y[w], -10, 10); Xz = X[w]; D = dia[w] - dia[w].min(); beta = np.linalg.lstsq(np.delete(Xz, 6, 1), Y, rcond=None)[0]; e1 = []
        for c in range(10): t = np.bincount(D, Xz[:, c] * Y); m_ = np.bincount(D, abs(Xz[:, c])); r = t.sum() / m_.sum(); se = np.sqrt(((t - r * m_) ** 2).sum()) / m_.sum(); e1.append((r, r / se))
        con[z] = (np.array(e1), np.insert(beta, 6, 0))
    R['contrib'] = con; R['mod'] = dict(X=X.astype(np.int8), t=b['t'], ok=ok); pickle.dump(R, open(f'{B}/g26_{at}_{mn}.pkl', 'wb')); print(at, mn, flush=True)
