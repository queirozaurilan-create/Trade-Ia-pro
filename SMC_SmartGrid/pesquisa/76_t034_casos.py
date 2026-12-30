#!/usr/bin/env python3
"""T034, rascunho 6: casos montados, prefixo e espelho. So precos inventados. Uso: 76_t034_casos.py motor"""
import sys, importlib, numpy as np
C = importlib.import_module('75_t034_conferencia'); M = sys.argv[1]; T0 = 1772712000000; OK = [0, 0]


def ok(q, nome, det=''): OK[0 if q else 1] += 1; print('PASSOU' if q else 'FALHOU', nome, '|', det)


def ticks(pts, sp=.05, passo=1000):
    """pts = [(segundo, preco)]; liga os pontos em linha reta, um tick por segundo"""
    s = np.arange(pts[0][0] * 1000, pts[-1][0] * 1000 + 1, passo); b = np.round(np.interp(s, [p[0] * 1000 for p in pts], [p[1] for p in pts]), 2); return T0 + s, b, np.round(b + sp, 2)


# 22 minutos parado entre 100,2 e 100,8; topo 101 no minuto 23; origem 100,00 no minuto 26; sobe a 110 ate o minuto 32
BASE = [(60 * k + (30 if k % 2 else 0), 100.8 if k % 2 else 100.2) for k in range(22)] + [(1350, 100.4), (1410, 101.0), (1470, 100.5), (1575, 100.0), (1930, 110.0)]
SUBIU = 1930


def espelha(T, b, a, K=300.0): return T, np.round(K - a, 2), np.round(K - b, 2)


def ev(L, cel, tipo=None, pre='C1-'): return [l.split(';') for l in L if l.split(';')[2].startswith(pre) and l.split(';')[3] == cel and (tipo is None or l.split(';')[4] == tipo or l[0] == tipo)]


def ambos(nome, X, f):
    """roda compra e a venda espelhada; o segundo programa tem de concordar nos dois"""
    for lado, Y, pre in (('compra', X, 'C1-'), ('venda', espelha(*X), 'V1-')):
        L = C.roda(M, *Y); R, F, K = C.separa(L); R2, F2, K2 = C.confere(*Y); d = C.iguais(R, R2, 0)[0] + C.iguais(F, F2, 0)[0] + sorted(K ^ K2); q, det = f(L, pre); ok(q and not d, f'{nome}, {lado}', det + (f' | programas diferem em {len(d)}' if d else ''))


fim = lambda L, cel, pre: [(v[5]) for v in ev(L, cel, 'FIM', pre)]
# 1. caso da Meta e do Codex: toca 105, cai a 102 (abaixo de 76,4% = 102,36), recupera a 104,5: nada entra depois
X = ticks(BASE + [(2100, 105.0), (2160, 102.0), (2220, 104.5), (2400, 104.6)])
ambos('toca 50%, passa de 76,4% e recupera: A2 nao entra depois', X, lambda L, p: (fim(L, 'A2', p) == ['passou do stop'] and not ev(L, 'A2', 'T', p), str(fim(L, 'A2', p))))
ambos('no mesmo caso a limitada A1 entrou em 61,8% e perdeu', X, lambda L, p: (len(ev(L, 'A1', 'T', p)) == 1 and ev(L, 'A1', 'T', p)[0][8] == 'stop', str([v[4:10] for v in ev(L, 'A1', 'T', p)])))
# 2. volta normal: toca, confirma, entra e chega ao alvo
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2900, 111.0), (2960, 111.0)])
ambos('toca, candle confirma, entra e vai ao alvo', X, lambda L, p: (len(ev(L, 'A2', 'T', p)) == 1 and ev(L, 'A2', 'T', p)[0][8] == 'alvo', str([v[4:10] for v in ev(L, 'A2', 'T', p)])))


# 3. salto que atravessa limite e stop com a ordem viva: preenche no limite e sai no preco do salto, perda maior que 1R
def salto(pts, extra, sp=.05): T, b, a = ticks(pts, sp); t = T[-1] + np.array([x[0] for x in extra]); q = np.array([x[1] for x in extra]); return np.r_[T, t], np.r_[b, q], np.round(np.r_[a, q + sp], 2)


X = salto(BASE + [(2000, 106.0)], [(400, 101.0), (700, 101.2), (900, 101.2), (60000, 101.2), (61000, 101.2)])
ambos('salto atravessa limite e stop com ordem viva: a perda conta inteira', X, lambda L, p: (len(ev(L, 'A1', 'T', p)) == 1 and float(ev(L, 'A1', 'T', p)[0][9]) < -1.3, 'R ' + str([v[9] for v in ev(L, 'A1', 'T', p)])))
# 4. ponta nova pede cancelamento: 150 ms depois a ordem ainda vale, 250 ms depois nao
for ms, vale in ((150, 1), (250, 0)):
    X = salto(BASE + [(1950, 109.0), (1985, 109.9), (1986, 109.95)], [(100, 110.3), (100 + ms, 103.0), (1500, 103.0), (90000, 103.0), (91000, 103.0)])
    ambos(f'cancelamento pedido e preco no limite {ms} ms depois: ' + ('ainda preenche' if vale else 'nao preenche'), X, lambda L, p: (len(ev(L, 'A1', 'ENTRADA', p)) == vale, 'entradas ' + str(len(ev(L, 'A1', 'ENTRADA', p)))))
# 5. ja no limite quando a ordem chega: recusada, sem preenchimento inventado
X = salto(BASE + [(1979, 108.0)], [(1000, 108.0), (1050, 103.0), (1300, 103.0), (90000, 103.0), (91000, 103.0)])
ambos('ponta e queda forte no mesmo candle', X, lambda L, p: (len(ev(L, 'A1', 'ENTRADA', p)) <= 1, str(fim(L, 'A1', p)) + ' entradas ' + str(len(ev(L, 'A1', 'ENTRADA', p)))))
# 6. spread alto: custo recusa
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2900, 111.0)], sp=.60)
ambos('spread de 0,60: recusado pelo custo', X, lambda L, p: (not ev(L, 'A2', 'T', p) and 'custo' in fim(L, 'A2', p), str(fim(L, 'A2', p))))
# 7. stop com recuperacao: sai 200 ms depois, no preco que houver, mesmo melhor
X = salto(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2310, 105.1)], [(1000, 102.0), (1100, 104.0), (1250, 104.8), (60000, 104.8)])
ambos('stop tocado e preco volta: a saida e no primeiro preco 200 ms depois', X, lambda L, p: (len(ev(L, 'A2', 'T', p)) == 1 and abs(float(ev(L, 'A2', 'T', p)[0][7]) - (104.8 if p[0] == 'C' else 195.2)) < 1e-6, str([v[7:10] for v in ev(L, 'A2', 'T', p)])))
# 8. prazo do gatilho: toca e fica parado 6 minutos sem candle a favor, depois sobe
X = ticks(BASE + [(2100, 104.9), (2600, 104.3), (2700, 106.0), (2760, 106.0)])
ambos('toca e so confirma fora do prazo: nao entra', X, lambda L, p: (fim(L, 'A2', p) == ['prazo do gatilho'], str(fim(L, 'A2', p))))
# 9. relogio: 16:45 de Nova York sem tick exato; sexta; virada das 17:00
D = 1772712000000 + 9 * 3600000 + 5 * 60000      # comeca as 16:05 de quinta em Nova York
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2300, 105.2), (2390, 105.2)]); X = (X[0] + int(D - T0 - 23 * 60000 + 0), X[1], X[2]); X = (np.r_[X[0], X[0][-1] + 25 * 60000, X[0][-1] + 25 * 60000 + 250, X[0][-1] + 26 * 60000], np.r_[X[1], 105.7, 105.8, 105.8], np.r_[X[2], 105.75, 105.85, 105.85])
ambos('sem tick as 16:45: sai no primeiro depois, com atraso', X, lambda L, p: (len(ev(L, 'A2', 'T', p)) == 1 and ev(L, 'A2', 'T', p)[0][8] == 'tempo', str([v[7:10] for v in ev(L, 'A2', 'T', p)])))
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2310, 105.2)]); X = (X[0] + int(D - T0), X[1], X[2])
ambos('gatilho depois das 16:30: recusado pelo horario', X, lambda L, p: (fim(L, 'A2', p) == ['horario'] and not ev(L, 'A2', 'T', p), str(fim(L, 'A2', p))))
# 9b. ponta nova logo antes do fechamento: a limitada antiga preenche antes de o cancelamento valer. A substituta nao pode entrar tambem
TOPO = BASE[:-1] + [(1900, 110.0)]
F0 = 1979                                       # o candle fecha em 1980 s
X = salto(TOPO + [(1950, 109.0), (F0, 109.9)], [(900, 110.3), (1000, 110.2), (1050, 103.8), (1150, 104.6), (1400, 104.6), (1700, 103.9), (2000, 104.8), (90000, 104.8), (91000, 104.8)])
ambos('limitada antiga entra durante a troca: a substituta nao entra', X, lambda L, p: (len(ev(L, 'A1', 'ENTRADA', p)) == 1, 'entradas ' + str(len(ev(L, 'A1', 'ENTRADA', p)))))
X = salto(TOPO + [(1950, 109.0), (F0, 109.9)], [(900, 110.3), (1000, 110.2), (1250, 104.8), (1290, 104.8), (1320, 103.9), (2000, 104.8), (90000, 104.8), (91000, 104.8)])
ambos('a substituta so vale 200 ms depois do cancelamento da antiga', X, lambda L, p: (not ev(L, 'A1', 'ENTRADA', p) and fim(L, 'A1', p) == ['preco ja passou do limite'], str(fim(L, 'A1', p)) + ' entradas ' + str(len(ev(L, 'A1', 'ENTRADA', p)))))
# 9c. zona C: com varredura e um FVG entre 104,00 e 104,40. Saltar por cima dele sem cotacao dentro nao conta
def varre(pts, extra=None):                     # fundo confirmado em 100,20 varrido pela origem em 100,00
    return salto(pts, extra) if extra else ticks(pts)
Z = [(60 * k + (30 if k % 2 else 0), 100.8 if k % 2 else 100.4) for k in range(18)] + [(1090, 100.15), (1140, 100.7), (1230, 100.4), (1290, 100.9), (1350, 100.5), (1410, 101.0), (1470, 100.5), (1575, 100.0), (1610, 100.45), (1621, 100.5), (1679, 103.9), (1681, 104.0), (1699, 104.35), (1739, 104.4), (1741, 104.6), (1930, 110.0)]
for nome, desce, entra in (('com cotacao dentro da zona', [(2100, 104.9), (2160, 103.6)], True), ('salto por cima da zona', None, False)):
    X = ticks(Z + desce + [(2230, 104.95), (2300, 105.1), (2320, 105.1)]) if desce else salto(Z + [(2100, 104.9)], [(1000, 103.6), (59000, 103.6), (60000, 104.95), (119000, 105.1), (121000, 105.1), (140000, 105.1)])
    def olha(L, p, entra=entra): s = ev(L, 'C', 'SINAL', p); f = fim(L, 'C', p); return ((len(s) > 0) == entra and 'sem varredura' not in f), f'sinais {len(s)}, {f}'
    ambos('C, ' + nome, X, olha)
# 9d. sem cotacao das 16:44 as 18:01: a posicao sai no primeiro tick depois; limitada e ordem a mercado nao entram com horas de atraso
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2310, 105.2)]); X = (X[0] + int(D - T0 - 23 * 60000), X[1], X[2]); v = X[0][-1] + 100 * 60000; Y = (np.r_[X[0], v, v + 250, v + 9000], np.r_[X[1], 105.3, 105.4, 105.4], np.r_[X[2], 105.35, 105.45, 105.45])
ambos('sem tick na virada: sai no primeiro tick do dia seguinte e fica marcado', Y, lambda L, p: (len(ev(L, 'A2', 'T', p)) == 1 and ev(L, 'A2', 'T', p)[0][8] == 'virada', str([v[7:9] for v in ev(L, 'A2', 'T', p)])))
X = ticks(BASE + [(2000, 106.0)]); X = (X[0] + int(D - T0 - 10 * 60000), X[1], X[2]); v = X[0][-1] + 120 * 60000; Y = (np.r_[X[0], v, v + 250, v + 9000], np.r_[X[1], 103.5, 103.5, 103.5], np.r_[X[2], 103.55, 103.55, 103.55])
ambos('limitada viva e mercado so volta depois das 18:00: o relogio ja cancelou', Y, lambda L, p: (not ev(L, 'A1', 'ENTRADA', p) and len(ev(L, 'A1', 'LIMITE', p)) > 0, 'limitadas ' + str(len(ev(L, 'A1', 'LIMITE', p)))))
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2219, 104.6), (2220, 104.6)]); Y = (np.r_[X[0], X[0][-1] + 90000, X[0][-1] + 91000], np.r_[X[1], 105.1, 105.1], np.r_[X[2], 105.15, 105.15])
ambos('ordem a mercado e 90 s sem cotacao: nao entra', Y, lambda L, p: (not ev(L, 'A2', 'ENTRADA', p) and 'sem cotacao em 1 minuto' in fim(L, 'A2', p), str(fim(L, 'A2', p))))
X = ticks(BASE + [(2100, 104.4), (2200, 104.4), (2280, 105.0), (2310, 105.2)])
ambos('dados acabam com posicao aberta: fica contada a parte, sem resultado', X, lambda L, p: (not ev(L, 'A2', 'T', p) and any(l.startswith('X;') and ';A2;aberta' in l and ';' + p in l for l in L), str([l.split(';')[2:] for l in L if l[0] == 'X' and ';A2;' in l])))
# 10. prefixo: cortar os dados em qualquer ponto nao muda nada do que ja saiu
ruim = n = 0
for sem in range(1, 5):
    Y = C.sorteio(sem, 12000); L = C.roda(M, *Y)
    for k in np.random.default_rng(sem).integers(500, 12000, 12): Q = C.roda(M, *[v[:k] for v in Y]); n += 1; ruim += [q for q in Q if q[0] != 'X'] != L[:len([q for q in Q if q[0] != 'X'])] or False
ok(ruim == 0, 'prefixo: 48 cortes sorteados, eventos anteriores identicos', f'{n} cortes, diferentes {ruim}')
# 11. espelho com spread fixo: venda no preco espelhado = compra
dif = tot = 0
for sem in range(1, 9):
    T, b, a = C.sorteio(sem, 20000); a = np.round(b + .08, 2); R, F, _ = C.separa(C.roda(M, T, b, a)); R2, F2, _ = C.separa(C.roda(M, *espelha(T, b, a, 7000.0))); tr = {'C': 'V', 'V': 'C'}
    k1 = sorted((r[1], r[2], r[7], round(r[8], 4)) for r in R); k2 = sorted((tr[r[1][0]] + r[1][1:], r[2], r[7], round(r[8], 4)) for r in R2); dif += len(set(k1) ^ set(k2)); tot += len(k1)
ok(dif == 0 and tot > 200, 'espelho: compra e venda iguais com preco invertido', f'{tot} operacoes, diferentes {dif}')
print('TOTAL:', OK[0], 'passaram,', OK[1], 'falharam'); sys.exit(OK[1] > 0)
