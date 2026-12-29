#!/usr/bin/env python3
"""5o parecer: relatorios. Uso: 28_relatorio_g.py sinal | grade | peso"""
import sys, importlib, pickle, os; sys.path.insert(0, 'pesquisa'); from lab import *
B = os.environ['B']; ATS = ('BTCUSDm', 'ETHUSDm', 'XAUUSDm'); TFS = (1, 5, 15, 30, 60, 240); nt = lambda m: f'M{m}' if m < 60 else f'H{m // 60}'; L = lambda p, a, m: pickle.load(open(f'{B}/{p}_{a}_{m}.pkl', 'rb'))
def sinal():
    import importlib; Q = importlib.import_module('26_qualidade_sinal'); Z = {(a, m): L('g26', a, m) for a in ATS for m in TFS}
    print('A) CUSTO: spread medio em ATR do proprio tempo [2023-jun25 | jul25-nov26]'); [print(f'  {nt(m):<4}', '  '.join(f"{a[:3]} {Z[a, m]['custo'][0][0]:.3f} | {Z[a, m]['custo'][1][0]:.3f}" for a in ATS)) for m in TFS]
    print('\nB) SINAL SEM STOP NEM ALVO: avanco medio do preco a favor, em ATR (preco medio, sem custo), apos N velas; t; e o custo'); 
    for k in Z['BTCUSDm', 1]['retorno']:
        if k[1] or k[2] < 0: continue
        for m in TFS:
            print(f'  {k[0]:<24}{nt(m):<4}', end='')
            for h in Q.HZ:
                v = np.sum([Z[a, m]['retorno'][k[0], z, d][h] for a in ATS for z in (0, 1) for d in (1, -1)], axis=0); r = v[1] / v[0]; print(f' {h}v {r:+.3f} (t {r / np.sqrt(v[2]) * v[0] / (1 + 0 * h):+.1f})', end='')
            v2 = [np.sum([Z[a, m]['retorno'][k[0], z, d][12] for a in ATS for d in (1, -1)], axis=0) for z in (0, 1)]; print(f' | custo {v[3] / v[0]:.3f} | n {int(v[0])} | 12v por periodo {v2[0][1] / v2[0][0]:+.3f} {v2[1][1] / v2[1][0]:+.3f}')
    print('\nC) COMPRA x VENDA, 12 velas, por ativo (forca 6 transicao): ATR a favor [per1|per2]')
    for m in TFS: print(f'  {nt(m):<4}', '  '.join(a[:3] + ' ' + ' '.join(('C' if d > 0 else 'V') + ' ' + '|'.join(f"{Z[a, m]['retorno']['forca 6 transicao', z, d][12][1] / Z[a, m]['retorno']['forca 6 transicao', z, d][12][0]:+.3f}" for z in (0, 1)) for d in (1, -1)) for a in ATS))
    print('\nD) MFE/MAE em ATR (48 velas), stops e alvos originais; "prematuro" = estopada que depois tocou o alvo antes de cair mais 1 ou 2 ATR')
    for k in ('forca 6 transicao', 'forca 6 transicao SORTEIO', 'forca 12 reentrada', 'forca 12 reentrada SORTEIO'):
        for m in TFS:
            x = np.vstack([Z[a, m]['exc'][k] for a in ATS]); s = x[x[:, 2] == 1]; print(f"  {k:<28}{nt(m):<4} n {len(x):7d} MFE med {np.median(x[:, 0]):.2f} MAE med {np.median(x[:, 1]):.2f} | estopadas {100 * len(s) / len(x):.0f}%, em ate 3 velas {100 * (s[:, 5] <= 3 * m).mean():.0f}% | prematuras +1ATR {100 * (s[:, 3] == 1).mean():.1f}% +2ATR {100 * (s[:, 4] == 1).mean():.1f}% | alvo/stop {np.median(x[:, 7]):.1f}")
    print('\nE) CORRELACAO entre itens da nota (M15, media dos ativos), pares acima de 0,5'); C = np.mean([Z[a, 15]['corr'] for a in ATS], axis=0); print('  ', '; '.join(f'{Q.NOMES[i]} x {Q.NOMES[j]} {C[i, j]:.2f}' for i in range(10) for j in range(i + 1, 10) if abs(C[i, j]) > .5)); w = np.linalg.eigvalsh(C)[::-1]; print('   variancia explicada por 1, 2, 3 fatores:', (np.cumsum(w) / 10)[:3].round(2), 'fatores efetivos', round(1 / ((w / 10) ** 2).sum(), 1))
    print('\nF) CONTRIBUICAO ISOLADA de cada item, 12 velas: ATR a favor (t), media dos 3 ativos [per1 | per2]')
    for i in range(10): print(f'  {Q.NOMES[i]:<18}', '  '.join(nt(m) + ' ' + ' | '.join(f"{np.mean([Z[a, m]['contrib'][z][0][i, 0] for a in ATS]):+.3f}({np.sum([Z[a, m]['contrib'][z][0][i, 1] for a in ATS]) / 3 ** .5:+.1f})" for z in (0, 1)) for m in TFS))
def tab():
    R = []; 
    for m in TFS:
        Z = [L('g25', a, m) for a in ATS]
        for k in Z[0]:
            V = np.array([z[k] for z in Z]); R.append((m,) + k + (V,))
    return R
def st(o): n, s, q = o[0], o[1], o[2]; r = s / max(n, 1); return n, r, r / max(1e-9, np.sqrt(max(q / max(n, 1) - r * r, 1e-9) / max(n, 1))), o[3] / max(n, 1), 100 * o[4] / max(n, 1), o[5] / max(o[6], 1e-9)
def grade():
    R = tab(); ix = {r[:-1]: r[-1] for r in R}; d1, d2 = 912, 518; ST = list(dict.fromkeys(r[4] for r in R)); AL = list(dict.fromkeys(r[5] for r in R)); T = lambda k: st(ix[k].sum((0, 1, 2)))
    print(len(R), 'combinacoes'); base = 'forca 6 transicao'
    for tit, i in (('bruto (sem spread)', 3), ('liquido', 1)):
        print(f'\nG) STOP x ALVO, {base}, a mercado: {tit} em R'); 
        for m in TFS:
            print(f'  {nt(m)}'.ljust(26), ' '.join(f'{a:>12}' for a in AL)); [print('   ', f'{s:<22}', ' '.join(f"{T((m, base, '-', 'mercado', s, a, '-'))[i]:+12.3f}" for a in AL)) for s in ST]
    D = pd.DataFrame([dict(mn=r[0], sinal=r[1], conf=r[2], entrada=r[3], stop=r[4], alvo=r[5], filtro=r[6], **dict(zip('n1 R1 t1 b1 a1 pf1'.split(), st(r[7][:, 0].sum((0, 1))))), **dict(zip('n2 R2 t2 b2 a2 pf2'.split(), st(r[7][:, 1].sum((0, 1)))))) for r in R]); D['dia'] = (D.n1 + D.n2) / (d1 + d2); D['R'] = (D.R1 * D.n1 + D.R2 * D.n2) / (D.n1 + D.n2); D['b'] = (D.b1 * D.n1 + D.b2 * D.n2) / (D.n1 + D.n2); D.to_pickle(f'{B}/g28.pkl')
    print('\nH) melhor combinacao de stop/alvo (escolhida no periodo 1) por tempo, entrada e confirmacao: R per1 -> per2 [op/dia]')
    for tit, col in (('entrada', 'entrada'), ('filtro', 'filtro'), ('sinal', 'sinal')):
        for m in TFS:
            print('  ' + nt(m))
            for v in D[col].unique():
                for c in ('-', 'H1+H4'):
                    x = D[(D.mn == m) & (D[col] == v) & (D.conf == c) & (D.n1 > 200)]; x = x[(x.filtro == '-')] if col == 'entrada' else x[x.entrada == 'mercado']
                    if col != 'sinal': x = x[x.sinal == base]
                    if len(x): y = x.loc[x.R1.idxmax()]; print(f"     {v:<28}{c:<6} media {x.R.mean():+.3f} (bruto {x.b.mean():+.3f}) | melhor {y.stop}/{y.alvo}: {y.R1:+.3f} -> {y.R2:+.3f} [{y.dia:.1f}]")
    D = D[(D.n1 >= 200) & (D.n2 >= 100)]; print(f'\nI) {len(D)} com amostra; positivas per1 {(D.R1 > 0).sum()}, nos dois {((D.R1 > 0) & (D.R2 > 0)).sum()}'); c = 'mn sinal conf entrada stop alvo filtro dia R1 t1 R2 t2 R b'.split(); pd.set_option('display.width', 260); pd.set_option('display.max_colwidth', 30)
    for tit, x in (('M1-M15', D[D.mn <= 15]), ('M1-H1, 10 a 25/dia', D[(D.mn <= 60) & D.dia.between(10, 25)]), ('M1-H1, 3 a 10/dia', D[(D.mn <= 60) & D.dia.between(3, 10)]), ('M1-H1, 1 a 3/dia', D[(D.mn <= 60) & D.dia.between(1, 3)]), ('H4', D[D.mn == 240])):
        u = x.sort_values('t1', ascending=False).head(50); print(f'\n  {tit}: {len(x)}; positivas per1 {(x.R1 > 0).sum()}, dois periodos {((x.R1 > 0) & (x.R2 > 0)).sum()}, t1>2 {(x.t1 > 2).sum()}; 50 melhores {u.R1.mean():+.3f} -> {u.R2.mean():+.3f}'); print(x.sort_values('R1', ascending=False)[c].head(5).round(3).to_string(index=False)); print('   melhor nos dois juntos:'); print(x.sort_values('R', ascending=False)[c].head(3).round(3).to_string(index=False))
    print('\nJ) POR ATIVO E POR LADO: melhor configuracao do periodo 1 (minimo 200 op), M1-H1, com 3+/dia por ativo ou 1+/dia; resultado no periodo 2')
    for ia, a in enumerate(ATS):
        for il, lado in ((None, 'compra+venda'), (0, 'so compra'), (1, 'so venda')):
            for mi in (1, 3):
                y = []
                for r in R:
                    if r[0] > 60: continue
                    V = r[7][ia]; o1, o2 = (V[z].sum(0) if il is None else V[z, il] for z in (0, 1))
                    if o1[0] >= max(200, mi * d1) and o2[0] >= 50: y.append((st(o1)[1], st(o2)[1], st(o1)[2], r[:7], (o1[0] + o2[0]) / 1430))
                y.sort(key=lambda q: -q[0]); 
                if y: print(f"  {a[:3]} {lado:<13}{mi}+/dia: {len(y)} testadas, + per1 {sum(q[0] > 0 for q in y)}, + nos dois {sum(q[0] > 0 and q[1] > 0 for q in y)}; 20 melhores {np.mean([q[0] for q in y[:20]]):+.3f} -> {np.mean([q[1] for q in y[:20]]):+.3f}; no 1 {y[0][0]:+.3f} -> {y[0][1]:+.3f} {y[0][3]} {y[0][4]:.1f}/dia")
def peso():
    for m in (5, 15, 30, 60, 240):
        if not os.path.exists(f'{B}/g27_{m}.pkl'): continue
        res, cor = pickle.load(open(f'{B}/g27_{m}.pkl', 'rb')); print(nt(m), {f'{k[0]} {k[1][:3]}': round(float(v), 3) for k, v in cor.items()}); 
        for var in dict.fromkeys(k[0] for k in res):
            for rg in dict.fromkeys(k[1] for k in res):
                x = {k[2:]: (st(o[0].sum(0)), st(o[1].sum(0)), st(o.sum((0, 1)))) for k, o in res.items() if k[:2] == (var, rg)}; bst = max(x, key=lambda q: x[q][0][1] if x[q][0][0] > 50 else -9); w = x[bst]; o = x['original', 'TP2']; print(f"   {var:<36}{rg:<22} original {o[2][1]:+.3f} [{o[2][0] / 1065:.1f}/dia] | melhor de 2024-jun25 {bst}: {w[0][1]:+.3f} -> {w[1][1]:+.3f} (t {w[1][2]:+.1f}) [{w[2][0] / 1065:.1f}/dia] | positivas nos dois: {sum(v[0][1] > 0 and v[1][1] > 0 for v in x.values())}/7")
if __name__ == '__main__': globals()[{'sinal': 'sinal', 'grade': 'grade', 'peso': 'peso'}[sys.argv[1]]]()
