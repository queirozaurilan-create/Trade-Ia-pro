#!/usr/bin/env python3
"""Dois pontos do documento: (1) atualizar os alvos depois do TP1; (2) M30, H1 e H4 na mesma direcao para operar em M1, M5 e M15.
Uso: 24_pine_alvos_e_tempos.py ATIVO | relatorio"""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('21_pontuacao_pine'); from lab import *
I, X13, K = M.I, M.X13, M.K; B = os.environ['B']
@njit(cache=True)
def atualiza(E, J, s, atr, H50, L50, H20, L20, be, sw):
    """Ao tocar o TP1 a posicao continua; a cada vela fechada o alvo passa a ser o nivel de 50 velas atual + 1 ATR. be=1 leva o stop para a entrada."""
    out = []; livre = -1; N = len(E); nb = len(s)
    for i in range(nb):
        d = s[i]; j = J[i]
        if d == 0 or j >= N or j < livre or not atr[i] > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]; a = atr[i]; sup = L20[i] - .2 * a if d > 0 else H20[i] + .2 * a; q = min(max((e - sup) * d, .5 * a), a); sl = e - d * q; lv = H50[i] if d > 0 else L50[i]
        t1 = lv if (lv - e) * d > 0 else e + d * 1.5 * a; t2 = lv + d * a if (lv + d * a - e) * d > 0 else e + d * 2.5 * a; k = j; toc = False; m = i + 1; g = 0.
        while True:
            if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
            else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
            while m < nb and J[m] <= k:
                if toc and J[m] < N: t2 = max(t2 * d, (H50[m] if d > 0 else L50[m]) * d + atr[m]) * d
                m += 1
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 else sl; g = (px - e) * d; break
            if (fav - t2) * d >= 0: g = (t2 - e) * d; break
            if not toc and (fav - t1) * d >= 0:
                toc = True
                if be: sl = max(sl * d, e * d) * d
            k += 1
            if k >= N: k = N - 1; g = (E[k, 4] - e) * d; break
        out.append((E[j, 0], (g - sw * (E[k, 0] - E[j, 0]) / 86400 * e) / q)); livre = k + 1
    return np.array(out) if len(out) else np.zeros((0, 2))
def coleta(at):
    E = K.ex(at); a = X13.m1ex(E); R = {}; sup = {}
    for mn in (30, 60, 240): g = I.prep(barras(a, mn)); p, al, _ = M.pontos(g); sup[mn] = (g['prox'], al, np.sign(p) * (abs(p) >= 6))
    for mn in M.TFS:
        b = I.prep(barras(a, mn)); p, _, _ = M.pontos(b); fim = b['t'] + mn * 60; J = np.searchsorted(E[:, 0], fim); ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J, len(E)); lv = [desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)), desl(mx(b['h'], 20)), desl(mn_(b['l'], 20))]
        for reg, (lim, re) in {'original': (6, 0), 'forca 12 + reentrada': (12, 1)}.items():
            s = M.transicao(p, lim)[re].astype(np.int64); f = lambda z: M.opera(E, J, z, b['atr'], *lv, 1, SWAP)[:, :2]
            R[mn, reg, 'TP2 fixo'] = f(s)
            for be in (0, 1): R[mn, reg, 'alvos atualizados' + (' + stop na entrada' if be else '')] = atualiza(E, J, s, b['atr'], *lv, be, SWAP)
            if mn <= 15:
                for w, nome in ((1, 'medias alinhadas em M30+H1+H4'), (2, 'nota >= 6 em M30+H1+H4')):
                    z = s.copy()
                    for g in sup.values(): k = np.searchsorted(g[0], b['prox'], side='right') - 1; z = z * (np.where(k >= 0, g[w][np.maximum(k, 0)], 0) == s)
                    R[mn, reg, nome] = f(z)
    pickle.dump(R, open(f'{B}/p24_{at}.pkl', 'wb'))
if __name__ == '__main__':
    if sys.argv[1] != 'relatorio': coleta(sys.argv[1]); sys.exit()
    Z = [pickle.load(open(f'{B}/p24_{at}.pkl', 'rb')) for at in M.TODOS[:3]]
    for k in Z[0]:
        x = np.vstack([z[k] for z in Z]); r = x[:, 1]; w = x[:, 0] >= M.CORTE; print(f"{'M' + str(k[0]) if k[0] < 60 else 'H' + str(k[0] // 60):<4}{k[1]:<22}{k[2]:<38}{len(r) / 1430:6.2f}/dia ac {100 * (r > 0).mean():.0f}% {r.mean():+.3f}R t {tst(r)[2]:+.1f} PF {r[r > 0].sum() / -r[r < 0].sum():.2f} | 23-jun25 {r[~w].mean():+.3f} depois {r[w].mean():+.3f}")
