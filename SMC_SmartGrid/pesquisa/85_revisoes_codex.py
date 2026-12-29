#!/usr/bin/env python3
"""Testes pedidos nas revisoes T015, T016, T018, T019, T021 e T022 do Codex (cb712da). Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/85_revisoes_codex.py T015|T016|T018|T018F MOEDA|T019|T021|T022 (T016 precisa de 71 baixa; T018 de 73 roda; T018F de SIM)"""
import sys, importlib; sys.path.insert(0, 'pesquisa'); import numpy as np, pandas as pd
def T015():
    e = pd.read_csv('../colaboracao/resultados/T012_extrato_conta_M5.csv'); c = [x for x in e.columns if x in ('t', 'data', 'entrada', 'hora')][0]; t = pd.to_datetime(e[c], unit='s' if e[c].dtype.kind in 'if' else None); k = (t >= '2023-01-01') & (t < '2026-12-01'); f = lambda x: x.groupby('decisao').R.agg(['size', 'mean']).round(3)
    print('T015 extrato inteiro\n', f(e), '\nsomente jan/2023 a nov/2026\n', f(e[k]))
def T019():
    C = importlib.import_module('32_modulos_curtos'); print('T019 custo em R (stop 2 ATR), jun-nov/2026: mediana, media, acerto de empate com alvo 2R')
    for at in C.ATIVOS:
        E = C.carrega(at, 'm')
        for mn in (1, 5, 15, 60):
            b = C.velas(E, mn); q = (b['t'] >= pd.Timestamp('2026-06-01').timestamp()) & np.isfinite(b['atr']) & (b['atr'] > 0); f = np.minimum(b['prox'], len(E) - 1); r = ((E[f, 5] + 1e-4 * E[f, 1]) / (2 * b['atr']))[q]; print(f'{at} M{mn}: {np.median(r):.3f} {r.mean():.3f} | {100 * (1 + np.median(r)) / 3:.1f}% {100 * (1 + r.mean()) / 3:.1f}%')
def T021():
    from scipy.stats import norm; print('poder: unilateral 5%% e 80%% = %.2f; bilateral 99%% e 80%% = %.2f; razao de n %.2f' % (norm.ppf(.95) + norm.ppf(.8), norm.ppf(.995) + norm.ppf(.8), ((norm.ppf(.995) + norm.ppf(.8)) / (norm.ppf(.95) + norm.ppf(.8))) ** 2))
    Q = importlib.import_module('76_t021_ciclo1'); C = Q.C
    for p in 'vm':
        Eb, Ee = C.carrega('BTCUSDm', p), C.carrega('ETHUSDm', p); t0, t1 = map(Q.ts, Q.PER[p]); z = Q.h13(Eb, Ee, t0, t1); y = Q.conta(Ee, z); mb, me = set((Eb[:, 0] // 60).astype(int)), set((Ee[:, 0] // 60).astype(int))
        s = np.array([all((int(x) // 60 - k) in mb and (int(x) // 60 - k) in me for k in (1, 6)) for x in y.t]); print(f'T021 H13 {p}: todas n {len(y)} R {y.R.mean():+.3f} | sem cotacao preenchida n {s.sum()} R {y.R[s].mean():+.3f} | com preenchida n {(~s).sum()} R {y.R[~s].mean():+.3f}')
def T022():
    M = importlib.import_module('78_t022_ciclo2'); C, Q = M.C, M.Q; print('T022 H15: operacoes que reabrem no mesmo minuto da saida')
    for at in C.ATIVOS:
        for p in 'vm':
            E = C.carrega(at, p, None); y = M.h15(E, at); y['R'] -= 2 * M.SL * y.en / y.q; y = y.sort_values('t').reset_index(drop=True); t0, t1 = map(Q.ts, Q.PER[p]); a = (y.t == y.sai.shift()) ; m = a & (y.d == y.d.shift()); k = (y.t >= t0) & (y.t < t1); print(f'{at} {p}: n {k.sum()} R {y.R[k].mean():+.3f} | reabre mesmo lado {(m & k).sum()} R {y.R[m & k].mean():+.3f} | vira a mao {(a & ~m & k).sum()} | sem as do mesmo lado R {y.R[k & ~m].mean():+.3f}')
def blocos(y, nome):
    for sem in (1, 4):
        w = y.groupby((y.t // 86400 + 3) // (7 * sem)).R.agg(['sum', 'size']).values; m = w[np.random.default_rng(1).integers(0, len(w), (8000, len(w)))].sum(1); m = m[:, 0] / m[:, 1]; print(f'{nome}: blocos de {sem} semana(s) n {len(y)} R {y.R.mean():+.3f} 95% {np.quantile(m, .025):+.3f} a {np.quantile(m, .975):+.3f}')
def T016():
    M = importlib.import_module('71_t016_c1_ineditas'); from concurrent.futures import ProcessPoolExecutor as PP
    with PP(4) as ex: Y = pd.concat(list(ex.map(M.roda, M.MOEDAS)))
    blocos(Y[(Y.tf == 30) & (Y.saida == 'tr') & (Y.custo == 'hoje') & (Y.tipo == 'C1') & (Y.t >= 1672531200)], 'T016 C1 M30')
def extrato(f, c):
    r = pd.read_csv(f); r['t'] = pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M').astype('datetime64[s]').astype('int64'); r = r.sort_values('saida', kind='stable'); r['R'] = r.liquido / (.0025 * (100000 + r.liquido.cumsum().shift(fill_value=0))); return r.assign(moeda=c)
def T018():
    import os; P = os.environ['B'] + '/t18/'; I, H = 'ETH_Impulso_H1_R025', 'ETH_Pontuacao_H4_R025'
    for nome, x in (('T018 Impulso', '{}_' + I), ('T018 Pontuacao', '{}_' + H), ('T023 corpo 1,8', 'c18_{}_' + I)): blocos(pd.concat([extrato(P + x.format(c) + '.csv', c) for c in ('BNB', 'XRP', 'LTC', 'ADA', 'SOL', 'DOGE', 'LINK', 'BCH')]), nome)
def T018F():
    """mesmo robo com o fator de escala fixado so pelo primeiro mes, antes da avaliacao"""
    import os, subprocess; P, L, c = os.environ['B'] + '/t18/', os.environ['SIM'], sys.argv[2]; x = pd.read_csv(f'{P}{c}.csv', header=None); k = 2000 / x[4][x[0] < x[0][0] + 30 * 86400].median(); x[[1, 2, 3, 4]] = (x[[1, 2, 3, 4]] * k).round(5); n = f'{P}f1_{c}'; x.to_csv(n + '_p.csv', header=False, index=False); p = 'ETH_Impulso_H1_R025'
    subprocess.run([L + '/sim', L + '/ea.so', 'conta', n + '_d', '100000', 'from=2023.03.10', 'to=2026.12.01', 'swap=0.02', 'slip=0.0001', 'real=0', f'extrato={n}.csv', 'InpEnableNewsFilter=false', 'InpMaximumLot=100000', 'InpMaxTotalLots=100000', f'ETHUSDm:{n}_p.csv:Presets/Risco_025/{p}.set:0.045'], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT, check=True)
    a, b = extrato(f'{P}{c}_{p}.csv', c), extrato(n + '.csv', c); m = a.merge(b, on='entrada'); print(f'T018 {c}: fator novo/antigo {k:.3f}; operacoes {len(a)} x {len(b)}, mesma entrada {len(m)}, |dif R| mediana {(m.R_x - m.R_y).abs().median():.4f} maxima {(m.R_x - m.R_y).abs().max():.3f}; R medio {a.R.mean():+.3f} x {b.R.mean():+.3f}; so em um: {sorted(set(a.entrada) ^ set(b.entrada))[:3]}'); os.remove(n + '_p.csv')
globals()[sys.argv[1]]()
