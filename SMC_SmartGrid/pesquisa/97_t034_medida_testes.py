#!/usr/bin/env python3
"""Testes do 78_t034_medida.py, so com precos, manifestos e pareceres inventados. Rodar: 78_t034_medida.py teste motor"""
import os, json, shutil, subprocess, tempfile, importlib, numpy as np
M = importlib.import_module('78_t034_medida'); E = M.E; SEG, SEMANA, CEL, DES = M.SEG, M.SEMANA, M.CEL, M.DES


def a_mao():
    """3 semanas, a do meio vazia; duas pernadas no mesmo instante; uma antes e uma depois do periodo; vivas no fim de cada jeito"""
    h = lambda s, x=0: SEG + s * SEMANA + x; P = {'C1-100': h(0, 5), 'V1-160': h(0, 5), 'C1-200': h(2, 5), 'C1-300': h(3, 5), 'C1-50': h(-1, 5), 'C1-210': h(2, 8), 'C1-220': h(2, 9), 'C1-230': h(2, 10), 'C15-900': h(2, 9)}
    tudo = [f'E;{ms};{id};-;ELEGIVEL;1' for id, ms in P.items()]; t = lambda id, cel, r, ent, sai: [f'E;{ent};{id};{cel};ENTRADA;1', f'T;{sai};{id};{cel};100;99;103;0;alvo;{r};{ent - 5};{ent}']; ns = {1: ('A1', 'A2', 'C'), 15: ('B5', 'B1')}
    def monta(ops, extra=(), vivas=()):
        L = list(tudo); tem = set()
        for o in ops: L += t(*o); tem.add(o[:2])
        for id in P:
            for n in ns[int(id[1:].split('-')[0])]:
                for x in ('',) + DES:
                    if (id, n + x) not in tem and (id, n + x) not in vivas: L.append(f'E;{P[id] + 50};{id};{n + x};FIM;voltou a ponta')
        return L + list(extra)
    ops = [('C1-100', 'A2', 2.0, h(0, 20), h(0, 90)), ('V1-160', 'A2', -1.0, h(0, 20), h(0, 50)), ('C1-200', 'A2', -1.0, h(2, 20), h(2, 90)), ('C1-300', 'A2', 9.0, h(3, 20), h(3, 90)), ('C1-50', 'A2', 7.0, h(-1, 20), h(0, 3)), ('C1-100', 'A2+10', 1.0, h(0, 20), h(0, 90)), ('C1-100', 'C', 0.5, h(0, 20), h(0, 90)),
           ('C1-210', 'A2', 5.0, h(2, 95), h(3, 40))]                                                         # entra dentro e sai depois do fim
    vivas = {('C1-220', 'A2'), ('C1-230', 'A2+20')}; extra = [f'E;{h(2, 60)};C1-220;A2;LIMITE;1', f'X;{h(3, 99)};C1-220;A2;pendente', f'E;{h(2, 60)};C1-200;A2;SINAL;1', f'E;{h(2, 61)};C1-200;A1;RECUSA;custo', f'E;{h(3, 61)};C1-300;A1;RECUSA;custo']
    b = monta(ops, extra, vivas); s = monta([('C1-100', 'A2', 1.5, h(0, 20), h(0, 90)), ('C1-300', 'A2', 8.0, h(3, 20), h(3, 90))]); v = [tudo[0]]
    return {('BTC', 'base'): b, ('BTC', 'estresse'): s, ('XAU', 'base'): v, ('XAU', 'estresse'): v}


class Repo:
    """repositorio de brinquedo com a regra, o codigo e os ramos das tres IAs"""
    def __init__(s, d):
        s.r = d + '/repo'; os.makedirs(s.r); s.n = 0; s.g('init', '-q', '-b', 'main')
        for p in [M.REGRA] + M.CODIGO: os.makedirs(os.path.dirname(f'{s.r}/{p}'), exist_ok=True); shutil.copy(f'{M.RAIZ}/{p}', f'{s.r}/{p}')
        s.g('add', '-A'); s.g('commit', '-qm', 'regra'); s.c = s.g('rev-parse', 'HEAD')
        for b in [*M.RAMO.values(), M.MEU]: s.g('update-ref', 'refs/remotes/' + b, s.c)

    def g(s, *a, quando='2026-12-31T00:00:00Z'): e = {**os.environ, 'GIT_COMMITTER_DATE': quando, 'GIT_AUTHOR_DATE': quando}; return subprocess.run(['git', '-C', s.r, '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', *a], check=True, capture_output=True, text=True, env=e).stdout.strip()

    def poe(s, ramo, arq, texto, quando='2026-12-31T00:00:00Z'):
        """commit de um arquivo no ramo, sem mexer na pasta"""
        s.n += 1; f = s.r + '/.git/x'; open(f, 'w').write(texto); b = s.g('hash-object', '-w', f); i = {**os.environ, 'GIT_INDEX_FILE': s.r + '/.git/ix'}; base = 'refs/remotes/' + ramo
        for a in (['read-tree', base], ['update-index', '--add', '--cacheinfo', f'100644,{b},{arq}']): subprocess.run(['git', '-C', s.r, *a], check=True, env=i)
        t = subprocess.run(['git', '-C', s.r, 'write-tree'], check=True, env=i, capture_output=True, text=True).stdout.strip(); x = s.g('commit-tree', t, '-p', base, '-m', f'c{s.n}', quando=quando); s.g('update-ref', base, x); return x

    def ponta(s, ramo): return s.g('rev-parse', 'refs/remotes/' + ramo)
    def volta(s, ramo, x): s.g('update-ref', 'refs/remotes/' + ramo, x)


def conta_(motor, T):
    S = a_mao(); A = M.agrega(S, 0, 3); num, den, est, conta, ops = A; j = CEL.index(('BTC', 1, 'A2')); k = CEL.index(('BTC', 1, 'C')); c = conta['BTC', 1, 'A2']
    T(num[:, j].tolist() == [1, 0, -1] and den[:, j].tolist() == [2, 0, 1], 'media: semana vazia entra; antes, depois e viva no corte ficam fora', f'{num[:, j]} {den[:, j]}')
    T(np.allclose(num[:, 16 + j], [2 - .25 - 1, 0, -1]) and den[:, 16 + j].tolist() == [2, 0, 1], 'contraste 1: sem operacao conta zero, par com algo vivo sai', f'{num[:, 16 + j]} {den[:, 16 + j]}')
    T(np.allclose(num[:, 32], [.5 - 2 + 1, 0, 1]) and den[:, 32].tolist() == [2, 0, 2], 'contraste 2: C menos A2, mesmo criterio', f'{num[:, 32]} {den[:, 32]}'); T(est[:, j].tolist() == [1.5, 1] and num[:, k].sum() == .5, 'estresse com o mesmo recorte', str(est[:, j]))
    f = M.uma_por_vez(ops['BTC', 1, 'A2']); r = M.resumo(f, 21); T([x[2] for x in f] == [-1.0, -1.0] and np.isclose(r['por_dia'], 2 / 21) and r['queda_R_realizado'] == 2, 'uma posicao por vez usa o mesmo recorte (o rascunho 6 dava -1, -1, +9)', f"{[x[2] for x in f]} {r['por_dia']:.4f} por dia, queda {r['queda_R_realizado']}")
    T(c['elegiveis'] == 6 == c['op'] + c['viva: posicao aberta'] + c['viva: ordem pendente'] + sum(v for q, v in c.items() if q.startswith('sem')) and c['viva: posicao aberta'] == c['viva: ordem pendente'] == 1 and c['pares fora por algo vivo'] == 3, 'contagem fecha: elegiveis = operacoes + vivas + sem operacao', str(dict(c))); T(conta['BTC', 1, 'A1']['RECUSA custo'] == 1, 'recusa fora do periodo nao conta')
    T(M.iguais(A, M.agrega2(S, 0, 3)), 'caso feito a mao: os dois agregadores iguais, contagens tambem'); T(num.shape == (3, 36), '16 medias, 16 contrastes 1 e 4 contrastes 2')
    z = M.uma_por_vez([(10, -1, None, None, None), (20, -2, 30, 5.0, 1.0)]); T(z == [], 'posicao aberta no fim ocupa a vaga e nao vira resultado')
    r = M.resumo([(0, 1, 2.0, 1.5), (2, 3, -1.0, 2.5), (4, 5, -.5, 5.0)], 3, dict(contrato=100, lote_min=.01)); T(r['ganho_medio_R'] == 2 and r['perda_media_R'] == -.75 and r['queda_R_realizado'] == 1.5 and np.isclose(r['cabe_com_US$200'], 1 / 3) and np.isclose(r['cabe_com_US$300'], 2 / 3), 'relatorio: ganho e perda medios, queda realizada e o que cabe em 200 e 300', str(r)); T('confirmar' in M.resumo([(0, 1, 2.0, 1.5)], 3)['cabe_com_US$200'], 'sem especificacao do MT5 o dinheiro sai como a confirmar')
    # 24 semanas inventadas, dois ativos
    g = np.random.default_rng(5); n = 750000; t0 = SEG + M.sem_de(M.ms_de('2026-02-02')) * SEMANA; s0 = M.sem_de(t0); dr = tempfile.mkdtemp(); arq = {}; corte = {}
    for a, p0, dp in (('BTC', 60000, 6.0), ('XAU', 3500, .35)):
        tt = t0 + np.cumsum(g.exponential(19300, n).astype(np.int64)); tt = tt[tt < t0 + 24 * SEMANA]; b = np.round(p0 + np.cumsum(g.normal(0, dp, len(tt))), 2); q = np.round(b + dp * .3, 2); L = [f'{x},{y:.2f},{w:.2f}\n' for x, y, w in zip(tt, b, q)]; arq[a] = f'{dr}/{a}.csv'; corte[a] = f'{dr}/{a}_c.csv'; open(arq[a], 'w').writelines(L); open(corte[a], 'w').writelines(l for l, x in zip(L, tt) if x < t0 + 20 * SEMANA)
    os.makedirs(dr + '/c'); S = M.roda(motor, arq, dr); Sc = M.roda(motor, corte, dr + '/c'); A = M.agrega(S, s0, s0 + 24); a2 = M.agrega2(S, s0, s0 + 24); T(M.iguais(A, a2), '24 semanas, dois ativos: os dois agregadores iguais', f'{int(A.den[:, :16].sum())} operacoes, {int(A.den[:, 16:32].sum())} pares')
    B, C = M.agrega(S, s0, s0 + 20), M.agrega(Sc, s0, s0 + 20); T(all(np.allclose(x, y) for x, y in zip(B[:3], C[:3])) and {q: M.uma_por_vez(v) for q, v in B.ops.items()} == {q: M.uma_por_vez(v) for q, v in C.ops.items()} and M.iguais(B, M.agrega2(S, s0, s0 + 20)), 'cortar na semana 20 da o mesmo que nunca ter tido dados depois dela', f"{sum(v for x in B.conta.values() for q, v in x.items() if q.startswith('viva'))} vivas no corte")
    d1, d2 = M.decide(*A[:3], 2000), M.decide(*a2[:3], 2000); T(np.allclose(d1['limite'], d2['limite'], equal_nan=True) and not d1['passa'].any(), 'preco ao acaso com custo: nada passa, decisao igual', f"maior limite inferior {np.nanmax(d1['limite'][:16]):+.3f}R")
    e = lambda m: sorted((l.split(';')[1], l.split(';')[2]) for l in S['XAU', m] if ';ELEGIVEL;' in l); T(e('base') == e('estresse'), 'estresse: mesmas pernadas nas mesmas horas'); u = M.uma_por_vez(A.ops['XAU', 1, 'A1']); T(len(u) < len(A.ops['XAU', 1, 'A1']) and all(x[1] <= y[0] for x, y in zip(u, u[1:])), 'uma posicao por vez: sem sobreposicao')
    R = json.loads(json.dumps(M.relatorio(A, d1, 24))); x = R['celulas']['XAU M1 A1']; T(all(q in x for q in ('menor_efeito_visivel_R', 'contagem', 'limitadas_sem_preencher')) and x['limitadas_sem_preencher'] > 0 and x['contagem']['elegiveis'] == sum(v for q, v in x['contagem'].items() if q == 'op' or q[:4] in ('viva', 'sem:')), 'relatorio completo e contagem fechada', str({q: x[q] for q in ('operacoes', 'menor_efeito_visivel_R', 'limitadas_sem_preencher')}))
    num2, den2, est2 = np.empty((96, 36)), np.tile(A.den, (4, 1)), A.est.copy(); num2 = np.random.default_rng(3).normal(0, 1, den2.shape) * np.sqrt(den2) - .1 * den2
    for q, m in ((0, .4), (16, .3)): num2[:, q] = den2[:, q] * m + np.random.default_rng(1 + q).normal(0, 1, 96)
    est2[0, 0] = est2[1, 0] * .3; d = M.decide(num2, den2, est2, 2000); T(d['escolhidas'] == [0] and d['semanas'] == 26, 'vantagem plantada em uma celula: so ela passa', str(d['pede'])); est2[0, 0] *= -1; T(not M.decide(num2, den2, est2, 2000)['passa'].any(), 'a mesma celula com estresse negativo: nao passa')
    # confirmacao: so as celulas fixadas
    y = M.confirmacao(num2[:26], den2[:26], [0], 26, 2000); T(list(y) == [M.NOMES[0]] and y[M.NOMES[0]]['veredito'] == 'confirma', 'confirmacao: vantagem que continua confirma', str(y)); y = M.confirmacao(num2[:52], den2[:52], [0, 1], 52, 2000); T([v['veredito'] for v in y.values()] == ['confirma', 'nao confirma'], 'confirmacao com duas celulas e 52 semanas: uma sim, uma nao')
    v = den2[:26].copy(); w = num2[:26].copy(); v[3] = w[3] = 0; T('inconclusivo' in M.confirmacao(w, v, [0], 26, 2000)[M.NOMES[0]]['veredito'], 'menos de 26 semanas validas: inconclusivo')
    for q, a in (('prazo menor que 26 semanas', (num2[:20], den2[:20], [0], 20)), ('semanas a mais que o fixado', (num2[:30], den2[:30], [0], 26)), ('tres celulas', (num2[:26], den2[:26], [0, 1, 2], 26))):
        try: M.confirmacao(*a, 200); T(False, q)
        except SystemExit as x: T(True, 'confirmacao recusa: ' + q)
    shutil.rmtree(dr)


def portao_(T, nega):
    # manifesto, pareceres e precos inventados
    dd = tempfile.mkdtemp(); R = Repo(dd); c = R.c; DEC = 'colaboracao/decisoes/'; RES = 'colaboracao/resultados/'; ok_ = 'Aprovo congelar e medir ' + c; p = f'{R.r}/{DEC}T034_congelado.json'; fora = f'{R.r}/{RES}T034_exploracao.json'; H = 3600000
    for x in (p, fora): os.makedirs(os.path.dirname(x), exist_ok=True)
    def cot(nome, de, ate, extra=(), tira=None): q = f'{dd}/{nome}.csv'; open(q, 'w').write(''.join(f'{x},1,2\n' for x in range(M.ms_de(de), M.ms_de(ate), H) if not tira or not M.ms_de(tira[0]) <= x < M.ms_de(tira[1])) + ''.join(extra)); return dict(arquivo=q, sha256=M.sha(q))
    ac = {q: R.poe(M.RAMO[q], M.ACEITE[q], f'# Aceite de {q}\n\n{ok_}\n') for q in M.RAMO}; bom = cot('bom', '2025-01-01', '2026-11-30'); base = dict(commit=c, aceites=ac, dados=dict(BTC=bom, XAU=bom), inicio='2025-01-01', fim='2026-12-01')
    def grava(arq=None, publica=True, **a): arq = arq or p; s = json.dumps({**base, **a}); open(arq, 'w').write(s); publica and R.poe(M.MEU, os.path.relpath(arq, R.r), s)
    abre = lambda: M.abre_exploracao(p, fora, R.r)
    grava(); _, a0, a1 = abre(); T((a1 - a0, M.ini_de(a0), M.ini_de(a1)) == (99, M.ms_de('2025-01-06'), M.ms_de('2026-11-30')), 'manifesto certo abre: 99 semanas inteiras, de 06/01/2025 ate antes de 30/11/2026')
    os.rename(p, p + 'x'); nega(abre, 'manifesto', 'sem manifesto'); open(p, 'w').close(); nega(abre, 'manifesto', 'manifesto vazio'); grava(commit='0' * 40); nega(abre, 'nao existe', 'commit errado'); grava(publica=False, espec={}); nega(abre, 'publicado', 'manifesto que so existe na minha maquina')
    grava(aceites={'Codex': ac['Codex']}); nega(abre, 'Meta', 'falta o aceite da Meta'); grava(aceites={'Codex': ac['Codex'], 'Meta': ac['Codex']}); nega(abre, 'ramo', 'parecer do ramo de outra IA')
    me = M.RAMO['Meta']; pt = R.ponta(me)
    for nome, txt in (('"nao aprovo" junto da linha', f'NÃO APROVO.\n{ok_}\n'), ('linha citada com >', f'> {ok_}\n'), ('linha entre aspas', f'"{ok_}"\n'), ('linha com ressalva depois', f'{ok_}, desde que mude o prazo\n'), ('aprovo de outro commit', 'Aprovo congelar e medir ' + 'a' * 40 + '\n'), ('aceite revogado', f'{ok_}\nRevogado.\n')):
        x = R.poe(me, M.ACEITE['Meta'], txt); grava(aceites={**ac, 'Meta': x}); nega(abre, 'linha exata', nome); R.volta(me, pt)
    x = R.poe(me, 'colaboracao/revisoes/outro.md', ok_ + '\n'); R.volta(me, c); y = R.poe(me, 'colaboracao/revisoes/outro.md', ok_ + '\n'); grava(aceites={**ac, 'Meta': y}); nega(abre, 'nao tem', 'linha certa em arquivo que nao e o do aceite'); R.volta(me, pt)
    R.poe(me, M.ACEITE['Meta'], 'Mudei de ideia.\n'); grava(); nega(abre, 'mudou', 'aceite trocado depois do commit citado'); R.volta(me, pt)
    q = f'{R.r}/{M.CODIGO[0]}'; t = open(q).read(); open(q, 'w').write(t + ' '); grava(); nega(abre, 'nao e igual', 'motor mexido depois do aprovo'); open(q, 'w').write(t); grava(inicio='2025-06-02'); nega(abre, 'periodo', 'periodo trocado')
    d = lambda x: grava(dados=dict(BTC=x, XAU=bom)); meio = M.ms_de('2026-01-01') + 5
    d(cot('res', '2025-01-01', '2026-11-30', [f'{M.RESERVA + 5},1,2\n'])); nega(abre, 'fora do periodo', 'tick do periodo reservado'); d(cot('fim', '2025-01-01', '2026-12-01')); nega(abre, 'fora do periodo', 'tick depois da ultima semana'); d(cot('ord', '2025-01-01', '2026-11-29', [f'{meio},1,2\n', f"{M.ms_de('2026-11-29T23:00')},1,2\n"])); nega(abre, 'ordem', 'primeira e ultima linhas certas, meio fora de ordem')
    d(cot('bur', '2025-01-01', '2026-11-30', tira=('2025-06-02', '2025-06-23'))); nega(abre, 'semanas com menos', 'buraco de tres semanas escondido'); grava(dados=dict(BTC={**M.json.loads(M.json.dumps(cot('bur', '2025-01-01', '2026-11-30', tira=('2025-06-02', '2025-06-23')))), 'semanas_curtas': [21, 22, 23]}, XAU=bom)); T(abre()[1] == a0, 'o mesmo buraco, declarado antes, abre')
    d(cot('neg', '2025-01-01', '2026-11-29T22:00', [f"{M.ms_de('2026-11-29T22:00')},2,1\n"])); nega(abre, 'impossivel', 'ask menor que bid'); d({**bom, 'sha256': '0' * 64}); nega(abre, 'diferentes', 'arquivo de precos trocado')
    cot('lon', '2024-12-01', '2027-03-01'); s0, s1 = M.semanas_exploracao(); z = M.prepara(dd + '/lon.csv', dd + '/cort.csv', M.ms_de('2025-01-01'), M.ini_de(s1)); T(z['sha256'] == bom['sha256'], 'prepara corta antes do motor: nada anterior ao inicio nem do fim em diante')
    grava(); open(fora, 'w').write('{}'); nega(abre, 'uma vez', 'segunda medicao'); R.poe(M.MEU, RES + 'T034_exploracao.json', '{}'); os.remove(fora); nega(abre, 'uma vez', 'resultado ja publicado e apagado da pasta')
    # confirmacao
    R.volta(M.MEU, c); ex = json.dumps(dict(commit=c, confirmar=[0], semanas=30)); open(fora, 'w').write(ex); R.poe(M.MEU, RES + 'T034_exploracao.json', ex); linha = 'Registro a exploracao da T034 ' + M.sha(fora); reg = {q: R.poe(M.RAMO[q], M.REGISTRO[q], linha + '\n', '2027-01-02T00:00:00Z') for q in M.RAMO}; pc = f'{R.r}/{DEC}T034_confirmacao.json'; f2 = f'{R.r}/{RES}T034_confirmacao.json'; bc = cot('conf', '2027-01-04', '2027-08-02'); conf = dict(registros=reg, dados=dict(BTC=bc, XAU=bc)); hoje = '2027-08-02'; abc = lambda: M.abre_confirmacao(pc, fora, f2, hoje, R.r)
    grava(pc, **conf); y = abc(); T(y[1] == [0] and (y[2], y[3] - y[2]) == (M.sem_de(M.RESERVA), 30), 'confirmacao certa abre: 30 semanas a partir de 04/01/2027'); hoje = '2027-07-30'; nega(abc, 'data', 'confirmacao antes da data'); hoje = '2027-08-02'
    mm = R.ponta(M.MEU); novo = json.dumps(dict(commit=c, confirmar=[1], semanas=26)); open(fora, 'w').write(novo); nega(abc, 'publicado', 'exploracao trocada so na pasta'); R.poe(M.MEU, RES + 'T034_exploracao.json', novo); nega(abc, 'mudado', 'exploracao trocada e publicada de novo'); R.volta(M.MEU, c); R.poe(M.MEU, RES + 'T034_exploracao.json', novo); grava(pc, **conf); nega(abc, 'linha exata', 'exploracao, celula e prazo trocados juntos, com historico refeito: os registros das outras duas nao batem'); open(fora, 'w').write(ex); R.volta(M.MEU, mm)
    grava(pc, **{**conf, 'registros': {'Codex': reg['Codex']}}); nega(abc, 'Meta', 'falta o registro da Meta'); pm = R.ponta(me); tarde = R.poe(me, M.REGISTRO['Meta'], '\n' + linha + '\n', '2027-03-10T00:00:00Z'); grava(pc, **{**conf, 'registros': {**reg, 'Meta': tarde}}); hoje = '2027-12-01'; nega(abc, 'fora do periodo', 'registro feito em marco: a conta so comeca na segunda seguinte'); bt = cot('tar', '2027-03-15', '2027-10-11'); grava(pc, **{**conf, 'registros': {**reg, 'Meta': tarde}, 'dados': dict(BTC=bt, XAU=bt)}); T(M.ini_de(abc()[2]) == M.ms_de('2027-03-15'), 'com precos a partir dessa segunda, abre'); R.volta(me, pm); hoje = '2027-08-02'
    bl = cot('lon2', '2027-01-04', '2027-08-09'); grava(pc, **{**conf, 'dados': dict(BTC=bl, XAU=bl)}); nega(abc, 'fora do periodo', 'tick depois da data da analise unica'); ba = cot('ant', '2027-01-01', '2027-08-02'); grava(pc, **{**conf, 'dados': dict(BTC=ba, XAU=ba)}); nega(abc, 'fora do periodo', 'tick anterior a reserva na confirmacao'); grava(pc, **conf); open(f2, 'w').write('{}'); nega(abc, 'uma vez', 'segunda confirmacao')
    r = subprocess.run(['python3', M.AQUI + '/78_t034_medida.py', 'mede'], capture_output=True, text=True); T('RECUSADO' in r.stderr and r.returncode != 0, 'no repositorio de verdade, hoje, a medicao recusa', r.stderr.strip()); shutil.rmtree(dd)


def testes(motor, parte='tudo'):
    """parte: conta, portao ou tudo. As duas partes nao dependem uma da outra"""
    ok = [0, 0]

    def T(q, n, d=''): ok[0 if q else 1] += 1; print('PASSOU' if q else 'FALHOU', n, '|', d)

    def nega(f, trecho, n):
        try: f(); T(False, n, 'aceitou')
        except M.Recusa as e: T(trecho in str(e), n, str(e))
    if parte in ('conta', 'tudo'): conta_(motor, T)
    if parte in ('portao', 'tudo'): portao_(T, nega)
    print('TOTAL:', *ok); return ok[1]
