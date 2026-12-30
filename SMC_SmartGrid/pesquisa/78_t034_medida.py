#!/usr/bin/env python3
"""T034, rascunho 8: da saida do motor 74 ate a decisao. Dois agregadores escritos por caminhos diferentes tem de dar os mesmos numeros.
Uso: 78_t034_medida.py teste motor [conta|portao]   so precos inventados
     78_t034_medida.py prepara BTC.csv XAU.csv pasta   corta o periodo da exploracao e escreve a parte de dados do manifesto
     78_t034_medida.py mede                     exploracao, com colaboracao/decisoes/T034_congelado.json
     78_t034_medida.py confirma                 confirmacao, com colaboracao/decisoes/T034_confirmacao.json
`mede` e `confirma` conferem o manifesto e os pareceres antes de abrir qualquer preco, compilam o motor do commit congelado e rodam uma vez so.
Recorte unico para tudo: semanas inteiras [s0, s1); vale a pernada que ficou elegivel nelas; o que ainda estava vivo no fim de s1 e 'viva':
nao e operacao, nao e zero, sai da conta e e contado."""
import sys, os, re, json, hashlib, importlib, subprocess, tempfile, shutil, collections, datetime, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.normpath(AQUI + '/../..'); sys.path.insert(0, AQUI)
E = importlib.import_module('77_t034_estatistica'); SEMANA = 7 * 86400000; SEG = 4 * 86400000      # 05/01/1970 foi segunda
ATIVOS = ('BTC', 'XAU'); TFS = ((1, ('A1', 'A2', 'C')), (2, ('A1', 'A2', 'C')), (15, ('B5', 'B1')))
CEL = [(a, tf, n) for a in ATIVOS for tf, ns in TFS for n in ns]; DES = ('-25', '-15', '+10', '+20'); C2 = [(a, tf) for a in ATIVOS for tf in (1, 2)]
NOMES = [f'{a} M{t} {n}' for a, t, n in CEL]; sem_de = lambda ms: (ms - SEG) // SEMANA; ini_de = lambda s: SEG + s * SEMANA
RESERVA = 1799020800000                                # 04/01/2027 00:00 UTC: a exploracao nao pode ter nada daqui em diante
REGRA = 'colaboracao/tarefas/T034_fibonacci_do_dono.md'; CODIGO = [f'SMC_SmartGrid/pesquisa/{x}' for x in ('74_t034_motor.cpp', '75_t034_conferencia.py', '76_t034_casos.py', '77_t034_estatistica.py', '78_t034_medida.py', '97_t034_medida_testes.py')]
RAMO = {'Codex': 'origin/codex/auditoria', 'Meta': 'origin/meta/pesquisa'}; MEU = 'origin/claude/practical-wozniak-oq2emd'; PERIODO = ('2025-01-01', '2026-12-01'); HORAS = {'BTC': 150, 'XAU': 100}
ACEITE = {'Codex': 'colaboracao/revisoes/T036_aceite_codex.md', 'Meta': 'colaboracao/revisoes/T036_aceite_meta.md'}; REGISTRO = {q: f'colaboracao/revisoes/T034_registro_exploracao_{q.lower()}.md' for q in RAMO}
Agregado = collections.namedtuple('Agregado', 'num den est conta ops')      # conta[ativo, tf, celula][o que aconteceu]; ops = (entrada, -rompimento, saida ou None, R, S)


# ---------------------------------------------------------------- agregadores
def agrega(saidas, s0, s1):
    """caminho 1: linha a linha, com dicionarios"""
    n = s1 - s0; lim = ini_de(s1); num, den = np.zeros((n, 36)), np.zeros((n, 36)); est = np.zeros((2, 16)); conta = collections.defaultdict(collections.Counter); ops = collections.defaultdict(list)
    for a in ATIVOS:
        for modo in ('base', 'estresse'):
            pern = {}; T = {}; X = set(); fim = {}; entrou = {}; env = collections.Counter()
            for l in saidas[a, modo]:
                v = l.rstrip('\n').split(';'); ms, id, cel = int(v[1]), v[2], v[3]
                if v[0] == 'T':
                    if (id, cel) in T: raise SystemExit('duas operacoes da mesma pernada e celula: ' + l)
                    T[id, cel] = (ms, float(v[9]), int(v[11]), abs(float(v[4]) - float(v[5])))
                elif v[0] == 'X': X.add((id, cel))
                elif v[4] == 'ELEGIVEL': pern[id] = ms
                elif v[4] == 'FIM': fim[id, cel] = (ms, v[5])
                elif v[4] == 'ENTRADA': entrou[id, cel] = ms
                elif v[4] in ('LIMITE', 'SINAL', 'RECUSA') and ms < lim: env[id, cel, v[4] + (' ' + v[5] if v[4] == 'RECUSA' else '')] += 1

            def des(id, cel):
                """('op', R), ('sem', motivo) ou ('viva', como)"""
                k = (id, cel)
                if entrou.get(k, lim) < lim and (k not in T or T[k][0] >= lim): return 'viva', 'posicao aberta'
                if k in T and T[k][0] < lim: return 'op', T[k][1]
                if k in T or k in X or k in entrou: return 'viva', 'ordem pendente'
                if k in fim and fim[k][0] < lim: return 'sem', fim[k][1]
                return 'viva', 'pernada viva'
            val = lambda d: d[1] if d[0] == 'op' else 0.0
            for id, ms in pern.items():
                w = sem_de(ms) - s0
                if not 0 <= w < n: continue
                tf, romp = id[1:].split('-'); tf = int(tf)
                for j, (ca, ct, cn) in enumerate(CEL):
                    if ca != a or ct != tf: continue
                    d = des(id, cn)
                    if modo == 'estresse':
                        if d[0] == 'op': est[0, j] += d[1]; est[1, j] += 1
                        continue
                    k = conta[CEL[j]]; k['elegiveis'] += 1; k[d[0] if d[0] == 'op' else d[0] + ': ' + d[1]] += 1
                    for q in ('LIMITE', 'SINAL'): k['enviada ' + q] += env[id, cn, q]
                    if d[0] == 'op': num[w, j] += d[1]; den[w, j] += 1; t = T[id, cn]; ops[CEL[j]].append((t[2], -int(romp), t[0], t[1], t[3]))
                    elif d[1] == 'posicao aberta': ops[CEL[j]].append((entrou[id, cn], -int(romp), None, None, None))
                    ct4 = [des(id, cn + x) for x in DES]
                    if 'viva' in [d[0]] + [x[0] for x in ct4]: k['pares fora por algo vivo'] += 1
                    else: num[w, 16 + j] += val(d) - sum(map(val, ct4)) / 4; den[w, 16 + j] += 1
                    if cn == 'C':
                        o = des(id, 'A2'); c = 32 + C2.index((a, tf))
                        if 'viva' not in (d[0], o[0]): num[w, c] += val(d) - val(o); den[w, c] += 1
            if modo == 'base':
                for (id, cn, q), x in env.items():
                    if q.startswith('RECUSA') and id in pern and 0 <= sem_de(pern[id]) - s0 < n and (a, int(id[1:].split('-')[0]), cn) in CEL: conta[a, int(id[1:].split('-')[0]), cn][q] += x
    return Agregado(num, den, est, conta, ops)


def agrega2(saidas, s0, s1):
    """caminho 2: tabelas do pandas, sem usar nada do caminho 1 alem da ordem das celulas. Devolve num, den, est e, por celula, operacoes, vivas e sem operacao"""
    import pandas as pd
    lim = 345600000 + s1 * 604800000; L = []
    for (a, modo), v in saidas.items(): d = pd.Series(v).str.strip().str.split(';', expand=True).reindex(columns=range(12)); d['a'] = a; d['modo'] = modo; L.append(d)
    D = pd.concat(L, ignore_index=True); D[1] = D[1].astype('int64'); ch = ['modo', 'a', 2, 3]
    P = D[(D[0] == 'E') & (D[4] == 'ELEGIVEL')][['modo', 'a', 2, 1]].copy(); P['sem'] = (P[1] - 345600000) // 604800000 - s0; P = P[P['sem'].between(0, s1 - s0 - 1)]; P['tf'] = P[2].str.extract(r'^[CV](\d+)-')[0].astype(int)
    grade = pd.concat([P.assign(**{'cel': n + x, 'n': n, 'x': x})[P.tf == tf] for tf, ns in TFS for n in ns for x in ('',) + DES]).drop(columns=1)
    t = D[D[0] == 'T'].assign(r=lambda z: z[9].astype(float), ts=lambda z: z[1])[ch + ['r', 'ts']]; e = D[(D[0] == 'E') & (D[4] == 'ENTRADA')].assign(te=lambda z: z[1])[ch + ['te']]; f = D[(D[0] == 'E') & (D[4] == 'FIM')].assign(tf_=lambda z: z[1])[ch + ['tf_']].drop_duplicates(ch); x = D[D[0] == 'X'].assign(xx=1)[ch + ['xx']].drop_duplicates(ch)
    G = grade.rename(columns={'cel': 3})
    for q in (t, e, f, x): G = G.merge(q, on=ch, how='left')
    G['op'] = G.ts < lim; G['sem_op'] = ~G.op & G.te.isna() & G.ts.isna() & G.xx.isna() & (G.tf_ < lim); G['viva'] = ~G.op & ~G.sem_op; G['v'] = G.r.where(G.op, 0.0)
    idx = range(s1 - s0); num, den, est, tot = [], [], np.zeros((2, 16)), []; c1, c2 = [], []; por = lambda s, v: v.groupby(s).sum().reindex(idx, fill_value=0).to_numpy(float)
    for j, (a, tf, n) in enumerate(CEL):
        g = G[(G.a == a) & (G.tf == tf) & (G.n == n)]; b = g[(g.modo == 'base') & (g.x == '')].set_index(2); z = g[(g.modo == 'estresse') & (g.x == '') & g.op]; est[:, j] = z.r.sum(), len(z)
        num.append(por(b['sem'], b.v)); den.append(por(b['sem'], b.op.astype(float))); tot.append((int(b.op.sum()), int(b.viva.sum()), int(b.sem_op.sum())))
        c = g[(g.modo == 'base') & (g.x != '')].groupby(2).agg(m=('v', 'mean'), viva=('viva', 'any')); u = b.join(c, rsuffix='_c'); u = u[~(u.viva | u.viva_c)]; c1.append((por(u['sem'], u.v - u.m), por(u['sem'], u.v * 0 + 1)))
        if n == 'C': o = G[(G.a == a) & (G.tf == tf) & (G[3] == 'A2') & (G.modo == 'base')].set_index(2); u = b.join(o[['v', 'viva']], rsuffix='_o'); u = u[~(u.viva | u.viva_o)]; c2.append((por(u['sem'], u.v - u.v_o), por(u['sem'], u.v * 0 + 1)))
    return np.array(num + [q[0] for q in c1 + c2]).T, np.array(den + [q[1] for q in c1 + c2]).T, est, tot


def iguais(A, B): return all(np.allclose(x, y) for x, y in zip(A[:3], B[:3])) and [(A.conta[c]['op'], sum(v for k, v in A.conta[c].items() if k.startswith('viva')), sum(v for k, v in A.conta[c].items() if k.startswith('sem'))) for c in CEL] == B[3]


# ---------------------------------------------------------------- resumo e decisao
def uma_por_vez(ops):
    """uma posicao por vez na celula; entradas no mesmo instante: fica a pernada de rompimento mais recente. Posicao aberta no fim ocupa a vaga e nao vira resultado"""
    livre = -1; fica = []
    for ent, _, sai, r, s in sorted(ops, key=lambda x: x[:2]):
        if ent >= livre: livre = float('inf') if sai is None else sai; fica.append((ent, sai, r, s))
    return [x for x in fica if x[1] is not None]


def resumo(f, dias, espec=None):
    """f = (entrada, saida, R, distancia ate o stop). A queda e so de R ja realizado; nao e a queda do patrimonio com posicao aberta"""
    if not f: return dict(operacoes=0, por_dia=0.0)
    r = np.array([x[2] for x in sorted(f, key=lambda x: x[1])]); c = np.r_[0, np.cumsum(r)]; k = m = 0
    for x in r: k = k + 1 if x < 0 else 0; m = max(m, k)
    g, p = r[r > 0], r[r < 0]; d = dict(operacoes=len(r), por_dia=len(r) / dias, acerto=float((r > 0).mean()), ganho_medio_R=float(g.mean()) if len(g) else None, perda_media_R=float(p.mean()) if len(p) else None, soma_R=float(r.sum()), queda_R_realizado=float((np.maximum.accumulate(c) - c).max()), fator=float(g.sum() / -p.sum()) if len(p) else None, perdas_seguidas=m)
    for b in (200, 300): d[f'cabe_com_US${b}'] = 'a confirmar no MT5' if not espec else float(np.mean([x[3] * espec['contrato'] * espec['lote_min'] <= .01 * b for x in f]))
    return d


def decide(num, den, est, sorteios=E.SORT):
    W = E.pesos(len(num), sorteios); th, li, c, ep = E.avalia(num, den, W); n = den[:, :16].sum(0); bl = E.blocos_ativos(den[:, :16]); me = np.where(est[1] > 0, est[0] / np.maximum(est[1], 1), np.nan)
    ok = (np.nan_to_num(li[:16], nan=-1) > 0) & (np.nan_to_num(li[16:32], nan=-1) > 0) & (np.nan_to_num(me, nan=-1) > 0) & (n >= E.MIN_OP) & (bl >= E.MIN_BL); o = sorted(np.flatnonzero(ok), key=lambda j: (-li[j], -th[16 + j], -n[j]))[:2]; k = len(o)
    pede = {int(j): max(E.semanas_confirmacao(th[i], ep[i], len(num), k) for i in (j, 16 + j)) for j in o}; vai = [j for j, v in pede.items() if v <= 52]
    return dict(medida=th, limite=li, quantil=c, erro=ep, n=n, blocos=bl, estresse=me, passa=ok, menor_efeito=(c + .842) * ep, escolhidas=[int(x) for x in o], pede=pede, confirmar=vai, semanas=max([26] + [pede[j] for j in vai]) if vai else None)


def confirmacao(num, den, celulas, semanas, sorteios=E.SORT):
    """so as medidas das celulas escolhidas na exploracao: a media e o contraste 1 de cada uma"""
    if not celulas or len(celulas) > 2 or len(num) != semanas or not 26 <= semanas <= 52: raise SystemExit('confirmacao: celulas ou prazo diferentes do que foi fixado')
    col = list(celulas) + [16 + j for j in celulas]; validas = int((den[:, [16 + j for j in celulas]].min(1) > 0).sum()); th, li, c, ep = E.avalia(num[:, col], den[:, col], E.pesos(semanas, sorteios)); k = len(celulas); passa = (np.nan_to_num(li[:k], nan=-1) > 0) & (np.nan_to_num(li[k:], nan=-1) > 0)
    return {NOMES[j]: dict(media=float(th[i]), limite=float(li[i]), contraste=float(th[k + i]), limite_contraste=float(li[k + i]), operacoes=int(den[:, j].sum()), semanas_validas=validas, veredito='inconclusivo: menos de 26 semanas validas' if validas < 26 else 'confirma' if passa[i] else 'nao confirma') for i, j in enumerate(celulas)}


# ---------------------------------------------------------------- manifesto
class Recusa(Exception): pass


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def git(raiz, *a): r = subprocess.run(['git', '-C', raiz, *a], capture_output=True); return r.stdout if r.returncode == 0 else None


def parecer(raiz, quem, arq, ref, linha):
    """o arquivo previsto, no ramo daquela IA, com a linha exata e sozinha. Tem de estar igual no commit citado e na ponta do ramo (nao revogado). Devolve a hora do commit"""
    if not re.fullmatch('[0-9a-f]{40}', str(ref)) or git(raiz, 'merge-base', '--is-ancestor', ref, RAMO[quem]) is None: raise Recusa(f'aceite de {quem} nao esta no ramo dele')
    a, b = git(raiz, 'show', f'{ref}:{arq}'), git(raiz, 'show', f'{RAMO[quem]}:{arq}')
    if a is None or b is None: raise Recusa(f'{quem} nao tem {arq}')
    if a != b: raise Recusa(f'{quem} mudou {arq} depois do commit citado')
    L = b.decode('utf-8', 'replace').splitlines()
    if L.count(linha) != 1 or re.search(r'n[aã]o\s+aprovo|revog', b.decode('utf-8', 'replace'), re.I): raise Recusa(f'{quem} nao escreveu a linha exata "{linha[:40]}..."')
    return int(git(raiz, 'show', '-s', '--format=%ct', ref)) * 1000


def confere_aprovacao(m, raiz):
    """a regra e o codigo na pasta sao os do commit, e Codex e Meta aprovaram ESTE commit"""
    c = str(m.get('commit', ''))
    if not re.fullmatch('[0-9a-f]{40}', c): raise Recusa('manifesto sem o commit inteiro da regra')
    for p in [REGRA] + CODIGO:
        g = git(raiz, 'show', f'{c}:{p}')
        if g is None: raise Recusa(f'{p} nao existe no commit {c[:7]}')
        if not os.path.exists(f'{raiz}/{p}') or open(f'{raiz}/{p}', 'rb').read() != g: raise Recusa(f'{p} nao e igual ao do commit aprovado')
    for q in RAMO: parecer(raiz, q, ACEITE[q], (m.get('aceites') or {}).get(q), 'Aprovo congelar e medir ' + c)


def publicado(raiz, arq):
    """o arquivo da pasta e o que ja esta no meu ramo no GitHub"""
    r = os.path.relpath(arq, raiz); g = git(raiz, 'show', f'{MEU}:{r}')
    if g is None or not os.path.exists(arq) or open(arq, 'rb').read() != g: raise Recusa(f'{os.path.basename(arq)} nao esta publicado igual no GitHub')


def inedito(raiz, saida, nome):
    """nem na pasta, nem em commit nenhum de ramo nenhum, mesmo que apagado depois"""
    if os.path.exists(saida) or git(raiz, 'log', '--all', '--format=%H', '--', os.path.relpath(saida, raiz)): raise Recusa(f'a {nome} ja foi medida uma vez')


def varre(p, de, ate):
    """le o arquivo inteiro: ordem do relogio, precos possiveis, nada fora de [de, ate). Devolve horas com cotacao por semana"""
    import pandas as pd
    ant = -1; horas = set()
    try:
        for b in pd.read_csv(p, header=None, names=['t', 'b', 'a'], dtype={'t': 'int64', 'b': float, 'a': float}, chunksize=2000000):
            x = b.t.to_numpy()
            if x[0] < ant or (np.diff(x) < 0).any(): raise Recusa('fora da ordem do relogio')
            if x[0] < de or x[-1] >= ate: raise Recusa('tem cotacao fora do periodo')
            if not ((b.b > 0) & (b.a >= b.b)).all(): raise Recusa('tem preco impossivel')
            ant = x[-1]; horas.update(np.unique(x // 3600000).tolist())
    except (ValueError, OverflowError): raise Recusa('nao e um arquivo de cotacoes')
    n = collections.Counter(sem_de(h * 3600000) for h in horas); return n


def confere_dados(m, de, s0, s1):
    """o arquivo conferido aqui e exatamente o que o motor recebe. Semana com poucas horas so passa se estiver declarada no manifesto"""
    for a in ATIVOS:
        d = (m.get('dados') or {}).get(a) or {}; p = str(d.get('arquivo', ''))
        if not os.path.exists(p): raise Recusa(f'dados de {a} nao encontrados')
        if sha(p) != d.get('sha256'): raise Recusa(f'dados de {a} diferentes dos declarados')
        try: n = varre(p, de, ini_de(s1))
        except Recusa as e: raise Recusa(f'dados de {a}: {e}')
        f = [s - s0 for s in range(s0, s1) if n[s] < HORAS[a]]
        if f != d.get('semanas_curtas', []): raise Recusa(f'dados de {a}: semanas com menos de {HORAS[a]} horas de cotacao diferentes das declaradas {f}')


def prepara(origem, destino, de, ate):
    """corta [de, ate) antes de qualquer motor. Nao calcula nada de estrategia"""
    with open(origem, 'rb') as f, open(destino, 'wb') as g:
        for l in f:
            t = int(l.split(b',', 1)[0])
            if t >= ate: break
            if t >= de: g.write(l)
    return dict(arquivo=destino, sha256=sha(destino))


ms_de = lambda x: int(np.datetime64(x).astype('datetime64[ms]').astype('int64')); semanas_exploracao = lambda: (-(-(ms_de(PERIODO[0]) - SEG) // SEMANA), sem_de(ms_de(PERIODO[1])))


def portao(arq, raiz=RAIZ):
    try: m = json.load(open(arq))
    except Exception: raise Recusa('sem manifesto valido em ' + os.path.basename(arq))
    if not isinstance(m, dict): raise Recusa('manifesto vazio')
    confere_aprovacao(m, raiz); return m


def abre_exploracao(arq, saida, raiz=RAIZ):
    m = portao(arq, raiz); publicado(raiz, arq); inedito(raiz, saida, 'exploracao')
    if (m.get('inicio'), m.get('fim')) != PERIODO: raise Recusa('periodo diferente do escrito na regra')
    s0, s1 = semanas_exploracao(); confere_dados(m, ms_de(PERIODO[0]), s0, s1); return m, s0, s1


def abre_confirmacao(arq, explorado, saida, hoje, raiz=RAIZ):
    m = portao(arq, raiz); publicado(raiz, arq); publicado(raiz, explorado); inedito(raiz, saida, 'confirmacao'); h = sha(explorado); x = json.load(open(explorado))
    if len(git(raiz, 'log', '--format=%H', MEU, '--', os.path.relpath(explorado, raiz)).split()) != 1: raise Recusa('o resultado da exploracao foi mudado depois de publicado')
    quando = max(parecer(raiz, q, REGISTRO[q], (m.get('registros') or {}).get(q), 'Registro a exploracao da T034 ' + h) for q in RAMO)      # a prova do resultado fica com as outras duas, nao no meu manifesto
    if x['commit'] != m['commit']: raise Recusa('regra diferente da que foi explorada')
    if not x['confirmar']: raise Recusa('nenhuma celula da exploracao pode ser confirmada')
    s0 = max(sem_de(RESERVA), sem_de(quando) + 1); s1 = s0 + x['semanas']                 # so semanas que comecam depois dos dois registros
    if ms_de(hoje) < ini_de(s1): raise Recusa('a data da analise unica ainda nao chegou')
    confere_dados(m, ini_de(s0), s0, s1); return m, x['confirmar'], s0, s1


# ---------------------------------------------------------------- execucao
def roda(motor, dados, pasta):
    ps = [((a, modo), subprocess.Popen([motor, dados[a], e], stdout=open(f'{pasta}/{a}_{modo}.txt', 'w'))) for a in ATIVOS for modo, e in (('base', '1'), ('estresse', '1.5'))]
    for k, p in ps:
        if p.wait(): raise SystemExit(f'motor falhou em {k}')
    return {k: open(f'{pasta}/{k[0]}_{k[1]}.txt').readlines() for k, _ in ps}


def medido(m, s0, s1):
    dr = tempfile.mkdtemp(); subprocess.run(['g++', '-std=c++17', '-O2', '-include', 'array', AQUI + '/74_t034_motor.cpp', '-o', dr + '/motor'], check=True)
    S = roda(dr + '/motor', {a: m['dados'][a]['arquivo'] for a in ATIVOS}, dr); A = agrega(S, s0, s1)
    if not iguais(A, agrega2(S, s0, s1)): raise SystemExit('agregadores diferentes: nada publicado')
    shutil.rmtree(dr)
    if any(sha(m['dados'][a]['arquivo']) != m['dados'][a]['sha256'] for a in ATIVOS): raise SystemExit('os precos mudaram durante a medicao: nada publicado')
    return A


def relatorio(A, d, semanas, espec=None):
    f = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 4); cel = {}
    for j, nm in enumerate(NOMES):
        c = CEL[j]; k = A.conta[c]; n = int(d['n'][j]); cel[nm] = dict(situacao='passa' if d['passa'][j] else 'insuficiente' if n < E.MIN_OP or d['blocos'][j] < E.MIN_BL else 'nao passa', operacoes=n, media_R=f(d['medida'][j]), limite=f(d['limite'][j]), contraste=f(d['medida'][16 + j]), limite_contraste=f(d['limite'][16 + j]), estresse_R=f(d['estresse'][j]), menor_efeito_visivel_R=f(d['menor_efeito'][j]), uma_por_vez=resumo(uma_por_vez(A.ops[c]), semanas * 7, (espec or {}).get(c[0])), contagem=dict(k), limitadas_sem_preencher=(k['enviada LIMITE'] - k['op'] - k['viva: posicao aberta'] - k['viva: ordem pendente']) if c[2] == 'A1' else None)
    return dict(celulas=cel, contraste2={f'{a} M{t}': [f(d['medida'][32 + i]), f(d['limite'][32 + i])] for i, (a, t) in enumerate(C2)}, escolhidas=d['escolhidas'], pede_semanas={NOMES[j]: v for j, v in d['pede'].items()}, confirmar=d['confirmar'], semanas=d['semanas'])


def atualiza():
    if subprocess.run(['git', '-C', RAIZ, 'fetch', '-q', 'origin']).returncode: raise Recusa('nao consegui ler os ramos no GitHub')


def mede():
    atualiza(); dec, saida = RAIZ + '/colaboracao/decisoes/T034_congelado.json', RAIZ + '/colaboracao/resultados/T034_exploracao.json'; m, s0, s1 = abre_exploracao(dec, saida); A = medido(m, s0, s1); r = dict(commit=m['commit'], semanas_medidas=s1 - s0, precos_sha256={a: m['dados'][a]['sha256'] for a in ATIVOS}, **relatorio(A, decide(*A[:3]), s1 - s0, m.get('espec')))
    json.dump(r, open(saida, 'w'), indent=1, ensure_ascii=False); print(open(saida).read())


def confirma():
    atualiza(); dec = RAIZ + '/colaboracao/decisoes/T034_confirmacao.json'; saida = RAIZ + '/colaboracao/resultados/T034_confirmacao.json'; m, cel, s0, s1 = abre_confirmacao(dec, RAIZ + '/colaboracao/resultados/T034_exploracao.json', saida, datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M')); A = medido(m, s0, s1)
    json.dump(confirmacao(A.num, A.den, cel, s1 - s0), open(saida, 'w'), indent=1, ensure_ascii=False); print(open(saida).read())


if __name__ == '__main__':
    try:
        if sys.argv[1:2] == ['teste']: sys.exit(importlib.import_module('97_t034_medida_testes').testes(*sys.argv[2:4]) > 0)
        elif sys.argv[1:2] == ['prepara']: s0, s1 = semanas_exploracao(); print(json.dumps({a: prepara(o, f'{sys.argv[4]}/{a}_t034.csv', ms_de(PERIODO[0]), ini_de(s1)) for a, o in zip(ATIVOS, sys.argv[2:4])}, indent=1))
        elif sys.argv[1:] == ['mede']: mede()
        elif sys.argv[1:] == ['confirma']: confirma()
        else: raise SystemExit(__doc__)
    except Recusa as e: raise SystemExit(f'RECUSADO: {e}. Nada foi medido.')
