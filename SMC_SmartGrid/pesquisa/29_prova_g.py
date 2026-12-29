#!/usr/bin/env python3
"""5o parecer: escolhe a FAMILIA (tempo, sinal, confirmacao, filtro) pela media das 64 saidas so no periodo 1 e a prova em: periodo 2, anos, 5 outros ativos e historico anterior a 2023.
Uso: 29_prova_g.py familias | prova MIN SINAL"""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); G = importlib.import_module('25_diagnostico_g'); from lab import *
from concurrent.futures import ProcessPoolExecutor as PP
M, X13, B = G.M, G.X13, os.environ['B']; NAN = np.nan
@njit(cache=True)
def lista(E, J, s, atr, qs, tp_, rr, sw):
    out = []; livre = -1; N = len(E)
    for i in range(len(s)):
        d = s[i]; j = J[i]
        if d == 0 or j >= N or j < livre or not atr[i] > 0: continue
        e = E[j, 6] if d > 0 else E[j, 1]; q = qs[i] if qs[i] > 0 else max((e + qs[i]) * d, .5 * atr[i]); sl = e - d * q; tp = e + d * rr * q if rr > 0 else tp_[i]
        if not (tp - e) * d > 0: tp = e + d * 2.5 * atr[i]
        k = j
        while True:
            if d > 0: op, adv, fav = E[k, 1], E[k, 3], E[k, 2]
            else: op, adv, fav = E[k, 6], E[k, 7], E[k, 8]
            if (adv - sl) * d <= 0: px = op if (op - sl) * d < 0 and k > j else sl; break
            if (fav - tp) * d >= 0: px = tp; break
            k += 1
            if k >= N: k = N - 1; px = E[k, 4]; break
        out.append((E[j, 0], ((px - e) * d - sw * (E[k, 0] - E[j, 0]) / 86400 * e) / q, d, E[j, 5] / q, e / q)); livre = k + 1
    return np.array(out) if len(out) else np.zeros((0, 5))
def bin_(arq, de, ate, custo): a = m1(arq, de, ate); s = a[:, 1] * custo; return np.column_stack([a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], s, a[:, 1] + s, a[:, 2] + s, a[:, 3] + s, a[:, 5]])
FONTE = {**{a: None for a in M.TODOS}, 'BTC 17-20': ('BTCOLD', '2017', '2021', 1e-4), 'BTC 21-22': ('BTCUSDT', '2021', '2023', 1e-4), 'ETH 17-20': ('ETH', '2017', '2021', 4e-4), 'ETH 21-22': ('ETH', '2021', '2023', 4e-4), 'PAXG 21-22': ('PAXGUSDT', '2021', '2023', 1e-4)}
SAIDAS = [(q, r) for q in (.5, 1., 1.5, 2., 2.5, 3., 'est') for r in (1., 1.5, 2., 3., 'fib1.618', 'fib2.0', 'TP2')]
def um(arg):
    f, mn, ns, lim = arg; orig = M.K.ex; 
    if FONTE[f]: G.K.ex = lambda a: bin_(*FONTE[f])
    E, a, b, p, al, J, h, (LO, HI), sp = G.dados(f, mn); G.K.ex = orig; A = b['atr']; s = G.sinais(b, p, al)[ns]; s = np.where((h == s) & (sp < lim * A), s, 0).astype(np.int64); D = G.F19.pernas(b['h'], b['l'], A, 5); H, L = desl(mx(b['h'], 50)), desl(mn_(b['l'], 50)); niv = np.where(s > 0, LO - .2 * A, HI + .2 * A); o = {}
    for q, r in SAIDAS:
        tp = np.where(s > 0, H + A, L - A) if r == 'TP2' else np.where(D[:, 0] == s, D[:, 1] + float(r[3:]) * (D[:, 2] - D[:, 1]), NAN) if isinstance(r, str) else np.zeros(len(A)); o[q, r] = lista(E, J, s, A, -niv if q == 'est' else q * A, tp, 0. if isinstance(r, str) else r, SWAP)
    return f, o
if __name__ == '__main__':
    if sys.argv[1] == 'familias':
        D = pd.read_pickle(f'{B}/g28.pkl'); D = D[(D.entrada == 'mercado') & (D.n1 >= 100)]; g = D.groupby(['mn', 'sinal', 'conf', 'filtro']).agg(R1=('R1', 'mean'), R2=('R2', 'mean'), pos1=('R1', lambda x: (x > 0).mean()), pos2=('R2', lambda x: (x > 0).mean()), dia=('dia', 'median'), k=('R1', 'size')).reset_index(); g = g[g.k >= 40]
        for t, x in (('M1-M15', g[g.mn <= 15]), ('M30-H1', g[g.mn.between(30, 60)]), ('H4', g[g.mn == 240])): print(f'\n{t}: {len(x)} familias; positivas no 1o {(x.R1 > 0).sum()}, nos dois {((x.R1 > 0) & (x.R2 > 0)).sum()}, correlacao {np.corrcoef(x.R1, x.R2)[0, 1]:+.2f}'); print(x.sort_values('R1', ascending=False).head(8).round(3).to_string(index=False))
        sys.exit()
    mn, ns, lim = int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    with PP(4) as ex_: Z = dict(ex_.map(um, [(f, mn, ns, lim) for f in FONTE]))
    G3 = M.TODOS[:3]; print(f'=== M{mn} | {ns} | H1+H4 | spread < {100 * lim:.0f}% ATR: media das {len(SAIDAS)} saidas [quantas positivas]')
    def ln(nome, fs, w=lambda t: t > 0):
        v = [np.concatenate([Z[f][k][w(Z[f][k][:, 0]), 1] for f in fs]) for k in SAIDAS]; v = [x for x in v if len(x) > 20]
        if v: print(f'  {nome:<24} n medio {np.mean([len(x) for x in v]):6.0f}  {np.mean([x.mean() for x in v]):+.3f}R  [{sum(x.mean() > 0 for x in v)}/{len(v)}]')
    an = lambda y: (lambda t: pd.to_datetime(t, unit='s').year == y); ln('BTC+ETH+XAU', G3); [ln(f'   {y}', G3, an(y)) for y in (2023, 2024, 2025, 2026)]; [ln('   ' + f, [f]) for f in G3]; ln('5 OUTROS ATIVOS', M.TODOS[3:]); [ln('   ' + f, [f]) for f in M.TODOS[3:]]; ln('ANTES DE 2023', list(FONTE)[8:]); [ln('   ' + f, [f]) for f in list(FONTE)[8:]]
    b1 = max(SAIDAS, key=lambda k: np.concatenate([Z[f][k][Z[f][k][:, 0] < M.CORTE, 1] for f in G3]).mean()); print('  saida escolhida no periodo 1:', b1)
    for nome, fs in (('BTC+ETH+XAU', G3), ('5 outros', M.TODOS[3:]), ('antes de 2023', list(FONTE)[8:])):
        x = np.vstack([Z[f][b1] for f in fs]); x = x[np.argsort(x[:, 0])]; r = x[:, 1]; w = x[:, 0] >= M.CORTE; sem = pd.Series(r).groupby((x[:, 0] // 604800)).sum(); print(f"   {nome:<14} n {len(r)} ac {100 * (r > 0).mean():.0f}% {r.mean():+.3f}R PF {r[r > 0].sum() / -r[r < 0].sum():.2f} t semanal {sem.mean() / sem.std() * len(sem) ** .5:+.1f} deslize 0,02%: {(r - 2e-4 * x[:, 4]).mean():+.3f}" + (f' | per1 {r[~w].mean():+.3f} per2 {r[w].mean():+.3f} | compra {r[x[:, 2] > 0].mean():+.3f} venda {r[x[:, 2] < 0].mean():+.3f}' if fs is G3 else ''))
