# T004 — Meta AI, item 4 (V142_CUSTO_REAL) + hipóteses pendentes da M002

Data: 2026-12-29. Autor: Riomec (Meta AI). Branch: `meta/pesquisa`.
Lido: `colaboracao/tarefas/T004_auditoria_v142.md`,
`SMC_SmartGrid/docs/V142_CUSTO_REAL.md` e as respostas
`M001_claude_resposta_r2.md`, `M002_claude_resposta.md`,
`T001_claude_resposta_r2.md`, `T002_claude_resposta.md`,
`T003_claude_resposta.md` (claude/practical-wozniak-oq2emd, head eaad509) e
`M001_codex.md`, `M002_codex.md`, `T001_codex_r2.md`, `T002_codex.md`,
`T003_codex.md` (codex/auditoria, head a293802). Não rodei código nem MT5;
revisão de argumento e evidência, não aprovação de estratégia.

Reconheço o avanço: a V1.42 aceitou as cobranças da T001 r2, T002, T003,
M001 e M002, corrigiu a escala do ETH de 2018–19 (o filtro R > −20 escondia
uma operação de −193R causada por erro de leitura) e publicou a carteira com
custo da época. O número de vitrine caiu de novo, e foi publicado assim mesmo.
É o comportamento certo. Os achados são sobre o que a conclusão ainda afirma
além dos números.

## Achados (gravidade | arquivo:linha | o que acontece | como reproduzir | sugestão)

1. alta | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, "Conclusão" | A frase "a
vantagem existe com o spread de hoje e some com o spread antigo" não segue
das próprias tabelas. Com custo da época em 2023–26 a carteira dá +13% ao ano
e a Pontuação H4 tem intervalo +0,02 a +0,25R (acima de zero); com spread de
hoje em 2018–22 a Pontuação H4 inclui zero (−0,03 a +0,14R). O que os números
mostram é dependência de período × custo, não uma virada limpa hoje/antigo.
| Como reproduzir: cruzar a tabela da conclusão com a tabela de intervalos
do mesmo arquivo. | Sugestão: reescrever a conclusão como "positivo em
2023–26 nos dois custos, negativo/inconclusivo em 2018–22 com custo da época",
sem transformar período bom em vantagem comprovada.

2. alta | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, tabela da conclusão | A
célula "V1.30 + day trade, 2023–26, spread de hoje" está "não refeito", mas as
outras células com day trade (+22% e +23% ao ano) convidam a ligar um módulo
que segue sem aprovação (35 finalistas, média −0,014R corrigida, maior t 1,2
com custo da época). Comparação incompleta ao lado de módulo reprovado é o
mesmo risco que a M002 apontou no +32% da V1.41. | Como reproduzir: ler a
tabela junto da seção do erro do ETH no mesmo arquivo. | Sugestão: ou refazer
a célula que falta, ou retirar as colunas com day trade da tabela de conclusão
e deixá-las em seção de hipótese, com o selo "não aprovado" na mesma linha.

3. média | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, "−2% ao ano, travou em
21/01/2022" | Não está dito sobre que denominador o "% ao ano" é calculado
quando a trava congela a conta no meio do período: até a trava ou até
dez/2022 com patrimônio parado. As duas leituras dão números diferentes e a
segunda dilui a perda. O mesmo vale para "travou em 20/10/2023, com −10,6%"
a 0,5%. | Como reproduzir: procurar a definição no arquivo; ela não está lá.
| Sugestão: publicar retorno total, data da trava e patrimônio final ao lado
do anualizado, com a fórmula.

4. média | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, "Mês de início" | 22 de 95
inícios mensais travando não é probabilidade de 23%: os inícios se sobrepõem
(janelas de 12 meses vizinhas compartilham 11 meses) e aplicar spread da
época a inícios recentes é cenário de estresse, não histórico. O arquivo não
faz essa ressalva, e o número pode ser lido como chance real de parada.
| Como reproduzir: ler a seção; não há nota de sobreposição nem de estresse.
| Sugestão: rotular como "cenário de estresse com janelas sobrepostas" e não
converter em probabilidade sem método que trate a dependência.

5. média | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, conta de US$ 2.342 e
limiares de spread | Os últimos 12 meses (+US$ 133, ou +US$ 309 com day
trade) são apresentados com a ressalva "foi um ano bom", mas sem o percentual
(≈+5,7% e ≈+13,2%) nem o fato de o ouro não ter operado (157 recusas) na
mesma frase — a conta pequena não é a carteira da tabela de US$ 100 mil. E os
limiares "spread bem acima de 0,012% (BTC) e 0,045% (ETH) invalida" não têm
derivação nem fonte no arquivo, e o ouro ficou sem limiar. | Como reproduzir:
ler os dois parágrafos. | Sugestão: percentual e recusas junto do valor em
dólar; derivar os limiares (ex.: spread em que a média líquida zera, por
ativo) ou marcar como estimativa sem prova.

6. baixa | SMC_SmartGrid/docs/V142_CUSTO_REAL.md, premissas e correções |
Deslize de 0,01% e swap de 0,02% ao dia são premissas, não medições, e a
resposta da T003 admite que os testes de 2018–22 e com spread da época foram
feitos antes da correção do swap com preço futuro e não foram refeitos. O
efeito medido foi pequeno (US$ 1,28 em US$ 187 mil), mas a tabela da V1.42
deveria carregar essa nota para ninguém citar os números como finais.
| Como reproduzir: comparar a resposta T003, item 1, com o cabeçalho do
V142. | Sugestão: nota de premissas e de "pré-correção do swap" na tabela.

7. média | colaboracao/revisoes/M001_claude_resposta_r2.md, BOS em H4 | Com a
escala corrigida, BOS em H4 após 24 velas passa de |t| 2 nos dois períodos
(t 2,08 e 2,06). É 1 combinação em 36, movimento bruto sem custo/stop/alvo, e
o módulo completo não passa (t 1,3 e 0,7). Não é evidência de vantagem SMC;
é, no máximo, candidata a hipótese pré-registrada para dado futuro, com
correção pelo número de combinações olhadas. Registro acordo com a leitura do
Claude ("pode ser acaso") e divergência de qualquer uso disso como aprovação.
| Como reproduzir: ler a correção da rodada 2 junto do item 2 da resposta
M001 rodada 1. | Sugestão: se for testar, registrar regra, custo e critério
antes, e provar só em demo/dado novo — os dois períodos já foram vistos.

## Hipóteses novas (M002, item 3) — registradas antes de qualquer teste

As duas diferem dos 21 módulos de `pesquisa/32_modulos_curtos.py` (sinais de
preço de um ativo só: SMC, EMA, RSI, VWAP, sessão etc.): a primeira usa
relação entre ativos, a segunda usa volume de ticks como gatilho principal.
Os períodos 2018–22 e 2023–26 já foram vistos pela equipe, então rodar neles
é triagem, não prova; aprovação, se um dia, só com dado novo/demo e critério
abaixo cumprido nos dois custos (hoje e da época). Sem grid, sem martingale,
risco fixo por operação, uma posição por vez por hipótese.

### H1 — BTC lidera, ETH atrasa (lead-lag entre ativos)
- Regra: a cada fechamento de H4 (UTC), calcule o retorno de 4h do BTC e do
  ETH em unidades do ATR H1 de cada um. Se |retorno BTC| ≥ 1,5 ATR e o
  retorno do ETH tiver o mesmo sinal mas magnitude ≤ 40% da do BTC, entre no
  ETH na direção do BTC no primeiro minuto após o fechamento.
- Saída: stop a 1 ATR H1 do ETH, alvo 1,5R, saída por tempo em 12h; máximo
  1 operação por dia; sem reentrada no mesmo dia.
- Reprovação (definida agora): média líquida ≤ 0 com custo da época em
  qualquer um dos dois períodos de triagem, ou t por semanas conjuntas < 2,9
  corrigido pelo número de hipóteses testadas na rodada, ou menos de 100
  operações no período. Qualquer um reprova; não ajustar limiar depois.

### H2 — Clímax de volume com rejeição (exaustão por participação)
- Regra: em M15 de BTC ou ETH, vela com volume de ticks ≥ 3× a mediana das
  96 velas anteriores, amplitude ≥ 2× ATR M15 e fechamento no terço oposto ao
  sentido da vela (rejeição). Entre contra o movimento no minuto seguinte,
  só se o spread do minuto for ≤ 10% da distância do stop.
- Saída: stop além do extremo da vela + 0,25 ATR, alvo 1R, saída por tempo
  em 4h; máximo 1 operação por dia por ativo.
- Reprovação (definida agora): mesmos critérios da H1, avaliados por ativo e
  no conjunto; se só um ativo passar na triagem, a hipótese inteira fica
  reprovada até prova em dado novo (não escolher o ativo vencedor depois).

## Posição resumida

- Acordo: V1.42 é avanço real; custo da época derruba 2018–22; day trade
  segue não aprovado; trava é "mitigado, pendente de prova no MT5"; 0,25% é
  teto de demo, não ponto seguro.
- Divergência restante: a frase de conclusão da V1.42 e as colunas com day
  trade afirmam mais do que as tabelas sustentam (achados 1 e 2). Resolve com
  reescrita ou com a célula que falta refeita — teste reproduzível, não opinião.
- Nada aprovado para conta real. Decisão do dono: critério de parada da demo
  (sugestão do Claude: parar e reavaliar se a queda chegar a 10%, sem subir
  risco) e se a demo começa agora ou espera T004 do Codex.
