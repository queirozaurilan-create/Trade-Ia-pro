#!/usr/bin/env python3
"""Testes da trava 79 com repositorio de brinquedo e precos inventados. Uso: 98_portao_testes.py [B=pasta temporaria]. Nao usa rede nem preco real."""
import importlib, json, multiprocessing as mp, os, shutil, subprocess, sys, tempfile, time, zipfile, hashlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); P = importlib.import_module('79_portao'); Recusa = P.Recusa
EU = 'SMC_SmartGrid/pesquisa/79_portao.py'; REGRA = 'colaboracao/tarefas/regra.md'; MED = 'SMC_SmartGrid/pesquisa/mede_teste.py'; ok = [0, 0]; H = 3600000; env = {**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}; os.environ.update(env)


def T(c, nome, det=''): ok[not c] += 1; print('PASSOU' if c else 'FALHOU', nome, '|', str(det)[:170], flush=True)
def nega(f, trecho, nome):
    try: f(); T(False, nome, 'ACEITOU')
    except Recusa as e: T(trecho in str(e), nome, e)
def sh(*a, d=None): return subprocess.run(a, cwd=d, check=True, capture_output=True, text=True).stdout.strip()


def zips(d, ativo, meses, preco, simb=None, tira=(), mexe=None):
    """arquivos mensais no formato oficial, uma cotacao por minuto"""
    L = []; s = P.SIMBOLO[ativo]; os.makedirs(d, exist_ok=True)
    for m in meses:
        t = np.arange(np.datetime64(m + '-01', 'm'), np.datetime64(str(np.datetime64(m) + np.timedelta64(1, 'M')) + '-01', 'm')); t = t[~np.isin(P.sem_de(t.astype('datetime64[ms]').astype('int64')), tira)]
        f = pd.DataFrame(dict(Exness='exness', Symbol=simb or s, Timestamp=[x.replace('T', ' ') + ':00.125Z' for x in np.datetime_as_string(t)], Bid=preco, Ask=preco + 1.0))
        if mexe: f = mexe(f)
        q = f'{d}/Exness_{s}_{m[:4]}_{m[5:]}.zip'
        with zipfile.ZipFile(q, 'w') as Z: Z.writestr(os.path.basename(q)[:-3] + 'csv', f.to_csv(index=False))
        L.append(q)
    return L


MEDE = """import json, os, numpy as np
def mede(e):
    L = os.environ.get('T900_LOG'); L and os.write(os.open(L, os.O_APPEND | os.O_CREAT | os.O_WRONLY), b'motor\\n')
    if os.environ.get('T900_MORRE'): os._exit(9)
    r = dict(segue=os.environ.get('T900_SEGUE', '1') == '1', semanas=int(os.environ.get('T900_SEMANAS', '30')), versao=1, linhas={}, selado=[], anterior=e['anterior'])
    for a, p in e['series'].items():
        s = np.memmap(p, dtype=[('t', '<i8'), ('b', '<f8'), ('a', '<f8')], mode='r'); r['linhas'][a] = [len(s), float(s['b'][0])]
        for f in (lambda: open(p, 'r+b', buffering=0).write(b'x'), lambda: os.write(int(p.split('/')[-1]), b'x'), lambda: os.truncate(int(p.split('/')[-1]), 0)):
            try: f(); r['selado'].append(False)
            except OSError: r['selado'].append(True)
    return r
"""


class Mundo:
    """um GitHub de brinquedo (repositorio nu) e copias dele"""
    def __init__(s, d):
        s.d = d; s.nu = d + '/hub.git'; s.n = 0; s.envios = {}; sh('git', 'init', '-q', '--bare', '-b', 'main', s.nu); s.a = d + '/a'; sh('git', 'init', '-q', '-b', 'main', s.a); sh('git', 'remote', 'add', 'origin', s.nu, d=s.a)
        for x, c in ((EU, open(P.__file__).read()), (REGRA, 'regra\n'), (MED, MEDE)): os.makedirs(os.path.dirname(f'{s.a}/{x}'), exist_ok=True); open(f'{s.a}/{x}', 'w').write(c)
        sh('git', 'add', '-A', d=s.a); sh('git', 'commit', '-qm', 'regra', d=s.a); s.c = sh('git', 'rev-parse', 'HEAD', d=s.a)
        for b in ('main', P.MEU, *P.RAMO.values()): sh('git', 'push', '-q', 'origin', f'HEAD:refs/heads/{b}', d=s.a)
        P.atualiza(s.a)
    def copia(s): s.n += 1; q = f'{s.d}/c{s.n}'; sh('git', 'clone', '-q', s.nu, q); return q
    def poe(s, ramo, arq, texto, quando='2026-12-31T00:00:00Z'):
        """outra IA (ou eu) envia um arquivo ao ramo"""
        q = f'{s.d}/w'; shutil.rmtree(q, ignore_errors=True); sh('git', 'clone', '-q', '-b', ramo, s.nu, q); os.makedirs(os.path.dirname(f'{q}/{arq}'), exist_ok=True); open(f'{q}/{arq}', 'wb').write(texto if isinstance(texto, bytes) else texto.encode())
        sh('git', 'add', '-A', d=q); sh('git', 'commit', '-qm', arq, d=q); sh('git', 'push', '-q', 'origin', ramo, d=q); c = sh('git', 'rev-parse', 'HEAD', d=q); s.envios.setdefault(ramo, []).append((quando, '', c)); return c
    def ponta(s, r): return sh('git', 'rev-parse', r, d=s.nu)
    def volta(s, r, c): sh('git', 'update-ref', 'refs/heads/' + r, c, d=s.nu)


def corre(raiz, barreira, fila, morre, ZIP):
    """um processo de medicao com motor de mentira, que anota cada vez que e chamado"""
    try:
        if morre: P.roda = lambda m: os._exit(9)
        barreira.wait(); P.executa(raiz, 'T900', 'exploracao', ZIP, agora=P.RESERVADO); fila.put('publicou')
    except Recusa as e: fila.put('recusado: ' + str(e)[:90])


def juntos(raizes, morre, ZIP, log):
    os.environ['T900_LOG'] = log; open(log, 'w').close(); b, f = mp.Barrier(len(raizes)), mp.SimpleQueue(); L = [mp.Process(target=corre, args=(r, b, f, morre, ZIP)) for r in raizes]; [p.start() for p in L]; [p.join() for p in L]; o = open(log).read().split()
    while not f.empty(): o.append(f.get())
    return o


def main():
    d = tempfile.mkdtemp(dir=os.environ.get('B')); LOG = d + '/motor.txt'; M9 = ['2025-01', '2025-02', '2025-03']; per = ('2025-01-01', '2025-03-31')
    # precos
    zb, zx = zips(d + '/z', 'BTC', M9, 90000.0), zips(d + '/z', 'XAU', M9, 3000.0); ZIP = dict(BTC=zb, XAU=zx); (B, mb), (X, mx) = P.prepara('BTC', zb, *per), P.prepara('XAU', zx, *per); dados = P.prepara_tudo(ZIP, *per); P.TAREFAS['T900'] = dict(inicio=per[0], fim=per[1], arquivos=[REGRA], medida=MED, fases={'contagem': None, 'exploracao': None, 'confirmacao': 'exploracao'})
    T((B['semanas'], B['semanas_curtas'], len(B['fontes'])) == (12, [], 3) and dados == dict(BTC=B, XAU=X) and 'mediana' not in json.dumps(dados), 'monta os precos dos arquivos oficiais e corta no fim', B['linhas'])
    pr = lambda z, a='BTC', p=per: P.prepara(a, z, *p)[0]; q = lambda n, **k: zips(f'{d}/{n}', 'BTC', M9, 90000.0, **k)
    nega(lambda: pr(zx), 'nao sao os meses oficiais', 'arquivo do ouro entregue como BTC'); nega(lambda: pr(q('s', simb='XAUUSDm')), 'simbolo nao e', 'arquivo com nome de BTC e conteudo de ouro'); nega(lambda: pr(zb[:2]), 'nao sao os meses', 'falta um mes')
    def inf(f): f.loc[5, ['Bid', 'Ask']] = np.inf; return f
    def cruz(f): f.loc[5, 'Ask'] = f.Bid[5] - 1; return f
    nega(lambda: pr(q('i', mexe=inf)), 'impossivel', 'preco infinito'); nega(lambda: pr(q('c', mexe=cruz)), 'impossivel', 'ask menor que bid'); nega(lambda: pr(q('o', mexe=lambda f: f.iloc[::-1])), 'ordem', 'fora da ordem do relogio')
    s0 = P.sem_de(P.ms_de('2025-02-03')); T(pr(q('1', tira=[s0]))['semanas_curtas'] == [s0 - P.sem_de(P.ms_de('2025-01-06'))], 'uma semana sem cotacao: aceita e anota sozinho qual foi'); nega(lambda: pr(q('2', tira=[s0, s0 + 2])), 'INCONCLUSIVO', 'duas semanas sem cotacao em doze: inconclusivo, sem escolha de quem mede')
    q_i = q('i', mexe=inf); q_h = q('h', mexe=lambda f: f.iloc[::60]); nega(lambda: P.confere_par(dict(BTC=B, XAU={**B, 'simbolo': 'XAUUSDm'}), dict(BTC=mb, XAU=mb)), 'origem trocados', 'o mesmo arquivo nos dois ativos'); fx = [{**f, 'url': f['url'].replace('BTCUSDm', 'XAUUSDm')} for f in B['fontes']]; nega(lambda: P.confere_par(dict(BTC=B, XAU={**B, 'simbolo': 'XAUUSDm', 'fontes': fx}), dict(BTC=mb, XAU=mb)), 'duas vezes', 'o mesmo arquivo com o rotulo trocado'); nega(lambda: P.confere_par(dados, dict(BTC=mx, XAU=mb)), 'trocados', 'precos trocados entre os ativos')
    # aceite e manifesto
    W = Mundo(d); man = dict(tarefa='T900', fase='exploracao', commit=W.c, dados=dados, inicio=per[0], fim=per[1]); N = lambda t, q='', f='exploracao': P.nome('T900', f, t, q); hs = lambda b: hashlib.sha256(b).hexdigest()
    base = W.ponta(P.MEU), {q: W.ponta(r) for q, r in P.RAMO.items()}
    def zera(): W.volta(P.MEU, base[0]); [W.volta(P.RAMO[q], c) for q, c in base[1].items()]; sh('git', 'fetch', '-q', '-p', 'origin', d=W.a)
    def monta(m=man, ac=None):
        b = json.dumps(m).encode(); W.poe(P.MEU, N('manifesto'), b); l = P.linha_aceite('T900', 'exploracao', m, hs(b))
        for q, r in P.RAMO.items():
            x = (ac or {}).get(q, l + '\n'); x is not None and W.poe(r, N('aceite', q), x.replace('LINHA', l))
    def caso(trecho, nome, m=man, ac=None, antes=None, raiz=None, z=None):
        zera(); monta(m, ac); antes and antes(); q = raiz or W.copia(); nega(lambda: P.abre(q, 'T900', 'exploracao', z or ZIP, agora=P.RESERVADO), trecho, nome); T(sh('git', 'log', '--all', '--format=%H', '--', N('reserva'), d=W.nu) == '', '   e nenhuma reserva foi gasta')
    caso('Meta nao tem', 'falta o aceite da Meta', ac=dict(Meta=None)); caso('exatamente', 'aceite dentro de bloco de codigo', ac=dict(Meta='```\nLINHA\n```\n')); caso('exatamente', 'aceite com "Nao autorizo" embaixo', ac=dict(Codex='LINHA\nNao autorizo.\n')); caso('exatamente', 'aceite de outro manifesto', ac=dict(Codex=P.linha_aceite('T900', 'exploracao', man, '0' * 64)))
    def muda(): W.poe(P.RAMO['Meta'], N('aceite', 'Meta'), 'Revogado.\n')
    caso('exatamente', 'aceite revogado depois', antes=muda); caso('mudado depois', 'manifesto trocado depois do aceite', antes=lambda: W.poe(P.MEU, N('manifesto'), json.dumps({**man, 'fim': '2025-03-24'}))); caso('periodo diferente', 'periodo que entra na reserva', m={**man, 'fim': '2027-02-01'})
    zera(); monta(); q = W.copia(); open(f'{q}/{REGRA}', 'a').write('x'); nega(lambda: P.abre(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'nao e igual', 'regra mexida depois do aceite')
    # quatro furos achados pelo Codex na rodada 1, com manifesto e aceites validos
    caso('diferentes dos aprovados', 'dados desde 01/01 com a regra e o manifesto dizendo 08/01', m={**man, 'inicio': '2025-01-08'}, antes=lambda: P.TAREFAS['T900'].update(inicio='2025-01-08')); P.TAREFAS['T900']['inicio'] = per[0]
    caso('diferentes dos aprovados', 'SHA trocado no manifesto', m={**man, 'dados': dict(BTC={**B, 'sha256': 'f' * 64}, XAU=X)}); caso('os precos sao diferentes dos aprovados no manifesto', 'arquivo com preco infinito: a recusa nao mostra nada do preco', z=dict(BTC=q_i, XAU=zx))
    zera(); monta({**man, 'arquivos': [EU]}); q = W.copia(); open(f'{q}/{REGRA}', 'a').write('x'); nega(lambda: P.abre(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'nao e igual', 'manifesto que esconde a regra da lista: a lista obrigatoria e a do programa')
    def outra(f): b = json.dumps({**man, 'fase': f}).encode(); W.poe(P.MEU, N('manifesto', '', f), b); [W.poe(r, N('aceite', a, f), P.linha_aceite('T900', f, man, hs(b)) + '\n') for a, r in P.RAMO.items()]
    zera(); outra('confirmacao'); outra('exploracao2'); q = W.copia(); nega(lambda: P.abre(q, 'T900', 'confirmacao', ZIP, agora=P.RESERVADO), 'exploracao nao esta publicado', 'confirmacao sem exploracao'); nega(lambda: P.abre(q, 'T900', 'exploracao2', ZIP, agora=P.RESERVADO), 'nao existe', 'repetir a fase com outro nome')
    nega(lambda: P.abre(q, 'T901', 'exploracao', ZIP, agora=P.RESERVADO), 'nao esta', 'tarefa fora da lista') if W.poe(P.MEU, P.nome('T901', 'exploracao', 'manifesto'), json.dumps({**man, 'tarefa': 'T901'})) else 0
    nega(lambda: pr(q_h), 'INCONCLUSIVO', 'uma cotacao por hora nao conta como hora com cotacao')
    # tentativa unica
    zera(); monta(); q = W.copia(); o = juntos([q] * 6, False, ZIP, LOG); T(o.count('motor') == 1 and o.count('publicou') == 1 and len(o) == 7, 'seis processos ao mesmo tempo na mesma pasta: um chega ao motor', o)
    nega(lambda: P.abre(W.copia(), 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'uma tentativa', 'copia nova depois do resultado')
    vezes = []
    for _ in range(3): zera(); monta(); o = juntos([W.copia() for _ in range(5)], False, ZIP, LOG); vezes.append(o.count('motor'))
    T(vezes == [1, 1, 1], 'cinco copias separadas ao mesmo tempo, tres vezes: uma chega ao motor em cada', vezes)
    zera(); monta(); q = W.copia(); o = juntos([q], True, ZIP, LOG); T(o == [], 'queda do programa logo depois da reserva', o); nega(lambda: P.abre(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'uma tentativa', 'depois da queda, na mesma pasta: recusa'); nega(lambda: P.abre(W.copia(), 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'uma tentativa', 'depois da queda, em copia nova: recusa')
    W.poe(P.MEU, 'x.md', 'x'); q = f'{d}/ap'; sh('git', 'clone', '-q', '-b', P.MEU, W.nu, q); sh('git', 'rm', '-q', N('reserva'), d=q); sh('git', 'commit', '-qm', 'apaga', d=q); sh('git', 'push', '-q', 'origin', P.MEU, d=q); nega(lambda: P.abre(W.copia(), 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'uma tentativa', 'reserva apagada do ramo: o historico ainda mostra')
    zera(); monta(); q = W.copia(); g = f'{W.nu}/hooks/pre-receive'; open(g, 'w').write('#!/bin/sh\nexit 1\n'); os.chmod(g, 0o755); nega(lambda: P.abre(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'nao foi publicada', 'GitHub recusa a reserva: nada e medido'); os.remove(g)
    zera(); monta(); q = W.copia(); os.environ['T900_MORRE'] = '1'; nega(lambda: P.executa(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'tentativa esta gasta', 'a medicao morre no meio'); del os.environ['T900_MORRE']; nega(lambda: P.executa(W.copia(), 'T900', 'exploracao', ZIP, agora=P.RESERVADO), 'uma tentativa', 'depois dela, em copia nova: recusa')
    # tres furos achados pelo Codex na rodada 2
    for onde, no in (('monta', 'outro reserva, e um fetch de fundo atualiza a minha copia, enquanto monto os precos'), ('commit-tree', 'o mesmo, entre ler a ponta e enviar')):
        zera(); monta(); a, b = W.copia(), W.copia(); g_, mp_ = P.git, P.monta_precos; feito = []
        def outro(): P.git, P.monta_precos = g_, mp_; feito.append(P.abre(a, 'T900', 'exploracao', ZIP, agora=P.RESERVADO)); P.atualiza(b)
        def g2(r, *k, **w): (r == b and k[0] == 'commit-tree' and not feito) and outro(); return g_(r, *k, **w)
        def m2(*k): x = mp_(*k); feito or outro(); return x
        if onde == 'monta': P.monta_precos = m2
        else: P.git = g2
        try: P.abre(b, 'T900', 'exploracao', ZIP, agora=P.RESERVADO); T(False, no, 'as duas abriram')
        except Recusa as e: T(len(feito) == 1 and P.no_ramo(b, P.MEU, N('reserva')) == feito[0]['reserva'], no, e)
        P.git, P.monta_precos = g_, mp_
    P.TAREFAS['T900']['fases']['exploracao'] = 'contagem'
    def cadeia(tira=(), troca={}):
        """fase contagem publicada a mao, com partes faltando ou trocadas, e a exploracao pedindo para abrir"""
        zera(); mc = json.dumps({**man, 'fase': 'contagem'}).encode(); rc = json.dumps(dict(tarefa='T900', fase='contagem', manifesto=hs(mc), quem='x', **troca.get('reserva', {}))).encode(); C = lambda t, a='': N(t, a, 'contagem')
        x = json.dumps({**dict(tarefa='T900', fase='contagem', commit=W.c, manifesto=hs(mc), reserva=hs(rc), resultado=dict(segue=True)), **troca.get('resultado', {})}).encode(); pr_ = [('manifesto', mc), ('reserva', rc), ('resultado', x)]
        for t_, b_ in (reversed(pr_) if 'ordem' in tira else pr_): t_ in tira or W.poe(P.MEU, C(t_), b_)
        for a, r in P.RAMO.items(): 'aceite' in tira or W.poe(r, C('aceite', a), P.linha_aceite('T900', 'contagem', man, hs(mc)) + '\n')
        monta({**man, 'anterior': troca.get('cita', hs(x))}); return lambda: P.abre(W.copia(), 'T900', 'exploracao', ZIP, agora=P.RESERVADO)
    for tr, no, k in (('a reserva da fase contagem nao esta', 'resultado da contagem sem reserva', dict(tira=['reserva'])), ('o manifesto nao esta', 'sem manifesto', dict(tira=['manifesto'])), ('nao tem', 'sem aceites', dict(tira=['aceite'])), ('nao veio depois', 'resultado enviado antes da reserva', dict(tira=['ordem'])),
                      ('nao e desta reserva', 'resultado de outra reserva', dict(troca=dict(resultado=dict(reserva='0' * 64)))), ('nao e desta reserva', 'resultado so com commit e "segue", como no exemplo do Codex', dict(troca=dict(resultado=dict(manifesto=None, reserva=None)))), ('nao cita', 'manifesto novo que nao cita o resultado anterior', dict(troca=dict(cita=None)))): nega(cadeia(**k), tr, 'fase anterior: ' + no)
    T(cadeia()()['resultado_anterior'] == dict(segue=True), 'fase anterior completa: abre'); P.TAREFAS['T900']['fases']['exploracao'] = None
    zera(); monta(); q = W.copia(); g_ = P.roda
    def troca_no_meio(m): open(f'{q}/{MED}', 'a').write('\nraise SystemExit(5)\n'); L = [open(z, 'rb').read() for z in zb]; [open(z, 'wb').write(b'x') for z in zb]; r = g_(m); [open(z, 'wb').write(c) for z, c in zip(zb, L)]; return r
    P.roda = troca_no_meio; h = P.executa(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO); P.roda = g_; x = json.loads(P.no_ramo(q, P.MEU, N('resultado')))['resultado']
    T(x['linhas'] == dict(BTC=[B['linhas'], 90000.0], XAU=[X['linhas'], 3000.0]) and x['versao'] == 1, 'precos e programa trocados na pasta durante a medicao e devolvidos depois: a medicao nem ve', x['linhas']); T(len(x['selado']) == 6 and all(x['selado']), 'quem mede nao consegue escrever nos precos', x['selado'])
    nega(lambda: P.fecha(W.copia(), 'T900', 'exploracao', dict(reserva=b'x'), dict(segue=False)), 'sem a reserva', 'publicar resultado sem ter a reserva')
    # confirmacao
    man = {**man, 'anterior': h}; l = P.linha_registro('T900', 'exploracao', h) + '\n'; reg = {a: W.poe(r, N('registro', a), l, '2027-03-10T12:00:00Z' if a == 'Meta' else '2027-01-02T00:00:00Z') for a, r in P.RAMO.items()}; q = W.copia(); env_ = lambda r: W.envios[r]
    f = lambda i, z: P.confere_confirmacao(q, 'T900', {**man, 'inicio': i, 'fim': z}, env_); T(f('2027-03-15', '2027-10-11')['semanas'] == 30, 'confirmacao: 30 semanas a partir da segunda depois do ultimo registro, pela hora do GitHub'); nega(lambda: f('2027-01-04', '2027-08-02'), '2027-03-15', 'janela que comeca antes do segundo registro')
    nega(lambda: P.confere_confirmacao(q, 'T900', man, lambda r: []), 'nao informa quando', 'sem a hora do GitHub, a data do commit nao serve'); nega(lambda: P.confere_confirmacao(q, 'T900', {**man, 'commit': '1' * 40}, env_), 'regra diferente', 'regra trocada depois da exploracao')
    W.poe(P.MEU, N('resultado'), '{}'); P.atualiza(q); nega(lambda: f('2027-03-15', '2027-10-11'), 'mudado depois', 'resultado da exploracao trocado')
    for n, seg, tr, no in ((30, False, 'nao autoriza', 'exploracao que nao passou nao abre a confirmacao'), (10, True, '26 a 52', 'confirmacao de 10 semanas'), (60, True, '26 a 52', 'confirmacao de 60 semanas')):
        man.pop('anterior', None); zera(); monta(); q = W.copia(); os.environ.update(T900_SEGUE='01'[seg], T900_SEMANAS=str(n)); man['anterior'] = P.executa(q, 'T900', 'exploracao', ZIP, agora=P.RESERVADO); nega(lambda: f('2027-03-15', '2027-10-11'), tr, no)
    shutil.rmtree(d); print('TOTAL:', *ok); return ok[1]


if __name__ == '__main__': sys.exit(main() > 0)
