#!/usr/bin/env python3
"""Analise de robustez das cestas gravadas pelo robo (arquivo *_cestas.csv). So usa a biblioteca padrao do Python 3.

  python analisar.py BTCUSDm_260100_cestas.csv --saldo 10000 --custo-lote 18
  python analisar.py btc.csv xau.csv --saldo 10000 --corte 2025.07.01

--custo-lote  spread + comissao de ida e volta por 1,00 lote (moeda da conta), usado no estresse de custos
--corte       data que separa amostra de desenvolvimento e fora da amostra (padrao: 70% / 30%)
--curva       grava a curva de saldo em CSV (data;saldo;drawdown)
--simulacoes  quantidade de sorteios do Monte Carlo (padrao 2000)
"""
import argparse, csv, datetime as dt, random, sys
from collections import defaultdict

def ler(arqs):
    out = []
    for a in arqs:
        with open(a, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter=';'):
                try:
                    out.append(dict(ab=dt.datetime.strptime(r['abertura'], '%Y.%m.%d %H:%M:%S'), fe=dt.datetime.strptime(r['fechamento'], '%Y.%m.%d %H:%M:%S'),
                        sim=r['simbolo'], est=r['estrategia'], modo=r['modo'], dir=r['direcao'], reg=r['regime'], ses=r['sessao'], pos=int(r['posicoes']), lot=float(r['lotes']),
                        score=float(r['score']), risco=float(r['risco']), liq=float(r['resultado_liquido']), R=float(r['resultado_R']), custos=float(r.get('custos') or 0), mfe=float(r.get('max_flutuante') or 0), mae=float(r.get('min_flutuante') or 0), fim=r['motivo_saida']))
                except (KeyError, ValueError) as e:
                    sys.exit(f'{a}: formato inesperado ({e!r})')
    return sorted(out, key=lambda x: x['fe'])

def resumo(v, saldo):
    if not v: return None
    g = sum(x for x in v if x > 0); p = -sum(x for x in v if x < 0)
    eq = pico = saldo; dd = 0.0; seq = mseq = 0
    for x in v:
        eq += x; pico = max(pico, eq); dd = max(dd, 100 * (pico - eq) / pico if pico > 0 else 100)
        seq = seq + 1 if x < 0 else 0; mseq = max(mseq, seq)
    return dict(n=len(v), ac=100 * sum(x > 0 for x in v) / len(v), pf=g / p if p else float('inf'), liq=g - p, exp=(g - p) / len(v), dd=dd, seq=mseq)

def desempenho(c, saldo, arq=None):
    """Metricas de carteira. Sharpe e Sortino usam retornos diarios do saldo (dias sem fechamento contam como zero), anualizados por 365 dias."""
    L = [x['liq'] for x in c]; g = [x for x in L if x > 0]; p = [x for x in L if x < 0]; eq = pico = saldo; dda = 0.0; sg = sp = mg = mp = 0; dia = defaultdict(float); curva = []
    for x in c:
        eq += x['liq']; pico = max(pico, eq); dda = max(dda, pico - eq); dia[x['fe'].date()] += x['liq']; curva.append((x['fe'], eq, pico - eq))
        sg = sg + 1 if x['liq'] > 0 else 0; sp = sp + 1 if x['liq'] < 0 else 0; mg = max(mg, sg); mp = max(mp, sp)
    d, fim, eq, ret = c[0]['ab'].date(), c[-1]['fe'].date(), saldo, []
    while d <= fim: ret.append(dia.get(d, 0.0) / eq if eq > 0 else 0.0); eq += dia.get(d, 0.0); d += dt.timedelta(days=1)
    m = sum(ret) / len(ret); dp = (sum((r - m) ** 2 for r in ret) / max(1, len(ret) - 1)) ** .5; dn = (sum(min(r, 0) ** 2 for r in ret) / len(ret)) ** .5; k = 365 ** .5
    md = lambda v: sum(v) / len(v) if v else 0.0; r = [x for x in c if x['risco'] > 0]; h = [(x['fe'] - x['ab']).total_seconds() / 3600 for x in c]
    itens = [('Lucro bruto', f'{sum(g):.2f}'), ('Prejuizo bruto', f'{sum(p):.2f}'), ('Resultado liquido', f'{sum(L):.2f}'), ('Custos somados (swap e comissao)', f"{sum(x['custos'] for x in c):.2f}"),
             ('Drawdown maximo (dinheiro)', f'{dda:.2f}'), ('Fator de recuperacao', f'{sum(L) / dda:.2f}' if dda else '-'), ('Sharpe anual', f'{m / dp * k:.2f}' if dp else '-'), ('Sortino anual', f'{m / dn * k:.2f}' if dn else '-'),
             ('Ganho medio / perda media', f'{md(g):.2f} / {md(p):.2f}'), ('Risco-retorno efetivo', f'{md(g) / -md(p):.2f}' if p else '-'), ('Maior sequencia de ganhos / perdas', f'{mg} / {mp}'),
             ('Cestas / posicoes', f"{len(c)} / {sum(x['pos'] for x in c)}"), ('Cestas por dia', f'{len(c) / len(ret):.2f}'), ('Duracao media (horas)', f'{md(h):.1f}'), ('Maior lote somado numa cesta', f"{max(x['lot'] for x in c):.2f}"),
             ('MFE medio (quanto chegou a ganhar)', f"{md([x['mfe'] / x['risco'] for x in r]):.2f}R"), ('MAE medio (quanto chegou a perder)', f"{md([x['mae'] / x['risco'] for x in r]):.2f}R")]
    print('\nDESEMPENHO')
    for a, b in itens: print(f'{a:<42}{b:>18}')
    if arq:
        with open(arq, 'w', encoding='utf-8', newline='') as f: f.write('data;saldo;drawdown\n' + ''.join(f'{t:%Y.%m.%d %H:%M:%S};{e:.2f};{x:.2f}\n' for t, e, x in curva))
        print(f'Curva de saldo gravada em {arq}')

def linha(nome, v, saldo, R=None):
    s = resumo(v, saldo)
    if s is None: print(f'{nome:<34} sem cestas'); return
    print(f"{nome:<34}{s['n']:>7}{s['ac']:>8.1f}%{s['pf']:>8.2f}{s['liq']:>13.2f}{s['exp']:>10.2f}{(sum(R) / len(R) if R else 0):>9.3f}{s['dd']:>8.2f}%{s['seq']:>6}")

def cab(t): print(f"\n{t}\n{'':<34}{'cestas':>7}{'acerto':>9}{'PF':>8}{'liquido':>13}{'exp.$':>10}{'exp.R':>9}{'DD':>9}{'perdas':>6}")

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('csv', nargs='+'); p.add_argument('--saldo', type=float, default=10000); p.add_argument('--custo-lote', type=float, default=0)
    p.add_argument('--corte'); p.add_argument('--curva', help='grava a curva de saldo neste CSV'); p.add_argument('--simulacoes', type=int, default=2000); p.add_argument('--ruina', type=float, default=30, help='drawdown %% considerado ruina'); p.add_argument('--semente', type=int, default=7)
    a = p.parse_args(); c = ler(a.csv)
    if not c: sys.exit('Nenhuma cesta no arquivo.')
    L = lambda xs: [x['liq'] for x in xs]; RR = lambda xs: [x['R'] for x in xs]
    print(f"Periodo {c[0]['ab']:%d/%m/%Y} a {c[-1]['fe']:%d/%m/%Y}  |  saldo inicial {a.saldo:.2f}  |  drawdown medido no fechamento das cestas")
    cab('RESULTADO GERAL'); linha('Todas', L(c), a.saldo, RR(c))
    desempenho(c, a.saldo, a.curva)
    corte = dt.datetime.strptime(a.corte, '%Y.%m.%d') if a.corte else c[0]['ab'] + (c[-1]['fe'] - c[0]['ab']) * 0.7
    cab(f'DENTRO x FORA DA AMOSTRA (corte {corte:%d/%m/%Y})')
    d, f = [x for x in c if x['ab'] < corte], [x for x in c if x['ab'] >= corte]
    linha('Desenvolvimento', L(d), a.saldo, RR(d)); linha('Fora da amostra', L(f), a.saldo, RR(f))
    cab('CUSTOS MAIORES' + ('' if a.custo_lote else '  (informe --custo-lote para calcular)'))
    if a.custo_lote:
        for k in (1, 1.5, 2): linha(f'Custo x {k}', [x['liq'] - (k - 1) * a.custo_lote * x['lot'] for x in c], a.saldo, [x['R'] - (k - 1) * a.custo_lote * x['lot'] / x['risco'] if x['risco'] > 0 else x['R'] for x in c])
    cab('SEM AS MELHORES CESTAS'); o = sorted(range(len(c)), key=lambda i: -c[i]['liq'])
    for q in (max(1, len(c) // 100), max(1, len(c) // 20), max(1, len(c) // 10)):
        fora = set(o[:q]); r = [x for i, x in enumerate(c) if i not in fora]; linha(f'Sem as {q} melhores', L(r), a.saldo, RR(r))
    for t, k in (('POR ATIVO', lambda x: x['sim']), ('POR ANO', lambda x: f"{x['fe']:%Y}"), ('POR TRIMESTRE', lambda x: f"{x['fe']:%Y}-T{(x['fe'].month + 2) // 3}"), ('POR MES', lambda x: f"{x['fe']:%Y-%m}"), ('POR ESTRATEGIA', lambda x: x['est']), ('POR MODO', lambda x: x['modo']), ('POR REGIME', lambda x: x['reg']),
                 ('POR SESSAO', lambda x: {'0': 'Fora de sessao', '1': 'Asia', '2': 'Londres', '3': 'Nova York'}.get(x['ses'], x['ses'])), ('POR DIRECAO', lambda x: x['dir']), ('POR NUMERO DE POSICOES', lambda x: str(x['pos'])),
                 ('POR FAIXA DE SCORE', lambda x: f"{int(x['score'] // 10) * 10}-{int(x['score'] // 10) * 10 + 9}"), ('POR MOTIVO DE SAIDA', lambda x: x['fim'])):
        g = defaultdict(list)
        for x in c: g[k(x)].append(x)
        cab(t)
        for n in sorted(g): linha(n, L(g[n]), a.saldo, RR(g[n]))
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    def mc(titulo, perdidas, extra):                # sorteio com reposicao, em blocos de 5 para manter sequencias
        rnd = random.Random(a.semente); fr = [(x['liq'] - extra * a.custo_lote * x['lot']) / a.saldo for x in c]; fin, dds = [], []
        for _ in range(a.simulacoes):
            eq = pico = 1.0; dd = 0.0; n = 0
            while n < len(fr):
                i = rnd.randrange(len(fr))
                for x in fr[i:i + 5]:
                    n += 1
                    if perdidas and rnd.random() < perdidas: continue
                    eq += x; pico = max(pico, eq); dd = max(dd, (pico - eq) / pico)
                    if n >= len(fr): break
            fin.append(100 * (eq - 1)); dds.append(100 * dd)
        fin.sort(); dds.sort()
        print(f'{titulo:<44}{q(fin, .05):>10.1f}%{q(fin, .5):>10.1f}%{100 * sum(x < 0 for x in fin) / len(fin):>11.1f}%{q(dds, .5):>10.1f}%{q(dds, .95):>10.1f}%{100 * sum(x >= a.ruina for x in dds) / len(dds):>11.1f}%')
    print(f"\nMONTE CARLO ({a.simulacoes} sorteios de {len(c)} cestas; ruina = drawdown de {a.ruina:.0f}%)\n{'':<44}{'pior 5%':>11}{'mediana':>11}{'prejuizo':>12}{'DD med.':>11}{'DD 95%':>11}{'ruina':>12}")
    mc('Ordem sorteada', 0, 0); mc('Com 10% das cestas perdidas ao acaso', .10, 0)
    if a.custo_lote: mc('Com slippage extra de meio custo por lote', 0, .5); mc('Com as duas coisas', .10, .5)
    R = RR(c); m = sum(R) / len(R); s = (sum((x - m) ** 2 for x in R) / max(1, len(R) - 1)) ** .5; e = 1.96 * s / len(R) ** .5
    print(f'\nEXPECTATIVA: {m:+.3f}R por cesta, intervalo de 95%: {m - e:+.3f}R a {m + e:+.3f}R')
    print('Leitura: ' + ('poucas cestas para concluir (menos de 200).' if len(c) < 200 else 'o intervalo inclui zero: nao ha vantagem demonstrada.' if m - e <= 0 <= m + e else 'expectativa negativa nesta amostra.' if m < 0 else 'expectativa positiva nesta amostra; confirme fora da amostra e em demo.'))
if __name__ == '__main__': main()
