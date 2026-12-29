#!/usr/bin/env python3
"""5o parecer: por que a estrategia G perde nos tempos curtos? Grade de stop x alvo x entrada x confirmacao x filtro.
Uso: 25_diagnostico_g.py ATIVO MINUTOS (grava g25_*.pkl com as somas por combinacao, periodo e lado)"""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('21_pontuacao_pine'); from lab import *
I, X13, K, F19 = M.I, M.X13, M.K, M.F19; B = os.environ['B']; NAN = np.nan
@njit(cache=True)
def sim(E, J, JX, s, atr, q0, modoalvo, rr, al, L, sw, corte):
    """q0 = distancia do stop (se <0: estrutural, usa nivel -q em q0[1]). al = preco do alvo (modo 1). L = preco limite (nan = a mercado), valido ate o minuto JX.
    Stop conferido antes do alvo; ordem limite so conta se o preco ATRAVESSAR o nivel. Saida: soma por periodo(2) x lado(2): n, R, R2, bruto, ganhos, G, P"""
    o = np.zeros((2, 2, 7)); livre = -1; N = len(E)
    for i in range(len(s)):
        d = s[i]; j = J[i]
        if d == 0 or j >= N or j < livre or not atr[i] > 0: continue
        novo = True
        if np.isnan(L[i]): e = E[j, 6] if d > 0 else E[j, 1]
        else:
            e = L[i]; ref = E[j, 6] if d > 0 else E[j, 1]
            if (ref - e) * d <= 0: e = ref                                # ja esta no nivel ou melhor: entra a mercado
            else:
                k = j; fim = min(JX[i], N); ok = False
                while k < fim:
                    if (d > 0 and E[k, 8] < e) or (d < 0 and E[k, 2] > e): ok = True; break
                    k += 1
                if not ok: livre = k; continue
                j = k; novo = False
        q = q0[i, 0] if q0[i, 0] > 0 else max((e - q0[i, 1]) * d, .5 * atr[i])
        if not q > 0: continue
        sl = e - d * q; tp = al[i] if modoalvo else e + d * rr * q
        if modoalvo and not (tp - e) * d > 0: tp = e + d * 2.5 * atr[i]
        k = j; a = 0 if d > 0 else 1
        while True:
            if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
            else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 and k > j else sl; break
            if (novo or k > j) and (fav - tp) * d >= 0: px = tp; break
            k += 1
            if k >= N: k = N - 1; px = E[k, 4]; break
        r = ((px - e) * d - sw * (E[k, 0] - E[j, 0]) / 86400 * e) / q; z = o[1 if E[j, 0] >= corte else 0, a]
        z[0] += 1; z[1] += r; z[2] += r * r; z[3] += r + E[j, 5] / q; z[4] += r > 0
        if r > 0: z[5] += r
        else: z[6] -= r
        livre = k + 1
    return o
def dados(at, mn):
    E = K.ex(at); a = X13.m1ex(E); b = I.prep(barras(a, mn)); p, al, r = M.pontos(b); fim = b['t'] + mn * 60; J = np.searchsorted(E[:, 0], fim); ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J, len(E))
    conf = np.ones(len(p)); dirs = []
    for m in (60, 240): g = barras(a, m); _, ag, _ = M.pontos(g); k = np.searchsorted(g['prox'], b['prox'], side='right') - 1; dirs.append(np.where(k >= 0, ag[np.maximum(k, 0)], 0))
    h1h4 = np.where(dirs[0] == dirs[1], dirs[0], 0); sup = desl(mn_(b['l'], 20)), desl(mx(b['h'], 20)); sp = E[np.minimum(J, len(E) - 1), 5]
    return E, a, b, p, al, J, h1h4, sup, sp
def sinais(b, p, al):
    t6, r6 = M.transicao(p, 6); _, r12 = M.transicao(p, 12); m20 = sma(b['c'], 20)
    toc = np.where(S(np.where(b['l'] <= m20, 1, 0)).rolling(5).max().values > 0, 1, 0), np.where(S(np.where(b['h'] >= m20, 1, 0)).rolling(5).max().values > 0, 1, 0); c = b['c'] - b['o']
    pb = np.where((al > 0) & (toc[0] > 0) & (b['c'] > m20) & (c > 0), 1, 0) - np.where((al < 0) & (toc[1] > 0) & (b['c'] < m20) & (c < 0), 1, 0); pb = M.transicao(pb * 9, 6)[0]
    return {'forca 6 transicao': t6, 'forca 6 reentrada': r6, 'forca 12 reentrada': r12, 'reentrada em pullback': pb}
sma = M.sma
if __name__ == '__main__':
    at, mn = sys.argv[1], int(sys.argv[2]); E, a, b, p, al, J, h1h4, (LO, HI), sp = dados(at, mn); A = b['atr']; c = b['c']; N = len(E); n = len(c); JX = np.searchsorted(E[:, 0], b['t'] + mn * 60 * 13); sem = np.full(n, NAN); D = F19.pernas(b['h'], b['l'], A, 5); amp = D[:, 2] - D[:, 1]; OUT = {}
    med = S(A).rolling(500, min_periods=100).mean().values; H50, L50 = desl(mx(b['h'], 50)), desl(mn_(b['l'], 50))
    FIL = {'spread < 10% ATR': sp < .1 * A, 'spread < 5% ATR': sp < .05 * A, 'spread < 2% ATR': sp < .02 * A, 'ATR > media': A > med, 'ATR > 1,5 media': A > 1.5 * med, 'spread < 5% e ATR > media': (sp < .05 * A) & (A > med)}
    for ns, s0 in sinais(b, p, al).items():
        s0 = s0.astype(np.int64); nivel = np.where(s0 > 0, LO - .2 * A, HI + .2 * A)
        ST = {f'{x} ATR': np.column_stack([x * A, sem]) for x in (.5, 1., 1.5, 2., 2.5, 3.)}; ST['estrutural sem teto'] = np.column_stack([np.full(n, -1.), nivel]); ST['original (0,5-1 ATR)'] = np.column_stack([np.clip((c - nivel) * s0, .5 * A, A), sem])
        AL = {f'{x}R': (0, x, sem) for x in (1., 1.5, 2., 3.)}
        for x in (1.272, 1.618, 2.): AL[f'Fib {x}'] = (1, 0., np.where(D[:, 0] == s0, D[:, 1] + x * amp, NAN))
        AL['original TP2'] = (1, 0., np.where(s0 > 0, H50 + A, L50 - A))
        EN = {'mercado': (sem, True)}
        for x in (.25, .5, 1.): EN[f'limite {x} ATR'] = (c - s0 * x * A, True)
        for x in (.382, .5, .618, .705, .786): EN[f'limite Fib {x}'] = (D[:, 2] - x * amp, D[:, 0] == s0)
        ret = (D[:, 2] - c) / np.where(amp != 0, amp, 1); EN['mercado, preco na OTE'] = (sem, (D[:, 0] == s0) & (ret >= .618) & (ret <= .786)); EN['mercado, retracao 38-79%'] = (sem, (D[:, 0] == s0) & (ret >= .382) & (ret <= .786))
        for nc, cf in (('-', None), ('H1+H4', h1h4)):
            s1 = s0 if cf is None else np.where(cf == s0, s0, 0)
            def roda(s, ne, L, nst, nal, nf): m, rr, x = AL[nal]; OUT[ns, nc, ne, nst, nal, nf] = sim(E, J, JX, s, A, ST[nst], m, rr, x.astype(float), L, SWAP, M.CORTE)
            for ne, (L, f) in EN.items():
                for nst in ST:
                    for nal in AL: roda(np.where(f, s1, 0), ne, L, nst, nal, '-')
            for nf, f in FIL.items():
                for nst in ST:
                    for nal in AL: roda(np.where(f, s1, 0), 'mercado', sem, nst, nal, nf)
    pickle.dump(OUT, open(f'{B}/g25_{at}_{mn}.pkl', 'wb')); print(at, mn, len(OUT), flush=True)
