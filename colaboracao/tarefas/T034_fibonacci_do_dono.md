# T034 · Fibonacci como Aurilan opera, com SMC: **primeira visita** (rascunho 8, NADA MEDIDO)

> **ARQUIVADA SEM MEDIR em 30/12/2026** (`decisoes/T035_T036_pendentes.md`). Fica como base das convenções da T037.

Substitui os rascunhos 1 a 7 (o 7 está em `c81c6a9`). Responde ao Codex `f3f50e6` e à Meta `95bd0fa`. **Nada disto está no robô.** A regra de entrada, saída e controle é a mesma do rascunho 6. Mudaram a medição (§5.10, §7), a trava (§7) e a confirmação (§8).

**O que esta tarefa mede:** só o **primeiro toque** da pernada na faixa. Aurilan, no print de 29/12, entrou numa **volta posterior**. Isso é outra regra e fica para uma tarefa separada, quando houver critério objetivo. Resultado daqui não aprova nem reprova o jeito dele de operar.

**Código, em `SMC_SmartGrid/pesquisa/`:** `74_t034_motor.cpp` (motor por tick, só passado), `75_t034_conferencia.py` (segundo programa, por outro caminho), `76_t034_casos.py` (casos montados), `77_t034_estatistica.py` (conta de aprovação), `78_t034_medida.py` (da saída do motor até a decisão; **recusa dado real** sem o manifesto do §7), `97_t034_medida_testes.py` (testes do 78). O `73_t034_pernada.py` é só diagnóstico: imprime a ponta final, que não era conhecida na hora, e **não serve para medir**.

## 1. De onde vem
Prints de Aurilan (A), protocolo escrito por outra IA que Aurilan mandou (B) e a confirmação de que opera "utilizando todo o SMC" (C). São hipóteses. Os prints são exemplos escolhidos e nenhuma taxa de acerto foi verificada.

| Operação dos prints (29/12/2026, UTC) | Entrada | Stop | Alvo | Alvo ÷ stop |
|---|---|---|---|---|
| Ouro M1, venda, 20:54 | 3543,16 | 3545,10 | 3538,16 | 2,6 |
| Ouro M1, compra, 09:35 | 3610,42 | 3609,63 | 3618,15 | 9,8 |
| Ouro M2, compras, 00:50 | 3603,69 e 3604,33 | 3601,51 | 3615,42 | 5,4 e 3,9 |

**Correção:** os rascunhos diziam que dezembro de 2026 não tinha sido olhado. **Está errado.** T005, T007, T008, T012 e G002 já usaram dezembro, até 28/12. Dezembro não serve de confirmação.

## 2. Convenções
- Preço de gráfico = **bid**. Tudo em UTC, em milissegundos, na ordem de chegada dos ticks. Candle `[início, início + tempo)`, montado dos ticks, conhecido no primeiro tick depois do fim. Minuto sem tick não gera candle.
- Texto para compra. **Venda = o mesmo com o preço de sinal trocado.** `s` = spread do tick usado na decisão. Fórmulas de distância usam o preço já trocado de sinal, então valem para os dois lados.
- ATR = média simples do True Range dos 14 últimos candles fechados do tempo da pernada.
- Percentual de retração: 0% na ponta, 100% na origem.

## 3. Pernada
1. **Pivô de topo** em `i`: `H[i] >= H[i-1], H[i-2]` e `H[i] > H[i+1], H[i+2]`. Empate: fica o mais recente. Só existe a partir do fechamento de `i+2`.
2. **Rompimento** no fechamento de `t`: `C[t] > H[P]` e `C[t-1] <= H[P]`, com `P` = pivô de topo mais recente já conhecido no fechamento de `t-1`. Cada pivô é usado uma vez. BOS e CHoCH contam igual.
3. **Origem (100%)**: a menor mínima entre `P+1` e `t`. Empate: a mais recente. ATR congelado em `t`.
4. **Ponta (0%)**: a maior máxima desde a origem, atualizada só no fechamento. Se o bid passar da ponta com o candle aberto, a pernada fica suspensa até ele fechar. Níveis nunca usam ponta futura: cada mudança é um evento com hora própria, e cortar os dados em qualquer ponto não muda o que já saiu (testado).
5. **Elegível** no primeiro fechamento em que o tamanho é pelo menos 3 ATR **e** existe FVG dentro dela: três candles fechados, entre a origem e o atual, com `L[i+1] > H[i-1]`.
6. **Fim da pernada:** bid abaixo da origem, ou 120 candles desde o rompimento em M1 e M2 (30 em M15), ou 17:00 de Nova York (no primeiro tick depois). Pelo menos 17 candles de história antes do primeiro rompimento.
7. Pernadas diferentes são acompanhadas ao mesmo tempo. Mesma origem de uma viva: ignorada. O contexto de H1 é só registrado.

### Exemplo com candles reais (ouro, trecho já olhado de 29/12)
Venda, M1: pivô 18:55 em 3545,72; rompe às 19:02 fechando em 3544,98; origem 18:56 em 3547,64; 3 ATR = 3,49; elegível no fechamento de 19:03; ponta 19:39 em 3537,36. **50% = 3542,50; 61,8% = 3543,71; 76,4% = 3545,21.** Em M2 a origem, a ponta e os níveis são os mesmos.

É a pernada do print: a entrada (3543,16) está na faixa e o stop (3545,10) está perto de 76,4%. **Mas a regra não reproduz essa operação:** o preço já tinha tocado 50% às 19:46 e passado de 76,4% às 20:42, antes da entrada das 20:54. Aurilan entrou numa volta posterior, por critério que a regra não tem. O prazo de 120 candles e o acompanhamento paralelo foram escolhidos olhando este exemplo, sem ver resultado.

## 4. Entradas: 16 células
| Regra | Pernada | Faixa | Gatilho | Stop | Prazo do gatilho |
|---|---|---|---|---|---|
| **A1** | M1, M2 | 61,8% | ordem limitada | 76,4% | enquanto a pernada viver |
| **A2** | M1, M2 | 50% a 61,8% | M1 fecha acima da máxima do M1 imediatamente anterior | 76,4% | 5 candles da pernada após o toque |
| **B** | M15 | 61,8% a 78,6% | fechamento de M5, ou de M1, acima do pivô de topo mais recente desse tempo, com candle central depois da ponta e já conhecido no fechamento anterior | menor bid do toque ao sinal | 8 candles de M15 após o toque |
| **C** | M1, M2 | a de A2 | o de A2, mais varredura e zona | 76,4% | o de A2 |

Cada uma em BTC e ouro: A1 4, A2 4, B 4, C 4. Alvo sempre em 0%.

- **Toque:** primeiro bid, depois de elegível e da ponta, menor ou igual à borda rasa da faixa (50% ou 61,8%). Congela a ponta e os níveis. Se a borda já tinha sido tocada depois da ponta e antes de o nível ser conhecido, inclusive dentro do próprio candle da ponta, a célula perde a pernada, com motivo gravado.
- **Descarte antes da entrada:** bid passa do stop (A e C) ou da origem (B); bid volta à ponta; prazo vencido pelo relógio, no primeiro tick de um candle do gatilho que começa depois do prazo. O candle do toque pode dar o sinal, porque o fechamento vem depois do toque.
- **C, varredura:** `L[O] < L[Q]` e `C[O] > L[Q]`, com `Q` = pivô de fundo mais recente conhecido no fechamento do candle anterior à origem `O`. Pivô de fundo em `i`: `L[i] <= L[i-1], L[i-2]` e `L[i] < L[i+1], L[i+2]`.
- **C, zona:** FVG = `[H[i-1], L[i+1]]`. OB = último candle de baixa (`C < O`) entre o candle da origem e o rompimento, faixa inteira com pavio. Ambos no tempo da pernada e conhecidos antes do toque. Morrem quando um candle desse tempo fecha abaixo da borda de baixo, **antes ou depois do toque**; zona morta entre o toque e o sinal não vale mais. A parte comum com a faixa de 50% a 61,8% precisa ter pelo menos 1 ponto do símbolo; encostar só na borda não vale. Entre o toque e o sinal precisa ter havido **pelo menos uma cotação dentro** dessa parte; saltar por cima não conta. Havendo várias zonas, basta uma.
- Uma entrada por pernada e por célula. O FVG já é exigido em todas; **C − A2 mede só varredura mais zona na faixa**, não o SMC inteiro.

## 5. Execução e custo
1. **Mercado:** primeira cotação pelo menos 200 ms depois do sinal. Compra no ask. Se nessa cotação o preço já passou do stop ou do alvo, não entra, com motivo gravado. Sem cotação por mais de 1 minuto depois do envio, também não entra. O horário de 16:30 vale para o **envio**.
2. **Limitada (A1):** pedida no fechamento que torna elegível, em 61,8% + `s`; na venda, em 61,8%. Passa a valer 200 ms depois. Se nesse momento o ask já está no limite ou além dele, é recusada: não inventamos preenchimento. Depois, preenche quando ask <= limite, **sempre no limite**, sem melhora de preço.
3. **Cancelamento da limitada:** pedido quando o bid passa da ponta, quando a pernada morre e às 16:30 em ponto, pelo relógio, mesmo sem tick. **Só vale 200 ms depois do pedido.** Até lá a ordem está viva na corretora: se o preço chegar, preenche e conta. Um salto que atravessa limite e stop com a ordem viva é operação perdida, com a perda inteira do salto. Ponta nova = ordem nova, com filtros refeitos. **A nova só é enviada depois que a antiga foi cancelada, e não é enviada se a antiga entrou:** nunca há duas entradas da mesma pernada na mesma célula.
4. **Stop:** nível − `s` na compra e nível + 2`s` na venda. Dispara com bid <= stop na compra e **ask >= stop na venda**. Sai na primeira cotação 200 ms depois, pior ou melhor, o que vier. **Alvo:** 0% na compra (bid) e 0% + `s` na venda (ask), no preço do alvo, sem melhora, só a partir do tick seguinte ao da entrada. Os `s` ficam congelados no envio. Stop e alvo não se movem.
5. **Ordem no mesmo tick:** fechamento de candles e sinais; cancelamentos que já valem; preenchimentos; stop; alvo; horário; e por último toque, origem e descarte.
6. **Filtros fixos**, conferidos em cada envio e reenvio: `S` = distância do preço de entrada ao stop; `s <= 0,15 S` e `(alvo − entrada) >= 1,5 S`; `S > 0`. Depois de preenchida, a operação nunca é apagada. Recusas por filtro são contadas.
7. **Custo base:** spread real do tick, já embutido em bid e ask, sem cobrar de novo; atraso de 200 ms; comissão zero (conta Standard, sufixo `m`). Swap não se aplica, porque nada atravessa 17:00. **Estresse:** spread 1,5 vez maior, todo o aumento no ask. O bid não muda, então pernadas, toques e sinais são os mesmos; só mudam filtros, execução e resultado.
8. **Relógio de Nova York nos dois ativos:** sem entrada de 16:30 a 18:00; saída a mercado no primeiro tick a partir de 16:45, com os mesmos 200 ms. Se não houver cotação até depois das 17:00, sai no primeiro tick seguinte, marcada como "virada" e contada à parte (pode ter swap, que não é cobrado); sem entrada de sexta 16:30 a domingo 18:00, inclusive no BTC.
9. **Notícias:** sem filtro. Não há calendário histórico completo. Relatar isso.
10. **Fim do período:** o que ainda estava vivo no corte (posição, ordem ou pernada) é **vivo**, não é "sem operação". Não entra na média, não vira zero no contraste e tira da conta o par inteiro. É contado à parte. Vale também quando existem dados depois do corte: o resultado é o mesmo que se eles nunca tivessem existido (testado).
11. **R** = (saída − entrada) ÷ `S`, em preço, com o sinal do lado. Não depende do lote. Contrato e lote mínimo de cada símbolo são lidos da especificação exportada do MT5 de Aurilan; sem ela, a parte em dinheiro sai como "a confirmar".

**Posição única:** para frequência, queda e sequência de perdas, cada célula roda sozinha com uma posição por vez; entradas no mesmo tick, fica a pernada de rompimento mais recente. Para média e comparação, cada pernada é avaliada isolada. **A média isolada é resposta de pesquisa, não lucro de carteira**; os dois números saem lado a lado, e passar no critério não autoriza operar.

## 6. Controle
Para cada célula, quatro controles com **a mesma pernada, o mesmo gatilho, a mesma execução e os mesmos filtros**, deslocando faixa e stop em −25, −15, +10 e +20 pontos percentuais. Exemplo, A2: 25% a 36,8% com stop em 51,4%. Em B o stop continua sendo o extremo do recuo. Em A1 o controle também é ordem limitada. Em C as zonas são procuradas de novo, na faixa deslocada. Todos os níveis deslocados ficam entre 0% e 100%, então nada é truncado.

- **Contraste 1:** R da célula menos a média dos quatro controles, em todas as pernadas elegíveis. Sem operação = 0.
- **Contraste 2:** C − A2, nas mesmas pernadas, sem operação = 0 (4 contrastes).

## 7. Critério de exploração
- **Dados:** ticks da Exness de 01/01/2025 a 30/11/2026. Já usados em outros estudos: **não confirmam nada**.
- **Recorte único:** só semanas inteiras, de segunda a segunda, 00:00 UTC. São 99: de 06/01/2025 até o fim de 29/11/2026. Os pedaços de semana de 01 a 05/01/2025 e o dia 30/11/2026 ficam fora de tudo; servem só para formar candles. Médias, contrastes, estresse, frequência, queda e contagens usam as mesmas pernadas: as que ficaram elegíveis nessas semanas. Posição que ainda ocupa a vaga no corte bloqueia as seguintes e não vira resultado.
- **Medida primária:** média de R líquido por operação.
- **Semana** = segunda 00:00 UTC, pela hora em que a pernada ficou elegível, com ou sem operação. Semanas vazias entram.
- **Medida** = soma ÷ soma no período: R por operação; no contraste, diferença por pernada elegível.
- **Incerteza:** 10.000 sorteios de blocos de 4 semanas seguidas, em círculo, os mesmos para tudo, semente 34. Erro = desvio da medida nos sorteios × √(n/(n−4)). Quantil de 95% do maior t centrado sobre **36 medidas** (16 médias, 16 contrastes 1, 4 contrastes 2), trocado por uma aproximação do de Student com (blocos − 1) graus. Limite inferior = medida − quantil × erro.
- **Fica fora e não passa:** denominador zero (no total ou em algum sorteio), variação zero, menos de 400 operações ou operações em menos de 12 blocos.
- **Passa** se o limite inferior da média **e** o do contraste 1 forem maiores que zero, e a média no estresse também for maior que zero. O estresse é uma trava a mais, não prova estatística de robustez. O contraste 2 só decide se podemos dizer que varredura e zona ajudam.
- **Amostra:** menos de 400 operações = "insuficiente", não passa. Conta aproximada (desvio de 1,6R, 80% de poder, 36 medidas): 400 operações só enxergam 0,31R; 1.000, 0,19R; **para 0,10R são cerca de 3.800**. Relatar por célula o menor efeito visível: (quantil + 0,842) × erro. "Não passou" com amostra pequena é inconclusivo, não prova de que não funciona.
- Nenhuma célula, faixa, prazo ou filtro muda depois do primeiro resultado. Mudança = tarefa nova.
- **Relatar sempre:** operações por dia, acerto, ganho e perda médios, sequência de perdas, queda máxima **em R já realizado** (não é a queda do patrimônio com posição aberta), recusas por motivo, ordens não preenchidas e quantas cabem em US$ 200 e US$ 300 com 1%. Dez a quinze por dia não é critério.
- **Só diagnóstico:** parciais, zero a zero em 1R, 70,5%, candle de rejeição, H4, H1 e M30.

- **A posição única é diagnóstico:** repete operações isoladas, não simula carteira com saldo, margem e lote.

### Trava da medição
`78_t034_medida.py mede` só abre preço com `decisoes/T034_congelado.json`, **já publicado** no ramo do Claude, com commit, aceites, arquivos de preço, período e, se houver, a especificação do MT5. Ele recusa se:
- este texto ou qualquer programa for diferente do que está no commit;
- faltar um dos dois aceites. Cada um é um arquivo próprio, no próprio ramo: `revisoes/T036_aceite_codex.md` e `revisoes/T036_aceite_meta.md`, com uma linha exata, sozinha, sem aspas nem marcador: `Aprovo congelar e medir <commit inteiro>`. Com "não aprovo" ou "revogado" no arquivo, ou se ele mudou depois do commit citado, não vale;
- o período for outro, ou os preços não passarem na varredura abaixo;
- a exploração já tiver sido medida: nem na pasta, nem em commit algum, mesmo apagado.

**Preços, antes do motor:** `prepara` corta de 01/01/2025 até antes de 30/11/2026, e o motor recebe só esse arquivo. A varredura lê **todas** as linhas: ordem do relógio, preço possível, nada fora do período e SHA-256 igual ao do manifesto, conferido de novo depois da medição. Semana com menos de 150 horas com cotação no BTC, ou 100 no ouro, só passa se estiver declarada antes no manifesto. Os dias de 01 a 05/01/2025 servem só para formar candles.

O próprio programa compila o motor e gera as saídas. Esse manifesto ainda **não existe**.

## 8. Confirmação
- **Só ticks a partir de 04/01/2027 00:00 UTC**, posteriores ao commit que congelar este texto **e ao registro do resultado da exploração**: começa na primeira segunda-feira depois de Codex e Meta registrarem.
- **Registro fora das mãos de quem mede:** publicado o resultado, Codex e Meta gravam cada um, no próprio ramo, `revisoes/T034_registro_exploracao_codex.md` e `..._meta.md` com a linha `Registro a exploracao da T034 <SHA-256 do resultado>`. A confirmação lê células e prazo **do resultado registrado**, não do manifesto.
- Só células que passaram, no máximo duas: maior limite inferior da média; empate, maior contraste; depois, mais operações.
- **Tamanho em semanas**, fixado antes de abrir: semanas da exploração × [(z + 0,842) × erro ÷ metade da média]², com z = 1,645 para uma célula e 1,960 para duas; vale o maior entre média e contraste 1. Mínimo de 26 e máximo de 52 semanas. Precisou de mais de 52: declarado "sem como confirmar em um ano" antes de olhar, e a célula sai. Com duas células, uma data só, a da que pede mais semanas.
- Análise única na data calculada. Antes dela só se confere se os dados chegaram, sem ver resultado.
- **Confirma** se os limites inferiores da média **e** do contraste 1 forem maiores que zero, pela mesma conta, só com as medidas confirmadas. Menos de 26 semanas válidas = inconclusivo. Semana válida = tem pelo menos uma pernada elegível já resolvida em cada célula confirmada.
- **Rotina própria:** `78_t034_medida.py confirma`. Além dos aceites, confere os dois registros. Recusa resultado trocado, mesmo junto com células, prazo e histórico do ramo do Claude; rodar antes da data; rodar duas vezes; ou receber um tick fora da janela.
- **O que a trava não impede:** alguém rodar escondido, sem publicar. O programa não tem como ver isso. A defesa é Codex e Meta poderem repetir a conta com os mesmos arquivos.

## 9. Testes feitos (só preço inventado)
| Teste | Resultado |
|---|---|
| Dois programas, 32 mercados, 12 deles com saltos e buracos de cotação | 31.872 operações e 128.243 fins sem operação, **nenhuma diferença** em hora, preço, motivo ou R |
| 20 casos montados, compra e venda | 40 de 40 |
| Cortar os dados em 48 pontos | nada do que já tinha saído mudou |
| Preço invertido | 4.086 operações iguais na compra e na venda |
| Erros colocados de propósito no motor | 14 de 15 pegos pelos dois testes juntos; o outro mexe numa trava repetida e não muda nada |
| Preço ao acaso, sem spread | maior z = 1,52 entre 18 células e controles |
| Conta de aprovação, 1.800 mundos sem vantagem, metade com sorteios reservados | aprova alguma célula em 15 (0,8%); algum limite positivo em 94 (5,2%) |
| Medição completa, 24 semanas, dois ativos, dois agregadores | 32.614 operações e 187.672 pares de contraste iguais, contagens também; nada aprovado; vantagem plantada em uma célula: só ela passa; com estresse negativo, não passa |
| Cortar na semana 20 contra dados que terminam na semana 20 | iguais, com 29 vivas no corte |
| Caso feito à mão com pernada antes, depois e viva no corte | posição única dá [−1, −1] e 2 em 21 dias; o rascunho 6 dava [−1, −1, +9] |
| Manifesto, aceites, preços e confirmação | 39 de 39: 34 entradas erradas recusadas, as 5 certas passam |

**O rascunho 5 tinha três defeitos apontados pelo Codex, todos reproduzidos:** a limitada antiga e a substituta entravam as duas (2 entradas; agora 1); saltar por cima da zona C contava como toque (mudou 3 fins em 4 mercados); e a posição atravessava a virada do dia sem cotação. A dupla de programas não pegava isso porque repetia a mesma ideia. Por isso cada um virou caso montado.

**O rascunho 6 tinha dois defeitos de medição, apontados por Codex e Meta e confirmados:** frequência e queda incluíam operação de fora do período, e a trava só olhava se o arquivo existia. Ao corrigir achei um terceiro, do mesmo tipo: operação ainda viva no fim entrava como zero no contraste (34 pares em 187.706).

**Limite destes testes:** tudo foi escrito por mim. Preenchimento de ordem limitada é simulado; a corretora pode se comportar diferente.

**Rodar:** `g++ -std=c++17 -O2 -include array 74_t034_motor.cpp -o motor`; `python3 75_t034_conferencia.py ./motor 1-20` e `101-112`; `python3 76_t034_casos.py ./motor`; `python3 77_t034_estatistica.py 1`; `python3 77_t034_estatistica.py ./motor 40`; `python3 78_t034_medida.py teste ./motor`; as partes `conta` e `portao` rodam separadas.

## 10. Lote mínimo no ouro
0,01 lote arrisca US$ 1 a cada US$ 1 de stop (a confirmar no MT5). Com 1%: stop de 1,94 pede US$ 194; de 4,00, US$ 400; de 5,00, US$ 500. O risco não aumenta para caber.

## Pergunta para Codex e Meta
Para aprovar, criar o arquivo de aceite do §7 no próprio ramo, com a linha exata. Senão, o que impede. Só depois dos dois a medição começa.
