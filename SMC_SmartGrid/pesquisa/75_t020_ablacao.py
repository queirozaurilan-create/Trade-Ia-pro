#!/usr/bin/env python3
"""T020a: ablacao do proprio EA no simulador de tests/. Registro em colaboracao/tarefas/T019_T020_custos_ablacao_pos_sinal.md.
Uso, dentro de SMC_SmartGrid: B=<pasta com exr/> SIM=<pasta com sim e ea.so> python pesquisa/75_t020_ablacao.py [lista | roda ATIVO PRESET PERIODO VARIANTE | resultado]"""
import sys, os, re, subprocess, numpy as np, pandas as pd
B = os.environ['B']; P = B + '/t20'; os.makedirs(P, exist_ok=True); SM = [f'InpEnable{x}=false' for x in ('BOS', 'CHoCH', 'FVG', 'OrderBlocks', 'LiquiditySweep', 'PremiumDiscount')]; SP = ['InpMaxSpreadATR=0', 'InpMaxSpreadStop=0', 'InpMaxCostPercent=1000']; LI = ['InpMaxTradesPerDay=1000', 'InpMaxTradesPerSession=1000']
V = {'Impulso_H1': dict(base=[], sem_filtro_H4=['InpImpulseH4Filter=false'], corpo_0_6=['InpImpulseBodyATR=0.6'], corpo_1_8=['InpImpulseBodyATR=1.8'], trailing_2=['InpImpulseTrailATR=2'], trailing_5=['InpImpulseTrailATR=5'], sem_filtro_spread=SP, sem_filtro_sessao=['InpEnableSessionFilter=false'], sem_limite_dia=LI, sem_SMC=SM),
     'Pontuacao_H4': dict(base=[], nota_9=['InpScoreForce=9'], nota_6=['InpScoreForce=6'], sem_reentrada=['InpScoreReentry=false'], alvo_1=['InpScoreTargetTP2=false'], sem_filtro_spread=SP, sem_limite_dia=LI, sem_SMC=SM)}
PER = {'m': ('2023.03.10', '2026.12.01'), 'v': ('2018.03.10', '2023.01.01')}; SD = {'BTC': '0.012', 'ETH': '0.045'}; a = sys.argv[1:]
if a[0] == 'lista': [print(at, e, p, v) for e in V for v in V[e] for at in SD for p in PER]
elif a[0] == 'roda':
    at, e, p, v = a[1:]; n = f'{P}/{at}_{e}_{p}_{v}'
    if not os.path.exists(n + '.ok'):
        r = subprocess.run([os.environ['SIM'] + '/sim', os.environ['SIM'] + '/ea.so', 'conta', n + '_d', '100000', 'from=' + PER[p][0], 'to=' + PER[p][1], 'swap=0.02', 'slip=0.0001', 'real=1', f'extrato={n}.csv', 'InpEnableNewsFilter=false', 'InpMaximumLot=100000', 'InpMaxTotalLots=100000', 'InpMaxDrawdownPercent=90'] + V[e][v] + [f'{at}USDm:{B}/exr/{at}USDm_{p}.csv:Presets/Risco_025/{at}_{e}_R025.set:{SD[at]}'], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT)
        t = open(n + '.txt').read()
        if r.returncode == 0 and 'RESULT' in t: open(n + '.ok', 'w').close()
        else: print('FALHOU', n, r.returncode, t[-200:])
else:
    def le(at, e, p, v):
        r = pd.read_csv(f'{P}/{at}_{e}_{p}_{v}.csv'); r['t'] = pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M'); r = r.sort_values('saida', kind='stable'); r['R'] = r.liquido / (.0025 * (100000 + r.liquido.cumsum().shift(fill_value=0))); r['w'] = (r.t - pd.Timestamp('2018-01-01')).dt.days // 7; return r
    L = []; rg = np.random.default_rng(1)
    for e in V:
        for v in V[e]:
            for p in PER:
                X = {(at, k): le(at, e, p, k) for at in SD for k in ('base', v)}; sem = range((pd.Timestamp(PER[p][0].replace('.', '-')) - pd.Timestamp('2018-01-01')).days // 7, (pd.Timestamp(PER[p][1].replace('.', '-')) - pd.Timestamp('2018-01-01')).days // 7 + 1); s = {k: sum(X[at, k].groupby('w').R.sum().reindex(sem, fill_value=0) for at in SD).values for k in ('base', v)}; d = s[v] - s['base']; q = d[rg.integers(0, len(d), (4000, len(d)))].mean(1) * 52; y = pd.concat([X[at, v] for at in SD]); L.append(dict(estrategia=e, variante=v, p=p, n=len(y), R=y.R.mean(), PF=y.liquido[y.liquido > 0].sum() / -y.liquido[y.liquido < 0].sum(), R_ano=52 * s[v].mean(), dif_R_ano=52 * d.mean(), ic0=np.quantile(q, .025), ic1=np.quantile(q, .975)))
    T = pd.DataFrame(L); W = T.set_index(['estrategia', 'variante', 'p']).unstack('p'); m, v = (T[T.p == k].set_index(['estrategia', 'variante']) for k in 'mv'); le_ = [('sem efeito medido' if not (m.ic0[i] > 0 or m.ic1[i] < 0) or np.sign(m.dif_R_ano[i]) != np.sign(v.dif_R_ano[i]) else 'mudanca melhora' if m.dif_R_ano[i] > 0 else 'mudanca piora') if abs(m.dif_R_ano[i]) + abs(v.dif_R_ano[i]) > 1e-9 else ('-' if i[1] == 'base' else 'IDENTICA: a peca nao atua') for i in m.index]
    pd.set_option('display.width', 250); print('BTC e ETH juntos, R por ano somando os dois ativos')
    for nm, z in (('2023-nov/26', m), ('2018-22', v)): print('\n' + nm + '\n' + z.drop(columns='p').assign(leitura=le_).round(3).to_string())
    T.round(4).to_csv('../colaboracao/resultados/T020_ablacao.csv', index=False)
