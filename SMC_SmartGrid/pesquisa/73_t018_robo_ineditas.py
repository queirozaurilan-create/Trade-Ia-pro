#!/usr/bin/env python3
"""T018: o proprio EA (simulador de tests/) com os presets do ETH nas oito moedas da T016. Registro em colaboracao/tarefas/T018_robo_em_moedas_ineditas.md.
Uso, dentro de SMC_SmartGrid, depois de 71 baixa: B=<pasta> SIM=<pasta com sim e ea.so> python pesquisa/73_t018_robo_ineditas.py [prepara|roda MOEDA PRESET|resultado]"""
import sys, os, re, glob, subprocess, numpy as np, pandas as pd
B = os.environ['B']; P = B + '/t18'; M = ('BNB', 'XRP', 'LTC', 'ADA', 'SOL', 'DOGE', 'LINK', 'BCH'); PR = ('ETH_Impulso_H1_R025', 'ETH_Pontuacao_H4_R025'); os.makedirs(P, exist_ok=True); a = sys.argv[1:]
if a[0] == 'prepara':
    for c in M:
        x = np.vstack([np.load(f) for f in sorted(glob.glob(f'{B}/bin/{c}_202[3-6]-*.npy'))]); k = 2000 / np.median(x[:, 4]); x[:, 1:5] *= k
        pd.DataFrame(dict(t=x[:, 0].astype(np.int64), o=x[:, 1].round(5), h=x[:, 2].round(5), l=x[:, 3].round(5), c=x[:, 4].round(5), v=np.maximum(x[:, 5], 1).astype(int))).to_csv(f'{P}/{c}.csv', header=False, index=False); print(c, len(x), f'fator {k:.4g}', f'escala {x[:,4].min():.0f} a {x[:,4].max():.0f}')
elif a[0] == 'roda':
    c, p = a[1:]; n = f'{P}/{c}_{p}'; L = os.environ['SIM']
    subprocess.run([L + '/sim', L + '/ea.so', 'conta', n + '_d', '100000', 'from=2023.03.10', 'to=2026.12.01', 'swap=0.02', 'slip=0.0001', 'real=0', f'extrato={n}.csv', 'InpEnableNewsFilter=false', 'InpMaximumLot=100000', 'InpMaxTotalLots=100000', f'ETHUSDm:{P}/{c}.csv:Presets/Risco_025/{p}.set:0.045'], stdout=open(n + '.txt', 'w'), stderr=subprocess.STDOUT, check=True)
else:
    for p in PR:
        L = []; print('\n' + p)
        for c in M:
            r = pd.read_csv(f'{P}/{c}_{p}.csv'); r['t'] = [int(x.timestamp()) for x in pd.to_datetime(r.entrada, format='%Y.%m.%d %H:%M').dt.tz_localize('UTC')]; r = r.sort_values('saida', kind='stable'); saldo = 100000 + r.liquido.cumsum().shift(fill_value=0); r['R'] = r.liquido / (.0025 * saldo); r['moeda'] = c; L.append(r); t = open(f'{P}/{c}_{p}.txt').read()
            print(f"  {c:5} n {len(r):4}  R {r.R.mean():+.3f}  PF {r.liquido[r.liquido>0].sum()/-r.liquido[r.liquido<0].sum():.2f}  | {re.search('RESULT.*?violacoes', t).group(0)[7:-10]} | {re.search(r'expR=(\S+)', t).group(0)} {t.split('| OK')[-1].strip()[:150]}")
        y = pd.concat(L); w = y.groupby((y.t // 86400 + 3) // 7).R.agg(['sum', 'size']).values; q = np.random.default_rng(1).integers(0, len(w), (6000, len(w))); m = w[q].sum(1); m = m[:, 0] / m[:, 1]; pos = int((y.groupby('moeda').R.mean() > 0).sum()); a = pd.to_datetime(y.t, unit='s').dt.year
        k = [bool(y.R.mean() > .05), bool(np.quantile(m, .025) > 0), pos >= 6]; print(f"  JUNTAS n {len(y)}  R {y.R.mean():+.3f}  95% {np.quantile(m,.025):+.3f} a {np.quantile(m,.975):+.3f}  moedas positivas {pos}/8  por ano {y.groupby(a).R.mean().round(3).to_dict()}  criterio {k} {'PASSOU' if all(k) else 'NAO PASSOU'}")
