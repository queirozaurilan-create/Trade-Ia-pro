"""T027 e T028: mede a familia SMC so se a regua (89) passou. B=<dados> python 90_t027_t028.py saida.txt
Semana (segunda a domingo) e a unidade; sorteio de 10.000 com semente 1. Correcao das 24 tentativas: maior desvio entre elas, cada uma dividida pelo proprio erro."""
import sys, importlib, numpy as np; from multiprocessing import Pool; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('87_smc_motor')
AT, PER = ('BTC', 'ETH', 'XAU'), ('v', 'm'); LOTE = {'BTC': (.01, 1), 'ETH': (.1, 1)}
def um(a):
    at, per, T = a; d = M.carrega(at, per); out = {}
    for z in range(3):
        for al in range(2):
            x, ct = M.sinais(d, T, z, al, M.TICK[at]); R = M.roda(d, x, T, M.TICK[at]); f = M.fila(d, x, R); r0 = M.roda(d, x, T, M.TICK[at], custo=False); f0 = M.fila(d, x, r0)
            out[z, al] = dict(x=x[f], R=R[f], ct=ct, motivos=np.bincount(R[:, 3].astype(int), minlength=7), R0=r0[f0], x0=x[f0], custo=(d[np.maximum(np.minimum(np.searchsorted(d[:, 0], x[:, 0]), len(d) - 1) - 1, 0), 6] + M.SLIP * x[:, 2]) / np.abs(x[:, 2] - x[:, 3]) if len(x) else np.zeros(0), todos=(x, R) if (T, z, al) == (5, 0, 0) and at != 'XAU' else None, t=d[:, 0] if (T, z, al) == (5, 0, 0) and at != 'XAU' else None, ini=d[0, 0], fim=d[-1, 0])
    return a, out
sem = lambda s: ((np.asarray(s) // 86400 + 3) // 7).astype(int)
def boot(n, r, B=10000, bloco=1):
    """n, r: semanas x colunas. Devolve medias, medias sorteadas."""
    W = len(n); g = np.random.default_rng(1); ix = g.integers(0, W, (B, -(-W // bloco)))
    if bloco > 1: ix = ((ix[:, :, None] + np.arange(bloco)) % W).reshape(B, -1)[:, :W]
    N = np.zeros((B, W)); np.add.at(N, (np.arange(B)[:, None], ix), 1); return r.sum(0) / np.maximum(n.sum(0), 1), (N @ r) / np.maximum(N @ n, 1)
def tabela(D, per, custo=True):
    cols = [(T, z, al) for T in M.MAPA for z in range(3) for al in range(2)]; ks = [D[a, per, T][z, al] for a in AT for T, z, al in cols]; w0, w1 = sem(min(k['ini'] for k in ks)), sem(max(k['fim'] for k in ks))
    n = np.zeros((w1 - w0 + 1, 24)); r = n.copy(); pa = np.zeros((3, 24)); pn = np.zeros((3, 24)); v = np.zeros(24)
    for c, (T, z, al) in enumerate(cols):
        for i, a in enumerate(AT):
            k = D[a, per, T][z, al]; x, R = (k['x'], k['R']) if custo else (k['x0'], k['R0']); u = R[:, 0] >= 0; s = sem(x[u, 0]) - w0; np.add.at(n[:, c], s, 1); np.add.at(r[:, c], s, R[u, 2]); pa[i, c] = R[u, 2].mean() if u.any() else 0; pn[i, c] = u.sum(); v[c] += (R[u, 2] > 0).sum()
    return cols, n, r, pa, pn, v / np.maximum(n.sum(0), 1), (max(k['fim'] for k in ks) - min(k['ini'] for k in ks)) / 86400
def conta(D, per, banca):
    """T027: BTC e ETH na mesma conta, risco 1%, lote minimo real, uma ordem por vez, travas do robo (2% dia, 4% semana, 8% rebaixamento com destrave manual, 4 perdas = 240 min, 20 min apos perda)."""
    it = []
    for a in LOTE:
        k = D[a, per, 5][0, 0]; x, R = k['todos']
        for i in range(len(x)): it.append((x[i, 0], k['custo'][i], a, i))      # empate no minuto: menor custo em relacao ao stop; depois BTC
    it.sort(); s = pico = de = se = banca; livre = -1; seq = 0; dia = sm = -1; trava = False; td = tw = -1; us = set(); r = []; cnt = dict(ocupada=0, lote=0, trava=0, enviadas=0, preenchidas=0); par = set(); mdd = 0; tr0 = None; f1 = D['BTC', per, 5][0, 0]['fim'] // 86400
    for S, _, a, i in it:
        x, R = D[a, per, 5][0, 0]['todos']; tt = D[a, per, 5][0, 0]['t']; di = S // 86400; w = sem(S)
        if di != dia: dia = di; de = s
        if w != sm: sm = w; se = s
        if R[i, 3] in (4, 5, 6) or (a, x[i, 5]) in us: continue
        if trava or td == di or tw == w: cnt['trava'] += 1; par.add(di); continue
        if S < livre: cnt['ocupada'] += 1; continue
        mn, ct = LOTE[a]; risco = (abs(x[i, 2] - x[i, 3]) + M.SLIP * x[i, 2]) * ct; lote = np.floor(s * .01 / risco / mn + 1e-9) * mn
        if lote < mn: cnt['lote'] += 1; continue
        us.add((a, x[i, 5])); cnt['enviadas'] += 1; livre = tt[int(R[i, 1])] + 60
        if R[i, 0] < 0: continue
        cnt['preenchidas'] += 1; g = R[i, 2] * lote * risco; s += g; r.append((S, R[i, 2], a)); pico = max(pico, s); q = 1 - s / pico; mdd = max(mdd, q); sd = (livre - 60) // 86400
        if g < 0: seq += 1; livre += 1200
        else: seq = 0
        if seq >= 4: livre += 14400; seq = 0
        if s <= de * .98: td = sd
        if s <= se * .96: tw = sem(livre - 60)
        if q >= .08 and not trava: trava = True; tr0 = sd
    tot = f1 - D['BTC', per, 5][0, 0]['ini'] // 86400 + 1; return s, mdd, r, cnt, (f1 - tr0 if trava else 0) + len([p for p in par if tr0 is None or p <= tr0]), tot
if __name__ == '__main__':
    job = [(a, p, T) for T in M.MAPA for p in PER for a in AT]
    with Pool(4) as p: D = dict(p.imap_unordered(um, job, chunksize=1))
    L = []; P = lambda *s: (L.append(' '.join(map(str, s))), print(L[-1], flush=True)); esc = []; nome = lambda c: f'M{c[0]:<2} {M.ZONAS[c[1]]} {M.ALVOS[c[2]]:4}'
    for per, tit in (('v', '2018-22 (escolha)'), ('m', '2023-nov/26 (confirmacao)')):
        cols, n, r, pa, pn, v, dias = tabela(D, per); m, b = boot(n, r); se = b.std(0); q = np.quantile(((b - m) / np.maximum(se, 1e-9)).max(1), .95); lo, hi = np.quantile(b, [.025, .975], 0); fam = m - q * se; _, n0, r0, *_ = tabela(D, per, False); m0, b0 = boot(n0, r0); l0, h0 = np.quantile(b0, [.025, .975], 0)
        P(f'\n== {tit}: BTC, ETH e ouro. R liquido por operacao. Limite de familia: media - {q:.2f} erros'); P('combinacao    | oper. | por dia | acerto | media R | 95% de/ate      | lim. familia | BTC/ETH/XAU             | sem custo (95%)')
        for c in range(24): P(f'{nome(cols[c])} | {int(n[:, c].sum()):6d} | {n[:, c].sum() / dias:5.2f} | {100 * v[c]:4.1f}% | {m[c]:+.3f} | {lo[c]:+.3f} {hi[c]:+.3f} | {fam[c]:+.3f} | {pa[0, c]:+.3f} {pa[1, c]:+.3f} {pa[2, c]:+.3f} | {m0[c]:+.3f} ({l0[c]:+.3f} {h0[c]:+.3f}, n={int(n0[:, c].sum())})')
        i = np.arange(0, 24, 2); P(f'F180 menos LIQ, media das 12 duplas: {(m[i + 1] - m[i]).mean():+.3f}R ({np.quantile((b[:, i + 1] - b[:, i]).mean(1), .025):+.3f} a {np.quantile((b[:, i + 1] - b[:, i]).mean(1), .975):+.3f}); F180 melhor em {(m[i + 1] > m[i]).sum()} de 12')
        P(f'Todas as 24 somadas: {n.sum() / dias:.1f} operacoes por dia; melhor media {nome(cols[int(m.argmax())])} {m.max():+.3f}R')
        if per == 'v': esc = [c for c in range(24) if m[c] >= .05 and fam[c] > 0]; P('ESCOLHIDAS em 2018-22:', [nome(cols[c]) for c in esc] or 'nenhuma')
        else:
            for c in esc: P('CONFIRMACAO', nome(cols[c]), 'PASSOU' if m[c] >= .05 and lo[c] > 0 and (pa[:, c] > 0).sum() >= 2 else 'FALHOU')
            if not esc: P('T028: FAMILIA REPROVADA')
    for per in PER:
        P(f'\n== T027 ({"2018-22" if per == "v" else "2023-nov/26"}), BTC e ETH'); P('caminho dos sinais (varreduras, com CHoCH, com FVG, contexto, alvo>=1,5R):', {a: D[a, per, 5][0, 0]['ct'][:5].tolist() for a in LOTE}, '| motivos (0 sem preencher,1 alvo,2 stop,3 fim do dia,4 custo,5 horario,6 alem):', {a: D[a, per, 5][0, 0]['motivos'].tolist() for a in LOTE})
        for bc in (300., 200.):
            s, dd, r, cnt, par, tot = conta(D, per, bc); w = sem([k[0] for k in r]) if r else np.zeros(0, int); a0, a1 = sem(D['BTC', per, 5][0, 0]['ini']), sem(D['BTC', per, 5][0, 0]['fim']); n = np.zeros((a1 - a0 + 1, 1)); q = n.copy(); np.add.at(n[:, 0], w - a0, 1); np.add.at(q[:, 0], w - a0, [k[1] for k in r]); m, b = boot(n, q); m4, b4 = boot(n, q, bloco=4)
            P(f'conta US${bc:.0f}: final US${s:.2f}, maior queda {100 * dd:.1f}%, {len(r)} operacoes ({len(r) / tot:.2f}/dia), media {m[0]:+.3f}R (95% {np.quantile(b, .025):+.3f} a {np.quantile(b, .975):+.3f}; blocos de 4 semanas {np.quantile(b4, .025):+.3f} a {np.quantile(b4, .975):+.3f}), por ativo', {a: round(float(np.mean([k[1] for k in r if k[2] == a] or [0])), 3) for a in LOTE}, f'dias parados {100 * par / tot:.0f}%', cnt)
        n = r = None; X = [(k['x'], k['R']) for a in LOTE for k in [D[a, per, 5][0, 0]]]; u = [(x[R[:, 0] >= 0, 0], R[R[:, 0] >= 0, 2]) for x, R in X]; s = sem(np.concatenate([i[0] for i in u])); a0, a1 = sem(D['BTC', per, 5][0, 0]['ini']), sem(D['BTC', per, 5][0, 0]['fim']); n = np.zeros((a1 - a0 + 1, 1)); r = n.copy(); np.add.at(n[:, 0], s - a0, 1); np.add.at(r[:, 0], s - a0, np.concatenate([i[1] for i in u])); m, b = boot(n, r); P(f'sinal puro, sem conta: {int(n.sum())} operacoes, media {m[0]:+.3f}R (95% {np.quantile(b, .025):+.3f} a {np.quantile(b, .975):+.3f}); BTC {u[0][1].mean():+.3f}, ETH {u[1][1].mean():+.3f}')
    open(sys.argv[1], 'w').write('\n'.join(L) + '\n')
