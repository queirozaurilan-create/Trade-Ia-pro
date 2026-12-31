#!/usr/bin/env python3
# Gera o robo com o preset BTC_Fogo_GRID ja embutido (nao precisa carregar .set). Rodar depois de gerar_presets.py.
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
PRE, NOME = 'BTC_Fogo_GRID', 'SMC_SmartGrid_BTC_GRID_PRONTO'
inc = R / 'MQL5/Include/SMC_SmartGrid'
rd = lambda p: p.read_bytes().decode('utf-8-sig').replace('\r\n', '\n')
wr = lambda p, t: p.write_bytes(b'\xef\xbb\xbf' + t.replace('\n', '\r\n').encode('utf-8'))
cfg = dict(l.split('=', 1) for l in (R / f'Presets/DayTrade_Demo/{PRE}.set').read_text('ascii').splitlines() if l and l[0] != ';')
TF = {'PERIOD_CURRENT': 0, 'PERIOD_M1': 1, 'PERIOD_M2': 2, 'PERIOD_M3': 3, 'PERIOD_M4': 4, 'PERIOD_M5': 5, 'PERIOD_M6': 6, 'PERIOD_M10': 10, 'PERIOD_M12': 12, 'PERIOD_M15': 15,
      'PERIOD_M20': 20, 'PERIOD_M30': 30, 'PERIOD_H1': 16385, 'PERIOD_H4': 16388, 'PERIOD_D1': 16408}
EN = {'ENUM_TIMEFRAMES': TF}
for m in re.finditer(r'enum (ENUM_SSG_\w+)\s*\{(.*?)\};', rd(inc / 'Defines.mqh'), re.S):
    n = -1
    for l in m[2].splitlines():
        k = re.match(r'\s*(\w+)\s*(?:=\s*(\d+))?\s*,?\s*(?://.*)?$', l)
        if k: n = int(k[2]) if k[2] else n + 1; EN.setdefault(m[1], {})[k[1]] = n
usados = set()
def troca(m):
    a, t, sp, n, eq, v, resto = m.groups()
    if n not in cfg: return m[0]
    usados.add(n); q = cfg[n]
    if t == 'string': novo = f'"{q}"'
    elif t in EN: novo = {x: k for k, x in EN[t].items()}[int(q)]
    elif t == 'double': novo = v if float(v) == float(q) else (q if '.' in q else q + '.0')
    else: novo = v if v == q else q
    return a + t + sp + n + eq + novo + resto
src = rd(inc / 'Inputs.mqh')
out = re.sub(r'^(input\s+)(\w+)(\s+)(\w+)(\s*=\s*)(.+?)(;.*)$', troca, src, flags=re.M)
assert usados == set(cfg), set(cfg) ^ usados
out = out.replace('//| Inputs.mqh - parametros', f'//| GERADO por tools/gerar_pronto.py: nao editar. {PRE} embutido\n//| Inputs.mqh - parametros', 1)
wr(inc / 'Inputs_BTC_GRID.mqh', out)
ea = rd(R / 'MQL5/Experts/SMC_SmartGrid/SMC_SmartGrid_Sniper.mq5')
a = '#include <SMC_SmartGrid/Visuals.mqh>'; assert ea.count(a) == 1
ea = ea.replace(a, '#include <SMC_SmartGrid/Inputs_BTC_GRID.mqh>   // tem o mesmo guarda do Inputs.mqh: so este vale\n' + a)
ea = ea.replace('//| SMC_SmartGrid_Sniper.mq5    ', f'//| GERADO por tools/gerar_pronto.py: nao editar\n//| {NOME}.mq5', 1)
wr(R / f'MQL5/Experts/SMC_SmartGrid/{NOME}.mq5', ea)
print(len(usados), 'parametros embutidos')
