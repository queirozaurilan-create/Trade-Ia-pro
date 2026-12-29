#!/usr/bin/env python3
"""(a) G002, protocolo do Codex em 9799ec4: ouro, faixa de bid das 0h as 6h UTC; primeiro fechamento M5 ou M15 fora da faixa, entre 6h05 e 10h; entrada no minuto seguinte; stop no meio da faixa; alvo de 2 vezes o stop; saida ate 16h; uma tentativa por dia. Dia com buraco de mais de 5 minutos entre 0h e 16h e descartado.
(b) G001, regra da Meta AI em 2c68aee: ETH Impulso H1 e Pontuacao H4 com e sem filtro do BTC (ultimo H1 fechado contra a EMA20 do H1; barra ausente = recusado)."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); P31 = importlib.import_module('31_mais_retorno'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; M, G, T8, X13 = P31.M, P31.G, P31.T8, P31.X13; from concurrent.futures import ProcessPoolExecutor as PP
PER = {'v': ('2018-22', '2018-01-01', '2023-01-01'), 'm': ('2023-26', '2023-01-02', '2026-12-01'), 'd': ('dez/2026', '2026-12-01', '2026-12-29')}; tt = lambda s: s.mean() / s.std(ddof=1) * len(s) ** .5; lim = lambda p: [int(pd.Timestamp(x).timestamp()) for x in PER[p][1:]]
def sem(t, R, p): a, z = lim(p); m = (t >= a) & (t < z); return np.bincount(((t[m] - a) // 604800).astype(int), R[m], (z - a - 1) // 604800 + 1)
qd = lambda R: (lambda e: (np.maximum.accumulate(np.r_[0, e]) - np.r_[0, e]).max())(np.cumsum(R))
def asia(z):
    p, c = z; E = C.carrega('XAUUSDm', p, C.HOJE['XAUUSDm'] if c == 'hoje' else None); a, z1 = lim(p); E = E[(E[:, 0] >= a) & (E[:, 0] < z1)]; T = E[:, 0].astype(np.int64); o = []; sl = .5e-4
    for mn in (5, 15):
        L = []; n = dict(dias=0, buraco=0, sem_sinal=0)
        for d in range(a // 86400, z1 // 86400):
            if (d + 3) % 7 > 4: continue
            i0, i6, i16 = np.searchsorted(T, [d * 86400, d * 86400 + 21600, d * 86400 + 57600]); n['dias'] += 1; t = T[i0:i16]
            if len(t) < 100 or t[0] > d * 86400 + 300 or t[-1] < d * 86400 + 57600 - 360 or np.diff(t).max() > 300: n['buraco'] += 1; continue
            H, Lo = E[i0:i6, 2].max(), E[i0:i6, 3].min(); s = 0
            for fim in range(21600 + (300 if mn == 5 else 900), 36001, mn * 60):
                j = np.searchsorted(T, d * 86400 + fim); f = E[j - 1, 4]; s = 1 if f > H else -1 if f < Lo else 0
                if s: break
            if not s: n['sem_sinal'] += 1; continue
            e0 = E[j, 6] if s > 0 else E[j, 1]; st = (H + Lo) / 2; q = (e0 - st) * s
            if q <= 0: n['sem_sinal'] += 1; continue
            e = e0 * (1 + s * sl); tg = e0 + s * 2 * q; x = None
            for i in range(j, i16):
                ab, pior, bom = (E[i, 1], E[i, 3], E[i, 2]) if s > 0 else (E[i, 6], E[i, 7], E[i, 8])
                if (pior - st) * s <= 0: x = (ab if i > j and (ab - st) * s < 0 else st) * (1 - s * sl); break
                if (bom - tg) * s >= 0: x = tg; break
            if x is None: i = min(i16, len(E) - 1); x = (E[i, 1] if s > 0 else E[i, 6]) * (1 - s * sl)
            L.append((T[j], (x - e) * s / q, q + 2 * sl * e0))
        x = np.array(L); s = sem(x[:, 0], x[:, 1], p); o.append((s, dict(tempo=f'M{mn}', periodo=PER[p][0], custo=c, **n, entradas=len(x), por_dia_util=len(x) / n['dias'], acerto=100 * (x[:, 1] > 0).mean(), R=x[:, 1].mean(), t=tt(s), total=x[:, 1].sum(), queda=qd(x[:, 1]), risco_mediano_usd_001=np.median(x[:, 2]), cabem_2342=100 * (x[:, 2] <= 5.855).mean(), R_cabem=x[x[:, 2] <= 5.855, 1].mean())))
    return o
def eth(z):
    p, c = z; ld = lambda a: C.carrega(a, p, C.HOJE[a] if c == 'hoje' else None); E = ld('ETHUSDm'); w = C.velas(ld('BTCUSDm'), 60); fw = w['t'] + 3600; ld_ = np.sign(w['c'] - C.ema(w['c'], 20)); orig = G.K.ex; G.K.ex = lambda a: E; o = []
    def lado(J): k = np.searchsorted(fw, E[np.minimum(J, len(E) - 1), 0], side='right') - 1; ok = (k >= 20) & (E[np.minimum(J, len(E) - 1), 0] - fw[np.maximum(k, 0)] < 3600); return np.where(ok, ld_[np.maximum(k, 0)], 0)
    E_, a, b, q, al, J, h, (LO, HI), sp = G.dados('ETHUSDm', 240); A = b['atr']; H, L = P31.desl(P31.mx(b['h'], 50)), P31.desl(P31.mn_(b['l'], 50)); s4 = M.transicao(q, 12)[1].astype(np.int64); bi, si = T8.imp(a, 60, True); si = si.astype(np.int64)
    f4 = lambda s: M.opera(E, J, s, A, H, L, HI, LO, 1, C.SWAP); fi = lambda s: X13.seq(E, bi['prox'], s, 2 * bi['atr'], 0., 1.5, 10 ** 9, C.SWAP); r = {}
    for nm, s, J_, f in (('Pontuacao H4', s4, J, f4), ('Impulso H1', si, bi['prox'], fi)):
        g = lado(J_); r[nm] = [(lambda x: np.column_stack([x[:, 0], x[:, 1] - 1e-4 * x[:, 3]]))(f(y)) for y in (s, np.where(g == s, s, 0))]
    G.K.ex = orig; r['conjunto'] = [np.vstack([r[k][i] for k in ('Pontuacao H4', 'Impulso H1')]) for i in (0, 1)]
    for nm, v in r.items():
        v = [x[np.argsort(x[:, 0], kind='stable')] for x in v]; o.append(((nm, c, sem(v[1][:, 0], v[1][:, 1], p)), dict(modulo=nm, periodo=PER[p][0], custo=c, n_sem=len(v[0]), R_sem=v[0][:, 1].mean(), total_sem=v[0][:, 1].sum(), queda_sem=qd(v[0][:, 1]), n_com=len(v[1]), R_com=v[1][:, 1].mean(), total_com=v[1][:, 1].sum(), queda_com=qd(v[1][:, 1]), corte=100 * (1 - len(v[1]) / len(v[0])))))
    return o
if __name__ == '__main__':
    with PP(3) as ex: a = [y for x in ex.map(asia, [(p, c) for c in ('hoje', 'real') for p in 'vmd']) for y in x]; e = [y for x in ex.map(eth, [(p, c) for p in 'vm' for c in ('hoje', 'real')]) for y in x]
    pd.set_option('display.width', 260); A = pd.DataFrame([x[1] for x in a]).sort_values(['tempo', 'custo']).round(3); A.to_csv('../colaboracao/resultados/G002_faixa_asiatica_ouro.csv', index=False); print(A.to_string(index=False)); F = pd.DataFrame([x[1] for x in e]).sort_values(['modulo', 'custo']).round(3); F.to_csv('../colaboracao/resultados/G001_filtro_h1_eth.csv', index=False); print(F.to_string(index=False))
    for nm in ('conjunto', 'Impulso H1', 'Pontuacao H4'): print(nm, 't com filtro, dois periodos:', {c: round(tt(np.concatenate([x[0][2] for x in e if x[0][0] == nm and x[0][1] == c])), 2) for c in ('hoje', 'real')})
