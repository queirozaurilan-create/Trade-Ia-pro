#!/usr/bin/env python3
"""Compara as operacoes do Testador do MT5 com as do simulador deste projeto. So usa a biblioteca padrao do Python 3.

  python compara_mt5.py referencia_cestas.csv mt5_cestas.csv [--horas 0] [--tolerancia 5]

Os dois arquivos sao o *_cestas.csv que o proprio robo grava (no Testador: Common/Files/SSG/tester/).
--horas       somar ao horario do MT5 se o servidor nao for GMT+0
--tolerancia  minutos de diferenca aceitos na entrada (padrao 5)
"""
import argparse, csv, datetime as dt, statistics as st, sys
def ler(a, h=0):
    with open(a, encoding='utf-8-sig', newline='') as f: v = list(csv.DictReader(f, delimiter=';'))
    if not v: sys.exit(f'{a}: nenhuma operacao')
    d = lambda s: dt.datetime.strptime(s, '%Y.%m.%d %H:%M:%S') + dt.timedelta(hours=h)
    return sorted((dict(e=d(r['abertura']), s=d(r['fechamento']), d=r['direcao'], R=float(r['resultado_R']), m=r['motivo_saida']) for r in v), key=lambda x: x['e'])
def compara(a, b, tol):
    i0, i1 = max(a[0]['e'], b[0]['e']) - dt.timedelta(minutes=tol), min(a[-1]['e'], b[-1]['e']) + dt.timedelta(minutes=tol); a = [x for x in a if i0 <= x['e'] <= i1]; b = [x for x in b if i0 <= x['e'] <= i1]; livre = list(b); par = []; so = []
    for x in a:
        c = [y for y in livre if y['d'] == x['d'] and abs((y['e'] - x['e']).total_seconds()) <= 60 * tol]
        if c: y = min(c, key=lambda y: abs((y['e'] - x['e']).total_seconds())); livre.remove(y); par.append((x, y))
        else: so.append(x)
    return a, b, par, so, livre
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('ref'); p.add_argument('mt5'); p.add_argument('--horas', type=float, default=0); p.add_argument('--tolerancia', type=float, default=5); o = p.parse_args()
    a, b, par, so, sob = compara(ler(o.ref), ler(o.mt5, o.horas), o.tolerancia); print(f'No periodo comum: simulador {len(a)}, MT5 {len(b)}, iguais em hora e lado {len(par)}')
    if a and b: print(f'R medio: simulador {st.mean(x["R"] for x in a):+.3f}, MT5 {st.mean(x["R"] for x in b):+.3f}')
    if par: dR = [y['R'] - x['R'] for x, y in par]; print(f'Nas iguais: diferenca media {st.mean(dR):+.3f}R, maior {max(dR, key=abs):+.3f}R; mesmo motivo de saida em {sum(x["m"] == y["m"] for x, y in par)} de {len(par)}')
    for nm, v in (('So no simulador', so), ('So no MT5', sob)): print(f'{nm}: {len(v)}'); [print('  ', x['e'], x['d'], f'{x["R"]:+.2f}R', x['m']) for x in v[:20]]
    q = len(par) / max(len(a), len(b), 1); print(f'Coincidencia {100*q:.0f}%. ' + ('Equivalente para estudo (90% ou mais).' if q >= .9 and par and abs(st.mean(dR)) <= .05 else 'NAO equivalente: investigar antes de confiar nos resultados do simulador.'))
