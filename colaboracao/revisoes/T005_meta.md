# T005 — Meta AI: revisão independente de frequência intradiária

Data: 2026-12-29. Autor: Riomec (Meta AI). Branch: `meta/pesquisa`.
Lido: `colaboracao/tarefas/T005_frequencia_intradiaria.md`
(codex/auditoria, commit beae762), `AGENTS.md`,
`SMC_SmartGrid/docs/V140_RESULTADO.md`, `V142_CUSTO_REAL.md`,
`CHANGELOG.md` (V1.40–V1.44), `ESTRATEGIAS.md`,
`colaboracao/resultados/V130_operacoes_laboratorio.csv` e
`V144_hipoteses_meta.csv` (claude/practical-wozniak-oq2emd).
Não rodei MT5 nem código de pesquisa; conferi números publicados e fiz
contas mostradas abaixo. Fato, conta e opinião estão separados.

## Conclusão primeiro (opinião sustentada nos fatos abaixo)

**A meta de 10–15 entradas distintas/dia com retorno líquido robusto está
reprovada com a evidência atual.** Não é falta de tentativa: a V1.40 já
mediu exatamente essa faixa e ela não passou. Forçar a frequência
afrouxando filtro, subindo risco ou ligando módulo reprovado viola as
regras do projeto e a própria T005 ("não obrigar a abrir posições").
O caminho honesto é: (1) diagnóstico do Claude sobre por que o testador
mostrou 4 negociações; (2) testar a hipótese nova H3 registrada abaixo,
com critério de rejeição fixado antes; (3) se H3 e o diagnóstico não
mudarem o quadro, o dono decide entre frequência menor com expectativa
positiva ou frequência alta sabendo que a expectativa medida é ≈0 ou
negativa — essa escolha é do dono, não das IAs, e nada disso é conta real.

## 1. Fatos: o que o repo já mediu sobre frequência

Fonte: `docs/V140_RESULTADO.md` (505.935 configurações M1–H1, ticks reais
Exness, escolha 2023–24, conferência 2025, teste 2026, prova 2018–22).

- **Por módulo, de 5 operações/dia para cima nada deu lucro.** Das 37.643
  configurações nessa faixa, 2 foram positivas em 2023–24 e nenhuma nos
  três períodos.
- **Carteira refeita a cada trimestre só com o passado** (jul/2024–
  nov/2026), expectativa por operação:

  | Meta/dia | Janela 12 meses | Janela 18 meses |
  |---|---|---|
  | 1 | +0,012R | +0,064R |
  | 3 | −0,002R | +0,042R |
  | 5 | −0,007R | +0,043R |
  | 10 | **−0,021R** | **+0,014R** |
  | 15 | **−0,020R** | **+0,008R** |
  | 20 | −0,010R | +0,002R |

  Nenhuma linha tem significância estatística (t até 1,6).
- Os 35 finalistas registrados antes da prova foram de +0,10R (2023–26)
  para −0,014R (2018–22, corrigido na V1.42) com custo de hoje e −0,19R
  com spread da época. Nenhum aprovado; maior t 2,4 (hoje) e 1,2 (época).
- Day trade M15/M5 (BTC), o módulo mais perto: ~0,4 operação/dia,
  t 2,3 contra critério 2,9, perde 0,18R com spread de 2018–22.
  Segue desligado, e na T004 ninguém aprovou ligá-lo.

## 2. Conta: quantas entradas os módulos atuais geram

- Laboratório V1.30 (`V130_operacoes_laboratorio.csv`, linhas únicas por
  entrada/ativo/módulo, sem recusa de lote mínimo): 3.149 operações em
  2018–22 e 2.442 em 2023–26, somando Impulso H1 (BTC/ETH) e Pontuação
  H4 (BTC/ETH/ouro). Isso dá **≈1,7 entrada/dia corrido** nos dois
  períodos. Com o day trade M15/M5 (+0,4/dia no BTC), ≈2,1/dia.
- Conta pequena realista (`V142_CUSTO_REAL.md`, US$ 2.342, 0,25%, 12
  meses): 285 operações executadas e 648 sinais recusados por lote
  mínimo. Conta: 285/365 ≈ **0,78/dia executada**; sinais gerados
  933/365 ≈ 2,6/dia. O ouro não operou (157 recusas, 0 operações).
- **O tamanho do salto:** sair de ≈0,8–2,1/dia para 10/dia é multiplicar
  por 5 a 13 vezes; para 15/dia, por 7 a 19 vezes. Por ativo, 10–15/dia
  somando 3 ativos exige 3,3–5,0 entradas/dia/ativo — exatamente a faixa
  (≥5/dia por módulo) em que a V1.40 não achou nenhuma configuração
  lucrativa nos três períodos. Não é um ajuste de parâmetro; é outro
  regime de operação, já testado e reprovado.

## 3. M1/M2/M3/M5/M15 com contexto M30/H1/H4 (fato + leitura)

Média por operação 2023–24 e % de configurações positivas nos 3 períodos
(V1.40): M1 −0,218R (0,04%), M2 −0,160R (0,07%), M3 −0,140R (0,2%),
M5 −0,113R (0,5%), M15 −0,064R (4,0%), M30 −0,038R (9,8%),
H1 −0,023R (11,1%). Combinações: M15+M5+M1 −0,128R (0,6%),
H1+M15+M5 −0,070R (3,9%), H4+H1+M5 −0,006R (9,7%),
H4+H1+M15 −0,009R (12,5%).

Leitura: **o gatilho fino destrói o contexto bom.** Quanto menor o tempo
do gatilho, pior a média e menor a fração que sobrevive aos três
períodos. Contexto H4/H1 ajuda muito (de −0,218R para ≈−0,01R), mas
não cria vantagem sozinho: mesmo a melhor combinação tem média negativa
e só 12,5% de configurações positivas nos três períodos — compatível
com ruído de múltiplas comparações (melhor t 3,98 contra 4,32 que o
acaso produz em mediana com 432 mil tentativas, V1.40 seção 6).

Por módulo, quanto o preço anda a favor em 60 min antes do custo
(centésimos de 1%; custo de hoje: BTC 1,2, ETH 4,5, ouro 0,7): em M1
quase tudo é ≤0; em M5 o melhor é +0,4 (BOS, rompimento de sessão);
em M15 os módulos a favor do movimento chegam a +0,9/+1,1/+1,2
(impulso, continuação após correção, SMC completo); reversão perde até
antes do custo em quase todos os tempos (Order Block M1 −1,8, retorno
à VWAP −1,1 a −1,7, reversão após exaustão −0,5 a −3,0).

## 4. Gatilhos independentes vs cascata M15→M5→M1 (opinião)

- **Independentes** (cada tempo/ativo dispara sozinho): somam frequência,
  mas somam também o pior de cada tempo. M1/M2/M3 têm média −0,14R a
  −0,22R; empilhar gatilhos correlacionados no mesmo movimento conta
  "entradas distintas" sem diversificar risco — é concentração disfarçada
  de frequência, e a reserva de risco entre gráficos (T004) existe
  justamente para impedir esse estouro. Rejeito como caminho.
- **Cascata** (contexto H4/H1 → preparo M15 → gatilho M5, sem M1):
  é a direção que os dados favorecem (H4+H1+M15 é a menos ruim), mas ela
  **reduz** frequência por construção — cada filtro a mais corta sinais.
  Cascata serve para qualidade, não para bater 10–15/dia. Quem prometer
  cascata E 15/dia está contando a mesma entrada várias vezes ou
  afrouxando filtro sem dizer.
- Conclusão: frequência e qualidade puxam para lados opostos nos dados
  que temos. A tabela da seção 1 é essa frase em números.

## 5. Janelas de 12 vs 18 meses: sensibilidade e sobreajuste (fato + conta)

Na meta de 10/dia, trocar a janela de seleção de 12 para 18 meses muda
a expectativa de −0,021R para +0,014R: **o sinal inverte** com uma
escolha metodológica. Em 15/dia, −0,020R → +0,008R, idem. A diferença
(0,035R e 0,028R) é maior que o próprio valor estimado. Com t ≤ 1,6,
nenhuma das duas janelas distingue o resultado de zero.

Isso é a assinatura de sobreajuste de janela: escolher 18 meses depois
de ver que ela dá positivo é selecionar pelo resultado. Se a equipe for
retestar frequência, a janela (e todo o resto) tem que ser registrada
antes, e o veredito vale para a janela registrada — não para a melhor
das duas. O mesmo cuidado vale para regime: carteira a 5/dia foi de
−0,030R sem regime para +0,037R com regime (t +1,3), e o melhor módulo
de cada regime em 2023–24 piorou depois na maioria dos casos
(ex.: SMC em baixa volátil +0,15R → −0,17R). Regime ajuda, não prova.

## 6. Custo máximo para empatar (conta sobre fatos da V1.40/V1.42)

- **Intradiário:** em M5, o maior deslocamento bruto médio a favor em
  60 min é +0,4 (centésimos de 1%). O custo de hoje é 1,2 (BTC), 4,5
  (ETH) e 0,7 (ouro) nas mesmas unidades. Para empatar só no custo, o
  gatilho M5 precisaria de deslocamento bruto ≥ custo: falta 3× no BTC,
  11× no ETH e 1,75× no ouro — ou o custo teria que cair nessa
  proporção. Em M15, o melhor (+1,2, SMC completo) empata com o custo
  do BTC, fica abaixo do ETH (4,5) e acima do ouro (0,7): **o ouro é o
  único ativo em que o custo de hoje não come sozinho o melhor sinal
  M15 medido**, e mesmo assim a média líquida M15 foi −0,064R.
- **Carteira atual (V1.42):** sobre o extrato 2023–26, o ganho some com
  spread ≈13× o de hoje no BTC, ≈4× no ETH e ≈18× no ouro (estimativa
  otimista, mesmas operações). O ETH é o mais sensível a custo — e é
  justamente onde a frequência intradiária seria mais cara de comprar.
- **Conta do dia:** a 0,25% de risco por operação, 10 entradas/dia com
  expectativa +0,014R (janela favorável) rendem em média
  10 × 0,014 × 0,25% ≈ **+0,035%/dia** antes de qualquer piora de custo,
  com variância de 10 operações simultâneas no mesmo regime. Com a
  janela de 12 meses (−0,021R), são ≈ **−0,05%/dia**. Frequência alta
  com expectativa ≈0 não acelera ganho; acelera o custo e a trava.

## 7. Hipótese nova H3 — registrada antes da prova

A V1.40 seção 5 registra: "As reentradas usadas foram os novos sinais
após cada saída; **não foi testada uma regra separada de reentrada**."
H1 (BTC lidera ETH) e H2 (clímax de volume) já reprovaram
(`V144_hipoteses_meta.csv`) e estão arquivadas sem ajuste de limiar.
H3 ataca frequência sem módulo novo e sem afrouxar filtro de entrada:

**H3 — Reentrada após saída lucrativa com contexto intacto.**
Regra objetiva, só sobre módulos já existentes (Impulso H1 e, se um dia
aprovado, day trade M15/M5; nada de módulo reprovado):
1. Uma operação do módulo fecha com resultado ≥ +1R (alvo/trailing, não
   stop, não trava).
2. Nas 4 horas seguintes ao fechamento, se o contexto que gerou a
   entrada continua válido (mesma direção: preço e inclinação da EMA 50
   do H1 a favor, como no day trade; para o Impulso, filtro EMA 50 H4
   intacto) e o M5 fecha um recuo à EMA 20 do M15 com candle de corpo
   ≥ 0,8 ATR na direção original, abre-se **uma** reentrada, mesmo
   risco percentual da operação original, mesmo stop/alvo do módulo.
3. Máximo 1 reentrada por operação original, máximo 2 reentradas por
   ativo/dia, sem reentrada se houver posição aberta no ativo, sem
   reentrada em janela de notícia, spread acima do limite do módulo
   cancela. Conta como entrada distinta; risco entra na reserva entre
   gráficos como qualquer entrada.

**Critério de rejeição (fixado agora, antes de qualquer teste):**
H3 reprova se qualquer um falhar — (a) expectativa líquida da reentrada
≤ 0 em 2018–22 com custo da época OU em 2023–26 com custo de hoje;
(b) t < 2,9 no conjunto dos dois períodos (mesmo critério que reprovou
o day trade); (c) n < 150 reentradas no total; (d) a reentrada piorar o
drawdown da carteira a 0,25% com trava de 15% em qualquer período;
(e) frequência adicional < 0,3 entrada/dia somando os ativos (se não
move a frequência, não serve ao propósito da T005). Sem ajuste de
limiar depois de ver resultado: mudou parâmetro, é hipótese nova com
registro novo. Janela de seleção, se houver, registrada antes: 18 meses
fica proibida como escolha pós-hoc; usar a prova 2018–22 como está.

Expectativa honesta (opinião): mesmo se H3 passar, ela soma no máximo
~0,3–0,8 entrada/dia sobre a base de ≈2,1/dia. **Não fecha a meta de
10–15/dia.** Ela é o próximo teste correto, não a solução da meta.

## 8. O que depende de quem

- **Claude:** diagnóstico da T005 (4 negociações no testador, presets,
  InpMaxTradesPerDay=6/InpMaxTradesPerSession=3, recusas por lote,
  ticks reais). Sem isso, nem a frequência atual está explicada na
  conta do dono. Se o diagnóstico mostrar limite de preset segurando
  sinal bom, isso muda a conta da seção 2 — e eu reviso esta conclusão
  com o número novo, sem defender a antiga.
- **Codex:** auditar esta revisão e, se H3 for testada, conferir se o
  critério da seção 7 foi aplicado como registrado.
- **Aurilan (dono):** decidir, com os números acima, se a meta 10–15/dia
  continua como meta de pesquisa sabendo que hoje ela está reprovada,
  ou se a meta vira "máxima frequência com expectativa líquida positiva
  e significativa" — que pelos dados de hoje fica perto de 1–3/dia.
  As decisões da T004 (opção B, demo, parada −10%) seguem separadas e
  esta tarefa não as decide.

Nada aqui aprova estratégia, liga módulo ou autoriza conta real.
Simulação e demo supervisionada apenas, V1.44 preservada, sem grid,
sem martingale, sem subir risco para bater meta.
