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


def repositorio(d):
    """repositorio de brinquedo com a regra, o codigo e um parecer por ramo. Devolve manifesto valido e quem escreve pareceres"""
    r = d + '/repo'; os.makedirs(r); g = lambda *a: subprocess.run(['git', '-C', r, '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'commit.gpgsign=false', *a], check=True, capture_output=True, text=True).stdout.strip(); g('init', '-q', '-b', 'main')
    for p in [M.REGRA] + M.CODIGO: os.makedirs(os.path.dirname(f'{r}/{p}'), exist_ok=True); shutil.copy(f'{M.RAIZ}/{p}', f'{r}/{p}')
    g('add', '-A'); g('commit', '-qm', 'regra'); c = g('rev-parse', 'HEAD')
    def parecer(ramo, texto): g('checkout', '-q', '-B', 'tmp', c); open(r + '/p.md', 'w').write(texto); g('add', '-A'); g('commit', '-qm', 'p'); x = g('rev-parse', 'HEAD'); (ramo and g('update-ref', 'refs/remotes/' + ramo, x)); g('checkout', '-q', 'main'); return dict(commit=x, arquivo='p.md')
    return r, c, {q: parecer(ramo, f'# parecer de {q}\n\nAprovo congelar e medir {c}\n') for q, ramo in M.RAMO.items()}, parecer


def testes(motor):
    ok = [0, 0]

    def T(q, n, d=''): ok[0 if q else 1] += 1; print('PASSOU' if q else 'FALHOU', n, '|', d)

    def nega(f, trecho, n):
        try: f(); T(False, n, 'aceitou')
        except M.Recusa as e: T(trecho in str(e), n, str(e))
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
    # manifesto e pareceres inventados
    dd = tempfile.mkdtemp(); raiz, co, ac, parecer = repositorio(dd); p = dd + '/m.json'; fora = dd + '/saida.json'
    def dados(de, ate, extra=0):
        o = {}
        for a in M.ATIVOS: q = f'{dd}/{a}{de}{extra}.csv'; open(q, 'w').write(''.join(f'{x},1,2\n' for x in range(M.ms_de(de), M.ms_de(ate) + extra, 86400000 // 2))); o[a] = dict(arquivo=q, sha256=M.sha(q))
        return o
    base = dict(commit=co, aceites=ac, dados=dados('2025-01-01', '2026-12-01'), inicio='2025-01-01', fim='2026-12-01'); abre = lambda: M.abre_exploracao(p, fora, raiz); grava = lambda **a: json.dump({**base, **a}, open(p, 'w'))
    grava(); _, a0, a1 = abre(); T((a1 - a0, M.ini_de(a0), M.ini_de(a1)) == (99, M.ms_de('2025-01-06'), M.ms_de('2026-11-30')), 'manifesto certo abre: 99 semanas inteiras, de 06/01/2025 ate antes de 30/11/2026')
    os.rename(p, p + 'x'); nega(abre, 'manifesto', 'sem manifesto'); open(p, 'w').close(); nega(abre, 'manifesto', 'manifesto vazio'); grava(commit='0' * 40); nega(abre, 'nao existe', 'commit errado')
    grava(aceites={'Codex': ac['Codex']}); nega(abre, 'Meta', 'falta o aceite da Meta'); grava(aceites={'Codex': ac['Codex'], 'Meta': ac['Codex']}); nega(abre, 'ramo', 'parecer do ramo de outra IA')
    grava(aceites={**ac, 'Meta': parecer(None, f'Aprovo congelar e medir {co}')}); nega(abre, 'ramo', 'aceite escrito fora do ramo da Meta')
    guarda = subprocess.run(['git', '-C', raiz, 'rev-parse', M.RAMO['Meta']], capture_output=True, text=True).stdout.strip()
    grava(aceites={**ac, 'Meta': parecer(M.RAMO['Meta'], f'NÃO APROVO congelar e medir {co}\n')}); nega(abre, 'nao escreveu', '"nao aprovo congelar e medir" nao vale como aprovo'); grava(aceites={**ac, 'Meta': parecer(M.RAMO['Meta'], f'Aprovo congelar e medir {"a" * 40}\n')}); nega(abre, 'nao escreveu', 'aprovo de outro commit'); subprocess.run(['git', '-C', raiz, 'update-ref', 'refs/remotes/' + M.RAMO['Meta'], guarda])
    q = f'{raiz}/{M.CODIGO[0]}'; t = open(q).read(); open(q, 'w').write(t + ' '); grava(); nega(abre, 'nao e igual', 'motor mexido depois do aprovo'); open(q, 'w').write(t)
    grava(inicio='2025-06-02'); nega(abre, 'periodo', 'periodo trocado'); grava(dados=dados('2025-01-01', '2027-01-08')); nega(abre, 'reservado', 'dado do periodo reservado'); grava(dados=dados('2025-08-01', '2026-12-01')); nega(abre, 'cobrem', 'dados que nao cobrem o periodo'); o = dados('2025-01-01', '2026-12-01', 1); o['BTC']['sha256'] = '0' * 64; grava(dados=o); nega(abre, 'diferentes', 'arquivo de precos trocado')
    grava(); open(fora, 'w').write('{}'); nega(abre, 'uma vez', 'segunda medicao'); ex = dd + '/ex.json'; json.dump(dict(commit=co, confirmar=[0], semanas=30), open(ex, 'w')); f2 = dd + '/c.json'; conf = dict(exploracao_sha256=M.sha(ex), celulas=[M.NOMES[0]], semanas=30, dados=dados('2027-01-04', '2027-08-02')); hoje = '2027-08-02'; abc = lambda: M.abre_confirmacao(p, ex, f2, hoje, raiz)
    grava(**conf); y = abc(); T(y[1] == [0] and y[3] - y[2] == 30, 'confirmacao certa abre: 30 semanas a partir de 04/01/2027'); hoje = '2027-07-30'; nega(abc, 'data', 'confirmacao antes da data'); hoje = '2027-08-02'; grava(**{**conf, 'celulas': [M.NOMES[1]]}); nega(abc, 'fixados', 'trocar a celula depois da exploracao'); grava(**{**conf, 'semanas': 26}); nega(abc, 'fixados', 'trocar o prazo'); grava(**{**conf, 'dados': dados('2027-01-01', '2027-08-02')}); nega(abc, 'antes da reserva', 'dado anterior a reserva na confirmacao')
    grava(**conf); json.dump(dict(commit=co, confirmar=[1], semanas=30), open(ex, 'w')); nega(abc, 'alterado', 'resultado da exploracao mexido'); json.dump(dict(commit=co, confirmar=[], semanas=None), open(ex, 'w')); grava(**{**conf, 'exploracao_sha256': M.sha(ex)}); nega(abc, 'nenhuma', 'nada aprovado: nao ha o que confirmar')
    r = subprocess.run(['python3', M.AQUI + '/78_t034_medida.py', 'mede'], capture_output=True, text=True); T('RECUSADO' in r.stderr and r.returncode != 0, 'no repositorio de verdade, hoje, a medicao recusa', r.stderr.strip()); shutil.rmtree(dd); shutil.rmtree(dr); print('TOTAL:', *ok); return ok[1]
