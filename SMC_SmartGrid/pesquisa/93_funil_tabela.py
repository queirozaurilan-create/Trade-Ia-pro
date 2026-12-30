"""Le os CSV de decisoes gerados por 92_funil_recusas.sh e separa as velas por causa. Um episodio = velas seguidas com o mesmo sinal (estrategia+direcao).
Uso: python3 93_funil_tabela.py pasta dias"""
import sys, glob, csv, collections as C
P, DIAS = sys.argv[1], float(sys.argv[2])
GR = {'conta pequena demais (lote minimo)': ['MIN_LOT_RISK'], 'custo': ['HIGH_SPREAD', 'COST_TOO_HIGH', 'LOW_RR'],
      'horario/fechamento': ['SESSION', 'ROLLOVER', 'WEEKEND', 'MARKET_CLOSED'], 'espera entre operacoes': ['COOLDOWN'],
      'nota baixa': ['LOW_SCORE'], 'zona ja usada': ['ZONE_USED'], 'stop fora da faixa': ['INVALID_STOP', 'STRUCTURE_INVALID'],
      'sem confirmacao M1': ['REFINE_EXPIRED'], 'risco/margem/ordem': ['OPEN_RISK', 'EXPOSURE', 'LOW_MARGIN', 'MAX_POSITIONS', 'ORDER_REJECTED', 'ORDER_UNCERTAIN', 'DUPLICATE_ORDER', 'FOREIGN_POSITION', 'DATA_UNAVAILABLE', 'RECOVERY']}
DE = {'BLOCK_' + c: g for g, l in GR.items() for c in l}; ordem = ['ORDEM ENVIADA'] + list(GR) + ['outros']
SEM = {'BLOCK_NO_SETUP': 'sem desenho de entrada', 'BLOCK_NO_TREND': 'contra a tendencia', 'BLOCK_LOW_VOLATILITY': 'mercado parado', 'BLOCK_HIGH_VOLATILITY': 'volatil demais', 'BLOCK_DIRECTION': 'direcao desligada'}
tab, vel, tot = {}, {}, {}
for f in sorted(glob.glob(P + '/*/Common/SSG/tester/*_decisoes.csv')):
    n = f[len(P):].strip('/').split('/')[0]; ep, v, ant, N = C.Counter(), C.Counter(), None, 0
    for r in csv.reader(open(f, encoding='utf-8-sig', errors='replace'), delimiter=';'):
        if len(r) < 22 or r[0] == 'data': continue
        N += 1; cod, det = r[-2], r[-1]
        pediu = 'haveria' in det or cod in ('OK', 'BLOCK_NONE') or (cod in DE and DE[cod] not in ('horario/fechamento', 'espera entre operacoes') and cod != 'BLOCK_HIGH_SPREAD' and not det.startswith('Sem'))
        if not pediu: v[SEM.get(cod, 'porta fechada e sem sinal' if cod in DE else cod)] += 1; ant = None; continue
        g = 'ORDEM ENVIADA' if cod in ('OK', 'BLOCK_NONE') else DE.get(cod, 'outros'); ch = (r[3], r[5], g)
        if ch != ant or g == 'ORDEM ENVIADA': ep[g] += 1
        ant = ch
    tab[n], vel[n], tot[n] = ep, v, N
ks = list(tab); print(f'Episodios com pedido de entrada, por dia ({DIAS:.0f} dias)'); print(f"{'':36s}" + ''.join(f'{k:>15s}' for k in ks))
for g in ordem: print(f'{g:36s}' + ''.join(f'{tab[k][g] / DIAS:15.1f}' for k in ks))
print(f"{'TOTAL de pedidos':36s}" + ''.join(f'{sum(tab[k].values()) / DIAS:15.1f}' for k in ks))
print('\nVelas sem pedido, % das avaliadas')
for g in sorted({x for k in ks for x in vel[k]}): print(f'{g[:35]:36s}' + ''.join(f'{100 * vel[k][g] / tot[k]:14.1f}%' for k in ks))
print(f"{'velas avaliadas':36s}" + ''.join(f'{tot[k]:15d}' for k in ks))
