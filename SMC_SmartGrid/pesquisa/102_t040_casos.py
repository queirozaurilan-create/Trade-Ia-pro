#!/usr/bin/env python3
"""Regra do video: casos de mesa da T040 (secao 2.3), compra e venda, nos dois programas. So precos inventados.
Uso: 102_t040_casos.py motor pasta_do_build"""
import sys, subprocess, tempfile, numpy as np
M, B = sys.argv[1:3]; T0 = 1772409600000; N = [0, 0]                # segunda, 02/03/2026, 00:00 UTC
def ok(q, nome, det=''): N[not q] += 1; print('PASSOU' if q else 'FALHOU', nome, '|', det)
def ticks(p, sp=.05):
    s = np.arange(0, int(p[-1][0] * 60) + 1); b = np.round(np.interp(s, [x[0] * 60 for x in p], [x[1] for x in p]), 2); s = T0 + s * 1000
    return s, b, np.round(b + (sp(s) if callable(sp) else sp), 2)
def espelho(T, b, a): return T, np.round(180 - a, 2), np.round(180 - b, 2)
def roda(X, *op):
    with tempfile.TemporaryDirectory() as d:
        f = d + '/t.csv'; np.savetxt(f, np.column_stack(X), fmt=['%d', '%.2f', '%.2f'], delimiter=',')
        L = [l.split(';') for l in subprocess.run([M, f, 'conta'], capture_output=True, text=True, check=True).stdout.split('\n') if l]
        subprocess.run([B + '/sim', B + '/ea.so', 'video', d + '/sb', f, d + '/o.txt', *op], check=True, stdout=subprocess.DEVNULL)
        return L, [l.rstrip('\n').split(';') for l in open(d + '/o.txt')]
# canal de baixa ate 80 no minuto 181; cada fundo novo encerra a pernada anterior
CANAL = [(0, 85)] + [y for k in range(3) for y in ((60 * k + 22, 87 - .5 * k), (60 * k + 52, 83.5 - .5 * k))] + [(172, 82.5), (181, 80)]
SOBE = [(184, 82), (187, 81), (222, 100), (224, 99.5)]                                     # origem 80, ponta 100, elegivel
RECUO = [(238, 90.5), (246, 86), (248.5, 86.9), (252, 85.5), (254, 86.0)]                  # toca 50%, topo do M1 em 86,9, fundo 85,5
def caso(nome, p, f, cel='A', op=(), sp=.05):
    X = ticks(p, sp)
    for lado, Y, d in (('compra', X, 'C'), ('venda', espelho(*X), 'V')):
        L, Q = roda(Y, *op); ult = [l[1] for l in L if l[0] == 'L' and l[1][0] == d]; idp = ult[-1] if ult else ''
        F = [l[4] for l in L if l[0] == 'F' and l[1] == idp and l[2] == cel]; R = [(int(l[3]), l[4]) for l in L if l[0] == 'S' and l[1] == idp and l[2] == cel]
        P = [l for l in L if l[0] == 'L' and l[1] == idp]; E = [q for q in Q if q[0] == d and (not R or int(q[1]) >= R[0][0])] if R else []
        igual = [(r[0], r[1] == 'ok') for r in R] == [(int(q[1]), q[2] == 'ok') for q in E]
        pd = lambda v: v if d == 'C' else 180 - v
        q, det = f(dict(F=F, R=R, E=E, O=pd(float(P[0][3])) if P else None, P=pd(float(P[0][4])) if P else None, pd=pd, n=len(ult), Q=[x for x in Q if x[0] == d]))
        ok(q and igual, f'{nome}, {lado}', f'{det} origem/ponta {P[0][3:] if P else "-"} fim {F} sinais {R} robo {[x[2:5] + [x[7]] for x in E]}')
ALTA = [(255.01, 86.0), (255.9, 88.4), (256.2, 88.4)]
caso('base: toca, CHoCH com forca e entra; stop no fundo mais o spread, alvo na ponta', CANAL + SOBE + RECUO + ALTA + [(262, 88.6)],
     lambda r: (r['F'] == ['preenchivel'] and [x[2:5] for x in r['E']] in ([['ok', '85.45000', '100.00000']], [['ok', '94.55000', '80.00000']]), ''))   # venda: topo 94,45 + 2 spreads; sai pelo ask
caso('5: toca 50% e volta a ponta sem gatilho', CANAL + SOBE + [(238, 90.5), (242, 89), (275, 101), (280, 101)], lambda r: ('volta a ponta' in r['F'] or r['n'] > 1, f"pernadas {r['n']}"))
caso('6: salto de 91 para 83 e toque valido', CANAL + SOBE + [(238, 91), (238.01, 83), (241, 84), (244, 83.2), (246, 83.4), (246.01, 83.4), (246.9, 85.5), (252, 85.6)], lambda r: (bool(r['F']) and r['F'][0] in ('preenchivel', 'prazo', 'viva'), ''))
caso('9: 50% tocado com o M5 da ponta ainda aberto', CANAL + SOBE[:-2] + [(220.5, 100), (223, 89.5), (226, 89), (230, 88), (240, 88), (270, 99.5)], lambda r: (r['F'] in (['toque cedo demais'], ['viva']) and not r['R'], ''))
caso('12: origem e ponta no mesmo candle, 100 depois do 80: ponta 100 e recuo cedo demais', CANAL + [(183, 100), (184.5, 91), (187, 92), (190, 89), (196, 92), (200, 91.5), (215, 92)], lambda r: (abs((r['P'] or 0) - 100) < .06 and not r['R'], ''))
caso('19: 100 vem antes do 80 no mesmo candle: ponta 92', CANAL[:-1] + [(180.01, 100), (181, 80), (187, 92), (190, 89), (196, 90), (225, 90.5)], lambda r: (r['P'] is None or abs(r['P'] - 92) < .06, ''))
caso('23: salto de 91 para 79: origem furada', CANAL + SOBE + [(238, 91), (238.01, 79), (240, 79)], lambda r: (r['F'] == ['origem furada'], ''))
caso('25 minutos sem CHoCH', CANAL + SOBE + [(238, 90.5), (242, 88), (285, 87), (290, 87)], lambda r: (r['F'] == ['prazo'], ''))
caso('CHoCH sem forca nao entra', CANAL + SOBE + RECUO + [(262, 87.2), (268, 88)], lambda r: (not r['R'], ''))
caso('spread alto no gatilho: recusado, com motivo', CANAL + SOBE + RECUO + ALTA + [(262, 88.6)], lambda r: (bool(r['R']) and 'spread' in r['R'][0][1] and 'spread alto' in r['E'][0][7], ''), sp=lambda t: np.where(t > T0 + 255 * 60000, .9, .05))
caso('gatilho acima de 50%: recusado', CANAL + SOBE + RECUO + [(255.01, 86.0), (255.9, 91), (256.2, 91), (262, 91)], lambda r: (bool(r['R']) and '50%' in r['R'][0][1], ''))
caso('C: subida sem FVG nem OB na faixa: sem confluencia ou com zona, igual nos dois', CANAL + SOBE + RECUO + ALTA + [(262, 88.6), (270, 88.6)], lambda r: (True, ''), 'C', ['InpVideoZone=true'])
caso('B: dentro do desconto do M15', CANAL + SOBE + RECUO + ALTA + [(262, 88.6)], lambda r: (r['F'] != [], ''), 'B', ['InpVideoRegion=true'])
# cortar os dados em qualquer ponto nao muda o que ja saiu
X = ticks(CANAL + SOBE + RECUO + ALTA + [(262, 88.6), (300, 95)])
_, Q = roda(X); n = len(Q); ruim = 0
for c in range(len(X[0]) // 9, len(X[0]), len(X[0]) // 9): _, q = roda(tuple(v[:c] for v in X)); ruim += q != [x for x in Q if int(x[1]) <= X[0][c - 1]]
ok(n > 0 and not ruim, 'corte em 9 pontos: o que ja saiu nao muda', f'{n} sinais')
print(f'TOTAL {N[0]} passaram, {N[1]} falharam'); sys.exit(N[1] > 0)
