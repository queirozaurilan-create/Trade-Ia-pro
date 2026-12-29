#!/usr/bin/env python3
"""Mais retorno no mesmo robo: G H4 + M15 pullback + Impulso H1, com deslize (menos no Impulso), anos anteriores e Monte Carlo da queda."""
import sys, importlib, os; sys.path.insert(0, 'pesquisa'); P = importlib.import_module('29_prova_g'); from lab import *
from concurrent.futures import ProcessPoolExecutor as PP
M, G, X13 = P.M, P.G, P.X13; T8 = importlib.import_module('8_tempos_e_score'); G3 = M.TODOS[:3]; ANT = list(P.FONTE)[8:]; SL = 1e-4      # deslize 0,01% do preco por operacao
ATUAL = 'atual' in sys.argv; CUSTO = {'B': 1.2e-4, 'E': 4.5e-4, 'X': 7e-5, 'P': 7e-5}
def atual(E, f):
    if not ATUAL: return E
    E = E.copy(); s = E[:, 1] * CUSTO[f[0]]; E[:, 5] = s; E[:, 6] = E[:, 1] + s; E[:, 7] = E[:, 2] + s; E[:, 8] = E[:, 3] + s; return E
def um(f):
    orig = M.K.ex
    if P.FONTE[f] or ATUAL: src = (lambda a: P.bin_(*P.FONTE[f])) if P.FONTE[f] else orig; G.K.ex = lambda a: atual(src(a), f)
    o = {}
    for mn in (240, 15):
        E, a, b, p, al, J, h, (LO, HI), sp = G.dados(f, mn); A = b['atr']; H, L = desl(mx(b['h'], 50)), desl(mn_(b['l'], 50))
        if mn == 240: s = M.transicao(p, 12)[1]
        else: s = G.sinais(b, p, al)['reentrada em pullback']; s = np.where((h == s) & (sp < .1 * A), s, 0)
        x = M.opera(E, J, s.astype(np.int64), A, H, L, HI, LO, 1, SWAP); o['G H4' if mn == 240 else 'M15 pullback'] = np.column_stack([x[:, 0], x[:, 1] - SL * x[:, 3]])
    if 'XAU' not in f and 'PAXG' not in f: b, s = T8.imp(a, 60, True); x = X13.seq(E, b['prox'], s, 2 * b['atr'], 0., 1.5, 10 ** 9, SWAP); o['Impulso H1'] = np.column_stack([x[:, 0], x[:, 1] - SL * x[:, 2] / (CUSTO[f[0]] if ATUAL else 2e-4)])
    G.K.ex = orig; return f, o
if __name__ == '__main__':
    with PP(4) as ex: Z = dict(ex.map(um, G3 + ANT))
    print('por fonte (R por operacao, n):'); [print(f'  {f:<12}', '  '.join(f'{k} {x[:, 1].mean():+.3f} ({len(x)})' for k, x in o.items())) for f, o in Z.items()]
    D1 = int(pd.Timestamp('2017-08-17').timestamp() // 86400); D2 = int(pd.Timestamp('2026-12-01').timestamp() // 86400); nd = D2 - D1; an = pd.date_range('2017-08-17', periods=nd).year.values; bins = lambda x: np.bincount((x[:, 0] // 86400).astype(int) - D1, x[:, 1], nd); S_ = {}; N_ = {}
    G4 = {k: [o[k] for f, o in Z.items() if k in o and f != 'PAXG 21-22'] for k in ('G H4', 'M15 pullback', 'Impulso H1')}; rec = an >= 2023
    for k, v in G4.items(): S_[k] = sum(map(bins, v)); N_[k] = sum((x[:, 0] >= pd.Timestamp('2023-01-01').timestamp()).sum() for x in v) / rec.sum()
    w = lambda k, m: S_[k][m][:m.sum() // 7 * 7].reshape(-1, 7).sum(1); print('correlacao semanal 2017-26', np.corrcoef([w(k, an > 0) for k in S_]).round(2).tolist()); ks = tuple(S_); rg = np.random.default_rng(3)
    dd = lambda y: 100 * (1 - np.cumprod(1 + y) / np.maximum.accumulate(np.r_[1, np.cumprod(1 + y)])[1:]).max(); ano = lambda y: 100 * (np.prod(1 + y) ** (365 / len(y)) - 1)
    for c in (ks[:1], ks[1:2], ks[2:], (ks[0], ks[1]), (ks[0], ks[2]), ks):
        y = sum(S_[k] for k in c); print(f"\n{' + '.join(c)}: {sum(N_[k] for k in c):.1f}/dia desde 2023")
        for r in (.25, .35, .5):
            q = r * y / 100; z = q[rec]; mc = [dd(z[(rg.integers(0, len(z) - 20, len(z) // 20)[:, None] + np.arange(20)).ravel()]) for _ in range(500)]; print(f"   risco {r}%: 2023-26 {ano(z):+.0f}%/ano queda {dd(z):.0f}% razao {ano(z) / dd(z):.1f} (sorteio 5% piores {np.quantile(mc, .95):.0f}%) | 2017-22 {ano(q[~rec]):+.0f}%/ano queda {dd(q[~rec]):.0f}% | " + ' '.join(f'{g % 100} {100 * (np.prod(1 + q[an == g]) - 1):+.0f}' for g in range(2017, 2027)))
