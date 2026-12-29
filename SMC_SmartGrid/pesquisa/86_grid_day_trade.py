#!/usr/bin/env python3
"""Diagnostico pedido pelo dono em 29/12/2026: day trade SMC em M5 com e sem grid, risco TOTAL de 1%, BTC e ETH. So simulacao; nao muda preset nem robo.
g3: estrategia C com ate 3 entradas de lote igual. g1: os mesmos sinais com uma entrada so. smc: A, B, D e E, sem grid. Conta 100 mil com travas soltas mede a regra; conta 300 com travas normais mostra a banca do dono.
Uso, em SMC_SmartGrid: B=<pasta com exr/> SIM=<pasta com sim e ea.so> python pesquisa/86_grid_day_trade.py [lista | roda PERIODO VARIANTE CONTA ATIVO|JUNTOS | resultado]"""
import sys, os, glob, subprocess, numpy as np, pandas as pd
B = os.environ['B']; P = B + '/grid'; os.makedirs(P, exist_ok=True); a = sys.argv[1:]; SD = {'BTC': '0.012', 'ETH': '0.045'}; PER = {'m': ('2023.03.10', '2026.12.01'), 'v': ('2018.03.10', '2023.01.01')}
RISCO = ['InpRiskPercent=1', 'InpBasketRiskPercent=1', 'InpMaxOpenRiskPercent=2', 'InpEnableNewsFilter=false']; SOLTO = ['InpMaximumLot=100000', 'InpMaxTotalLots=100000', 'InpMaxDrawdownPercent=90', 'InpMaxDailyLossPercent=90', 'InpMaxWeeklyLossPercent=90', 'InpMaxConsecutiveLosses=0']
G = ['InpStrategyMode=3', 'InpEnableSmartGrid=true', 'InpEnableScalping=false', 'InpEnableReversal=false']; V = {'g3': G + ['InpMaxGridPositions=3'], 'g1': G + ['InpMaxGridPositions=1'], 'smc': ['InpEnableTrendFollowing=true', 'InpEnableBreakout=true']}
if a[0] == 'lista':
    for x in SD: open(f'{P}/{x}.set', 'wb').write(open('Presets/Estudo/BTC_Scalping_M5.set', 'rb').read().replace(b'InpPresetId=BTC_Scalping_M5', f'InpPresetId={x}_TESTE'.encode()))      # a trava de preset exige o nome do ativo
    [print(p, v, c, x) for v in V for p in PER for c, x in (('100000', 'BTC'), ('100000', 'ETH'), ('300', 'JUNTOS')) if not (v == 'smc' and c != '300')]
elif a[0] == 'roda':
    p, v, c, x = a[1:]; n = f'{P}/{p}_{v}_{c}_{x}'; L = os.environ['SIM']; ats = ['BTC', 'ETH'] if x == 'JUNTOS' else [x]
    subprocess.run([L + '/sim', L + '/ea.so', 'conta', n + '_d', c, 'from=' + PER[p][0], 'to=' + PER[p][1], 'swap=0.02', 'slip=0.0001', 'real=1', f'extrato={n}.csv'] + RISCO + (SOLTO if c != '300' else []) + V[v] + [f'{y}USDm:{B}/exr/{y}USDm_{p}.csv:{P}/{y}.set:{SD[y]}' for y in ats], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT)
else:
    D = {}
    for f in sorted(glob.glob(P + '/*.txt')):
        k = os.path.basename(f)[:-4]; q = glob.glob(f[:-4] + '_d/Common/SSG/tester/*cestas.csv'); t = open(f).read()
        if 'RESULT' not in t: print('incompleto', k); continue
        D[tuple(k.split('_'))] = pd.concat([pd.read_csv(x, sep=';') for x in q]) if q else None
        print(k, '|', [l.strip()[:230] for l in t.splitlines() if l.startswith('RESULT') or 'por ano' in l])
    print(next(iter(D.values())).columns.tolist())
    for p in PER:
        for v in ('g1', 'g3'):
            c = pd.concat([D[p, v, '100000', x] for x in SD]); print(p, v, 'n', len(c), 'R %.3f erro %.3f acerto %.1f%% pior %.2f' % (c.resultado_R.mean(), c.resultado_R.sem(), 100 * (c.resultado_R > 0).mean(), c.resultado_R.min()))
