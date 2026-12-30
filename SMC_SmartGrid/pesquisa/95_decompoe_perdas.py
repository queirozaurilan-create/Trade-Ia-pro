#!/usr/bin/env python3
"""De onde vem a perda: por OPERACAO (cesta inteira, parciais somadas), nao por linha do extrato.
Uso: 95_decompoe_perdas.py pasta_bt pasta_precos
pasta_bt: <preset>_<banca>_<travas>.csv + _d/Common/SSG/tester/*_cestas.csv e *_eventos.csv (simulador); pasta_precos: <ativo>USDm_m.csv, M1 em bid.
So le extratos prontos. Nao ajusta nada: e diagnostico do mesmo periodo, nao validacao."""
import sys, csv, glob, os, re, calendar, time, numpy as np
bt, px = sys.argv[1:3]; rng = np.random.default_rng(7); seg = lambda s: calendar.timegm(time.strptime(s[:16], '%Y.%m.%d %H:%M')); P = {}
for a in () if bt == 'teste' else ('BTC', 'XAU'):
    L = os.popen(f"awk -F, '$1>=1787500000' {px}/{a}USDm_m.csv").read().split(); M = np.array([l.split(',')[:5] for l in L], float); P[a] = M


def ic(x, sem):                                # reamostra semanas inteiras
    x = np.asarray(x, float); u = np.unique(sem); s = np.array([x[sem == k].sum() for k in u]); n = np.array([(sem == k).sum() for k in u]); i = rng.integers(0, len(u), (4000, len(u))); m = s[i].sum(1) / n[i].sum(1); return np.percentile(m, [2.5, 97.5])


def sai(M, i, d, ent, risco, alvo, mins=240):  # saida de referencia: stop 1R, alvo fixo, tempo. Stop e alvo no mesmo minuto = stop. Sem custo.
    f = M[i:i + mins]; f = f[f[:, 0] < M[i, 0] + mins * 60]; ad = (f[:, 3] - ent if d > 0 else ent - f[:, 2]) / risco; fa = (f[:, 2] - ent if d > 0 else ent - f[:, 3]) / risco; s = np.flatnonzero(ad <= -1); t = np.flatnonzero(fa >= alvo); s = s[0] if len(s) else 10**9; t = t[0] if len(t) else 10**9
    if s <= t and s < 10**9: return min(-1.0, d * (f[s, 1] - ent) / risco)
    return alvo if t < 10**9 else d * (f[-1, 4] - ent) / risco


if bt == 'teste':                              # preco ao acaso: media tem de dar zero; subida plantada: compra ganha, venda perde
    for nome, dr in (('acaso', 0), ('subida', .02)):
        c = 1000 + np.cumsum(rng.normal(dr, .5, (400000, 12)).ravel()); c = c.reshape(-1, 12); o = np.r_[1000, c[:-1, -1]]; M = np.c_[np.arange(len(c)) * 60 + 1.8e9, o, np.maximum(o, c.max(1)), np.minimum(o, c.min(1)), c[:, -1]]
        for d in (1, -1):
            for alvo in (1, 2): v = [sai(M, i, d, M[i, 1], 8, alvo) for i in range(0, 399000, 57)]; print(nome, 'compra' if d > 0 else 'venda', f'{alvo}R media {np.mean(v):+.3f} erro {np.std(v)/len(v)**.5:.3f}')
    sys.exit()
tot = {}; G = {}
print('preset_banca_travas; linhas do extrato; operacoes; por dia; acerto; R bruto; custo R; R liquido; IC95 do bruto; ganho medio R; perda media R; acerto para empatar; fator de lucro; maior ganho aberto (mediana) R: ganhadoras/perdedoras')
for f in sorted(glob.glob(bt + '/*.csv')):
    nome = os.path.basename(f)[:-4]; a = nome[:3]; E = list(csv.DictReader(open(f)))
    if not E: continue
    T = glob.glob(f'{f[:-4]}_d/Common/SSG/tester/'); C = list(csv.DictReader(open(glob.glob(T[0] + '*_cestas.csv')[0], encoding='utf-8-sig'), delimiter=';')); ab = np.array([seg(c['abertura']) for c in C]); custo = np.zeros(len(C)); br = np.zeros(len(C)); li = np.zeros(len(C))
    for r in E: k = np.searchsorted(ab, seg(r['entrada']), 'right') - 1; custo[k] -= float(r['spread']) + float(r['deslize']) + float(r['swap']); br[k] += float(r['bruto_sem_custos']); li[k] += float(r['liquido'])
    ri = np.array([float(c['risco']) for c in C]); net = np.array([float(c['resultado_liquido']) for c in C]); dif = np.abs(li - net).max(); assert dif < .06, (nome, dif); R, B, K = net / ri, br / ri, custo / ri; sem = (ab - 345600) // 604800; g, p = R[R > 0].mean(), -R[R <= 0].mean(); mf = np.array([float(c['max_flutuante']) for c in C]) / ri; lo, hi = ic(B, sem); dias = 91 if a == 'BTC' else 78
    print(f'{nome}; {len(E)}; {len(C)}; {len(C)/dias:.1f}; {100*(R>0).mean():.0f}%; {B.mean():+.3f}; {K.mean():.3f}; {R.mean():+.3f}; {lo:+.3f} a {hi:+.3f}; {g:.2f}; {p:.2f}; {100*p/(g+p):.0f}%; {net[net>0].sum()/-net[net<=0].sum():.2f}; {np.median(mf[R>0]):.2f}/{np.median(mf[R<=0]):.2f}')
    if nome.endswith('_1'):
        for c, r, b, k, s in zip(C, R, B, K, sem):
            for q in ('estrategia', 'regime', 'sessao', 'motivo_saida'): G.setdefault((a, q, c[q]), []).append((r, b, k, s))
        sl = {}
        for l in open(glob.glob(T[0] + '*_eventos.csv')[0], encoding='utf-8-sig'):
            m = re.match(r'([\d.]+ [\d:]+);.*;ENTRADA;(BUY|SELL).*SL ([\d.]+)', l)
            if m: sl[seg(m[1])] = (1 if m[2] == 'BUY' else -1, float(m[3]))
        M = P[a]; tot.setdefault(a, []).extend((t, *sl[t]) for t in ab if t in sl)
print('\nPor grupo, travas afrouxadas, presets somados (o mesmo sinal pode aparecer em mais de um preset: IC otimista). operacoes; R bruto; custo R; R liquido; IC95 do bruto')
for k, v in sorted(G.items(), key=lambda z: (z[0][1], z[0][0], -len(z[1]))):
    v = np.array(v); lo, hi = ic(v[:, 1], v[:, 3]); print(f'{k[1]}; {k[0]}; {k[2]}; {len(v)}; {v[:,1].mean():+.3f}; {v[:,2].mean():.3f}; {v[:,0].mean():+.3f}; {lo:+.3f} a {hi:+.3f}')
print('\nEntrada testada com saida igual para todos, SEM custo: stop da propria operacao, alvo fixo, 240 min. Entradas repetidas entre presets contam uma vez.')
print('ativo; alvo; entradas; R das entradas do robo; IC95; R das mesmas entradas ao contrario; R de horas sorteadas (mesma direcao e stop, 30 a 1440 min DEPOIS; antes seria olhar o futuro, porque o sinal nasce do movimento anterior); diferenca robo - sorteadas, IC95')
for a, X in tot.items():
    M = P[a]; X = sorted(set(X)); t0 = M[:, 0]; Y = []
    for t, d, s in X:
        i = np.searchsorted(t0, t)
        if i >= len(M) - 5000 or t0[i] - t > 60: continue
        e = M[i, 1]; r = d * (e - s)
        if r <= 0: continue
        z = []
        for alvo in (1, 2):
            ac = []
            for _ in range(10):
                for _ in range(20):
                    j = np.searchsorted(t0, t + int(rng.integers(30, 1441)) * 60)
                    if 0 < j < len(M) - 300 and t0[j] - t0[j - 1] < 120: break
                ac.append(sai(M, j, d, M[j, 1], r, alvo))
            z += [sai(M, i, d, e, r, alvo), sai(M, i, -d, e, r, alvo), np.mean(ac)]
        Y.append(z + [(t - 345600) // 604800])
    Y = np.array(Y)
    for q, alvo in enumerate((1, 2)):
        x, inv, ac = Y[:, 3 * q], Y[:, 3 * q + 1], Y[:, 3 * q + 2]; l1, h1 = ic(x, Y[:, 6]); l2, h2 = ic(x - ac, Y[:, 6]); print(f'{a}; {alvo}R; {len(Y)}; {x.mean():+.3f}; {l1:+.3f} a {h1:+.3f}; {inv.mean():+.3f}; {ac.mean():+.3f}; {(x-ac).mean():+.3f}, {l2:+.3f} a {h2:+.3f}')
