#!/usr/bin/env python3
"""T019: laboratorio de custos com os minutos de bid e ask da Exness. Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/74_t019_custos.py"""
import sys, importlib; sys.path.insert(0, 'pesquisa'); C = importlib.import_module('32_modulos_curtos'); np, pd = C.np, C.pd; SL = 5e-5; pd.set_option('display.width', 220); L = []; H = []; K = []; Y = []
def pc(x): return dict(zip(('P50', 'P75', 'P90', 'P95', 'P99'), np.percentile(x, [50, 75, 90, 95, 99])))
for at in C.ATIVOS:
    for p in 'vm':
        E = C.carrega(at, p); t = pd.to_datetime(E[:, 0], unit='s', utc=True); s = 1e4 * E[:, 5] / E[:, 1]; an = t.year.values
        for y in np.unique(an): Y.append(dict(ativo=at, ano=y, **pc(s[an == y])))
        if p == 'v': continue
        u = E[:, 0] >= pd.Timestamp('2026-06-01').timestamp(); hr = t.hour.values
        for h in range(24):
            k = u & (hr == h)
            if k.sum() > 500: H.append(dict(ativo=at, hora=h, P50=np.median(s[k]), P95=np.percentile(s[k], 95)))
        ny = t.tz_convert('America/New_York'); mi = ny.hour.values * 60 + ny.minute.values - 510; sx = (ny.dayofweek.values == 4) & (abs(mi) <= 30); pr = ny.day.values <= 7
        for nm, a, b in (('30 a 5 min antes', -30, -5), ('2 min antes a 2 depois', -2, 2), ('5 a 30 min depois', 5, 30)):
            j = sx & (mi >= a) & (mi <= b); K.append(dict(ativo=at, janela=nm, payroll_P50=np.median(s[j & pr]), payroll_P95=np.percentile(s[j & pr], 95), outras_P50=np.median(s[j & ~pr]), outras_P95=np.percentile(s[j & ~pr], 95)))
        for mn in (1, 2, 3, 5, 10, 15, 30, 60, 240):
            b = C.velas(E, mn); q = (b['t'] >= pd.Timestamp('2026-06-01').timestamp()) & np.isfinite(b['atr']); f = np.minimum(b['prox'], len(E) - 1); atr = 1e4 * b['atr'] / b['c']; c = 1e4 * E[f, 5] / E[f, 1] + 2 * SL * 1e4; r = c / (2 * atr); m = np.median(r[q]); L.append(dict(ativo=at, tf=mn, ATR_pb=np.median(atr[q]), custo_pb=np.median(c[q]), custo_R=m, **{f'x{k}': k * m for k in (1.5, 2, 3)}, acerto_empate_2R=100 * (1 + m) / 3, acerto_empate_1R=100 * (1 + m) / 2))
T = pd.DataFrame(L).round(3); print('Custo de ida e volta (spread + 2 x 0,005%), jun-nov/2026. pb = 0,01%. R com stop de 2 ATR\n' + T.to_string(index=False)); T.to_csv('../colaboracao/resultados/T019_custos.csv', index=False)
print('\nSpread por ano, em pb\n' + pd.DataFrame(Y).round(2).to_string(index=False)); h = pd.DataFrame(H).pivot(index='hora', columns='ativo'); print('\nSpread por hora UTC, jun-nov/2026, em pb\n' + h.round(2).to_string()); print('\nPayroll contra outras sextas, 08h30 de Nova York, 2023-nov/26, em pb\n' + pd.DataFrame(K).round(2).to_string(index=False))
