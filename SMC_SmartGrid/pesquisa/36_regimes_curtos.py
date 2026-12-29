#!/usr/bin/env python3
"""V1.40: escolher o modulo pelo regime ajuda? Regime no H1 ja fechado: alta, baixa ou lateral (ADX 22 e EMA 50) x volatilidade alta ou baixa (ATR contra a media de 500 velas).
Carteira refeita a cada trimestre so com as 78 semanas anteriores: com e sem separar por regime, mesma regra de escolha e mesma frequencia alvo."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); Q = importlib.import_module('33_triagem_curtos'); C = Q.C; np, pd = Q.np, Q.pd
from concurrent.futures import ProcessPoolExecutor as PP
SAI = ('EST 2R', 'ATR2 2R', 'ATR3 2R', 'ATR2 trailing'); REG = ['alta/vol alta', 'alta/vol baixa', 'baixa/vol alta', 'baixa/vol baixa', 'lateral/vol alta', 'lateral/vol baixa']
def f(z):
    at, mn = z; E = C.carrega(at, custo=C.HOJE[at]); b, g = C.velas(E, mn), C.velas(E, 60); X, x = C.sinais(b); e = C.ema(g['c'], 50); tr = np.where(g['adx'] < 22, 2, np.where(g['c'] > e, 0, 1)); vb = g['atr'] / g['c'] < C.sma(g['atr'] / g['c'], 500); rg = C.maior(b, g, tr * 2 + vb).astype(int); fl = [np.zeros(len(E), np.int8)] * 3; o = []
    for fam, s in X.items():
        P = Q.prepara(E, b, s, b['atr'], Q.estrut(b, s), np.zeros(len(s))); i, d, J = P[:3]
        if len(i) < 60: continue
        for nm in SAI:
            R, X_, fr = Q.roda(E, P, fl, nm)
            for k in range(-1, 6): u = C.fila(J, X_, R, np.ones(len(i), bool) if k < 0 else rg[i] == k, .15, fr); w, n = Q.soma(E, J, R, u) if len(u) else (np.zeros(204), np.zeros(204)); o.append((at, mn, fam, nm, k, w, n))
    return o
if __name__ == '__main__':
    with PP(4) as ex: Z = [y for x in ex.map(f, [(a, m) for m in (5, 15, 30, 60) for a in C.ATIVOS]) for y in x]
    I = pd.DataFrame([z[:5] for z in Z], columns=['at', 'mn', 'fam', 'saida', 'reg']); W = np.array([z[5] for z in Z], float); N = np.array([z[6] for z in Z], float); sem = pd.date_range('2023-01-02', periods=204, freq='7D'); an = sem.year
    print('melhor modulo por regime, escolhido em 2023-24 (media das 4 saidas e 3 ativos) e o que fez depois')
    for k in range(6):
        g = I[I.reg == k]; r = []
        for (mn, fam), h in g.groupby(['mn', 'fam']): w, n = W[h.index].sum(0), N[h.index].sum(0); a = an <= 2024; r.append((w[a].sum() / max(n[a].sum(), 1), n[a].sum() / 4, mn, fam, w[~a].sum() / max(n[~a].sum(), 1)))
        r = sorted([x for x in r if x[1] > 80], reverse=True); print(f'  {REG[k]:<18}', ' | '.join(f'{x[3]} M{x[2]}: {x[0]:+.2f} -> {x[4]:+.2f}' for x in r[:3]), f'| todos os {len(r)}: {np.mean([x[0] for x in r]):+.3f} -> {np.mean([x[4] for x in r]):+.3f}, correlacao {np.corrcoef([x[0] for x in r], [x[4] for x in r])[0, 1]:+.2f}')
    for nome, m in (('SEM regime', I.reg == -1), ('COM regime', I.reg >= 0)):
        J = I[m].reset_index(drop=True); w, n = W[m], N[m]; ch = (J['at'] + J.mn.astype(str) + J.fam + J.reg.astype(str)).values
        for alvo in (3, 5, 10):
            r, q = np.zeros(204), np.zeros(204)
            for a in range(78, 204, 13):
                x = w[:, a - 78:a]; nn = n[:, a - 78:a].sum(1); t = np.where(nn >= 40, x.mean(1) / np.maximum(x.std(1), 1e-9) * 78 ** .5, -9); us = set(); so = 0
                for i in np.argsort(-t):
                    if t[i] <= 0 or so >= alvo: break
                    if ch[i] in us: continue
                    us.add(ch[i]); so += nn[i] / 546; r[a:a + 13] += w[i, a:a + 13]; q[a:a + 13] += n[i, a:a + 13]
            z, u = r[78:], q[78:]; print(f'{nome}, alvo {alvo}/dia: {u.sum() / len(u) / 7:.1f}/dia {z.sum() / u.sum():+.3f}R t {z.mean() / z.std() * len(z) ** .5:+.1f}')
