#!/usr/bin/env python3
"""T038: trava de medicao. Garante uma tentativa so, com a regra, os programas e os precos que Codex e Meta aprovaram.
Nao calcula nada de estrategia. A tarefa que mede importa este arquivo e chama `abre` antes de qualquer conta e `fecha` depois.

Ordem: prepara_tudo -> manifesto publicado -> aceite de Codex e Meta -> executa (monta os precos, reserva no GitHub, mede e publica o resultado).
Tudo dentro de `executa`: ele refaz a cotacao dos arquivos mensais numa area de memoria selada, que o sistema nao deixa mais mudar, e so compara com o
manifesto: a resposta e igual ou diferente, sem mostrar nada do preco. Os programas saem do commit aprovado, tambem selados. Depois publica a reserva, e so
entao mede. Se cair depois da reserva, a tentativa esta gasta: outra exige decisao do dono e outro ID.
Cada tarefa que mede tem de estar em TAREFAS, com periodo, arquivos obrigatorios, programa de medida e a ordem das fases.
Limite: isto evita erro e repeticao. Nao impede quem tem a maquina de medir escondido, nem prova que o arquivo veio mesmo da Exness."""
import collections, datetime, fcntl, hashlib, io, json, os, re, subprocess, sys, zipfile
import numpy as np, pandas as pd
RAMO = {'Codex': 'codex/auditoria', 'Meta': 'meta/pesquisa'}; MEU = 'claude/practical-wozniak-oq2emd'; GIT = 'queirozaurilan-create/Trade-Ia-pro'
SEMANA = 7 * 86400000; SEG = 4 * 86400000; RESERVADO = 1799020800000      # 05/01/1970 foi segunda; 04/01/2027 00:00 UTC
SIMBOLO = {'BTC': 'BTCUSDm', 'XAU': 'XAUUSDm'}; ORIGEM = 'https://ticks.ex2archive.com/ticks/{s}/{a}/{m}/Exness_{s}_{a}_{m}.zip'
HORAS = {'BTC': 150, 'XAU': 80}; MINUTOS = 30; CURTAS = 0.04                # horas por semana com cotacao em pelo menos 30 minutos; parte maxima de semanas curtas
SEMANAS = (26, 52)                                                         # tamanho permitido da confirmacao
EU = 'SMC_SmartGrid/pesquisa/79_portao.py'
TAREFAS = {}      # tarefa: dict(inicio, fim, arquivos=[regra, motor, testes...], medida='caminho do .py com mede(entrada)', fases={'contagem': None, 'exploracao': 'contagem', 'confirmacao': 'exploracao'})
REG = np.dtype([('t', '<i8'), ('b', '<f8'), ('a', '<f8')])                 # cada cotacao: ms UTC, bid, ask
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
def cotacoes(ativo, zips, de, ate, meses):
    """blocos ms,bid,ask de [de, ate), lidos dos arquivos mensais oficiais, com simbolo e mes conferidos dentro do arquivo"""
    s = SIMBOLO[ativo]
    for z, m in zip(zips, meses):
        with zipfile.ZipFile(z) as Z:
            exige(len(Z.namelist()) == 1, f'{ativo} {m}: arquivo com mais de um conteudo')
            for b in pd.read_csv(Z.open(Z.namelist()[0]), usecols=['Symbol', 'Timestamp', 'Bid', 'Ask'], chunksize=2000000):
                exige((b.Symbol == s).all(), f'{ativo} {m}: o arquivo diz que o simbolo nao e {s}')
                t = pd.to_datetime(b.Timestamp, format='ISO8601', utc=True).dt.tz_localize(None).values.astype('datetime64[ms]').astype('int64')
                exige(((t >= ms_de(m + '-01')) & (t < ms_de(str(np.datetime64(m) + np.timedelta64(1, 'M')) + '-01'))).all(), f'{ativo} {m}: cotacao de outro mes')
                k = (t >= de) & (t < ate)
                if k.any(): yield pd.DataFrame(dict(t=t[k], b=b.Bid.values[k], a=b.Ask.values[k]))


def prepara(ativo, zips, inicio, fim, destino=None):
    """monta a cotacao [inicio, fim) no arquivo aberto `destino`, se houver. Devolve a parte do manifesto e, a parte, as medianas por semana"""
    s = SIMBOLO[ativo]; de, ate = ms_de(inicio), ms_de(fim); meses = [str(x) for x in np.arange(np.datetime64(inicio, 'M'), np.datetime64(fim, 'M') + np.timedelta64(1, 'M')) if ms_de(str(x) + '-01') < ate]
    exige([os.path.basename(z) for z in zips] == [f'Exness_{s}_{m[:4]}_{m[5:]}.zip' for m in meses], f'{ativo}: os arquivos nao sao os meses oficiais de {meses[0]} a {meses[-1]}, em ordem')
    fontes = [dict(url=ORIGEM.format(s=s, a=m[:4], m=m[5:]), sha256=sha(z)) for z, m in zip(zips, meses)]
    h = hashlib.sha256()
    ant = -1; n = 0; minutos = collections.Counter(); ultimo = -1; med = collections.defaultdict(list)
    for q in cotacoes(ativo, zips, de, ate, meses):
        t, x, y = q.t.to_numpy(), q.b.to_numpy(dtype=float), q.a.to_numpy(dtype=float)
        exige(t[0] >= ant and (np.diff(t) >= 0).all(), f'{ativo}: cotacao fora da ordem do relogio')
        exige(np.isfinite(x).all() and np.isfinite(y).all() and (x > 0).all() and (y >= x).all(), f'{ativo}: preco impossivel')
        u = np.unique(t // 60000); u = u[u > ultimo]; minutos.update((u // 60).tolist()); ultimo = max(ultimo, int(t[-1] // 60000)); ant = t[-1]; n += len(t)
        w = sem_de(t); [med[int(k)].append(float(np.median(x[w == k]))) for k in np.unique(w)]
        c = np.empty(len(t), REG); c['t'], c['b'], c['a'] = t, x, y; c = c.tobytes(); h.update(c); destino and destino.write(c)
    s0, s1 = -((SEG - de) // SEMANA), sem_de(ate); W = range(s0, s1); exige(len(W) > 0, f'{ativo}: nenhuma semana inteira')
    c = collections.Counter(sem_de(k * 3600000) for k, v in minutos.items() if v >= MINUTOS); curtas = [w - s0 for w in W if c[w] < HORAS[ativo]]; lim = max(1, int(CURTAS * len(W)))
    exige(len(curtas) <= lim, f'{ativo}: INCONCLUSIVO por falta de dados: {len(curtas)} semanas com menos de {HORAS[ativo]} horas de cotacao; o maximo e {lim}')
    return dict(simbolo=s, corretora='Exness, arquivo publico, conta Standard', fontes=fontes, sha256=h.hexdigest(), linhas=n, semanas=len(W), semanas_curtas=curtas), {w: float(np.median(med[w])) for w in W if w in med}


def confere_par(dados, med):
    """BTC e ouro nao podem ser o mesmo arquivo nem estar trocados: em toda semana comum o BTC vale mais de 5 vezes o ouro"""
    exige(set(dados) == set(SIMBOLO), 'faltam dados de um ativo'); b, x = dados['BTC'], dados['XAU']
    for a in dados: exige(dados[a]['simbolo'] == SIMBOLO[a] and all(f"/{SIMBOLO[a]}/" in f['url'] for f in dados[a]['fontes']), f'{a}: simbolo ou origem trocados')
    h = [d['sha256'] for d in (b, x)] + [f['sha256'] for d in (b, x) for f in d['fontes']]
    exige(len(set(h)) == len(h), 'o mesmo arquivo aparece duas vezes'); com = set(med['BTC']) & set(med['XAU'])
    exige(com and all(med['BTC'][s] > 5 * med['XAU'][s] for s in com), 'os precos de BTC e ouro parecem trocados')


def prepara_tudo(zips, inicio, fim, destinos=None):
    """os dois ativos de uma vez, conferidos um contra o outro. O que devolve vai para o manifesto e nao traz nenhum preco"""
    exige(set(zips) == set(SIMBOLO), 'faltam precos de um ativo'); r = {a: prepara(a, zips[a], inicio, fim, (destinos or {}).get(a)) for a in SIMBOLO}
    d = {a: r[a][0] for a in r}; confere_par(d, {a: r[a][1] for a in r}); return d


def selado(escreve):
    """area de memoria que ninguem mais consegue mudar, nem este programa"""
    fd = os.memfd_create('portao', os.MFD_ALLOW_SEALING)
    with os.fdopen(os.dup(fd), 'wb') as g: escreve(g)
    fcntl.fcntl(fd, 1033, 1 | 2 | 4 | 8); return fd      # F_ADD_SEALS: nao tirar o selo, nao encolher, nao crescer, nao escrever


def monta_precos(m, zips):
    """nada do que o manifesto diz sobre os precos e aceito sem refazer. Responde so igual ou diferente"""
    D = {}
    def grava(gs, resto):
        if not resto: D.update(dados=prepara_tudo(zips, m['inicio'], m['fim'], gs)); return
        D.setdefault('fd', {})[resto[0]] = selado(lambda g: grava({**gs, resto[0]: g}, resto[1:]))
    try: grava({}, list(SIMBOLO)); igual = D['dados'] == m['dados'] and all(sha(f'/proc/self/fd/{D["fd"][a]}') == m['dados'][a]['sha256'] for a in SIMBOLO)
    except (Recusa, KeyError, OSError, ValueError, zipfile.BadZipFile): igual = False
    if not igual: [os.close(f) for f in D.get('fd', {}).values()]
    exige(igual, 'os precos sao diferentes dos aprovados no manifesto'); return D['fd']


# ---------------------------------------------------------------- portao
def publica(raiz, arquivos, msg):
    """commit direto na ponta do meu ramo no GitHub, sem mexer na pasta. A ponta e lida uma vez: os arquivos nao podem existir nela nem no passado dela,
    e o commit nasce dela. Se outro chegou antes, ou o arquivo aparece aqui, ou o GitHub recusa o envio"""
    ponta = git(raiz, 'rev-parse', f'origin/{MEU}', falha=True).decode().strip(); d = git(raiz, 'rev-parse', '--absolute-git-dir', falha=True).decode().strip(); env = {'GIT_INDEX_FILE': f'{d}/portao-{os.getpid()}'}
    for a in arquivos: exige(not commits(raiz, a, ponta), f'{a} ja existe no GitHub: outro chegou antes')
    try:
        git(raiz, 'read-tree', ponta, env=env, falha=True)
        for a, c in arquivos.items():
            b = git(raiz, 'hash-object', '-w', '--stdin', entrada=c, falha=True).decode().strip(); git(raiz, 'update-index', '--add', '--cacheinfo', f'100644,{b},{a}', env=env, falha=True)
        t = git(raiz, 'write-tree', env=env, falha=True).decode().strip(); novo = git(raiz, 'commit-tree', t, '-p', ponta, '-m', msg, falha=True).decode().strip()
    finally:
        if os.path.exists(env['GIT_INDEX_FILE']): os.remove(env['GIT_INDEX_FILE'])
    git(raiz, 'push', '-q', 'origin', f'{novo}:refs/heads/{MEU}', falha=True); return novo


def unico(raiz, arq, que):
    """arquivo do meu ramo publicado uma vez so. Devolve o conteudo e o commit"""
    t = no_ramo(raiz, MEU, arq); exige(t is not None, f'{que} nao esta publicado'); c = commits(raiz, arq, f'origin/{MEU}')
    exige(len(c) == 1, f'{que} foi mudado depois de publicado'); return t, c[0]


def previa(raiz, tarefa, fase, m):
    """a fase anterior inteira, e as anteriores a ela: manifesto, aceites, reserva e resultado ligados um ao outro. None se a fase nao depende de outra"""
    ant = TAREFAS[tarefa]['fases'][fase]
    if ant is None: return None, None
    t, ct = unico(raiz, nome(tarefa, ant, 'resultado'), f'o resultado da fase {ant}'); r, cr = unico(raiz, nome(tarefa, ant, 'reserva'), f'a reserva da fase {ant}'); M, h = confere(raiz, tarefa, ant)
    x, y = json.loads(t), json.loads(r); hr, ht = hashlib.sha256(r).hexdigest(), hashlib.sha256(t).hexdigest()
    exige((y.get('tarefa'), y.get('fase'), y.get('manifesto')) == (tarefa, ant, h), f'a reserva da fase {ant} nao e deste manifesto')
    exige((x.get('tarefa'), x.get('fase'), x.get('manifesto'), x.get('reserva')) == (tarefa, ant, h, hr), f'o resultado da fase {ant} nao e desta reserva')
    exige(ct != cr and git(raiz, 'merge-base', '--is-ancestor', cr, ct) is not None, f'o resultado da fase {ant} nao veio depois da reserva')
    exige(M['commit'] == x.get('commit') == m['commit'], f'regra diferente da usada na fase {ant}'); exige(m.get('anterior') == ht, f'o manifesto nao cita este resultado da fase {ant}')
    exige(x['resultado'].get('segue') is True, f'a fase {ant} nao autoriza a seguinte'); previa(raiz, tarefa, ant, M); return x['resultado'], ht


def inedito(raiz, arq, que):
    exige(not os.path.exists(f'{raiz}/{arq}') and not commits(raiz, arq, '--all'), f'{que} ja existe: esta fase so tem uma tentativa')


def linha_aceite(tarefa, fase, m, h): return f'Aprovo a {fase} da {tarefa}, commit {m["commit"]}, manifesto {h}'
def linha_registro(tarefa, fase, h): return f'Registro o resultado da {fase} da {tarefa}: {h}'


def confere(raiz, tarefa, fase):
    """tudo que da para conferir sem abrir preco. Devolve o manifesto e o SHA-256 dele"""
    t, _ = unico(raiz, nome(tarefa, fase, 'manifesto'), 'o manifesto')
    m = json.loads(t); h = hashlib.sha256(t).hexdigest(); c = str(m.get('commit', ''))
    exige(tarefa in TAREFAS, f'{tarefa} nao esta na lista de tarefas que podem medir'); R = TAREFAS[tarefa]; exige(fase in R['fases'], f'a fase {fase} nao existe na {tarefa}')
    exige(m.get('tarefa') == tarefa and m.get('fase') == fase, 'manifesto de outra tarefa ou fase')
    exige(re.fullmatch('[0-9a-f]{40}', c), 'manifesto sem o commit inteiro')
    for p in [EU, R['medida'], *R['arquivos']]:                       # a lista vem daqui, nao do manifesto
        g = git(raiz, 'show', f'{c}:{p}'); exige(g is not None, f'{p} nao existe no commit {c[:7]}')
        exige(os.path.exists(f'{raiz}/{p}') and open(f'{raiz}/{p}', 'rb').read() == g, f'{p} nao e igual ao do commit aprovado')
    if fase != 'confirmacao': exige((m['inicio'], m['fim']) == (R['inicio'], R['fim']) and ms_de(m['fim']) <= RESERVADO, 'periodo diferente do escrito na regra')
    for q in RAMO: assinado(raiz, q, nome(tarefa, fase, 'aceite', q), linha_aceite(tarefa, fase, m, h))
    return m, h


def confere_confirmacao(raiz, tarefa, m, envios):
    """a janela comeca na primeira segunda-feira depois de o GitHub receber os dois registros da exploracao, com 26 a 52 semanas"""
    ant = TAREFAS[tarefa]['fases']['confirmacao']; x, h = previa(raiz, tarefa, 'confirmacao', m); exige(x is not None, 'confirmacao sem exploracao anterior')
    n = x.get('semanas'); exige(type(n) is int and SEMANAS[0] <= n <= SEMANAS[1], f'a confirmacao tem de ter de {SEMANAS[0]} a {SEMANAS[1]} semanas'); l = linha_registro(tarefa, ant, h)
    q = max(hora_publica(raiz, RAMO[i], assinado(raiz, i, nome(tarefa, ant, 'registro', i), l), envios) for i in RAMO)
    s0 = max(sem_de(RESERVADO), sem_de(q) + 1); s1 = s0 + n
    exige((ms_de(m['inicio']), ms_de(m['fim'])) == (ini_de(s0), ini_de(s1)), f'a janela da confirmacao tem de ser de {np.datetime64(ini_de(s0), "ms")} a {np.datetime64(ini_de(s1), "ms")}')
    return x


def programas(raiz, tarefa, c):
    """a regra e os programas do commit aprovado, num pacote selado. A medicao roda dele, nao da pasta"""
    R = TAREFAS[tarefa]; b = io.BytesIO(); med = os.path.basename(R['medida'])[:-3]
    with zipfile.ZipFile(b, 'w') as Z:
        for p in dict.fromkeys([EU, R['medida'], *R['arquivos']]): Z.writestr(os.path.basename(p) if p.endswith('.py') else p, git(raiz, 'show', f'{c}:{p}', falha=True))
        Z.writestr('__main__.py', f'import importlib, json, sys\ne = json.loads(sys.stdin.read()); r = importlib.import_module({med!r}).mede(e); print("\\n" + json.dumps(r, allow_nan=False))\n')
    return selado(lambda g: g.write(b.getvalue()))


def abre(raiz, tarefa, fase, zips, envios=atividade, agora=None):
    """confere tudo, monta precos e programas selados e gasta a tentativa. So `executa` deve chamar"""
    atualiza(raiz); m, h = confere(raiz, tarefa, fase); agora = agora or int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
    m['resultado_anterior'] = confere_confirmacao(raiz, tarefa, m, envios) if fase == 'confirmacao' else previa(raiz, tarefa, fase, m)[0]
    exige(agora >= ms_de(m['fim']), 'o periodo ainda nao terminou')
    r, saida = nome(tarefa, fase, 'reserva'), nome(tarefa, fase, 'resultado'); inedito(raiz, r, 'a reserva'); inedito(raiz, saida, 'o resultado')
    m['programas'] = programas(raiz, tarefa, m['commit']); m['series'] = monta_precos(m, zips); m['manifesto'] = h
    os.makedirs(os.path.dirname(f'{raiz}/{r}'), exist_ok=True); c = (json.dumps(dict(tarefa=tarefa, fase=fase, manifesto=h, quando=agora, quem=os.urandom(16).hex()), indent=1) + '\n').encode(); m['reserva'] = c
    atualiza(raiz); inedito(raiz, r, 'a reserva')        # montar os precos demora: outro pode ter reservado nesse tempo
    try: f = os.open(f'{raiz}/{r}', os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError: raise Recusa('a reserva ja existe: outro processo chegou antes')
    with os.fdopen(f, 'wb') as g: g.write(c); g.flush(); os.fsync(g.fileno())
    try: publica(raiz, {r: c}, f'{tarefa}: reserva da tentativa unica, {fase}')
    except Recusa as e: raise Recusa(f'a reserva nao foi publicada, e nada foi medido. A reserva local fica; apagar so depois de conferir o GitHub. {e}')
    atualiza(raiz); exige(no_ramo(raiz, MEU, r) == c and len(commits(raiz, r, f'origin/{MEU}')) == 1, 'a reserva publicada nao e a minha'); return m


def roda(m):
    """a medicao, em outro processo, que so recebe areas seladas. A ultima linha da saida e o resultado"""
    e = dict(fase=m['fase'], inicio=m['inicio'], fim=m['fim'], series={a: f'/proc/self/fd/{f}' for a, f in m['series'].items()}, anterior=m['resultado_anterior'])
    r = subprocess.run([sys.executable, '-I', '-B', f'/proc/self/fd/{m["programas"]}'], input=json.dumps(e), capture_output=True, text=True, pass_fds=[m['programas'], *m['series'].values()])
    exige(r.returncode == 0, f'a medicao parou, e a tentativa esta gasta: {r.stderr[-300:]}'); return json.loads(r.stdout.strip().splitlines()[-1])


def fecha(raiz, tarefa, fase, m, resultado):
    """publica o resultado, bom ou ruim, preso ao manifesto, a reserva e aos precos. `segue` diz se a proxima fase pode abrir"""
    exige(type(resultado.get('segue')) is bool, 'o resultado precisa dizer se a proxima fase pode abrir')
    r, s = nome(tarefa, fase, 'reserva'), nome(tarefa, fase, 'resultado'); atualiza(raiz)
    exige(os.path.exists(f'{raiz}/{r}') and no_ramo(raiz, MEU, r) == open(f'{raiz}/{r}', 'rb').read() == m['reserva'], 'sem a reserva desta tentativa'); inedito(raiz, s, 'o resultado')
    c = (json.dumps(dict(tarefa=tarefa, fase=fase, commit=m['commit'], manifesto=m['manifesto'], reserva=hashlib.sha256(m['reserva']).hexdigest(), precos={a: m['dados'][a]['sha256'] for a in m['dados']},
                         versoes=dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__), resultado=resultado), indent=1, ensure_ascii=False, allow_nan=False) + '\n').encode()
    os.makedirs(os.path.dirname(f'{raiz}/{s}'), exist_ok=True)
    with open(f'{raiz}/{s}', 'xb') as g: g.write(c); g.flush(); os.fsync(g.fileno())
    publica(raiz, {s: c}, f'{tarefa}: resultado, {fase}'); return hashlib.sha256(c).hexdigest()


def executa(raiz, tarefa, fase, zips, envios=atividade, agora=None):
    """o unico caminho: reserva, mede uma vez e publica"""
    m = abre(raiz, tarefa, fase, zips, envios, agora)
    try: return fecha(raiz, tarefa, fase, m, roda(m))
    finally: [os.close(f) for f in (m['programas'], *m['series'].values())]
