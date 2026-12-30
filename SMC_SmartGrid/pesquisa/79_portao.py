#!/usr/bin/env python3
"""T038: trava de medicao. Garante uma tentativa so, com a regra, os programas e os precos que Codex e Meta aprovaram.
Nao calcula nada de estrategia. A tarefa que mede importa este arquivo e chama `abre` antes de qualquer conta e `fecha` depois.

Ordem: prepara (monta e confere os precos) -> manifesto publicado -> aceite de Codex e Meta -> abre (reserva publicada no GitHub) -> medicao -> fecha.
A reserva e gravada ANTES de abrir preco. Se o programa cair depois dela, a tentativa esta gasta: so uma decisao nova, com outro nome de fase, abre outra."""
import collections, datetime, hashlib, json, os, re, subprocess, zipfile
import numpy as np, pandas as pd
RAMO = {'Codex': 'codex/auditoria', 'Meta': 'meta/pesquisa'}; MEU = 'claude/practical-wozniak-oq2emd'; GIT = 'queirozaurilan-create/Trade-Ia-pro'
SEMANA = 7 * 86400000; SEG = 4 * 86400000; RESERVADO = 1799020800000      # 05/01/1970 foi segunda; 04/01/2027 00:00 UTC
SIMBOLO = {'BTC': 'BTCUSDm', 'XAU': 'XAUUSDm'}; ORIGEM = 'https://ticks.ex2archive.com/ticks/{s}/{a}/{m}/Exness_{s}_{a}_{m}.zip'
HORAS = {'BTC': 150, 'XAU': 80}; CURTAS = 0.04                              # horas com cotacao por semana; parte maxima de semanas curtas
sem_de = lambda ms: (ms - SEG) // SEMANA; ini_de = lambda s: SEG + s * SEMANA
ms_de = lambda x: int(np.datetime64(x).astype('datetime64[ms]').astype('int64'))


class Recusa(Exception): pass


def exige(ok, motivo):
    if not ok: raise Recusa(motivo)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- git
def git(raiz, *a, entrada=None, env=None, falha=False):
    r = subprocess.run(['git', '-C', raiz, *a], input=entrada, capture_output=True, env={**os.environ, **(env or {})})
    if r.returncode and falha: raise Recusa('git ' + a[0] + ': ' + r.stderr.decode('utf-8', 'replace').strip()[-200:])
    return None if r.returncode else r.stdout


def atualiza(raiz): git(raiz, 'fetch', '-q', 'origin', falha=True)
def no_ramo(raiz, ramo, arq): return git(raiz, 'show', f'origin/{ramo}:{arq}')
def commits(raiz, arq, *onde): return git(raiz, 'log', '--full-history', '--format=%H', *onde, '--', arq, falha=True).decode().split()


def nome(tarefa, fase, tipo, quem=''):
    p = {'manifesto': 'decisoes', 'reserva': 'decisoes', 'resultado': 'resultados', 'aceite': 'revisoes', 'registro': 'revisoes'}[tipo]
    return f'colaboracao/{p}/{tarefa}_{fase}_{tipo}{"_" + quem.lower() if quem else ""}.{"md" if quem else "json"}'


def assinado(raiz, quem, arq, linha):
    """o arquivo inteiro e so a linha, no ramo daquela IA, e nunca foi mudado. Devolve o commit"""
    t = no_ramo(raiz, RAMO[quem], arq)
    exige(t is not None, f'{quem} nao tem {arq}')
    exige(t in ((linha + '\n').encode(), linha.encode()), f'{arq} de {quem} nao e exatamente a linha esperada')
    c = commits(raiz, arq, f'origin/{RAMO[quem]}')
    exige(len(c) == 1, f'{arq} de {quem} foi mudado depois de criado')
    return c[0]


def atividade(ramo):
    """envios ao ramo, com a hora anotada pelo GitHub e nao por quem fez o commit"""
    L = []; url = f'repos/{GIT}/activity?ref=refs/heads/{ramo}&per_page=100'
    while url:
        r = subprocess.run(['gh', 'api', '-i', url], capture_output=True, text=True); exige(r.returncode == 0, 'nao consegui ler no GitHub a hora dos envios')
        cab, _, corpo = r.stdout.replace('\r', '').partition('\n\n'); L += json.loads(corpo); g = re.search(r'<https://api\.github\.com/([^>]+)>; rel="next"', cab); url = g and g[1]
    return [(y['timestamp'], y['before'], y['after']) for y in L]


def hora_publica(raiz, ramo, commit, envios=atividade):
    """primeira vez que o GitHub recebeu o commit naquele ramo, em ms"""
    h = [t for t, _, depois in envios(ramo) if git(raiz, 'merge-base', '--is-ancestor', commit, depois) is not None]
    exige(h, 'o GitHub nao informa quando o registro foi enviado')
    return int(datetime.datetime.fromisoformat(min(h).replace('Z', '+00:00')).timestamp() * 1000)


# ---------------------------------------------------------------- precos
def prepara(ativo, zips, inicio, fim, destino):
    """monta a cotacao [inicio, fim) a partir dos arquivos mensais oficiais, sem renomear nem escolher. Devolve a parte do manifesto"""
    s = SIMBOLO[ativo]; de, ate = ms_de(inicio), ms_de(fim); meses = [str(x) for x in np.arange(np.datetime64(inicio, 'M'), np.datetime64(fim, 'M') + np.timedelta64(1, 'M')) if ms_de(str(x) + '-01') < ate]
    exige([os.path.basename(z) for z in zips] == [f'Exness_{s}_{m[:4]}_{m[5:]}.zip' for m in meses], f'{ativo}: os arquivos nao sao os meses oficiais de {meses[0]} a {meses[-1]}, em ordem')
    fontes = []
    with open(destino, 'w') as g:
        for z, m in zip(zips, meses):
            fontes.append(dict(url=ORIGEM.format(s=s, a=m[:4], m=m[5:]), sha256=sha(z)))
            with zipfile.ZipFile(z) as Z:
                exige(len(Z.namelist()) == 1, f'{ativo} {m}: arquivo com mais de um conteudo')
                for b in pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Symbol', 'Timestamp', 'Bid', 'Ask'], chunksize=2000000):
                    exige((b.Symbol == s).all(), f'{ativo} {m}: o arquivo diz que o simbolo nao e {s}')
                    t = pd.to_datetime(b.Timestamp, format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype('int64')
                    exige(((t >= ms_de(m + '-01')) & (t < ms_de(str(np.datetime64(m) + np.timedelta64(1, 'M')) + '-01'))).all(), f'{ativo} {m}: cotacao de outro mes')
                    k = (t >= de) & (t < ate); pd.DataFrame(dict(t=t[k], b=b.Bid.values[k], a=b.Ask.values[k])).to_csv(g, header=False, index=False)
    return dict(simbolo=s, corretora='Exness, arquivo publico, conta Standard', fontes=fontes, arquivo=destino, sha256=sha(destino), **varre(ativo, destino, de, ate))


def varre(ativo, arq, de, ate):
    """todas as linhas: ordem do relogio, preco finito e possivel, nada fora de [de, ate), e a falta de cotacao pela regra fixa"""
    ant = -1; horas = set(); n = 0; med = collections.defaultdict(list)
    for b in pd.read_csv(arq, header=None, names=['t', 'b', 'a'], dtype={'t': 'int64', 'b': float, 'a': float}, chunksize=2000000):
        t, x, y = b.t.to_numpy(), b.b.to_numpy(), b.a.to_numpy()
        exige(t[0] >= ant and (np.diff(t) >= 0).all(), f'{ativo}: cotacao fora da ordem do relogio')
        exige(t[0] >= de and t[-1] < ate, f'{ativo}: cotacao fora do periodo')
        exige(np.isfinite(x).all() and np.isfinite(y).all() and (x > 0).all() and (y >= x).all(), f'{ativo}: preco impossivel')
        ant = t[-1]; n += len(t); horas.update(np.unique(t // 3600000).tolist())
        for s in np.unique(sem_de(t)): med[int(s)].append(float(np.median(x[sem_de(t) == s])))
    s0, s1 = -((SEG - de) // SEMANA), sem_de(ate); c = collections.Counter(sem_de(h * 3600000) for h in horas); W = range(s0, s1)
    exige(len(W) > 0, f'{ativo}: nenhuma semana inteira'); curtas = [s - s0 for s in W if c[s] < HORAS[ativo]]; lim = max(1, int(CURTAS * len(W)))
    exige(len(curtas) <= lim, f'{ativo}: INCONCLUSIVO por falta de dados: {len(curtas)} semanas com menos de {HORAS[ativo]} horas de cotacao; o maximo e {lim}')
    return dict(linhas=n, semanas=len(W), semanas_curtas=curtas, mediana={str(s - s0): round(float(np.median(med[s])), 2) for s in W if s in med})


def confere_par(dados):
    """BTC e ouro nao podem ser o mesmo arquivo nem estar trocados: em toda semana comum o BTC vale mais de 5 vezes o ouro"""
    exige(set(dados) == set(SIMBOLO), 'faltam dados de um ativo'); b, x = dados['BTC'], dados['XAU']
    for a in dados: exige(dados[a]['simbolo'] == SIMBOLO[a] and all(f"/{SIMBOLO[a]}/" in f['url'] for f in dados[a]['fontes']), f'{a}: simbolo ou origem trocados')
    h = [d['sha256'] for d in (b, x)] + [f['sha256'] for d in (b, x) for f in d['fontes']]
    exige(len(set(h)) == len(h), 'o mesmo arquivo aparece duas vezes'); com = set(b['mediana']) & set(x['mediana'])
    exige(com and all(b['mediana'][s] > 5 * x['mediana'][s] for s in com), 'os precos de BTC e ouro parecem trocados')


def mesmos_bytes(dados):
    for a in dados: exige(os.path.exists(dados[a]['arquivo']) and sha(dados[a]['arquivo']) == dados[a]['sha256'], f'precos de {a} diferentes dos aprovados')


# ---------------------------------------------------------------- portao
def publica(raiz, arquivos, msg):
    """commit direto na ponta do meu ramo no GitHub, sem mexer na pasta. Dois ao mesmo tempo: o GitHub so aceita um"""
    ponta = git(raiz, 'rev-parse', f'origin/{MEU}', falha=True).decode().strip(); d = git(raiz, 'rev-parse', '--absolute-git-dir', falha=True).decode().strip(); env = {'GIT_INDEX_FILE': f'{d}/portao-{os.getpid()}'}
    try:
        git(raiz, 'read-tree', ponta, env=env, falha=True)
        for a, c in arquivos.items():
            b = git(raiz, 'hash-object', '-w', '--stdin', entrada=c, falha=True).decode().strip(); git(raiz, 'update-index', '--add', '--cacheinfo', f'100644,{b},{a}', env=env, falha=True)
        t = git(raiz, 'write-tree', env=env, falha=True).decode().strip(); novo = git(raiz, 'commit-tree', t, '-p', ponta, '-m', msg, falha=True).decode().strip()
    finally:
        if os.path.exists(env['GIT_INDEX_FILE']): os.remove(env['GIT_INDEX_FILE'])
    git(raiz, 'push', '-q', 'origin', f'{novo}:refs/heads/{MEU}', falha=True); return novo


def inedito(raiz, arq, que):
    exige(not os.path.exists(f'{raiz}/{arq}') and not commits(raiz, arq, '--all'), f'{que} ja existe: esta fase so tem uma tentativa')


def linha_aceite(tarefa, fase, m, h): return f'Aprovo a {fase} da {tarefa}, commit {m["commit"]}, manifesto {h}'
def linha_registro(tarefa, fase, h): return f'Registro o resultado da {fase} da {tarefa}: {h}'


def confere(raiz, tarefa, fase):
    """tudo que da para conferir sem abrir preco. Devolve o manifesto e o SHA-256 dele"""
    a = nome(tarefa, fase, 'manifesto'); t = no_ramo(raiz, MEU, a); exige(t is not None, f'{a} nao esta publicado')
    exige(len(commits(raiz, a, f'origin/{MEU}')) == 1, 'o manifesto foi mudado depois de publicado')
    m = json.loads(t); h = hashlib.sha256(t).hexdigest(); c = str(m.get('commit', ''))
    exige(m.get('tarefa') == tarefa and m.get('fase') == fase, 'manifesto de outra tarefa ou fase')
    exige(re.fullmatch('[0-9a-f]{40}', c) and m.get('arquivos') and 'SMC_SmartGrid/pesquisa/79_portao.py' in m['arquivos'], 'manifesto sem commit inteiro ou sem a lista de regra e programas')
    for p in m['arquivos']:
        g = git(raiz, 'show', f'{c}:{p}'); exige(g is not None, f'{p} nao existe no commit {c[:7]}')
        exige(os.path.exists(f'{raiz}/{p}') and open(f'{raiz}/{p}', 'rb').read() == g, f'{p} nao e igual ao do commit aprovado')
    exige(ms_de(m['inicio']) < ms_de(m['fim']), 'periodo invalido')
    for q in RAMO: assinado(raiz, q, nome(tarefa, fase, 'aceite', q), linha_aceite(tarefa, fase, m, h))
    confere_par(m['dados']); return m, h


def confere_confirmacao(raiz, tarefa, m, explorada, envios):
    """a janela comeca na primeira segunda-feira depois de o GitHub receber os dois registros da exploracao"""
    a = nome(tarefa, explorada, 'resultado'); t = no_ramo(raiz, MEU, a); exige(t is not None and len(commits(raiz, a, f'origin/{MEU}')) == 1, 'resultado da exploracao ausente ou mudado')
    x = json.loads(t); exige(x['commit'] == m['commit'], 'regra diferente da que foi explorada'); exige(x['resultado'].get('confirmar'), 'nada da exploracao pode ser confirmado')
    l = linha_registro(tarefa, explorada, hashlib.sha256(t).hexdigest())
    q = max(hora_publica(raiz, RAMO[i], assinado(raiz, i, nome(tarefa, explorada, 'registro', i), l), envios) for i in RAMO)
    s0 = max(sem_de(RESERVADO), sem_de(q) + 1); s1 = s0 + int(x['resultado']['semanas'])
    exige((ms_de(m['inicio']), ms_de(m['fim'])) == (ini_de(s0), ini_de(s1)), f'a janela da confirmacao tem de ser de {np.datetime64(ini_de(s0), "ms")} a {np.datetime64(ini_de(s1), "ms")}')
    return x['resultado']


def abre(raiz, tarefa, fase, explorada=None, envios=atividade, agora=None):
    """confere, reserva a unica tentativa no GitHub e so entao le os precos aprovados"""
    atualiza(raiz); m, h = confere(raiz, tarefa, fase); agora = agora or int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
    if explorada: m['explorado'] = confere_confirmacao(raiz, tarefa, m, explorada, envios)
    else: exige(ms_de(m['fim']) <= RESERVADO, 'a exploracao nao pode chegar a 04/01/2027')
    exige(agora >= ms_de(m['fim']), 'o periodo ainda nao terminou')
    r, saida = nome(tarefa, fase, 'reserva'), nome(tarefa, fase, 'resultado'); inedito(raiz, r, 'a reserva'); inedito(raiz, saida, 'o resultado')
    os.makedirs(os.path.dirname(f'{raiz}/{r}'), exist_ok=True); c = (json.dumps(dict(tarefa=tarefa, fase=fase, manifesto=h, quando=agora, quem=os.urandom(16).hex()), indent=1) + '\n').encode()
    try: f = os.open(f'{raiz}/{r}', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError: raise Recusa('a reserva ja existe: outro processo chegou antes')
    with os.fdopen(f, 'wb') as g: g.write(c); g.flush(); os.fsync(g.fileno())
    try: publica(raiz, {r: c}, f'{tarefa}: reserva da tentativa unica, {fase}')
    except Recusa as e: raise Recusa(f'a reserva nao foi publicada, e nada foi medido. A reserva local fica; apagar so depois de conferir o GitHub. {e}')
    atualiza(raiz); exige(no_ramo(raiz, MEU, r) == c, 'a reserva publicada nao e a minha'); mesmos_bytes(m['dados']); return m


def fecha(raiz, tarefa, fase, m, resultado):
    """publica o resultado, bom ou ruim, preso ao manifesto e aos precos. So com a minha reserva"""
    r, s = nome(tarefa, fase, 'reserva'), nome(tarefa, fase, 'resultado'); atualiza(raiz)
    exige(os.path.exists(f'{raiz}/{r}') and no_ramo(raiz, MEU, r) == open(f'{raiz}/{r}', 'rb').read(), 'sem a reserva desta tentativa'); mesmos_bytes(m['dados']); inedito(raiz, s, 'o resultado')
    c = (json.dumps(dict(tarefa=tarefa, fase=fase, commit=m['commit'], precos={a: m['dados'][a]['sha256'] for a in m['dados']}, resultado=resultado), indent=1, ensure_ascii=False, allow_nan=False) + '\n').encode()
    os.makedirs(os.path.dirname(f'{raiz}/{s}'), exist_ok=True)
    with open(f'{raiz}/{s}', 'xb') as g: g.write(c); g.flush(); os.fsync(g.fileno())
    publica(raiz, {s: c}, f'{tarefa}: resultado, {fase}'); return hashlib.sha256(c).hexdigest()
