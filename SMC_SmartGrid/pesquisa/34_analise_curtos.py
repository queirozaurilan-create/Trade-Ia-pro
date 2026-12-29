#!/usr/bin/env python3
"""V1.40: leitura da triagem. Protocolo fixado antes de olhar: escolha em 2023-24, conferencia em 2025, teste em 2026; 2018-22 fica trancado para 35_prova_trancada.py.
Uso: 34_analise_curtos.py geral | familias | frequencia"""
import os, glob, sys, numpy as np, pandas as pd
O = os.environ['B'] + '/cur/'; COL = ['at', 'parte', 'T', 'M', 'L', 'fam', 'gat', 'ctx', 'hora', 'lim', 'saida']; SEM = pd.date_range('2023-01-02', periods=204, freq='7D'); D, V, T = (SEM.year <= 2024), (SEM.year == 2025), (SEM.year >= 2026); PER = {'2023-24': D, '2025': V, '2026': T}
def le():
    I, W, N = [], [], []
    for p in sorted(glob.glob(O + '[AB]_*.npz')): z = np.load(p); I.append(pd.read_pickle(p[:-3] + 'pkl')); W.append(z['W']); N.append(z['N'])
    I = pd.concat(I, ignore_index=True); I.columns = COL; I['tempo'] = np.where(I.parte == 'A', 'M' + I['T'].astype(str), 'x'); b = (I.parte == 'B').values; nm = lambda x: x.map({240: 'H4', 60: 'H1', 15: 'M15', 5: 'M5', 2: 'M2', 1: 'M1'}); I.loc[b, 'tempo'] = nm(I['T'][b]) + '+' + nm(I['M'][b]) + '+' + nm(I['L'][b]); return I, np.concatenate(W), np.concatenate(N)
R_ = lambda W, N, m: W[:, m].sum(1) / np.maximum(N[:, m].sum(1), 1)
def t_(W, m): x = W[:, m]; s = x.std(1, ddof=1); return x.mean(1) / np.where(s > 0, s, 1) * m.sum() ** .5
if __name__ == '__main__':
    I, W, N = le(); modo = sys.argv[1]
    for k, m in PER.items(): I['R' + k] = R_(W, N, m); I['n' + k] = N[:, m].sum(1)
    I['dia'] = N.sum(1) / (204 * 7); I['t'] = t_(W, D)
    if modo == 'geral':
        print(len(I), 'configuracoes'); I['faixa'] = pd.cut(I.dia, [0, .3, 1, 3, 5, 10, 20, 1e9], labels=['<0,3', '0,3-1', '1-3', '3-5', '5-10', '10-20', '>20'])
        def q(g): ok = (g['n2023-24'] >= 60) & (g['n2025'] >= 20) & (g['n2026'] >= 20); g = g[ok]; p = g['R2023-24'] > 0; tr = p & (g['R2025'] > 0) & (g['R2026'] > 0); return pd.Series(dict(n=len(g), mediaR=g['R2023-24'].mean(), pos_D=100 * p.mean() if len(g) else 0, pos3=100 * tr.mean() if len(g) else 0, corr_D_V=g['R2023-24'].corr(g['R2025']), corr_D_T=g['R2023-24'].corr(g['R2026'])))
        for c in ('tempo', 'faixa', 'at'): print('\n' + I.groupby(c, observed=True)[list(I.columns)].apply(q).round(3).to_string())
        # reality check: melhor t da escolha contra o melhor t de semanas sorteadas com media zero (mesma correlacao entre configuracoes)
        rg = np.random.default_rng(1); g = (I['n2023-24'] >= 100).values; X = W[g][:, D].astype(np.float32); X -= X.mean(1, keepdims=True); s = X.std(1, ddof=1); s = np.where(s > 0, s, 1); n = X.shape[1]; C = np.stack([np.bincount(rg.integers(0, n, n), minlength=n) for _ in range(300)], 1).astype(np.float32); Z = (X @ C) / (s[:, None] * n ** .5); mxx = Z.max(0)
        print(f"\nmelhor t em 2023-24: {I.t[g].max():.2f}; melhor t do acaso com {g.sum()} tentativas: mediana {np.median(mxx):.2f}, 95% {np.quantile(mxx, .95):.2f}"); [print(f'  t > {c}: observadas {(I.t[g] > c).sum()}, acaso {(Z > c).sum(0).mean():.0f} (95%: {np.quantile((Z > c).sum(0), .95):.0f})') for c in (1.5, 2., 2.5, 3.)]
        b = I[(I['n2023-24'] >= 100) & (I['n2025'] >= 30) & (I['n2026'] >= 30)]
        for nm, x in (('todas', b), ('sem H1 (M1 a M30)', b[(b.parte == 'B') | (b['T'] < 60)])):
            for k in (20, 100, 1000): y = x.nlargest(k, 't'); print(f"  {nm}: {k} melhores por t: 2023-24 {y['R2023-24'].mean():+.3f}R -> 2025 {y['R2025'].mean():+.3f}R ({100 * (y['R2025'] > 0).mean():.0f}% pos) -> 2026 {y['R2026'].mean():+.3f}R ({100 * (y['R2026'] > 0).mean():.0f}% pos)")
        d = pd.concat([pd.read_pickle(p) for p in glob.glob(O + 'D_*.pkl')]); d.columns = ['at', 'mn', 'fam', 'min', 'n', 'bps', 'atr', 'custo_atr']; d['w'] = d.bps * d.n; g = d[d['min'] == 60].groupby(['fam', 'mn']).agg(w=('w', 'sum'), n=('n', 'sum')); print('\nganho bruto da direcao em 60 min, em 0,01% do preco (custo de hoje: BTC 1,2 ETH 4,5 ouro 0,7)\n' + (g.w / g.n).unstack().round(2).to_string())
    if modo == 'familias':
        g = I.groupby(COL[:-1] + ['tempo'], sort=False); a = g.agg(k=('saida', 'size'), D=('R2023-24', 'mean'), V=('R2025', 'mean'), T26=('R2026', 'mean'), pD=('R2023-24', lambda x: (x > 0).mean()), dia=('dia', 'median'), t=('t', 'median'), nd=('n2023-24', 'median')).reset_index(); a = a[(a.k >= 14) & (a.nd >= 80)]; print(len(a), 'familias (media das 18 saidas)')
        for nm, x in (('M1 a M30 e combinacoes', a[(a.parte == 'B') | (a['T'] < 60)]), ('H1', a[(a.parte == 'A') & (a['T'] == 60)])): print(f'\n{nm}: {len(x)}; positivas 23-24 {(x.D > 0).sum()}, nos tres {((x.D > 0) & (x.V > 0) & (x.T26 > 0)).sum()}; corr D-V {x.D.corr(x.V):+.2f} D-26 {x.D.corr(x.T26):+.2f}'); print(x.sort_values('t', ascending=False).head(25)[['at', 'tempo', 'fam', 'gat', 'ctx', 'hora', 'lim', 'D', 'V', 'T26', 'pD', 't', 'dia']].round(2).to_string(index=False))
    if modo == 'frequencia':
        # carteira que se refaz a cada trimestre so com os 12 ou 18 meses anteriores: escolhe grupos ate a frequencia desejada; no maximo 1 configuracao por ativo+modulo+tempo
        base = ((I.parte == 'B') | (I['T'] < 60)).values & (N.sum(1) >= 60); J = I[base].reset_index(drop=True); X, Y = W[base], N[base]; chave = J.at_ if 'at_' in J else (J['at'] + J.tempo + J.fam + J.gat).values
        for jan in (52, 78):
            for alvo in (1, 3, 5, 10, 15, 20):
                r = np.zeros(204); q = np.zeros(204); mod = []
                for a in range(78, 204, 13):
                    m = slice(a - jan, a); x = X[:, m]; s = x.std(1, ddof=1); t = x.mean(1) / np.where(s > 0, s, 1) * jan ** .5; nn = Y[:, m].sum(1); t = np.where(nn >= jan * .7, t, -9); f = nn / (jan * 7); soma = 0; us = set(); esc = []
                    for i in np.argsort(-t)[:6000]:
                        if t[i] <= 0 or soma >= alvo: break
                        if chave[i] in us: continue
                        if esc and np.max([np.corrcoef(x[i], x[e])[0, 1] for e in esc[-40:]]) > .6: continue
                        us.add(chave[i]); esc.append(i); soma += f[i]
                    r[a:a + 13] = X[esc][:, a:a + 13].sum(0); q[a:a + 13] = Y[esc][:, a:a + 13].sum(0); mod.append(len(esc))
                z = r[78:]; u = q[78:]; eq = np.cumsum(z); an = SEM.year[78:]; print(f"janela {jan} sem, alvo {alvo:>2}/dia: feitas {u.sum() / len(u) / 7:4.1f}/dia, {np.mean(mod):.0f} modulos, {z.sum() / u.sum():+.3f}R por operacao, t {z.mean() / z.std(ddof=1) * len(z) ** .5:+.1f} | " + ' '.join(f'{y}: {z[an == y].sum() / max(u[an == y].sum(), 1):+.3f}' for y in (2024, 2025, 2026)) + f' | total {eq[-1]:+.0f}R, maior queda {(np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max():.0f}R', flush=True)
