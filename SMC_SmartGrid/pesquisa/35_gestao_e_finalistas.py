#!/usr/bin/env python3
"""V1.40: compara as saidas em pares (mesmas entradas) e escolhe os finalistas com 2023-26. Finalistas gravados em cur/finalistas.pkl ANTES de abrir 2018-22.
Criterio: media semanal das 18 saidas (nao a melhor saida); positiva em 2023-24, 2025 e 2026; >= 0,1 operacao/dia; ordem pelo t semanal; um por modulo+tempo."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); A = importlib.import_module('34_analise_curtos'); from importlib import reload; import numpy as np, pandas as pd
I, W, N = A.le(); CH = ['parte', 'T', 'M', 'L', 'tempo', 'fam', 'gat', 'ctx', 'hora']; ok = (I.lim == 9.).values; I, W, N = I[ok].reset_index(drop=True), W[ok], N[ok]; tot = N.sum(1)
print('SAIDAS, media em R das mesmas entradas (M5 a H1 e combinacoes): 23-24, 2025, 2026'); s = ((I.parte == 'B') | (I['T'] >= 5)) & (tot > 150); g = I[s].copy(); full = g.groupby(['at'] + CH).saida.transform('size') == 18; g = g[full]
for k, m in A.PER.items(): g[k] = A.R_(W[g.index], N[g.index], m)
g['pos'] = 100 * ((g[list(A.PER)] > 0).all(axis=1)); g['dia'] = tot[g.index] / 1428; print(g.groupby('saida')[list(A.PER) + ['pos', 'dia']].mean().sort_values('2026', ascending=False).round(3).to_string())
def junta(I, cols):
    k = I.groupby(cols, sort=False).ngroup().values; n = k.max() + 1; w = np.zeros((n, 204)); q = np.zeros((n, 204)); np.add.at(w, k, W[I.index]); np.add.at(q, k, N[I.index]); return I.drop_duplicates(cols)[cols].reset_index(drop=True), w, q
L = []
for nome, J, c in (('3 ativos', I, CH), ('por ativo', I, ['at'] + CH)):
    ne = J.groupby(c)['saida'].transform('size') >= (45 if nome == '3 ativos' else 15); F, w, q = junta(J[ne], c); r = {k: w[:, m].sum(1) / np.maximum(q[:, m].sum(1), 1) for k, m in A.PER.items()}; F['t'] = A.t_(w, np.ones(204, bool)); F['dia'] = q.sum(1) / 18 / 1428
    for k in r: F[k] = r[k]
    cur = (F.parte == 'B') | (F['T'] < 60); po = (F[list(A.PER)] > 0).all(axis=1) & (F.dia >= .1); print(f"\n{nome}: {len(F)} grupos; positivos nos 3 periodos: {po.sum()} ({(po & cur).sum()} abaixo de H1); maior t {F.t.max():.2f}")
    X = w.astype(np.float32); X = X - X.mean(1, keepdims=True); sd = X.std(1, ddof=1); rg = np.random.default_rng(2); C = np.stack([np.bincount(rg.integers(0, 204, 204), minlength=204) for _ in range(500)], 1).astype(np.float32); z = ((X @ C) / (np.where(sd > 0, sd, 1)[:, None] * 204 ** .5)).max(0); print(f'   maior t do acaso: mediana {np.median(z):.2f}, 95% {np.quantile(z, .95):.2f}')
    y = F[po & cur].sort_values('t', ascending=False).drop_duplicates((['at'] if 'at' in c else []) + ['tempo', 'fam', 'gat']).head(12 if nome == '3 ativos' else 15); y = pd.concat([y, F[po & ~cur].sort_values('t', ascending=False).drop_duplicates((['at'] if 'at' in c else []) + ['fam']).head(4)]); y['grupo'] = nome; print(y[[x for x in ['at', 'tempo', 'fam', 'gat', 'ctx', 'hora', 't', 'dia'] + list(A.PER) if x in y]].round(3).to_string(index=False)); L.append(y)
pd.concat(L, ignore_index=True).to_pickle(A.O + 'finalistas.pkl')
