#!/usr/bin/env python3
"""T010/H8: regra e criterio em colaboracao/tarefas/T010_hipotese_H8_recuo_EMA20.md, publicados antes. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/62_h8_recuo_ema20.py"""
import sys, importlib, os, heapq; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; from numba import njit; from concurrent.futures import ProcessPoolExecutor as PP
S = pd.Series; ts = lambda x: int(pd.Timestamp(x).timestamp()); PER = {'v': ('2018-22', '2018-01-01', '2023-01-01'), 'm': ('2023-nov/26', '2023-01-01', '2026-12-01'), 'd': ('dez/26 ate 28', '2026-12-01', '2026-12-29')}
LOTE = {'BTCUSDm': (.01, 1.), 'ETHUSDm': (.1, 1.), 'XAUUSDm': (.01, 100.)}; SL = 5e-5; OUT = '../colaboracao/resultados/'
@njit(cache=True)
def opera(E, J, s, st0, med, fecha, usamed):
    """st0: preco do stop. fecha: segundo do dia para sair (0 = nunca). Saida: sinal, R, j entrada, j saida, risco por unidade com custo, pior R em aberto."""
    o = []; livre = -1; n = len(E); canc = 0; ocup = 0; inv = 0
    for i in range(len(s)):
        D = float(s[i]); j = J[i]
        if D == 0: continue
        if j >= n: inv += 1; continue
        if j <= livre: ocup += 1; continue
        if usamed and E[j, 6] - E[j, 1] > med[i] * (1 + 1e-9): canc += 1; continue
        e = E[j, 6] if D > 0 else E[j, 1]; st = st0[i]; Q = (e - st) * D
        if not Q > 0 or ((E[j, 1] if D > 0 else E[j, 6]) - st) * D <= 0: inv += 1; continue
        tg = e + D * 2 * Q; k = j; al = False; pi = 0.; h = E[j, 0] % 86400; fim = E[j, 0] - h + fecha
        if fecha and fim <= E[j, 0]: fim += 86400
        while True:
            ab = E[k, 1] if D > 0 else E[k, 6]; ru = E[k, 3] if D > 0 else E[k, 7]; bo = E[k, 2] if D > 0 else E[k, 8]
            if fecha and k > j and E[k, 0] >= fim: x = ab; break
            if (ru - st) * D <= 0: x = ab if k > j and (ab - st) * D < 0 else st; break
            pi = min(pi, (ru - e) * D / Q)
            if (bo - tg) * D >= 0: x = tg; al = True; break
            if k + 1 >= n: x = E[k, 4] if D > 0 else E[k, 4] + E[k, 5]; break
            k += 1
        livre = k; o.append((float(i), ((x - e) * D - (1 if al else 2) * SL * e) / Q, float(j), float(k), Q + 2 * SL * e, min(pi, (x - e) * D / Q), Q))
    return (np.array(o) if len(o) else np.zeros((0, 7))), canc, ocup, inv
def sinais(b, H):
    o, h, l, c, A = (b[k] for k in 'o h l c atr'.split()); d = C.desl; e = C.ema(c, 20); par = lambda u, v: np.where(u, 1, 0) - np.where(v, 1, 0); ult5 = lambda x: d(C.mx(np.where(x, 1., 0.), 5)) > 0
    h2, l2 = np.fmax(d(h), d(h, 2)), np.fmin(d(l), d(l, 2)); gat = par((c > o) & (c > h2) & ult5(abs(l - e) <= .3 * A), (c < o) & (c < l2) & ult5(abs(h - e) <= .3 * A))
    eh = C.ema(H['c'], 50); dh = C.maior(b, H, par((H['c'] > eh) & (eh > d(eh, 3)), (H['c'] < eh) & (eh < d(eh, 3)))); adx = C.maior(b, H, H['adx']); ses = b['prox'] % 86400; ses = (ses >= 25200) & (ses < 57600)
    B = np.where(dh == gat, gat, 0); e50 = C.ema(c, 50); R = C.novo(par((e > e50) & (e50 > d(e50, 5)) & (l <= e) & (c > e) & (c > o), (e < e50) & (e50 < d(e50, 5)) & (h >= e) & (c < e) & (c < o)))
    st = lambda s: np.where(s > 0, d(C.mi(l, 5)) - .1 * A, d(C.mx(h, 5)) + .1 * A)
    V = {'R antiga': R, 'A recuo+gatilho': gat, 'B +H1': B, 'C +H1+ADX': np.where(adx >= 22, B, 0), 'D +H1+sessao': np.where(ses, B, 0), 'E completa': np.where((adx >= 22) & ses, B, 0)}
    fundo = np.where(gat > 0, d(C.mi((l - e) / A, 5)), -d(C.mx((h - e) / A, 5))); return V, st, fundo
def tarefa(z):
    at, p = z; t0, t1 = ts(PER[p][1]), ts(PER[p][2]); ou = []; ouro = at == 'XAUUSDm'
    for cst in ('epoca', 'nov/26'):
        E = C.carrega(at, p, C.HOJE[at] if cst == 'nov/26' else None); H = C.velas(E, 60); H['prox'] = H['t'] + 3600
        for mn in (5, 1, 2, 15):
            b = C.velas(E, mn); b['prox'] = b['t'] + mn * 60; V, st, fundo = sinais(b, H); f = b['prox']; k = np.searchsorted(E[:, 0], f) - 1; med = S(E[k, 5]).rolling(200).median().values
            for nm, s in V.items():
                for fe in ((0, 1) if nm[0] == 'E' and cst == 'epoca' else (0,)):
                    if cst == 'nov/26' and nm[0] != 'E': continue
                    s = s.astype(np.int64).copy(); s[:300] = 0; s[(b['t'] < t0) | (f >= t1)] = 0; r, canc, oc, iv = opera(E, b['J'], s, st(s), med, (75300 if ouro else 86100) if fe else 0, cst == 'epoca'); a, x = E[r[:, 2].astype(int), 0], E[r[:, 3].astype(int), 0]
                    ou.append(pd.DataFrame(dict(t=a, x=x, R=r[:, 1], q=r[:, 4], pior=r[:, 5], dist=r[:, 6], fundo=fundo[r[:, 0].astype(int)], atr=b['atr'][r[:, 0].astype(int)])).assign(ativo=at, p=p, custo=cst + (' fim do dia' if fe else ''), tf=mn, versao=nm, sinais=int((s != 0).sum()), canc=canc, ocup=oc, inval=iv))
        cob = len(np.unique(E[(E[:, 0] >= t0) & (E[:, 0] < t1), 0])) / ((t1 - t0) / 60)
    return pd.concat(ou), (at, PER[p][0], cob)
def ic(y, a, rg):
    w = y.groupby((y.t - a) // 604800).R.agg(['sum', 'size']).values
    if len(w) < 3: return np.nan, np.nan
    q = rg.integers(0, len(w), (3000, len(w))); m = w[q].sum(1); return tuple(np.quantile(m[:, 0] / m[:, 1], [.025, .975]))
def linha(y, p, rg):
    a = ts(PER[p][1]); dias = pd.date_range(PER[p][1], PER[p][2], inclusive='left'); dias = dias[dias.dayofweek < 5]; cont = lambda z: pd.to_datetime(z.t, unit='s').dt.normalize().value_counts().reindex(dias, fill_value=0); u = cont(y); ex = y[y.cabe]; ue = cont(ex); i0, i1 = ic(y, a, rg); cu = np.cumsum(y.sort_values('x').R.values)
    return dict(n=len(y), R=y.R.mean(), ic0=i0, ic1=i1, PF=y.R[y.R > 0].sum() / max(-y.R[y.R < 0].sum(), 1e-9), acerto=100 * (y.R > 0).mean(), queda_R=(np.maximum.accumulate(np.r_[0, cu]) - np.r_[0, cu]).max(), dia_util=u.mean(), dias0=100 * (u == 0).mean(), dias10=100 * (u >= 10).mean(), dias15=100 * (u >= 15).mean(), mediana=u.median(), n_cabe=len(ex), R_cabe=ex.R.mean(), dia_cabe=ue.mean(), dias10_cabe=100 * (ue >= 10).mean(), dias15_cabe=100 * (ue >= 15).mean(), mediana_cabe=ue.median(), vira_dia=100 * (y.t // 86400 != y.x // 86400).mean(), horas=(y.x - y.t).median() / 3600)
def conta(y, t0, t1, saldo=2342., risco=.0025):
    """Tres ativos na mesma conta, em ordem de horario: virada do dia/semana (UTC), depois saidas, depois entradas. Para de entrar com perda fechada de 2% no dia ou 4% na semana sobre o saldo
    fechado na virada. Queda conservadora: soma o pior momento de todas as posicoes abertas. Dias uteis contados no calendario inteiro do periodo."""
    y = y.sort_values('t'); ev = [(d, 0, None) for d in range(t0, t1, 86400)] + [(r.t, 2, r) for r in y.itertuples()]; heapq.heapify(ev := [(a, b, i, c) for i, (a, b, c) in enumerate(ev)])
    bal = pico = bd = bs = saldo; dd = 0.; ab = {}; n = rec = trv = 0; cd = {}
    while ev:
        t, tp, i, r = heapq.heappop(ev)
        if tp == 0:
            bd = bal
            if (t // 86400 + 3) % 7 == 0: bs = bal
        elif tp == 1: bal += r; del ab[i]; pico = max(pico, bal); dd = max(dd, 1 - bal / pico)
        else:
            if bal <= bd * .98 + 1e-9 or bal <= bs * .96 + 1e-9: trv += 1; continue
            mn, ct = LOTE[r.ativo]; lt = np.floor(risco * bal / (r.q * ct) / mn + 1e-9) * mn
            if lt <= 0: rec += 1; continue
            qd = lt * ct * r.dist; ab[i] = r.pior * qd; heapq.heappush(ev, (r.x, 1, i, r.R * qd)); n += 1; d = t // 86400; cd[d] = cd.get(d, 0) + 1; dd = max(dd, 1 - (bal + sum(ab.values())) / pico)
    u = np.array([cd.get(d, 0) for d in range(t0 // 86400, t1 // 86400) if (d + 3) % 7 < 5]); return dict(ops=n, recusa_lote=rec, recusa_trava=trv, por_dia_util=u.mean(), mediana=np.median(u), dias0=100 * (u == 0).mean(), dias10=100 * (u >= 10).mean(), dias15=100 * (u >= 15).mean(), saldo=bal, queda=100 * dd)
def testa():
    """Casos montados. Sexta 02/01/2026 a sexta 09/01/2026; saldo 1.000 e risco de 100% para o lote dar R = 1 unidade."""
    h = lambda d, k: ts(f'2026-01-{d:02d}') + k * 3600; L = lambda t, x, R: dict(t=t, x=x, R=R, q=1., pior=min(R, 0.), dist=1., ativo='XAUUSDm'); f = lambda v: conta(pd.DataFrame(v), h(2, 0), h(10, 0), 1000., 1.)['recusa_trava']
    c = [('sexta aberta, perde 2,5% segunda 08h, sinal 09h: recusa', [L(h(2, 9), h(5, 8), -.025), L(h(5, 9), h(5, 10), 0.)], 1), ('perda de 2,0% exata: recusa', [L(h(6, 1), h(6, 8), -.02), L(h(6, 9), h(6, 10), 0.)], 1), ('perda de 1,99%: aceita', [L(h(6, 1), h(6, 8), -.0199), L(h(6, 9), h(6, 10), 0.)], 0),
         ('perda de ontem nao trava hoje', [L(h(6, 1), h(6, 8), -.025), L(h(7, 9), h(7, 10), 0.)], 0), ('4% na semana, em dias diferentes: recusa', [L(h(5, 1), h(5, 8), -.0195), L(h(6, 1), h(6, 8), -.0195), L(h(7, 1), h(7, 8), -.0025), L(h(8, 9), h(8, 10), 0.)], 1), *[(f'semana com perda de {v}: {q}', [L(h(5, 1), h(5, 8), -.015), L(h(6, 1), h(6, 8), -(15 / 985)), L(h(7, 1), h(7, 8), -(w / 970)), L(h(8, 9), h(8, 10), 0.)], e) for v, q, w, e in (('4,00% exata', 'recusa', 10., 1), ('3,99%', 'aceita', 9.9, 0))],
         ('virada sem sinal no dia: a base e a do proprio dia', [L(h(5, 1), h(7, 8), -.021), L(h(7, 9), h(7, 10), 0.)], 1)]
    for nm, v, e in c: r = f(v); print('PASSOU' if r == e else 'FALHOU', nm, r)
    u = conta(pd.DataFrame([L(h(7, k), h(7, k) + 60, 0.) for k in range(5)]), h(5, 0), h(10, 0), 1000., 1.)['por_dia_util']; print('PASSOU' if u == 1 else 'FALHOU', 'semana com 5 entradas so na quarta = 1 por dia', u)
if __name__ == '__main__':
    if sys.argv[1:] == ['testa']: testa(); sys.exit()
    with PP(4) as ex: r = list(ex.map(tarefa, [(a, p) for p in 'vmd' for a in C.ATIVOS]))
    X = pd.concat([x[0] for x in r], ignore_index=True); X['cabe'] = X.q * X.ativo.map(lambda a: LOTE[a][0] * LOTE[a][1]) <= .0025 * 2342; X.to_pickle(os.environ['B'] + '/h8.pkl'); rg = np.random.default_rng(1); T = []
    for (tf, vs, cst, p), g in X.groupby(['tf', 'versao', 'custo', 'p']):
        for at in C.ATIVOS + ('todos',):
            y = g if at == 'todos' else g[g.ativo == at]
            if len(y): T.append(dict(tf=f'M{tf}', versao=vs, custo=cst, periodo=PER[p][0], ativo=at, **linha(y, p, rg)))
    T = pd.DataFrame(T).round(3); T.to_csv(OUT + 'T010_h8_tabela.csv', index=False); pd.set_option('display.width', 300); print('cobertura (minutos com cotacao / minutos do calendario)', [(a, q, round(c, 3)) for _, (a, q, c) in r])
    print(T[(T.tf == 'M5') & (T.ativo == 'todos')].drop(columns=['tf', 'ativo']).to_string(index=False)); print(T[(T.versao == 'E completa') & (T.custo == 'epoca')].drop(columns=['versao', 'custo']).to_string(index=False))
    for p in 'vmd':
        for tf in (5, 1, 2, 15): print(f'conta US$ 2.342, E, M{tf},', PER[p][0], {k: round(float(v), 2) for k, v in conta(X[(X.p == p) & (X.tf == tf) & (X.versao == 'E completa') & (X.custo == 'epoca')], ts(PER[p][1]), ts(PER[p][2])).items()})
    E = X[(X.versao == 'E completa') & (X.custo == 'epoca')]; print('\nPor que os sinais de E nao viram entrada (2023-nov/26)'); q = E[E.p == 'm'].groupby(['tf', 'ativo']).agg(sinais=('sinais', 'first'), posicao_aberta=('ocup', 'first'), spread=('canc', 'first'), invalido=('inval', 'first'), entradas=('R', 'size'), cabe=('cabe', 'sum')); print(q.to_string())
    m = E[E.p == 'm']; k = m.assign(j=m.t // 900); print('\nEntradas de E em 2023-nov/26, somando M1, M2, M5 e M15:', len(k), '; distintas (um ativo, um bloco de 15 min):', len(k.drop_duplicates(['ativo', 'j'])))
    q = m[m.tf == 5].copy(); q['stop_atr'] = q.dist / q.atr; q['furou'] = np.where(q.fundo < -.3, 'passou de 0,3 ATR alem da EMA', np.where(q.fundo < 0, 'furou ate 0,3 ATR', 'nao tocou a EMA')); g = q.groupby(['ativo', 'furou']).agg(n=('R', 'size'), R=('R', 'mean')).round(3); g['pct'] = (100 * g.n / g.groupby(level=0).n.transform('sum')).round(1); print('\nFundo do recuo nas cinco velas, E M5 2023-nov/26\n' + g.to_string())
    print('\nDistancia do stop em ATR, E M5 2023-nov/26\n' + q.groupby('ativo').stop_atr.quantile([.1, .5, .9]).unstack().round(2).to_string())
