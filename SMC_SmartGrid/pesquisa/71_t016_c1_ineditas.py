#!/usr/bin/env python3
"""T016: a C1 da T014, sem mudanca, em oito moedas ineditas da Binance a vista. Regra e criterio em colaboracao/tarefas/T016_c1_em_moedas_ineditas.md.
Uso, dentro de SMC_SmartGrid: B=<pasta> python pesquisa/71_t016_c1_ineditas.py [baixa|resultado]"""
import sys, importlib, os, io, time, zipfile, urllib.request, urllib.error; sys.path.insert(0, 'pesquisa'); M = importlib.import_module('67_t014_triagem'); C, np, pd = M.C, M.np, M.pd; from concurrent.futures import ProcessPoolExecutor as PP, ThreadPoolExecutor as TP
P = os.environ['B'] + '/bin'; MOEDAS = ('BNB', 'XRP', 'LTC', 'ADA', 'SOL', 'DOGE', 'LINK', 'BCH'); MESES = [f'{y}-{m:02d}' for y in range(2020, 2027) for m in range(1, 13) if (y, m) < (2026, 12)]
def baixa(z):
    c, m = z; f = f'{P}/{c}_{m}.npy'
    if os.path.exists(f): return 'ok'
    for k in range(4):
        try: d = urllib.request.urlopen(f'https://data.binance.vision/data/spot/monthly/klines/{c}USDT/1m/{c}USDT-1m-{m}.zip', timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return f'{c} {m} nao existe'
            time.sleep(2 ** k)
        except Exception: time.sleep(2 ** k)
    else: return f'{c} {m} FALHOU'
    a = zipfile.ZipFile(io.BytesIO(d)); x = pd.read_csv(a.open(a.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 8]); x = x[pd.to_numeric(x[0], errors='coerce').notna()].astype(float).values
    x[:, 0] = np.where(x[:, 0] > 1e14, x[:, 0] / 1e6, x[:, 0] / 1e3); x = x[x[:, 5] > 0]; np.save(f + '.t.npy', x); os.rename(f + '.t.npy', f); return 'ok'     # so minutos com negocio
def roda(c):
    X = np.vstack([np.load(f'{P}/{c}_{m}.npy') for m in MESES if os.path.exists(f'{P}/{c}_{m}.npy')]); L = []; rg = np.random.default_rng(list(MOEDAS).index(c) + 16)
    for cst, s in (('zero', 1e-9), ('hoje', 4.5e-4), ('dobro', 9e-4)):
        E = np.column_stack([X[:, 0], X[:, 1:5], X[:, 1] * s, X[:, 1] + X[:, 1] * s, X[:, 2] + X[:, 1] * s, X[:, 3] + X[:, 1] * s, X[:, 5]]); dia = E[:, 0] // 86400; fl = np.where((E[:, 0] % 86400 >= 86100) | (np.r_[dia[0], dia[:-1]] != dia), 2, 0).astype(np.int64)
        for mn in (30, 60):
            b = C.velas(E, mn); r, _ = M.regras(b); fe = b['t'] + mn * 60; s0 = np.where((np.arange(len(fe)) > 300) & ((mn >= 60) | (fe % 86400 < 82500)), r['C1'], 0); q = 2 * b['atr']; J = b['J']; e0 = np.where(J < len(E), E[np.minimum(J, len(E) - 1), 1], np.nan)
            for nome, sg in (('C1', s0), ('sorteio', np.where(s0 != 0, rg.choice([-1, 1], len(s0)), 0))):
                for sa in ('tr', '2R'):
                    R, x = C.opera(E, J, sg, q, np.zeros(len(sg)), 0. if sa == 'tr' else 2., 0., 1.5 if sa == 'tr' else 0., 0., fl if mn < 60 else np.zeros(len(E), np.int64), 0., 1440 if mn < 60 else 7200); R = R - 2 * M.SL * e0 / q; u = C.fila(J, x, R, sg != 0, 1e9, np.zeros(len(sg)))
                    L.append(pd.DataFrame(dict(t=E[J[u], 0], R=R[u])).assign(moeda=c, tf=mn, saida=sa, custo=cst, tipo=nome))
    return pd.concat(L)
def bloco(y, n=4000):
    w = y.groupby((y.t // 86400 + 3) // 7).R.agg(['sum', 'size']).values; q = np.random.default_rng(1).integers(0, len(w), (n, len(w))); m = w[q].sum(1); m = m[:, 0] / m[:, 1]
    return pd.Series(dict(n=len(y), R=y.R.mean(), ic0=np.quantile(m, .025), ic1=np.quantile(m, .975), PF=y.R[y.R > 0].sum() / -y.R[y.R < 0].sum(), moedas_pos=(y.groupby('moeda').R.mean() > 0).sum()))
if __name__ == '__main__':
    os.makedirs(P, exist_ok=True)
    if sys.argv[1:] == ['baixa']:
        with TP(6) as ex: r = list(ex.map(baixa, [(c, m) for c in MOEDAS for m in MESES]))
        print(r.count('ok'), 'arquivos;', [k for k in r if k != 'ok'][:12], 'falhas', sum('FALHOU' in k for k in r)); sys.exit()
    with PP(3) as ex: Y = pd.concat(list(ex.map(roda, MOEDAS)), ignore_index=True)
    Y['p'] = np.where(Y.t >= M.ts('2023-01-01'), '2023-nov/26', '2020-22'); Y['ano'] = pd.to_datetime(Y.t, unit='s').dt.year; T = Y.groupby(['tf', 'saida', 'p', 'tipo', 'custo'])[['t', 'R', 'moeda']].apply(bloco).round(3); pd.set_option('display.width', 220); pd.set_option('display.max_rows', 200)
    print('Oito moedas juntas\n' + T.to_string()); a = Y[(Y.tf == 30) & (Y.saida == 'tr') & (Y.custo == 'hoje') & (Y.tipo == 'C1')]; print('\nPrincipal, por moeda e ano\n' + a.pivot_table(index='moeda', columns='ano', values='R', margins=True).round(3).to_string()); T.to_csv('../colaboracao/resultados/T016_tabela.csv')
    z = T.loc[(30, 'tr', '2023-nov/26', 'C1', 'hoje')]; c = [z.R > .05, z.ic0 > 0, z.moedas_pos >= 6]; print('\nCriterio (media > 0,05R; limite inferior > 0; 6 de 8 moedas):', c, '=> PASSOU' if all(c) else '=> NAO PASSOU')
