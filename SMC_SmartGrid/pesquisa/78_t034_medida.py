#!/usr/bin/env python3
"""T034, rascunho 6: da saida do motor 74 ate a decisao. Dois agregadores escritos por caminhos diferentes tem de dar os mesmos numeros.
Uso: 78_t034_medida.py teste motor        so precos inventados
     78_t034_medida.py mede pasta inicio fim   pasta com BTC_base.txt, BTC_estresse.txt, XAU_base.txt, XAU_estresse.txt
`mede` se recusa a rodar sem colaboracao/decisoes/T034_congelado.md, que so existe depois do aprovo de Codex e Meta."""
import sys, os, importlib, subprocess, tempfile, collections, numpy as np
E = importlib.import_module('77_t034_estatistica'); SEMANA = 7 * 86400000; SEG = 4 * 86400000      # 05/01/1970 foi segunda
ATIVOS = ('BTC', 'XAU'); CEL = [(a, tf, n) for a in ATIVOS for tf, ns in ((1, ('A1', 'A2', 'C')), (2, ('A1', 'A2', 'C')), (15, ('B5', 'B1'))) for n in ns]; DES = ('-25', '-15', '+10', '+20'); sem_de = lambda ms: (ms - SEG) // SEMANA
NOMES = [f'{a} M{t} {n}' for a, t, n in CEL]; C2 = [(a, tf) for a in ATIVOS for tf in (1, 2)]


def agrega(saidas, s0, s1):
    """caminho 1: linha a linha, com dicionarios"""
    n = s1 - s0; num, den = np.zeros((n, 36)), np.zeros((n, 36)); est = np.zeros((2, 16)); ops = collections.defaultdict(list); rec = collections.Counter(); vivas = 0
    for a in ATIVOS:
        for modo in ('base', 'estresse'):
            pern = {}; R = {}
            for l in saidas[a, modo]:
                v = l.rstrip('\n').split(';')
                if v[0] == 'E' and v[4] == 'ELEGIVEL': pern[v[2]] = int(v[1])
                elif v[0] == 'T':
                    if (v[2], v[3]) in R: raise SystemExit('duas operacoes da mesma pernada e celula: ' + l)
                    R[v[2], v[3]] = float(v[9]); 
                    if modo == 'base': ops[a, int(v[2][1:].split('-')[0]), v[3]].append((int(v[11]), -int(v[2].split('-')[1]), int(v[1]), float(v[9]), abs(float(v[4]) - float(v[5]))))
                elif v[0] == 'X' and modo == 'base': vivas += v[4] == 'aberta'
                elif v[0] == 'E' and v[4] in ('FIM', 'RECUSA') and modo == 'base' and v[3][-3:] not in DES: rec[a, v[3], v[5]] += 1
            for p, ms in pern.items():
                w = sem_de(ms) - s0
                if not 0 <= w < n: continue
                tf = int(p[1:].split('-')[0])
                for j, (ca, ct, cn) in enumerate(CEL):
                    if ca != a or ct != tf: continue
                    r = R.get((p, cn))
                    if modo == 'estresse':
                        if r is not None: est[0, j] += r; est[1, j] += 1
                        continue
                    if r is not None: num[w, j] += r; den[w, j] += 1
                    num[w, 16 + j] += (r or 0) - sum(R.get((p, cn + d), 0) for d in DES) / 4; den[w, 16 + j] += 1
                    if cn == 'C': k = 32 + C2.index((a, tf)); num[w, k] += (r or 0) - R.get((p, 'A2'), 0); den[w, k] += 1
    return num, den, est, ops, rec, vivas


def agrega2(saidas, s0, s1):
    """caminho 2: tabelas do pandas, sem usar nada do caminho 1 alem da ordem das celulas"""
    import pandas as pd
    X = []; P = []
    for (a, modo), L in saidas.items():
        d = pd.Series(L).str.strip().str.split(';', expand=True).reindex(columns=range(12)); e = d[(d[0] == 'E') & (d[4] == 'ELEGIVEL')]; P.append(pd.DataFrame(dict(a=a, modo=modo, id=e[2], sem=(e[1].astype('int64') - 345600000) // 604800000 - s0))); t = d[d[0] == 'T']; X.append(pd.DataFrame(dict(a=a, modo=modo, id=t[2], cel=t[3], r=t[9].astype(float))))
    P = pd.concat(P); P = P[(P['sem'] >= 0) & (P['sem'] < s1 - s0)].copy(); P['tf'] = P.id.str.extract(r'^[CV](\d+)-')[0].astype(int); M = P.merge(pd.concat(X), on=['a', 'modo', 'id'], how='left'); idx = range(s1 - s0); num = []; den = []; est = np.zeros((2, 16)); D = []
    larg = M.pivot_table(index=['modo', 'a', 'tf', 'id', 'sem'], columns='cel', values='r', aggfunc='sum', dropna=True); todos = pd.MultiIndex.from_frame(P[['modo', 'a', 'tf', 'id', 'sem']]); larg = larg.reindex(todos)
    for a, tf, n in CEL:
        g = lambda m, c: larg.loc[(larg.index.get_level_values(0) == m) & (larg.index.get_level_values(1) == a) & (larg.index.get_level_values(2) == tf)].reindex(columns=[c])[c]
        b = g('base', n); s = b.index.get_level_values(4); por = lambda v: v.groupby(s).sum().reindex(idx, fill_value=0).to_numpy(float); num.append(por(b.fillna(0))); den.append(por(b.notna().astype(float))); c = b.fillna(0) - pd.concat([g('base', n + x).fillna(0) for x in DES], axis=1).mean(axis=1); D.append((por(c), por(c * 0 + 1))); e = g('estresse', n).dropna(); est[:, len(num) - 1] = e.sum(), len(e)
        if n == 'C': D.append((por(b.fillna(0) - g('base', 'A2').fillna(0)), por(b.fillna(0) * 0 + 1), 1))
    c1 = [x for x in D if len(x) == 2]; c2 = [x for x in D if len(x) == 3]; return np.array(num + [x[0] for x in c1] + [x[0] for x in c2]).T, np.array(den + [x[1] for x in c1] + [x[1] for x in c2]).T, est


def uma_por_vez(ops):
    """uma posicao por vez na celula; entradas no mesmo instante: fica a pernada de rompimento mais recente"""
    livre = -1; fica = []
    for ent, _, sai, r, s in sorted(ops):
        if ent >= livre: fica.append((ent, sai, r, s)); livre = sai
    return fica


def resumo(f, dias):
    if not f: return dict(operacoes=0)
    r = np.array([x[2] for x in sorted(f, key=lambda x: x[1])]); c = np.r_[0, np.cumsum(r)]; k = m = 0
    for x in r: k = k + 1 if x < 0 else 0; m = max(m, k)
    g, p = r[r > 0].sum(), -r[r < 0].sum(); return dict(operacoes=len(r), por_dia=len(r) / dias, acerto=float((r > 0).mean()), soma_R=float(r.sum()), queda_R=float((np.maximum.accumulate(c) - c).max()), fator=float(g / p) if p else None, perdas_seguidas=m)


def decide(num, den, est, sorteios=E.SORT):
    W = E.pesos(len(num), sorteios); th, li, c, ep = E.avalia(num, den, W); n = den[:, :16].sum(0); bl = E.blocos_ativos(den[:, :16]); me = np.where(est[1] > 0, est[0] / np.maximum(est[1], 1), np.nan)
    ok = (np.nan_to_num(li[:16], nan=-1) > 0) & (np.nan_to_num(li[16:32], nan=-1) > 0) & (np.nan_to_num(me, nan=-1) > 0) & (n >= E.MIN_OP) & (bl >= E.MIN_BL); o = sorted(np.flatnonzero(ok), key=lambda j: (-li[j], -th[16 + j], -n[j]))[:2]; k = len(o); sm = {int(j): max(E.semanas_confirmacao(th[i], ep[i], len(num), k) for i in (j, 16 + j)) for j in o}
    return dict(medida=th, limite=li, quantil=c, erro=ep, n=n, blocos=bl, estresse=me, passa=ok, escolhidas=[int(x) for x in o], semanas={j: ('sem como confirmar em um ano' if v > 52 else max(26, v)) for j, v in sm.items()})


def testes(motor):
    C = importlib.import_module('75_t034_conferencia'); ok = [0, 0]

    def T(q, n, d=''): ok[0 if q else 1] += 1; print('PASSOU' if q else 'FALHOU', n, '|', d)
    # caso feito a mao: 3 semanas, a do meio vazia; duas pernadas no mesmo instante; controle sem entrada; pernada fora do periodo
    h = lambda s, x=0: SEG + s * SEMANA + x; L = [f'E;{h(0, 5)};C1-100;-;ELEGIVEL;1', f'E;{h(0, 5)};V1-160;-;ELEGIVEL;1', f'E;{h(2, 5)};C1-200;-;ELEGIVEL;1', f'E;{h(3, 5)};C1-300;-;ELEGIVEL;1', f'E;{h(2, 9)};C15-900;-;ELEGIVEL;1']
    t = lambda id, cel, r, env, ent, sai: f'T;{sai};{id};{cel};100;99;103;0;alvo;{r};{env};{ent}'
    L += [t('C1-100', 'A2', 2.0, h(0, 10), h(0, 20), h(0, 90)), t('V1-160', 'A2', -1.0, h(0, 10), h(0, 20), h(0, 50)), t('C1-200', 'A2', -1.0, h(2, 10), h(2, 20), h(2, 90)), t('C1-300', 'A2', 9.0, h(3, 10), h(3, 20), h(3, 90)), t('C1-100', 'A2+10', 1.0, h(0, 10), h(0, 20), h(0, 90)), t('C1-100', 'C', 0.5, h(0, 10), h(0, 20), h(0, 90)), f'X;{h(3, 99)};C1-300;C;aberta']
    S = {('BTC', 'base'): L, ('BTC', 'estresse'): L[:5] + [t('C1-100', 'A2', 1.5, h(0, 10), h(0, 20), h(0, 90))], ('XAU', 'base'): [L[0]], ('XAU', 'estresse'): [L[0]]}; num, den, est, ops, rec, viv = agrega(S, 0, 3); j = CEL.index(('BTC', 1, 'A2')); k = CEL.index(('BTC', 1, 'C'))
    T(num[:, j].tolist() == [1, 0, -1] and den[:, j].tolist() == [2, 0, 1], 'media: soma e operacoes por semana, a do meio vazia e a pernada de fora ignorada', f'{num[:, j]} {den[:, j]}'); T(np.allclose(num[:, 16 + j], [2 - .25 - 1, 0, -1]) and den[:, 16 + j].tolist() == [2, 0, 1], 'contraste 1: controles sem entrada contam zero', str(num[:, 16 + j]))
    T(np.allclose(num[:, 32], [.5 - 2 + 1, 0, 1]) and den[:, 32].tolist() == [2, 0, 1], 'contraste 2: C menos A2, sem entrada conta zero', str(num[:, 32])); T(est[:, j].tolist() == [1.5, 1] and viv == 1 and num[:, k].sum() == .5, 'estresse e posicoes abertas no fim separados'); f = uma_por_vez(ops['BTC', 1, 'A2']); T([x[2] for x in f] == [-1.0, -1.0, 9.0], 'duas no mesmo instante, uma posicao por vez: fica a pernada mais recente; media isolada segue com as duas', str([x[2] for x in f]))
    a2 = agrega2(S, 0, 3); T(np.allclose(num, a2[0]) and np.allclose(den, a2[1]) and np.allclose(est, a2[2]), 'caso feito a mao: os dois agregadores iguais'); T(num.shape == (3, 36), '16 medias, 16 contrastes 1 e 4 contrastes 2')
    # medicao completa em 24 semanas inventadas, dois ativos
    g = np.random.default_rng(5); S = {}; n = 750000; t0 = int(np.datetime64('2026-02-02T00:00').astype('int64') * 60000); t0 = SEG + sem_de(t0) * SEMANA; ps = []; dr = tempfile.mkdtemp()
    for a, p0, dp in (('BTC', 60000, 6.0), ('XAU', 3500, .35)):
        tt = t0 + np.cumsum(g.exponential(19300, n).astype(np.int64)); tt = tt[tt < t0 + 24 * SEMANA]; b = np.round(p0 + np.cumsum(g.normal(0, dp, len(tt))), 2); q = np.round(b + dp * .3, 2); fn = f'{dr}/{a}.csv'; open(fn, 'w').write('\n'.join(f'{x},{y:.2f},{z:.2f}' for x, y, z in zip(tt, b, q)) + '\n')
        for modo, e in (('base', '1'), ('estresse', '1.5')): ps.append(((a, modo), subprocess.Popen(f'{motor} {fn} {e} > {dr}/{a}_{modo}.txt', shell=True)))
    for k_, p in ps: p.wait(); S[k_] = open(f'{dr}/{k_[0]}_{k_[1]}.txt').readlines()
    s0 = sem_de(t0); num, den, est, ops, rec, viv = agrega(S, s0, s0 + 24); a2 = agrega2(S, s0, s0 + 24); T(np.allclose(num, a2[0]) and np.allclose(den, a2[1]) and np.allclose(est, a2[2]), '24 semanas, dois ativos: os dois agregadores iguais', f'{int(den[:, :16].sum())} operacoes, {int(den[:, 16:32].sum())} pares, {int(est[1].sum())} no estresse')
    d1, d2 = decide(num, den, est, 2000), decide(*a2, 2000); T(np.allclose(d1['limite'], d2['limite'], equal_nan=True) and d1['escolhidas'] == d2['escolhidas'] and not d1['passa'].any(), 'preco ao acaso com custo: nada passa, decisao igual', f"maior limite inferior {np.nanmax(d1['limite'][:16]):+.3f}R"); e = lambda m: sorted((l.split(';')[1], l.split(';')[2]) for l in S['XAU', m] if ';ELEGIVEL;' in l); T(e('base') == e('estresse'), 'estresse: mesmas pernadas nas mesmas horas', f"{len(e('base'))}")
    u = uma_por_vez(ops['XAU', 1, 'A1']); T(len(u) < len(ops['XAU', 1, 'A1']) and all(x[1] <= y[0] for x, y in zip(u, u[1:])), 'uma posicao por vez: sem sobreposicao', f"{len(ops['XAU', 1, 'A1'])} isoladas, {len(u)} possiveis")
    num2, den2, est2 = num.copy(), den.copy(), est.copy(); den2 = np.tile(den2, (4, 1)); num2 = np.random.default_rng(3).normal(0, 1, den2.shape) * np.sqrt(den2) - .1 * den2; num2[:, 0] = den2[:, 0] * .4 + np.random.default_rng(1).normal(0, 1, 96); num2[:, 16] = den2[:, 16] * .3 + np.random.default_rng(2).normal(0, 1, 96); est2[0, 0] = est2[1, 0] * .3; d = decide(num2, den2, est2, 2000); T(d['escolhidas'] == [0], 'vantagem plantada em uma celula: so ela passa', str(d['semanas'])); est2[0, 0] *= -1; T(not decide(num2, den2, est2, 2000)['passa'].any(), 'a mesma celula com estresse negativo: nao passa')
    print('TOTAL:', *ok); return ok[1]


def mede(pasta, ini, fim):
    trava = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../colaboracao/decisoes/T034_congelado.md')
    if not os.path.exists(trava): raise SystemExit('T034 nao congelada: falta colaboracao/decisoes/T034_congelado.md com o aprovo de Codex e Meta. Nada foi medido.')
    ms = lambda x: int(np.datetime64(x).astype('datetime64[ms]').astype('int64')); s0, s1 = -(-(ms(ini) - SEG) // SEMANA), sem_de(ms(fim)); S = {(a, m): open(f'{pasta}/{a}_{m}.txt').readlines() for a in ATIVOS for m in ('base', 'estresse')}; A = agrega(S, s0, s1); B = agrega2(S, s0, s1); assert all(np.allclose(x, y) for x, y in zip(A[:3], B)), 'agregadores diferentes'
    d = decide(*A[:3]); print('celula; operacoes; media R; limite; contraste 1; limite; estresse; passa')
    for j, nm in enumerate(NOMES): print(f"{nm}; {int(d['n'][j])}; {d['medida'][j]:+.3f}; {d['limite'][j]:+.3f}; {d['medida'][16 + j]:+.3f}; {d['limite'][16 + j]:+.3f}; {d['estresse'][j]:+.3f}; {d['passa'][j]} | uma por vez: {resumo(uma_por_vez(A[3][CEL[j]]), (s1 - s0) * 7)}")
    for i, (a, tf) in enumerate(C2): print(f"C - A2 {a} M{tf}: {d['medida'][32 + i]:+.3f}; limite {d['limite'][32 + i]:+.3f}")
    print('escolhidas', [NOMES[j] for j in d['escolhidas']], d['semanas'], '| abertas no fim', A[5]); print(A[4].most_common())


if __name__ == '__main__': sys.exit(testes(sys.argv[2]) > 0 if sys.argv[1] == 'teste' else mede(*sys.argv[2:5]))
