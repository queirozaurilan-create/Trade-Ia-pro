#!/usr/bin/env python3
"""Gera Presets/*.set, docs/PARAMETROS.md e docs/CODIGOS_DE_BLOQUEIO.md a partir do codigo-fonte."""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
INC = R / 'MQL5/Include/SMC_SmartGrid'
src = (INC / 'Inputs.mqh').read_text('utf-8-sig')
dfn = (INC / 'Defines.mqh').read_text('utf-8-sig')
TF = dict(PERIOD_M1=1, PERIOD_M5=5, PERIOD_M15=15, PERIOD_M30=30, PERIOD_H1=16385, PERIOD_H4=16388, PERIOD_D1=16408)
ENUM, LABEL = {}, {}
for m in re.finditer(r'enum (ENUM_SSG_\w+)\s*\{(.*?)\};', dfn, re.S):
    n = -1
    for l in m[2].splitlines():
        k = re.match(r'\s*(\w+)\s*(?:=\s*(\d+))?\s*,?\s*(?://\s*(.*))?$', l)
        if not k: continue
        n = int(k[2]) if k[2] else n + 1
        ENUM[k[1]] = n
        LABEL.setdefault(m[1], []).append((n, (k[3] or k[1]).strip()))
inputs, group = [], ''
for l in src.splitlines():
    g = re.match(r'input group "(.*)"', l)
    if g: group = g[1]; continue
    m = re.match(r"input\s+(\w+)\s+(\w+)\s*=\s*(.+?);\s*//\s*(.*)$", l)
    if m: inputs.append((group, m[1], m[2], m[3].strip(), m[4].strip()))
NAMES = {i[2] for i in inputs}
def val(t, v):
    if v in TF: return str(TF[v])
    if v in ENUM: return str(ENUM[v])
    return v.strip('"')
SKIP = {'color'}  # aparencia fica a gosto do usuario

# --- diferencas estruturais entre os ativos (iguais em todos os presets do ativo)
BTC = dict(InpMinStopATR=1.2, InpMaxStopATR=4.5, InpStopBufferATR=0.25, InpGridATRMultiplier=0.90, InpGridDistanceMultiplier=1.35,
           InpGridFixedDistance=30000, InpGridMinSpreadMult=8, InpGridMaxStopATR=4.5, InpEqualLevelATR=0.15, InpMinimumFVGSizeATR=0.25,
           InpOBImpulseATR=1.4, InpMaxSpreadATR=0.25, InpMaxSpreadStop=0.12, InpSlippageATR=0.03, InpMaxCostPercent=15,
           InpHighVolRatio=2.0, InpBreakEvenExtraATR=0.10, InpTrailingATRMultiplier=2.2, InpLowLiquidityVolume=0.35,
           InpEnableWeekendTrading='true', InpCloseBeforeWeekend='false', InpUsePsychLevels='true', InpNewsMinutesBefore=30, InpNewsMinutesAfter=30)
XAU = dict(InpMinStopATR=1.0, InpMaxStopATR=4.0, InpStopBufferATR=0.20, InpGridATRMultiplier=0.75, InpGridDistanceMultiplier=1.25,
           InpGridFixedDistance=4000, InpGridMinSpreadMult=6, InpGridMaxStopATR=4.0, InpEqualLevelATR=0.10, InpMinimumFVGSizeATR=0.20,
           InpOBImpulseATR=1.2, InpMaxSpreadATR=0.20, InpMaxSpreadStop=0.10, InpSlippageATR=0.02, InpMaxCostPercent=12,
           InpHighVolRatio=1.8, InpBreakEvenExtraATR=0.05, InpTrailingATRMultiplier=2.0, InpSessionAsia='false', InpSessionLondon='true',
           InpSessionNewYork='true', InpCloseBeforeWeekend='true', InpEnableWeekendTrading='false', InpNewsMinutesBefore=30,
           InpNewsMinutesAfter=45, InpRolloverBefore=15, InpRolloverAfter=60)
def custom(score, rt, rb, ro, day, wk, dd, lv, td, ts, cd):
    return dict(InpTradingProfile=0, InpMinimumEntryScore=score, InpRiskPercent=rt, InpBasketRiskPercent=rb, InpMaxOpenRiskPercent=ro,
                InpMaxDailyLossPercent=day, InpMaxWeeklyLossPercent=wk, InpMaxDrawdownPercent=dd, InpMaxGridPositions=lv,
                InpMaxTradesPerDay=td, InpMaxTradesPerSession=ts, InpCooldownMinutes=cd)
LIGA = dict(InpEnableScalping='true', InpEnableTrendFollowing='true', InpEnableSmartGrid='true', InpEnableReversal='true', InpEnableImpulse='false', InpEnableScore='false')
ONLY = lambda **k: {**dict(InpEnableImpulse='false', InpEnableScalping='false', InpEnableTrendFollowing='false', InpEnableSmartGrid='false', InpEnableBreakout='false', InpEnableReversal='false'), **k}
# Timeframes maiores: nos testes com historico real, quanto menor o timeframe, maior a perda por custos (docs/TESTES.md)
H1 = dict(InpEntryTimeframe=16385, InpRefineTimeframe=15, InpConfirmTimeframe=16388, InpTrendTimeframe=16388, InpMacroTimeframe=16408, InpGridATRTimeframe=16388,
          InpTimeStopScalping=2880, InpTimeStopIntraday=5760, InpTimeStopTrend=20160, InpGridMaximumDuration=10080)
M30 = dict(InpEntryTimeframe=30, InpRefineTimeframe=5, InpConfirmTimeframe=16388, InpTrendTimeframe=16388, InpMacroTimeframe=16408, InpGridATRTimeframe=16385,
           InpTimeStopScalping=1440, InpTimeStopIntraday=2880, InpTimeStopTrend=10080, InpGridMaximumDuration=5760)
M5 = dict(InpEntryTimeframe=5, InpRefineTimeframe=1, InpConfirmTimeframe=15, InpTrendTimeframe=16385, InpMacroTimeframe=16388)
M15 = dict(InpEntryTimeframe=15, InpRefineTimeframe=5, InpConfirmTimeframe=16385, InpTrendTimeframe=16388, InpMacroTimeframe=16408, InpGridATRTimeframe=16385,
           InpTimeStopScalping=720, InpTimeStopIntraday=1440, InpTimeStopTrend=4320, InpGridMaximumDuration=2880)
P = {}
P['Conservative'] = (dict(H1, **LIGA, InpTradingProfile=1, InpUseMacroFilter='true', InpMinRiskReward=1.5, InpMaxConsecutiveLosses=3, InpEnableBreakout='false'),
                     dict(InpBTCActiveSessions='true', InpEnableWeekendTrading='false'), dict(InpOnlyOverlap='false'))
P['Moderate'] = (dict(M30, **LIGA, InpTradingProfile=2, InpEnableBreakout='false'), {}, {})
P['Aggressive'] = (dict(M15, **LIGA, InpTradingProfile=3, InpEnableBreakout='false', InpMaxConsecutiveLosses=5, InpLossPauseMinutes=180), {}, dict(InpSessionAsia='true'))
P['Scalping_M1'] = ({**custom(75, .25, .5, 1, 1.5, 3, 6, 2, 16, 8, 5), **ONLY(InpEnableScalping='true', InpEnableReversal='true'), 'InpEntryTimeframe': 1, 'InpRefineTimeframe': 1,
                     'InpUseRefinement': 'false', 'InpConfirmTimeframe': 5, 'InpTrendTimeframe': 15, 'InpMacroTimeframe': 16385, 'InpGridATRTimeframe': 5,
                     'InpRiskRewardRatio': 1.8, 'InpTimeStopScalping': 45, 'InpTimeStopIntraday': 90, 'InpTrailingStartR': 1.0, 'InpBreakEvenTrigger': 0.8, 'InpEnablePyramid': 'false'},
                    dict(InpBTCActiveSessions='true', InpMinStopATR=2.0, InpMaxStopATR=6.0), dict(InpMinStopATR=1.6, InpMaxStopATR=5.0))
P['Scalping_M5'] = ({**M5, **custom(70, .5, .5, 1.5, 2, 4, 8, 2, 12, 6, 10), **ONLY(InpEnableScalping='true', InpEnableReversal='true'), 'InpRiskRewardRatio': 1.8, 'InpEnablePyramid': 'false'},
                    dict(InpTimeStopScalping=180, InpBTCActiveSessions='true'), dict(InpTimeStopScalping=120))
P['SmartGrid'] = ({**H1, **custom(70, .5, 1, 1.5, 2, 4, 8, 3, 8, 4, 15), **ONLY(InpEnableSmartGrid='true'), 'InpStrategyMode': 3, 'InpGridTargetMode': 0, 'InpGridBasketTargetR': 1.2},
                  dict(InpGridMode=5), dict(InpGridMode=5, InpGridLotMode=1, InpGridLotDecay=0.8))
P['TrendFollowing'] = ({**H1, **custom(70, .5, 1, 1.5, 2, 4, 8, 1, 6, 3, 30), **ONLY(InpEnableTrendFollowing='true'), 'InpStrategyMode': 2, 'InpUseMacroFilter': 'true', 'InpRiskRewardRatio': 3.0,
                        'InpPartialCloseR': 1.2, 'InpPartial2R': 2.0, 'InpTrailingStartR': 1.5},
                       dict(InpTrailingMode=0, InpTrailingATRMultiplier=2.8, InpMaxPyramidPositions=3),
                       dict(InpTrailingMode=2, InpMaxPyramidPositions=2))
# Unica regra que passou nos dados intocados (docs/PARECER_RESPOSTA.md). O teto de drawdown e 15% porque 10% e normal neste estilo.
P['Impulso_H4'] = ({**custom(70, .5, .5, 1.5, 2, 4, 15, 1, 6, 3, 0), **ONLY(InpEnableImpulse='true'), 'InpStrategyMode': 6, 'InpEntryTimeframe': 16388, 'InpRefineTimeframe': 15, 'InpConfirmTimeframe': 16388,
                    'InpTrendTimeframe': 16388, 'InpMacroTimeframe': 16408, 'InpLossCooldownMinutes': 0, 'InpMaxConsecutiveLosses': 0, 'InpEnablePyramid': 'false',
                    'InpShowStructure': 'false', 'InpShowSweeps': 'false', 'InpShowSupportRes': 'false'}, dict(InpLowLiquidityVolume=0), None)  # desenhos SMC nao sao usados pela regra; as zonas limpas ficam so como referencia visual
_h4 = {k: v for k, v in P['Impulso_H4'][0].items() if k != 'InpEnableImpulse'}
P['Pontuacao_H4'] = ({**_h4, **ONLY(InpEnableScore='true'), 'InpStrategyMode': 7, 'InpEnableSessionFilter': 'false'}, dict(InpLowLiquidityVolume=0), dict(InpCloseBeforeWeekend='false'))
P['Pontuacao_Original_H4'] = ({**P['Pontuacao_H4'][0], 'InpScoreForce': 6, 'InpScoreReentry': 'false'}, P['Pontuacao_H4'][1], P['Pontuacao_H4'][2])
_m15 = dict(InpEntryTimeframe=15, InpRefineTimeframe=5, InpConfirmTimeframe=16385, InpTrendTimeframe=16388, InpMacroTimeframe=16408, InpGridATRTimeframe=16385,
            InpMagicNumber=260300, InpScoreEntry=1, InpScoreMaxSpreadATR=0.10, InpMaxSpreadStop=0.25, InpMaxCostPercent=40)
P['Recuo_M15'] = ({**P['Pontuacao_H4'][0], **_m15}, P['Pontuacao_H4'][1], P['Pontuacao_H4'][2])
P['Impulso_H1'] = ({**P['Impulso_H4'][0], 'InpEntryTimeframe': 16385, 'InpConfirmTimeframe': 16385, 'InpImpulseH4Filter': 'true', 'InpMagicNumber': 260200}, P['Impulso_H4'][1], None)
P['DayTrade_M5'] = ({**P['Impulso_H1'][0], 'InpEntryTimeframe': 5, 'InpRefineTimeframe': 1, 'InpEnableImpulse': 'false', 'InpImpulseH4Filter': 'false', 'InpEnableDay': 'true', 'InpStrategyMode': 8, 'InpMagicNumber': 260400, 'InpRiskPercent': 0.25, 'InpBasketRiskPercent': 0.25}, P['Impulso_H4'][1], None)
# --- V1.60: day trade operacional para DEMO. Todos os motores SMC, Fibonacci 61,8% e rompimento; H1 so da o contexto.
# Nenhum destes motores mostrou lucro comprovado (docs/V160_RESULTADO.md): e para observar em demo.
_dt = {**M5, **custom(70, 1, 1, 2, 3, 5, 10, 3, 0, 0, 0), **ONLY(InpEnableScalping='true', InpEnableTrendFollowing='true', InpEnableBreakout='true', InpEnableReversal='true'), 'InpEnableFib': 'true',
       'InpConfirmTimeframe': 15, 'InpTrendTimeframe': 16385, 'InpMacroTimeframe': 16385, 'InpEnableSessionFilter': 'false', 'InpLossCooldownMinutes': 5, 'InpGridCooldownMinutes': 0, 'InpTimeStopTrend': 720,
       'InpDailyProfitStart': 2, 'InpDailyProfitGiveback': 40, 'InpEnablePyramid': 'false', 'InpGridLotMode': 0, 'InpVisualMode': 1}
_btc, _xau = dict(InpLowLiquidityVolume=0, InpBTCActiveSessions='false'), dict(InpSessionAsia='true')
P['DayTrade_GRID_OFF'] = ({**_dt, 'InpGridMode': 0, 'InpMagicNumber': 260500}, _btc, _xau)
P['DayTrade_GRID_ON'] = ({**_dt, 'InpGridMode': 2, 'InpEnableSmartGrid': 'true', 'InpGridAllEngines': 'true', 'InpMagicNumber': 260520}, _btc, _xau)
P['Rapido_M1'] = ({**_dt, 'InpGridMode': 0, 'InpEntryTimeframe': 1, 'InpUseRefinement': 'false', 'InpMagicNumber': 260540, 'InpTimeStopScalping': 60, 'InpTimeStopIntraday': 120, 'InpTimeStopTrend': 240},
                  {**_btc, 'InpMinStopATR': 2.0, 'InpMaxStopATR': 6.0}, {**_xau, 'InpMinStopATR': 1.6, 'InpMaxStopATR': 5.0})
# --- V1.70: regra do video, sozinha. Os limites de custo do robo ficam iguais aos da regra (spread ate 15% do stop)
P['Regra_Video'] = ({**_dt, **ONLY(InpEnableVideo='true'), 'InpEnableFib': 'false', 'InpStrategyMode': 10, 'InpGridMode': 0, 'InpMagicNumber': 260560, 'InpEntryTimeframe': 1, 'InpUseRefinement': 'false', 'InpConfirmTimeframe': 5,
                     'InpTrendTimeframe': 15, 'InpMaxSpreadATR': 0, 'InpMaxSpreadStop': 0.15, 'InpMaxCostPercent': 20}, _btc, _xau)
# --- V1.74: teste de fogo pedido pelo dono, para DEMO de US$ 30. 10% por operacao porque o lote minimo nao cabe em 1%
_fogo = {'InpRiskPercent': 10, 'InpBasketRiskPercent': 10, 'InpMaxOpenRiskPercent': 20, 'InpMaxDailyLossPercent': 50, 'InpMaxWeeklyLossPercent': 50, 'InpMaxDrawdownPercent': 50,
         'InpMaxMarginUsagePercent': 90, 'InpMinimumMarginLevel': 100, 'InpMaxSymbolExposure': 400, 'InpMaxAccountExposure': 400}
P['Fogo_30'] = ({**P['DayTrade_GRID_OFF'][0], **_fogo, 'InpMagicNumber': 260570}, _btc, None)
P['Fogo_Video_30'] = ({**P['Regra_Video'][0], **_fogo, 'InpMagicNumber': 260580}, _btc, None)
# grid ligado na demo, pedido pelo dono: banca de US$ 300 ou mais (com US$ 30 so cabe uma posicao). Limites em % proporcionais a 3% por operacao
P['Fogo_GRID'] = ({**P['DayTrade_GRID_ON'][0], 'InpRiskPercent': 3, 'InpBasketRiskPercent': 3, 'InpMaxOpenRiskPercent': 6, 'InpMaxDailyLossPercent': 15, 'InpMaxWeeklyLossPercent': 25, 'InpMaxDrawdownPercent': 50,
                    'InpRefineMaxRunATR': 1.2, 'InpProfitLockScope': 1, 'InpMinimumEntryScore': 60, 'InpMaxGridPositions': 6, 'InpMaxPositions': 100, 'InpMaxMarginUsagePercent': 90, 'InpMinimumMarginLevel': 100, 'InpMaxSymbolExposure': 400,
                    'InpMaxAccountExposure': 400, 'InpMagicNumber': 260590}, _btc, None)
V160 = ('Fogo_GRID', 'Fogo_30', 'Fogo_Video_30', 'DayTrade_GRID_OFF', 'DayTrade_GRID_ON', 'Rapido_M1', 'Regra_Video')
TABELA = []
RAIZ = ('Impulso_H4', 'Pontuacao_H4', 'Impulso_H1', 'DayTrade_M5')
NOTA = {**{k: 'EXPERIMENTAL, somente DEMO. Nenhum motor deste preset tem lucro comprovado (docs/V160_RESULTADO.md).' for k in V160}, 'Fogo_GRID': 'EXPERIMENTAL, TESTE DE FOGO COM GRID, somente DEMO de US$ 300 ou mais. Risco de 3% por cesta. Perdeu na maioria dos periodos simulados (docs/V174_RESULTADO.md).', 'Fogo_30': 'EXPERIMENTAL, TESTE DE FOGO, somente DEMO de US$ 30. Risco de 10% por operacao: pode perder metade do saldo em poucas semanas (docs/V174_RESULTADO.md).', 'Fogo_Video_30': 'EXPERIMENTAL, TESTE DE FOGO, somente DEMO de US$ 30. Risco de 10% por operacao: pode perder metade do saldo em poucas semanas (docs/V174_RESULTADO.md).', 'Regra_Video': 'EXPERIMENTAL, somente DEMO. A regra do video nunca foi medida em preco real (docs/V174_RESULTADO.md).', 'DayTrade_M5': 'EXPERIMENTAL, somente demo e somente BTC. Nao passou no criterio de aprovacao; esta em observacao (docs/V140_RESULTADO.md).', 'Impulso_H1': 'EXPERIMENTAL, somente demo. Rode em um segundo grafico do mesmo ativo, junto com Pontuacao_H4 (docs/V130_RESULTADO.md).', 'Impulso_H4': 'Regra validada em BTC H4; vantagem pequena e irregular. Comece em demo.', 'Pontuacao_H4': 'EXPERIMENTAL, somente demo: positiva em BTC, ETH e ouro no H4, negativa em 5 outros ativos (docs/PONTUACAO_RESULTADO.md).'}
(R / 'Presets/DayTrade_Demo').mkdir(exist_ok=True)
for a, base in (('BTC', BTC), ('ETH', BTC), ('XAU', XAU)):
    for n, (common, b, x) in P.items():
        if (x if a == 'XAU' else b) is None or (a == 'ETH' and not n.startswith(('Pontuacao', 'Recuo', 'Impulso_H1'))): continue
        nota = NOTA.get(n, 'PRESET DE ESTUDO: reprovado ou sem vantagem comprovada. Nao use em conta real.')
        o = {'InpVisualMode': 3, **base, **common, **(x if a == 'XAU' else b), 'InpPresetId': f'{a}_{n}'}
        assert set(o) <= NAMES, set(o) - NAMES
        out = [f'; TRADE IA PRO V1.78 - {a}_{n}', f'; {nota}',
               f'; Use somente em {a}USD. Conta real continua bloqueada (InpAllowRealAccount=false).']
        for g, t, k, v, c in inputs:
            if t not in SKIP: out.append(f'{k}={o.get(k, val(t, v))}')
        cfg = dict(l.split('=', 1) for l in out[3:]); TABELA += [f"{a}_{n}{x}|{cfg['InpStrategyMode']}|{cfg['InpEntryTimeframe']}" for x in (['', '_R025'] if n in ('Pontuacao_H4', 'Impulso_H1') else [''])]
        if n in ('Pontuacao_H4', 'Impulso_H1'):      # mesma regra com metade do risco: a soma dos graficos fica abaixo da trava de 15% (docs/V141_CORRECOES.md)
            m = [l.replace('InpRiskPercent=0.5', 'InpRiskPercent=0.25').replace('InpBasketRiskPercent=0.5', 'InpBasketRiskPercent=0.25') for l in out]; m[0] += '_R025'; m = [l + '_R025' if l.startswith('InpPresetId=') else l for l in m]
            assert sum(x != y for x, y in zip(m, out)) == 4; (R / 'Presets/Risco_025').mkdir(exist_ok=True); (R / 'Presets/Risco_025' / f'{a}_{n}_R025.set').write_bytes(('\r\n'.join(m) + '\r\n').encode('ascii'))
        (R / 'Presets' / ('DayTrade_Demo' if n in V160 else '' if n in RAIZ else 'Estudo') / f'{a}_{n}.set').write_bytes(('\r\n'.join(out) + '\r\n').encode('ascii'))
L = ['//+------------------------------------------------------------------+', '//| PresetList.mqh - gerado por tools/gerar_presets.py: nao editar     |', '//| nome | estrategia | tempo operacional                              |', '//+------------------------------------------------------------------+', '#ifndef SSG_PRESETLIST_MQH', '#define SSG_PRESETLIST_MQH', '', 'string PresetTable()', '  {', '   string t=";";'] + [f'   t+="{x};";' for x in sorted(TABELA)] + ['   return t;', '  }', '', '#endif']
(INC / 'PresetList.mqh').write_bytes(b'\xef\xbb\xbf' + ('\r\n'.join(L) + '\r\n').encode('utf-8'))
# --- documentacao de parametros
prof = 'InpMinimumEntryScore InpMaxGridPositions InpRiskPercent InpBasketRiskPercent InpMaxOpenRiskPercent InpMaxDailyLossPercent InpMaxWeeklyLossPercent InpMaxDrawdownPercent InpMaxTradesPerDay InpMaxTradesPerSession InpCooldownMinutes'.split()
d = ['# Parâmetros', '', 'Gerado de `Inputs.mqh` por `tools/gerar_presets.py`. As cores não entram nos presets.', '',
     '> **Perfil manda.** Com `InpTradingProfile` diferente de Personalizado, os parâmetros marcados com † são ignorados e valem os da tabela de perfis:', '',
     '| Perfil | Score | Risco/operação | Risco/cesta | Risco aberto | Perda dia | Perda semana | Drawdown | Níveis | Op./dia | Op./sessão | Cooldown |', '|---|---|---|---|---|---|---|---|---|---|---|---|',
     '| Conservador | 80 | 0,25% | 0,50% | 0,75% | 1,5% | 3% | 5% | 2 | 6 | 3 | 30 min |', '| Moderado | 70 | 0,50% | 1,00% | 1,50% | 2% | 4% | 8% | 3 | 12 | 6 | 10 min |',
     '| Agressivo | 60 | 0,75% | 1,50% | 2,00% | 3% | 5% | 10% | 4 | 24 | 12 | 5 min |', '',
     '"Pontos" é sempre o menor passo do preço da corretora (`_Point`): na Exness, 1 dólar costuma ser 100 pontos no BTCUSD e 1000 no XAUUSD de 3 casas. Prefira os modos em ATR, que dispensam essa conversão.']
g0 = None
for g, t, k, v, c in inputs:
    if g != g0: d += ['', f'## {g}', '', '| Parâmetro | Descrição | Padrão | Opções |', '|---|---|---|---|']; g0 = g
    op = '; '.join(f'{n} = {x}' for n, x in LABEL.get(t, []))
    if t == 'bool': op = 'true / false'
    if t == 'ENUM_TIMEFRAMES': op = 'timeframe do MT5'
    dv = val(t, v); dv = v.replace('PERIOD_', '') if v in TF else (f'{dv}' if v != '""' else 'vazio')
    d.append(f'| `{k}`{"†" if k in prof else ""} | {c.replace("|", "/")} | {dv} | {op} |')
(R / 'docs/PARAMETROS.md').write_text('\n'.join(d) + '\n', 'utf-8')
txt = dict(re.findall(r'case (BLOCK_\w+):\s*return "([^"]+)"', dfn[dfn.index('string BlockToText'):]))
HOW = {'BLOCK_NO_PRESET': 'Aperte F7, clique em Carregar e escolha o preset do ativo. Presets de versões anteriores à V1.45 não servem.', 'BLOCK_REAL_ACCOUNT': 'Só libere `InpAllowRealAccount` depois do teste em demo.', 'BLOCK_TRADE_NOT_ALLOWED': 'Ligue o botão Algo Trading e a permissão do robô (F7).',
 'BLOCK_DATA_UNAVAILABLE': 'Aguarde o download; se persistir, abra os gráficos M1, M5, M15, H1 e H4 do ativo.', 'BLOCK_RECOVERY': 'O arquivo de estado se perdeu com posição aberta: a cesta é gerenciada até fechar, sem novas entradas.',
 'BLOCK_EMERGENCY': 'DESTRAVAR no painel (dois cliques).', 'BLOCK_DRAWDOWN': 'Exige DESTRAVAR. Entenda a causa antes.', 'BLOCK_DAILY_LOSS': 'Libera sozinho na virada do dia do servidor.', 'BLOCK_WEEKLY_LOSS': 'Libera sozinho na virada da semana.',
 'BLOCK_CONSECUTIVE_LOSSES': 'Libera após `InpLossPauseMinutes`.', 'BLOCK_NEWS_UNAVAILABLE': 'Calendário do MT5 fora do ar: verifique a conexão ou mude `InpNewsUnavailablePolicy`.',
 'BLOCK_HIGH_SPREAD': 'Spread acima da fração permitida do ATR ou do stop. Em M1 é comum.', 'BLOCK_COST_TOO_HIGH': 'Spread + comissão + slippage passam de `InpMaxCostPercent` do stop.',
 'BLOCK_MIN_LOT_RISK': 'O lote mínimo arriscaria mais que o permitido. O registro mostra o patrimônio necessário. O robô não aumenta o risco.', 'BLOCK_MIN_LOT': '', 'BLOCK_FOREIGN_POSITION': 'Conta netting com posição que não é do robô: use conta hedging ou outra conta.',
 'BLOCK_ORDER_UNCERTAIN': 'Uma ordem, deste ou de outro gráfico, está sem confirmação da corretora. Ninguém abre nova até conferir. Se o gráfico dela foi fechado, abra-o de novo ou confira as posições e use DESTRAVAR.', 'BLOCK_HOLD': 'Clique em RETOMAR.', 'BLOCK_OUTRANKED': 'Só aparece no diagnóstico: dois motores deram sinal no mesmo candle e o robô usou o outro.', 'BLOCK_GRID_OFF': 'Clique em GRID OFF para ligar, se o preset tiver grid.', 'BLOCK_LOW_SCORE': 'O registro mostra a nota de cada componente.', 'BLOCK_NO_SETUP': 'Situação normal na maior parte do tempo.'}
b = ['# Códigos de bloqueio', '', 'Cada recusa grava um código em `Files/SSG/*_decisoes.csv`; a aba STATS mostra os mais frequentes.', '', '| Código | Significado | O que fazer |', '|---|---|---|']
for k in re.findall(r'^\s*(BLOCK_\w+),?$', dfn, re.M):
    if k in txt: b.append(f'| `{k}` | {txt[k]} | {HOW.get(k, "")} |')
(R / 'docs/CODIGOS_DE_BLOQUEIO.md').write_text('\n'.join(b) + '\n', 'utf-8')
print(len(inputs), 'parametros;', len(b) - 6, 'codigos')
