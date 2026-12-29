#!/usr/bin/env python3
"""T012: H9 (rompimento da abertura com reteste) e H10 (varredura com retomada). Regra e criterio em colaboracao/tarefas/T012_day_trade_H9_H10.md, publicados antes.
Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/63_h9_h10_day_trade.py [testa]"""
import sys, importlib, os, heapq
sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); G = importlib.import_module('62_h8_recuo_ema20')
from numba import njit
from concurrent.futures import ProcessPoolExecutor as PP
np, pd, S = C.np, C.pd, C.S; PER, LOTE, SL, ts, OUT = G.PER, G.LOTE, G.SL, G.ts, G.OUT; TFS = (5, 1, 2, 15); FECHA = {'XAUUSDm': 75300, 'BTCUSDm': 86100, 'ETHUSDm': 86100}

@njit(cache=True)
def h9(o, h, l, c, A, sess, m, mn):
    """sess: numero da abertura, -1 fora da janela. m: minutos desde a abertura, no inicio da vela."""
    n = len(c); s = np.zeros(n, np.int64); st = np.full(n, np.nan); at = -1; H = L = 0.; q = 0
    tb = np.full(2, -1.); ex = np.full(2, np.nan); fez = np.zeros(2, np.bool_)           # tb: minuto em que a vela do rompimento fechou; -1 = sem rompimento
    for i in range(1, n):
        if sess[i] < 0: continue
        if sess[i] != at: at = sess[i]; H = -1e18; L = 1e18; q = 0; tb[:] = -1; fez[:] = False
        if m[i] < 30: H = max(H, h[i]); L = min(L, l[i]); q += 1; continue
        if q * mn < 20 or m[i] + mn > 240: continue
        for k in range(2):
            if fez[k]: continue
            D = 1 - 2 * k; nv = H if D > 0 else L; ru = l[i] if D > 0 else h[i]
            if tb[k] >= 0:
                if m[i] + mn - tb[k] > 60: tb[k] = -1
                else:
                    if np.isnan(ex[k]) or (ex[k] - ru) * D > 0: ex[k] = ru
                    if (c[i] - (H + L) / 2) * D < 0: tb[k] = -1; continue
                    if (ru - nv) * D <= .1 * A[i] and (c[i] - nv) * D > 0 and (c[i] - o[i]) * D > 0: s[i] = D; st[i] = ex[k] - D * .1 * A[i]; fez[k] = True
                    continue
            if (c[i] - nv) * D > 0 and (c[i - 1] - nv) * D <= 0: tb[k] = m[i] + mn; ex[k] = np.nan
    return s, st

@njit(cache=True)
def h10(o, h, l, c, A, N):
    """N: niveis, uma linha por nivel; as pares sao fundos (compra) e as impares, topos (venda). NaN = sem nivel."""
    n = len(c); K = len(N); s = np.zeros(n, np.int64); st = np.full(n, np.nan); e = np.zeros(K, np.int64); ex = np.zeros(K); v = np.full(K, np.nan)
    for i in range(1, n):                                                                  # e: 0 livre, 1 a 3 = velas ja usadas para retomar, 9 = gasto
        b = np.nan; w = np.nan
        for k in range(K):
            D = 1 if k % 2 == 0 else -1; nv = N[k, i]; ru = l[i] if D > 0 else h[i]
            if nv != v[k]: v[k] = nv; e[k] = 0
            if np.isnan(nv) or e[k] == 9: continue
            if e[k] == 0:
                if not ((nv - ru) * D > .1 * A[i] and (c[i - 1] - nv) * D >= 0): continue
                e[k] = 1; ex[k] = ru
            else:
                e[k] += 1
                if (ex[k] - ru) * D > 0: ex[k] = ru
            if (c[i] - nv) * D > 0 and (c[i] - o[i]) * D > 0:
                e[k] = 9
                if D > 0: b = ex[k] if np.isnan(b) else min(b, ex[k])
                else: w = ex[k] if np.isnan(w) else max(w, ex[k])
            elif e[k] == 3: e[k] = 9
        if np.isnan(b) == np.isnan(w): continue
        s[i] = 1 if not np.isnan(b) else -1; st[i] = b - .1 * A[i] if s[i] > 0 else w + .1 * A[i]
    return s, st

@njit(cache=True)
def isolada(E, J, s, st0, med, fecha, usamed):
    """Cada sinal sozinho; quem ocupa a posicao se decide depois. Saida: vela, R, j entrada, j saida, risco por unidade com custo, pior R aberto, distancia, 1 se saiu mais de 2 min depois do horario, segundos ate a posicao contar como livre (0 = saiu na abertura do minuto; 60 = tocou dentro dele, hora exata desconhecida)."""
    o = []; n = len(E); canc = 0; inv = 0
    for i in range(len(s)):
        D = float(s[i]); j = J[i]
        if D == 0: continue
        if j >= n: inv += 1; continue
        if usamed and E[j, 6] - E[j, 1] > med[i] * (1 + 1e-9): canc += 1; continue
        e = E[j, 6] if D > 0 else E[j, 1]; st = st0[i]; Q = (e - st) * D; ab1 = False
        if not Q > 0 or ((E[j, 1] if D > 0 else E[j, 6]) - st) * D <= 0: inv += 1; continue
        tg = e + D * 2 * Q; k = j; al = False; pi = 0.; fim = E[j, 0] - E[j, 0] % 86400 + fecha
        while True:
            ab = E[k, 1] if D > 0 else E[k, 6]; ru = E[k, 3] if D > 0 else E[k, 7]; bo = E[k, 2] if D > 0 else E[k, 8]
            if k > j and E[k, 0] >= fim: x = ab; ab1 = True; break
            if (ru - st) * D <= 0: ab1 = k > j and (ab - st) * D <= 0; x = ab if ab1 else st; break
            pi = min(pi, (ru - e) * D / Q)
            if (bo - tg) * D >= 0: x = tg; al = True; break
            if k + 1 >= n: x = E[k, 4] if D > 0 else E[k, 4] + E[k, 5]; break
            k += 1
        o.append((float(i), ((x - e) * D - (1 if al else 2) * SL * e) / Q, float(j), float(k), Q + 2 * SL * e, min(pi, (x - e) * D / Q), Q, 1. if E[k, 0] > fim + 120 else 0., 0. if ab1 else 60.))
    return (np.array(o) if len(o) else np.zeros((0, 9))), canc, inv

@njit(cache=True)
def fila(j, x):
    u = np.zeros(len(j), np.bool_); livre = -1.
    for i in range(len(j)):
        if j[i] > livre: u[i] = True; livre = x[i]
    return u

def aberturas(t):
    """Numero da abertura e minutos desde ela. Cada praca no proprio horario, com horario de verao."""
    d = pd.to_datetime(t, unit='s', utc=True); se = np.full(len(t), -1, np.int64); m = np.zeros(len(t))
    for q, (tz, a) in enumerate((('Europe/London', 480), ('America/New_York', 570))):
        z = d.tz_convert(tz); k = z.hour.values * 60 + z.minute.values - a; w = (k >= 0) & (k < 240); m[w] = k[w]; se[w] = (z.year.values * 1000 + z.dayofyear.values)[w] * 2 + q
    return se, m

def niveis(b, H):
    t = b['t']; d = t // 86400; s = t % 86400; D = pd.DataFrame(dict(d=d, h=b['h'], l=b['l'])); g = D.groupby('d').agg(h=('h', 'max'), l=('l', 'min')).shift(1); a = D[s < 25200].groupby('d').agg(h=('h', 'max'), l=('l', 'min')); dia = S(d); tarde = s >= 25200
    x, y = H['h'], H['l']; to = np.zeros(len(x)); fu = np.zeros(len(x)); tv = lambda z, k: C.desl(z, k)
    ok_t = np.logical_and.reduce([tv(x, 3) > tv(x, 3 + k) for k in (1, 2, 3)] + [tv(x, 3) >= tv(x, 3 - k) for k in (1, 2)] + [tv(x, 3) >= x]); ok_f = np.logical_and.reduce([tv(y, 3) < tv(y, 3 + k) for k in (1, 2, 3)] + [tv(y, 3) <= tv(y, 3 - k) for k in (1, 2)] + [tv(y, 3) <= y])
    to = S(np.where(ok_t, tv(x, 3), np.nan)).ffill().values; fu = S(np.where(ok_f, tv(y, 3), np.nan)).ffill().values; z = lambda u: (lambda r: np.where(r == 0, np.nan, r))(C.maior(b, H, u))
    return np.vstack([dia.map(g.l).values, dia.map(g.h).values, np.where(tarde, dia.map(a.l).values, np.nan), np.where(tarde, dia.map(a.h).values, np.nan), z(fu), z(to)]).astype(float)

def ctx(b, H): e = C.ema(H['c'], 50); d = C.desl(e, 3); return C.maior(b, H, C.par((H['c'] > e) & (e > d), (H['c'] < e) & (e < d)))
def sinais(b, H1):
    a = [b[k] for k in ('o', 'h', 'l', 'c', 'atr')]; se, m = aberturas(b['t']); s1 = h9(*a, se, m, b['mn']); s2, st2 = h10(*a, niveis(b, H1)); f = b['prox'] % 86400; s2 = np.where((f >= 25200) & (f < 72000), s2, 0); return {'H9': s1, 'H10': (s2, st2)}

def tarefa(z):
    at, p = z; t0, t1 = ts(PER[p][1]), ts(PER[p][2]); ou = []
    for cst in ('epoca', 'nov/26'):
        E = C.carrega(at, p, C.HOJE[at] if cst == 'nov/26' else None); H = {}
        for mn in (60, 240): H[mn] = C.velas(E, mn); H[mn]['prox'] = H[mn]['t'] + mn * 60
        for mn in TFS:
            b = C.velas(E, mn); b['prox'] = b['t'] + mn * 60; f = b['prox']; med = S(E[np.searchsorted(E[:, 0], f) - 1, 5]).rolling(200).median().values; cx = {'sem': None, 'H1': ctx(b, H[60]), 'H4': ctx(b, H[240])}
            for hp, (s, st) in sinais(b, H[60]).items():
                for nc, k in cx.items():
                    if cst == 'nov/26' and nc != 'sem': continue
                    v = (s if k is None else np.where(k == s, s, 0)).astype(np.int64).copy(); v[:300] = 0; v[(b['t'] < t0) | (f >= t1)] = 0; r, canc, inv = isolada(E, b['J'], v, st, med, FECHA[at], cst == 'epoca')
                    ou.append(pd.DataFrame(dict(t=E[r[:, 2].astype(int), 0], x=E[r[:, 3].astype(int), 0], R=r[:, 1], q=r[:, 4], pior=r[:, 5], dist=r[:, 6], tarde=r[:, 7], livre=E[r[:, 3].astype(int), 0] + r[:, 8], lado=v[r[:, 0].astype(int)], usa=fila(r[:, 2], r[:, 3]))).assign(ativo=at, p=p, custo=cst, tf=mn, hip=hp, ctx=nc, sinais=int((v != 0).sum()), canc=canc, inval=inv))
        if cst == 'epoca': cob = len(np.unique(E[(E[:, 0] >= t0) & (E[:, 0] < t1), 0])) / ((t1 - t0) / 60)
    return pd.concat(ou), (at, PER[p][0], round(cob, 3))

def conta(y, t0, t1, saldo=2342., risco=.0025):
    """Tres ativos na mesma conta: virada, saidas, entradas, nesta ordem. y traz os sinais isolados: so quem entra ocupa posicao. Saida dentro do minuto so libera posicao e saldo no fim dele (conservador). No mesmo minuto e ativo, H9 antes de H10."""
    y = y.assign(pr=(y.hip != 'H9').astype(int)).sort_values(['t', 'pr'], kind='stable'); ev = [(d, 0, i, None) for i, d in enumerate(range(t0, t1, 86400))] + [(r.t, 2, i, r) for i, r in enumerate(y.itertuples())]; heapq.heapify(ev)
    bal = pico = bd = bs = saldo; dd = 0.; ab = {}; oc = lote = trv = 0; cd = {}; en = []; de = []
    while ev:
        t, tp, i, r = heapq.heappop(ev)
        if tp == 0:
            bd = bal
            if (t // 86400 + 3) % 7 == 0: bs = bal
        elif tp == 1: bal += r[1]; del ab[r[0]]; pico = max(pico, bal); dd = max(dd, 1 - bal / pico)
        elif r.ativo in ab: oc += 1; de.append((r, 'posicao aberta'))
        elif bal <= bd * .98 + 1e-9 or bal <= bs * .96 + 1e-9: trv += 1; de.append((r, 'trava'))
        else:
            mn, ct = LOTE[r.ativo]; lt = np.floor(risco * bal / (r.q * ct) / mn + 1e-9) * mn
            if lt <= 0: lote += 1; de.append((r, 'lote minimo')); continue
            qd = lt * ct * r.dist; ab[r.ativo] = r.pior * qd; heapq.heappush(ev, (r.livre, 1, i, (r.ativo, r.R * qd))); d = t // 86400; cd[d] = cd.get(d, 0) + 1; en.append(r); de.append((r, 'entrou')); dd = max(dd, 1 - (bal + sum(ab.values())) / pico)
    ds = np.arange(t0 // 86400, t1 // 86400); u = np.array([cd.get(d, 0) for d in ds]); w = (ds + 3) % 7 < 5; k = u[w]; R = np.array([r.R for r in en]) if en else np.zeros(1)
    return dict(sinais=len(y), pos_aberta=oc, lote=lote, trava=trv, entradas=len(en), R=R.mean(), PF=R[R > 0].sum() / max(-R[R < 0].sum(), 1e-9), por_dia_util=k.mean(), mediana=np.median(k), dias0=100 * (k == 0).mean(), dias10=100 * (k >= 10).mean(), dias15=100 * (k >= 15).mean(), max_dia=u.max(), por_dia_fds=u[~w].mean(), falha_saida=int(sum(r.tarde for r in en)), saldo=bal, queda=100 * dd), de

def extrato(X9, de, p, nm):
    if nm == 'H9+H10 M5' and p != 'v': f = lambda t: pd.to_datetime(t, unit='s').strftime('%Y-%m-%d %H:%M'); X9.append(pd.DataFrame([dict(hip=r.hip, ativo=r.ativo, entrada=f(r.t), saida=f(r.x), saida_na_abertura=int(r.livre == r.x), lado=r.lado, R=round(r.R, 3), decisao=q) for r, q in de]))
    return X9

def testa():
    ok = lambda nm, v, e: print('PASSOU' if v == e else 'FALHOU', nm, v)
    v = lambda x: [np.array(z, float) for z in zip(*x)]; A = lambda n: np.ones(n)
    fx = [(100, 101, 99, 100)] * 7                                                         # vela 0 fora; 1 a 6 = faixa 99-101
    def r9(x, m0=0): o, h, l, c = v(fx + x); n = len(c); m = np.arange(n) * 5. - 5 + m0; se = np.ones(n, np.int64); se[0] = -1; s, st = h9(o, h, l, c, A(n), se, m, 5); return [(i - 7, int(s[i]), round(st[i], 2)) for i in np.flatnonzero(s)]
    ok('H9 rompe, retesta e entra', r9([(100, 102, 100, 102), (102, 102.5, 101.05, 102)] + [(102, 103, 100.5, 101.5)] + [(101.2, 103, 100.9, 102)]), [(3, 1, 100.4)])
    ok('H9 a propria vela do rompimento nao vale como reteste', r9([(100.5, 102, 100.2, 102), (102, 103, 101.8, 102.5)]), [])
    ok('H9 fecha abaixo do meio: cancela', r9([(100, 102, 100, 102), (102, 102, 99.5, 99.8), (99.9, 101, 99.8, 100.5)]), [])
    ok('H9 passou de 60 minutos: cancela', r9([(100, 103, 100, 103)] + [(103, 104, 102, 103)] * 12 + [(101.5, 103, 101, 102)]), [])
    ok('H9 aos 60 minutos exatos: vale', r9([(100, 103, 100, 103)] + [(103, 104, 102, 103)] * 11 + [(101.5, 103, 101, 102)]), [(12, 1, 100.9)])
    ok('H9 venda e o espelho', r9([(100, 100, 98, 98), (99, 99.05, 97, 98)]), [(1, -1, 99.15)])
    def r10(x, nv, lado=0): o, h, l, c = v([(101, 102, 100.5, 101)] + x); n = len(c); N = np.full((6, n), np.nan); N[lado] = nv; s, st = h10(o, h, l, c, A(n), N); return [(i - 1, int(s[i]), round(st[i], 2)) for i in np.flatnonzero(s)]
    ok('H10 fura e retoma na mesma vela', r10([(100.2, 101, 99, 100.5)], 100), [(0, 1, 98.9)])
    ok('H10 retoma na terceira vela, stop no pior fundo', r10([(100.5, 101, 99, 99.5), (99.5, 99.9, 98.5, 99.6), (99.6, 101, 99, 100.5)], 100), [(2, 1, 98.4)])
    ok('H10 retoma so na quarta: nao vale', r10([(100.5, 101, 99, 99.5), (99.5, 99.9, 98.5, 99.6), (99.6, 99.9, 99, 99.7), (99.7, 101, 99, 100.5)], 100), [])
    ok('H10 furo de 0,1 ATR ou menos: nao vale', r10([(100.2, 101, 99.95, 100.5)], 100), [])
    ok('H10 nivel serve uma vez', len(r10([(100.2, 101, 99, 100.5)] * 3, 100)), 1)
    ok('H10 topo: venda', r10([(101.8, 103, 101, 101.5)], 102, 1), [(0, -1, 103.1)])
    for nm, t, e in (('Londres no verao abre 07h UTC', '2026-07-01 07:00', 0), ('Londres no inverno abre 08h UTC', '2026-12-01 08:00', 0), ('Nova York no verao abre 13h30 UTC', '2026-07-01 13:30', 0), ('Nova York no inverno abre 14h30 UTC', '2026-12-01 14:30', 0), ('semana em que so Nova York mudou (10/03/2026)', '2026-03-10 13:30', 0)): se, m = aberturas(np.array([ts(t)])); ok(nm, int(m[0]) if se[0] > 0 else -1, e)
    d0 = ts('2026-01-05'); L = lambda h, x, R=0., at='XAUUSDm', q=1., hp='H9', dentro=0: dict(t=d0 + h * 3600, x=d0 + x * 3600, R=R, q=q, pior=min(R, 0), dist=1., ativo=at, hip=hp, tarde=0., livre=d0 + x * 3600 + dentro); ct = lambda y: conta(pd.DataFrame(y), d0, d0 + 7 * 86400, 1000., 1.)[0]
    u = ct([L(8, 12, q=1e9), L(9, 10)]); ok('sinal recusado por lote nao ocupa posicao', (u['lote'], u['entradas']), (1, 1)); u = ct([L(8, 12), L(9, 10), L(12, 13)]); ok('posicao aberta recusa; na hora da saida ja pode', (u['pos_aberta'], u['entradas']), (1, 2))
    u = ct([L(8, 9, 0., hp='H10'), L(8, 10)]); ok('mesmo minuto: H9 tem preferencia', (u['entradas'], u['pos_aberta']), (1, 1)); u = ct([L(8, 9, -.02), L(10, 11), L(34, 35)]); ok('perda de 2% trava o dia e libera no seguinte', (u['trava'], u['entradas']), (1, 2))
    u = ct([L(8, 9, dentro=60), L(9, 10)]); ok('saiu dentro do minuto das 9h: entrada das 9h recusada', u['pos_aberta'], 1); u = ct([L(8, 8, -.01, dentro=60), L(8, 9, hp='H10')]); ok('H9 e H10 juntas, a primeira sai na propria vela: a segunda e recusada', (u['entradas'], u['pos_aberta']), (1, 1)); u = ct([L(8, 9, -.02, dentro=60), L(9, 10, at='BTCUSDm')]); ok('perda de 2% dentro do minuto das 9h ainda nao e saldo as 9h', u['trava'], 0)
    E = C.carrega('XAUUSDm', 'd'); H = C.velas(E, 60); H['prox'] = H['t'] + 3600; b = C.velas(E, 5); b['prox'] = b['t'] + 300; T = sinais(b, H); er = 0
    for f in (.5, .7, .9):
        k = int(len(E) * f); e2 = E[:k]; h2 = C.velas(e2, 60); h2['prox'] = h2['t'] + 3600; b2 = C.velas(e2, 5); b2['prox'] = b2['t'] + 300; n = len(b2['c']) - 1; X = sinais(b2, h2)
        for hp in T: er += int((T[hp][0][:n] != X[hp][0][:n]).sum())
    ok('sem olhar o futuro: cortar os dados nao muda sinal passado', er, 0)

if __name__ == '__main__':
    if sys.argv[1:] == ['testa']: testa(); sys.exit()
    with PP(4) as ex: r = list(ex.map(tarefa, [(a, p) for p in 'vmd' for a in C.ATIVOS]))
    X = pd.concat([x[0] for x in r], ignore_index=True); X['cabe'] = X.q * X.ativo.map(lambda a: LOTE[a][0] * LOTE[a][1]) <= .0025 * 2342; X.to_pickle(os.environ['B'] + '/h910.pkl'); F = X[X.usa]; T = []; pd.set_option('display.width', 320); pd.set_option('display.max_columns', 40)
    for (hp, tf, cx, cst, p), g in F.groupby(['hip', 'tf', 'ctx', 'custo', 'p']):
        for at in C.ATIVOS + ('todos',):
            y = g if at == 'todos' else g[g.ativo == at]
            if len(y): T.append(dict(hip=hp, tf=f'M{tf}', ctx=cx, custo=cst, periodo=PER[p][0], ativo=at, **G.linha(y, p, np.random.default_rng(1))))
    T = pd.DataFrame(T).round(3); T.to_csv(OUT + 'T012_tabela.csv', index=False); print('cobertura:', [x[1] for x in r]); c1 = 'periodo ativo n R ic0 ic1 PF acerto queda_R dia_util horas'.split()
    for hp in ('H9', 'H10'): print(f'\n{hp}, M5, sem contexto, spread da epoca (PRINCIPAL)\n' + T[(T.hip == hp) & (T.tf == 'M5') & (T.ctx == 'sem') & (T.custo == 'epoca')][c1].to_string(index=False))
    q = T[(T.periodo == PER['m'][0])]; print('\nMedia em R, 2023-nov/26, todas as versoes\n' + q.pivot_table(index=['hip', 'custo', 'ctx', 'tf'], columns='ativo', values='R').to_string()); print('\nOperacoes\n' + q.pivot_table(index=['hip', 'custo', 'ctx', 'tf'], columns='ativo', values='n').to_string())
    M = []; X9 = []; e = X[(X.ctx == 'sem') & (X.custo == 'epoca')]
    for p in 'vmd':
        for nm, z in [(f'{h} M{tf}', e[(e.hip == h) & (e.tf == tf)]) for h in ('H9', 'H10') for tf in TFS] + [('H9+H10 M5', e[e.tf == 5])]:
            z = z[z.p == p]; cn = z.drop_duplicates(['ativo', 'hip']); u, de = conta(z, ts(PER[p][1]), ts(PER[p][2])); M.append(dict(periodo=PER[p][0], conta=nm, brutos=cn.sinais.sum(), spread=cn.canc.sum(), invalido=cn.inval.sum(), **u)); X9 = extrato(X9, de, p, nm)
    pd.concat(X9).to_csv(OUT + 'T012_extrato_conta_M5.csv', index=False); M = pd.DataFrame(M).round(2); M.to_csv(OUT + 'T012_conta.csv', index=False); print('\nConta de US$ 2.342, tres ativos, 0,25% por entrada\n' + M.to_string(index=False))
