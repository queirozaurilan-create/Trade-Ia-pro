#!/usr/bin/env python3
"""Sistema de pontuacao -12 a +12 (indicador Pine v6) com bid/ask reais da Exness. Sinal no fechamento, entrada no minuto seguinte.
Volume = ticks da Exness (o MT5 nao tem volume real); VWAP reinicia por dia UTC; volume forte = acima da media de 20.
Uso: 21_pontuacao_pine.py coleta ATIVO | relatorio"""
import sys, os, importlib, pickle, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, 'pesquisa')
from lab import *; K = importlib.import_module('15_previsoes'); X13 = K.X13; I = importlib.import_module('7_intradiario'); F19 = importlib.import_module('19_fibonacci'); T = K.T; B = os.environ['B']
TODOS = 'BTCUSDm ETHUSDm XAUUSDm USTECm US30m US500m DE30m USOILm'.split(); TFS = (1, 5, 15, 30, 60, 240); SUP = {1: 30, 5: 60, 15: 60, 30: 240, 60: 240, 240: 1440}; CORTE = pd.Timestamp('2025-07-01').timestamp(); D0 = int(pd.Timestamp('2023-01-01').timestamp() // 86400); ND = 1430
SAI = ('TP1', 'TP2', 'metade TP1 e TP2', 'metade TP1, resto sem perda com trailing')
sma = lambda x, n: S(x).rolling(n).mean().values
def rsi(c, n=14): d = np.diff(c, prepend=c[0]); w = lambda x: S(x).ewm(alpha=1 / n, adjust=False).mean().values; u, v = w(np.maximum(d, 0)), w(np.maximum(-d, 0)); return 100 * u / np.where(u + v > 0, u + v, 1)
def pontos(b, media=sma):
    o, h, l, c, v = b['o'], b['h'], b['l'], b['c'], b['v']; m9, m20, m100, m200 = (media(c, n) for n in (9, 20, 100, 200)); r = rsi(c); dia = b['t'] // 86400; tp = (h + l + c) / 3; vw = S(tp * v).groupby(dia).cumsum().values / S(v).groupby(dia).cumsum().values; bb = sma(c, 20); sg = lambda x, y: np.sign(x - y); vf = v > sma(v, 20); cd = np.sign(c - o)
    al = np.where((m9 > m20) & (m20 > m100) & (m100 > m200), 1, 0) - np.where((m9 < m20) & (m20 < m100) & (m100 < m200), 1, 0)
    p = 2 * sg(c, m200) + 2 * al + sg(m9, m20) + sg(c, m20) + (r >= 55) * 1 - (r <= 45) * 1 + sg(r, desl(r)) + sg(c, bb) + sg(c, vw) + np.where((cd != 0) & (cd == sg(c, m9)), cd, 0) + vf * cd
    p = np.nan_to_num(p); p[:250] = 0; return p.astype(np.int64), al, r
@njit(cache=True)
def opera(E, J, s, atr, H50, L50, H20, L20, modo, sw):
    """Stop: suporte/resistencia de 20 velas com folga de 0,2 ATR, limitado entre 0,5 e 1 ATR. Alvos conforme o indicador. Uma posicao por vez."""
    out = []; livre = -1; N = len(E)
    for i in range(len(s)):
        d = s[i]; j = J[i]
        if d == 0 or j >= N or j < livre or not atr[i] > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]; a = atr[i]; sup = L20[i] - .2 * a if d > 0 else H20[i] + .2 * a; q = min(max((e - sup) * d, .5 * a), a); sl = e - d * q; lv = H50[i] if d > 0 else L50[i]; f = (lv - e) * d > 0
        t1 = lv if f else e + d * 1.5 * a; t2 = lv + d * a if (lv + d * a - e) * d > 0 else e + d * 2.5 * a; k = j; vol = 1.; g = 0.; pico = 0.
        while True:
            if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
            else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 else sl; g += vol * (px - e) * d; break
            pico = max(pico, (fav - e) * d)
            if vol == 1. and modo != 1 and (fav - t1) * d >= 0:
                if modo == 0: g += (t1 - e) * d; break
                g += .5 * (t1 - e) * d; vol = .5
                if modo == 3: sl = max(sl * d, e * d) * d
            if modo in (1, 2) and (fav - t2) * d >= 0: g += vol * (t2 - e) * d; break
            if modo == 3 and vol < 1.: sl = max(sl * d, (e + d * pico) * d - a) * d
            k += 1
            if k >= N: k = N - 1; g += vol * (E[k, 4] - e) * d; break
        out.append((E[j, 0], (g - sw * (E[k, 0] - E[j, 0]) / 86400 * e) / q, E[j, 5] / q, e / q, abs(t1 - e) / q)); livre = k + 1
    return np.array(out) if len(out) else np.zeros((0, 5))
def transicao(p, lim): e = np.where(p >= lim, 1, 0) - np.where(p <= -lim, 1, 0); r = e.copy(); r[1:][e[1:] == e[:-1]] = 0; return r, e
def modulos(at, a, b, mn, r, al):
    """+1 / -1 quando o modulo esta a favor da compra / venda; so informacao de velas fechadas."""
    o, h, l, c, v, A = b['o'], b['h'], b['l'], b['c'], b['v'], b['atr']; par = lambda u, d: np.where(u, 1, 0) - np.where(d, 1, 0); m = {}
    mac = ema(c, 12) - ema(c, 26); m['MACD'] = np.sign(mac - ema(mac, 9)); up = h - desl(h); dn = desl(l) - l; W = lambda x: S(x).ewm(alpha=1 / 14, adjust=False).mean().values; pdi = W(np.nan_to_num(np.where((up > dn) & (up > 0), up, 0))); ndi = W(np.nan_to_num(np.where((dn > up) & (dn > 0), dn, 0))); m['ADX>25 e DMI'] = np.sign(pdi - ndi) * (b['adx'] > 25)
    m['EMA 50/200'] = np.sign(ema(c, 50) - ema(c, 200)); D = F19.pernas(h, l, A, 5); ret = (D[:, 2] - c) / np.where(D[:, 2] != D[:, 1], D[:, 2] - D[:, 1], 1); m['Fibonacci 38-79%'] = D[:, 0] * ((ret >= .382) & (ret <= .786)); m['OTE 62-79%'] = D[:, 0] * ((ret >= .618) & (ret <= .786))
    ev = estrutura(o, h, l, c, A, 5); rec = lambda x: np.sign(S(x).rolling(12).sum().fillna(0).values)
    for n, x in zip(('BOS', 'CHoCH', 'Varredura', 'FVG', 'Order Block'), ev): m[n] = rec(x)
    m['SMC 2 ou mais'] = par(sum((rec(x) > 0) * 1 for x in ev) >= 2, sum((rec(x) < 0) * 1 for x in ev) >= 2); pos = (c - mn_(l, 40)) / np.where(mx(h, 40) > mn_(l, 40), mx(h, 40) - mn_(l, 40), 1); m['Premium/Discount'] = par(pos < .5, pos > .5)
    lo, hi = desl(mn_(l, 20)), desl(mx(h, 20)); rl, rh = desl(mn_(r, 20)), desl(mx(r, 20)); m['Divergencia RSI'] = rec(par((l < lo) & (r > rl + 3), (h > hi) & (r < rh - 3))); rv = v > 1.5 * sma(v, 20); m['Volume relativo >1,5'] = rv * np.sign(c - o); m['Momentum 24 velas'] = np.sign(c - desl(c, 24)); m['Rompimento 20'] = par(c > hi, c < lo); m['Pullback a media 20'] = par((l <= sma(c, 20)) & (c > sma(c, 20)), (h >= sma(c, 20)) & (c < sma(c, 20)))
    g = barras(a, SUP[mn]); k = np.searchsorted(g['prox'], b['prox'], side='right') - 1; _, ag, _ = pontos(g); m['Tempo maior: medias'] = np.where(k >= 0, ag[np.maximum(k, 0)], 0); tg = np.sign(g['c'] - ema(g['c'], 50)); m['Tempo maior: EMA 50'] = np.where(k >= 0, tg[np.maximum(k, 0)], 0)
    if at in ('BTCUSDm', 'ETHUSDm'): z = T.velas(T.carrega(at[:3]), mn); f = S(2 * S(z['b']).rolling(3).sum().values / S(z['v']).rolling(3).sum().values - 1, index=z['t']).reindex(b['t']).fillna(0).values; m['Fluxo de ordens (Binance)'] = np.sign(f) * (abs(f) > .1)
    return {k: np.nan_to_num(x).astype(np.int64) for k, x in m.items()}
def coleta(at):
    E = K.ex(at); a = X13.m1ex(E); out = {}; ser = {}
    for mn in TFS:
        b = I.prep(barras(a, mn)); p, al, r = pontos(b); pe, _, _ = pontos(b, ema); fim = b['t'] + mn * 60; J = np.searchsorted(E[:, 0], fim); ok = J < len(E); ok[ok] = E[J[ok], 0] - fim[ok] <= 120; J = np.where(ok, J, len(E)); H50, L50, H20, L20 = desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)), desl(mx(b['h'], 20)), desl(mn_(b['l'], 20))
        def roda(chave, s, modo):
            x = opera(E, J, s.astype(np.int64), b['atr'], H50, L50, H20, L20, modo, SWAP); R = x[:, 1]; n2 = x[:, 0] >= CORTE; f = lambda y: (len(y), y.sum(), (y * y).sum()); out[(mn,) + chave] = f(R[~n2]) + f(R[n2]) + (x[:, 2].sum(), (R > 0).sum(), R[R > 0].sum(), -R[R < 0].sum(), x[:, 3].sum(), x[:, 4].sum()); return x
        for nome, q in (('SMA', p), ('EMA', pe)):
            for lim in (4, 5, 6, 7, 8, 10, 12):
                for tipo, s in zip(('transicao', 'reentrada'), transicao(q, lim)):
                    for modo in range(4) if lim == 6 else (0, 1):
                        x = roda((nome, lim, tipo, modo, '-'), s, modo)
                        if nome == 'SMA' and lim == 6: ser[mn, tipo, modo] = (np.bincount((x[:, 0] // 86400).astype(int) - D0, x[:, 1], ND), np.bincount((x[:, 0] // 86400).astype(int) - D0, minlength=ND))
        M = modulos(at, a, b, mn, r, al); nm = list(M); t, e = transicao(p, 6); inv = -t
        for modo in (0, 1): roda(('SMA', 6, 'invertido', modo, '-'), inv, modo)
        for tipo, s in (('transicao', t), ('reentrada', e)):
            for modo in (0, 1):
                for i, n in enumerate(nm):
                    roda(('SMA', 6, tipo, modo, n), s * (M[n] == s), modo)
                    if mn >= 5:
                        for n2 in nm[i + 1:]: roda(('SMA', 6, tipo, modo, n + ' + ' + n2), s * (M[n] == s) * (M[n2] == s), modo)
    pickle.dump((out, ser), open(f'{B}/pine_{at}.pkl', 'wb')); print(at, len(out), flush=True)
def st(v):
    n, s, q = v[0] + v[3], v[1] + v[4], v[2] + v[5]; f = lambda n, s, q: (s / n, s / n / max(1e-9, (q / n - (s / n) ** 2) / n) ** .5) if n > 30 else (np.nan, np.nan); m, t = f(n, s, q); return dict(n=int(n), R=m, t=t, bruto=(s + v[6]) / max(n, 1), ac=100 * v[7] / max(n, 1), PF=v[8] / max(v[9], 1e-9), slip=(s - 1e-4 * v[10]) / max(n, 1), rr=v[11] / max(n, 1), n1=int(v[0]), R1=f(*v[:3])[0], t1=f(*v[:3])[1], n2=int(v[3]), R2=f(*v[3:6])[0], t2=f(*v[3:6])[1])
def relatorio():
    Z = {at: pickle.load(open(f'{B}/pine_{at}.pkl', 'rb')) for at in TODOS}; G = {'BTC+ETH+XAU': TODOS[:3], '5 outros': TODOS[3:]}; W = {g: {k: st(np.sum([Z[x][0][k] for x in ats if k in Z[x][0]], axis=0)) for k in Z['BTCUSDm'][0] if any(k in Z[x][0] for x in ats)} for g, ats in G.items()}; dias = 1430; nt = lambda m: f'M{m}' if m < 60 else f'H{m // 60}'
    lin = lambda w, na: f"{w['n'] / dias / na:6.2f}/d ac {w['ac']:.0f}% bruto {w['bruto']:+.3f} liq {w['R']:+.3f} (t {w['t']:+.1f}) PF {w['PF']:.2f} slip {w['slip']:+.3f} alvo1/stop {w['rr']:.1f} | 23-jun25 {w['R1']:+.3f} jul25-nov26 {w['R2']:+.3f}"
    print('A) ORIGINAL (SMA, forca 6, so transicao), por dia e por ativo')
    for g, ats in G.items():
        for m in TFS:
            for modo in range(4): print(f'  {g:<12}{nt(m):<4}{SAI[modo]:<42}', lin(W[g][m, 'SMA', 6, 'transicao', modo, '-'], len(ats)))
    print('  por ativo, saida TP2:'); [print('   ', nt(m), ' '.join(f"{at[:-1]} {st(Z[at][0][m, 'SMA', 6, 'transicao', 1, '-'])['R']:+.3f}" for at in TODOS)) for m in TFS]
    w3 = W['BTC+ETH+XAU']; print('\nB) SINAL INVERTIDO (bruto), TP2:', ' '.join(f"{nt(m)} original {w3[m, 'SMA', 6, 'transicao', 1, '-']['bruto']:+.3f} invertido {w3[m, 'SMA', 6, 'invertido', 1, '-']['bruto']:+.3f} |" for m in TFS))
    print('\nC) SMA x EMA, forca minima, reentrada (BTC+ETH+XAU, saida TP2): liquido (op/dia por ativo)')
    for nome in ('SMA', 'EMA'):
        for tipo in ('transicao', 'reentrada'):
            for lim in (4, 5, 6, 7, 8, 10, 12): print(f'  {nome} {tipo:<10} {lim:2d}', '  '.join(f"{nt(m)} {w3[m, nome, lim, tipo, 1, '-']['R']:+.3f} ({w3[m, nome, lim, tipo, 1, '-']['n'] / dias / 3:.2f})" for m in TFS))
    nm = [k[5] for k in Z['BTCUSDm'][0] if k[0] == 1 and k[4] == 1 and k[3] == 'transicao' and k[1] == 'SMA' and k[2] == 6 and k[5] != '-']
    print('\nD) MODULOS como filtro (BTC+ETH+XAU, transicao, TP2): liquido (t) [op/dia por ativo]'); print(f"  {'sem modulo':<28}", '  '.join(f"{nt(m)} {w3[m, 'SMA', 6, 'transicao', 1, '-']['R']:+.3f}" for m in TFS))
    for n in nm: print(f'  {n:<28}', '  '.join(f"{nt(m)} {w3[m, 'SMA', 6, 'transicao', 1, n]['R']:+.3f}({w3[m, 'SMA', 6, 'transicao', 1, n]['t']:+.1f})[{w3[m, 'SMA', 6, 'transicao', 1, n]['n'] / dias / 3:.2f}]" for m in TFS))
    L = pd.DataFrame([dict(g=g, mn=k[0], med=k[1], f=k[2], tipo=k[3], sai=SAI[k[4]], mod=k[5], dia=v['n'] / dias, **v) for g in G for k, v in W[g].items() if k[3] != 'invertido']); L = L[(L.n1 >= 100) & (L.n2 >= 50)]; c = 'g mn med f tipo sai mod dia n1 R1 t1 n2 R2 t2 slip'.split()
    print(f'\nE) VALIDACAO: {len(L)} combinacoes; positivas em 2023-jun25 {(L.R1 > 0).sum()}; nos dois periodos {((L.R1 > 0) & (L.R2 > 0)).sum()}; t1>2 e R2>0: {((L.t1 > 2) & (L.R2 > 0)).sum()} de {(L.t1 > 2).sum()}; correlacao {np.corrcoef(L.R1, L.R2)[0, 1]:+.2f}'); pd.set_option('display.width', 250); u = L.sort_values('t1', ascending=False); print(u[c].head(15).round(3).to_string(index=False)); u = u.head(50); print('50 melhores no 1o periodo: %+.3fR -> 2o %+.3fR, positivas no 2o %d' % (u.R1.mean(), u.R2.mean(), (u.R2 > 0).sum()))
    v = L[(L.dia >= 10) & (L.dia <= 25)]; print(f'com 10 a 25 op/dia somando os ativos do grupo: {len(v)}; positivas no 1o {(v.R1 > 0).sum()}, nos dois {((v.R1 > 0) & (v.R2 > 0)).sum()}; as 5 melhores no total:'); print(v.sort_values('R', ascending=False)[c + ['R', 'ac', 'PF']].head(5).round(3).to_string(index=False))
    print('\nF) JANELAS (BTC+ETH+XAU, risco 1% por operacao; ultimos N dias; e % de janelas positivas com inicio a cada 7 dias)')
    for m in (1, 5, 15, 60):
        for tipo in ('transicao', 'reentrada'):
            y = sum(Z[at][1][m, tipo, 1][0] for at in TODOS[:3]); n = sum(Z[at][1][m, tipo, 1][1] for at in TODOS[:3]); print(f'  {nt(m):<4}{tipo:<10} {n.mean():5.1f}/dia dias + {100 * (y > 0).mean():.0f}% dia>=2% {100 * (y >= 2).mean():.0f}%', end='')
            for w in (30, 60, 90, 180, 365): cr = lambda z: 100 * np.prod(1 + np.maximum(z, -99) / 100); r = np.array([cr(y[i:i + w]) for i in range(0, len(y) - w + 1, 7)]); print(f' | {w}d US$100->{cr(y[-w:]):.0f} ({100 * (r > 100).mean():.0f}%+)', end='')
            print()
if __name__ == '__main__': coleta(sys.argv[2]) if sys.argv[1] == 'coleta' else relatorio()
