#!/usr/bin/env python3
"""T024 parte 3: o pedido original (SMC A, B, D, E em M5/M1/M15/H1) no proprio EA, com precos e custos da Exness.
Registro: colaboracao/tarefas/T024_auditoria_interpretacao_e_implementacao.md. Diagnostico; nao muda preset nem robo.
Uso, em SMC_SmartGrid: B=<pasta com exr/> SIM=<pasta com sim e ea.so> python pesquisa/81_t024_pedido_original.py [lista | roda ATIVO PERIODO VARIANTE | resultado]
DENS=5 repete com 16 precos por minuto (regua corrigida); sem DENS, como publicado na T024."""
import sys, os, glob, subprocess, numpy as np, pandas as pd
B = os.environ['B']; DN = os.environ.get('DENS', '1'); P = B + '/t24' + ('' if DN == '1' else 'd' + DN); os.makedirs(P, exist_ok=True); a = sys.argv[1:]
SD = {'BTC': '0.012', 'ETH': '0.045', 'XAU': '0.007'}; PER = {'m': ('2023.03.10', '2026.12.01'), 'v': ('2018.03.10', '2023.01.01')}
BASE = ['InpEnableTrendFollowing=true', 'InpEnableBreakout=true', 'InpEnableNewsFilter=false', 'InpMaximumLot=100000', 'InpMaxTotalLots=100000', 'InpMaxDrawdownPercent=90', 'InpMaxDailyLossPercent=90', 'InpMaxWeeklyLossPercent=90', 'InpMaxConsecutiveLosses=0']
V = {'base': [], 'sem_sessao': ['InpEnableSessionFilter=false'], 'sem_spread': ['InpMaxSpreadATR=0', 'InpMaxSpreadStop=0', 'InpMaxCostPercent=1000'], 'sem_refino': ['InpUseRefinement=false'], 'nota_0': ['InpMinimumEntryScore=0'],
     'sem_gestao': ['InpEnableBreakEven=false', 'InpEnableTrailing=false', 'InpEnablePartialClose=false', 'InpExitOnCHoCH=false', 'InpExitOnRegimeChange=false'], 'custo_zero': [],
     'M15': ['InpEntryTimeframe=15', 'InpRefineTimeframe=5', 'InpConfirmTimeframe=16385', 'InpTrendTimeframe=16388'], 'M1': []}
if a[0] == 'lista': [print(x, p, v) for v in V for p in PER for x in SD]
elif a[0] == 'roda':
    x, p, v = a[1:]; n = f'{P}/{x}_{p}_{v}'; z = v == 'custo_zero'
    if not os.path.exists(n + '.ok'):
        pr = f"Presets/Estudo/{'XAU' if x == 'XAU' else 'BTC'}_Scalping_{'M1' if v == 'M1' else 'M5'}.set"
        r = subprocess.run([os.environ['SIM'] + '/sim', os.environ['SIM'] + '/ea.so', 'conta', n + '_d', '100000', 'dens=' + DN, 'from=' + PER[p][0], 'to=' + PER[p][1], 'swap=' + ('0' if z else '0.02'), 'slip=' + ('0' if z else '0.0001'), 'real=' + ('0' if z else '1'),
                            f'extrato={n}.csv', f'InpPresetId={x}_TESTE'] + BASE + V[v] + [f'{x}USDm:{B}/exr/{x}USDm_{p}.csv:{pr}:' + ('0.0000001' if z else SD[x])], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT)
        t = open(n + '.txt').read()
        if r.returncode == 0 and 'RESULT' in t: open(n + '.ok', 'w').close()
        else: print('FALHOU', n, r.returncode, t[-300:])
else:
    pd.set_option('display.width', 230); at = list(SD); rg = np.random.default_rng(1)
    def le(x, p, v):
        c = pd.concat([pd.read_csv(f, sep=';') for f in glob.glob(f'{P}/{x}_{p}_{v}_d/Common/SSG/tester/*cestas.csv')]); c['t'] = pd.to_datetime(c.abertura); c['R'] = c.resultado_R; c['ativo'] = x; return c
    def sem(c, p): w = ((c.t - pd.Timestamp(PER[p][0].replace('.', '-'))).dt.days // 7).values; n = (pd.Timestamp(PER[p][1].replace('.', '-')) - pd.Timestamp(PER[p][0].replace('.', '-'))).days // 7 + 1; return np.bincount(w, c.R, n), np.bincount(w, minlength=n), n
    D = {(p, v): pd.concat([le(x, p, v) for x in at]) for p in PER for v in V if all(os.path.exists(f'{P}/{x}_{p}_{v}.ok') for x in at)}; L = []
    for (p, v), c in D.items():
        for x in ['todos'] + at:
            k = c if x == 'todos' else c[c.ativo == x]; b = D[p, 'base']; b = b if x == 'todos' else b[b.ativo == x]; s, m, n = sem(k, p); s0, m0, _ = sem(b, p); ix = rg.integers(0, n, (4000, n)); r = s[ix].sum(1) / m[ix].sum(1); d = r - s0[ix].sum(1) / m0[ix].sum(1); q = np.percentile
            L.append((p, v, x, len(k), len(k) / (n * 7), k.R.mean(), *q(r, [2.5, 97.5]), k.R.mean() - b.R.mean(), *q(d, [2.5, 97.5]), (k.R > 0).mean()))
    T = pd.DataFrame(L, columns='periodo variante ativo n por_dia R lo hi dif dlo dhi acerto'.split()); T.round(4).to_csv('../colaboracao/resultados/T024_pedido_original' + ('' if DN == '1' else '_dens' + DN) + '.csv', index=False)
    for p in PER: print('\n' + {'m': '2023-nov/26', 'v': '2018-22'}[p]); print(T[(T.periodo == p) & (T.ativo == 'todos')].drop(columns=['periodo', 'ativo']).round(3).to_string(index=False)); print(T[(T.periodo == p) & (T.ativo != 'todos')].pivot(index='variante', columns='ativo', values=['R', 'lo', 'hi', 'n']).round(3).to_string())
    print('\nPor estrategia, base e custo zero'); print(pd.concat({k: D[k].groupby('estrategia').R.agg(['size', 'mean', 'sem']) for k in D if k[1] in ('base', 'custo_zero', 'sem_gestao', 'M15')}).round(3).to_string())
    print('\nA nota de 0 a 100 preve o resultado? (variante nota_0)')
    for p in PER:
        if (p, 'nota_0') in D: c = D[p, 'nota_0']; print(p, 'correlacao de postos nota x R: %.3f (n %d)' % (c.score.rank().corr(c.R.rank()), len(c))); print(c.groupby(pd.cut(c.score, [0, 40, 50, 60, 70, 80, 90, 101], right=False)).R.agg(['size', 'mean', 'sem']).round(3).T.to_string())
    print('\nMotivos de saida na base'); print(pd.concat({k: D[k].groupby('motivo_saida').R.agg(['size', 'mean']) for k in D if k[1] == 'base'}).round(3).to_string())
