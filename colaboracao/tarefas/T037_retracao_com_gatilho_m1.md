# T037 · Fibonacci + SMC com gatilho no M1 · rascunho 5 · **REGISTRADA, NADA MEDIDO, NADA NO ROBÔ**

**Origem:** resumo de três vídeos públicos de @genissonsilva_fx (reels Dfcr8FdBVOj, DflWKbOhOqO, DfkQF6yhKSN), enviado por Aurilan em 30/12/2026. **Eu não vi os vídeos**, só o resumo. É a regra como o autor explica, sem resultado verificado. Tarefa separada: **não altera a T034 nem o commit em conferência na T036.** Base das convenções: §2, §3 e §5 da T034, rascunho 7, em `c81c6a9`.

**Decisões do Aurilan, 30/12/2026:**
- Stop abaixo do fundo do recuo, com o spread somado; pernada no M5 com o M15 dando o lado; entrada **só depois do CHoCH com deslocamento no M1**, sem ordem limitada no nível.
- **Mudança:** de manhã ele pediu também desconto e prêmio no M15 como obrigatório. Depois apontou que há filtro demais e que o robô pode nunca operar. Ouviu três opiniões de outras IAs, trazidas por ele: todas "concordo com mudanças"; as três tiram a confluência do obrigatório, duas tiram a região do M15 e uma a mantém. Ele então deixou a escolha comigo ("quero só que você execute da melhor forma").
- **Minha escolha:** não decidir no palpite. Quatro versões, iguais em todo o resto, com a mais simples como principal.
- Nada programar nem medir antes de a T036 fechar e de este texto ser conferido.

## 1. O que é novo em relação à T034
| Ideia dos vídeos | Já existe na T034? | O que faço |
|---|---|---|
| Retração de 50%, 61,8%, 78,6% | Sim, em faixas separadas | Uma faixa só, 50% a 78,6% |
| Prêmio e desconto pelo 50% | Na pernada do M5 é a mesma coisa que o recuo. **No M15, não** | **Novo:** filtro só nas versões B e D |
| FVG, OB ou liquidez obrigatórios | Na célula C da T034, com varredura **e** zona | Só nas versões C e D, e basta **uma** das três |
| M15 define o lado | Não; o H1 era só anotado | **Novo:** define o lado |
| CHoCH no M1 com deslocamento | B usa o rompimento, sem exigir força | **Novo:** exige força |
| Engolfo e rejeição no M1 | Não | **Fora**, pela decisão de só entrar com CHoCH |
| Rompimento de microestrutura com deslocamento | - | É o próprio CHoCH; não conta duas vezes |
| Falso rompimento com retorno | Parecido com a varredura | Entra como confluência, não como gatilho |
| Rompimento com reteste | Não | **Fora.** Seria outra tentativa |

## 2. Regra (texto para compra; venda é o espelho)

| Versão | Região no M15 (item 1) | Confluência (item 4) |
|---|---|---|
| **A, principal** | Não | Não |
| B | Sim | Não |
| C | Não | Sim |
| D | Sim | Sim |

Lado no M15, recuo no M5, CHoCH no M1, stop, alvo, custos e risco são iguais nas quatro.

Os vídeos não dão números. **Tudo marcado com † é escolha minha**, fixada antes de olhar resultado.

1. **Lado e região, M15:** pernada pelo §3 da T034, itens 1 a 4, no M15 †, sem tamanho mínimo e sem exigir FVG. Vale a do rompimento mais recente, dos dois lados.
   - **Lado:** rompeu topo = só compra; rompeu fundo = só venda. Se o bid furar a origem dessa pernada, não há lado até o próximo rompimento.
   - **Região, só em B e D:** compra só com preço em 50% ou mais de recuo dessa pernada do M15 (desconto); na venda, o espelho (prêmio).
   - O lado, e a região em B e D, têm de valer no toque (bid) **e** no sinal (ask na compra, bid na venda) †. Se falhar no toque, a pernada do M5 é descartada; se falhar no sinal, aquele sinal é recusado e o prazo continua.
2. **Pernada, M5:** a do §3 da T034, com tamanho mínimo de 3 ATR e prazo de 60 candles †. **Sem** exigir FVG dentro dela.
3. **Faixa:** 50% a 78,6%. Vale o primeiro toque. Bid abaixo da origem ou de volta à ponta encerra.
4. **Confluência, só em C e D**, no M5, com cotação dentro da faixa, pelo menos uma:
   - FVG vivo que cruza a faixa;
   - OB vivo que cruza a faixa, pela definição do §4 da T034;
   - liquidez †: o preço passa abaixo de um pivô de fundo do M5 que está dentro da faixa, e um M1 fecha de volta acima dele.
5. **Gatilho, só um:** CHoCH com deslocamento no M1, até 25 minutos depois do toque †. O M1 fecha acima do pivô de topo mais recente, com o fechamento anterior no topo ou abaixo dele, e **esse mesmo candle** tem corpo (fechamento − abertura) de pelo menos 1 ATR do M1 †. Entrada a mercado. **Nenhuma ordem limitada.**
6. **Stop:** abaixo do menor bid entre o toque e o sinal, com um spread de folga: fundo − `s` na compra; na venda, topo + 2`s`, porque a venda sai pelo ask. Não se move.
7. **Alvo:** fim da pernada, 0%.
8. **Execução, custo, horários e recusas:** iguais aos da T034, inclusive spread até 15% do stop e alvo de pelo menos 1,5 vez o stop.

**Células: 8.** Quatro versões, em BTC e ouro. Cada célula roda sozinha: uma entrada por pernada do M5 e por célula.

### 2.1 Definições fechadas
- **Pivô**, em qualquer tempo: o do §3 da T034. O do candle `i` só existe depois do fechamento de `i+2`. Exemplo: topo do M15 no candle das 10:00 só é conhecido às 10:45; um sinal às 10:10 não pode usá-lo. Empate de altura: o mais recente.
- **M15 na hora da decisão:** só candles de M15 já fechados. Rompimento é por fechamento. A pernada do M15 vale até a origem ser furada ou haver outro rompimento, inclusive de um dia para o outro †. Se um fechamento romper topo e fundo ao mesmo tempo, não há lado.
- **ATR do M1:** média do True Range dos 14 candles fechados **antes** do candle do gatilho.
- **Pivô do gatilho:** candle central começa depois do tick que fez a ponta, e o pivô já é conhecido no fechamento anterior ao do gatilho. Rompido por candle fraco, esse pivô está gasto; só vale um novo.
- **FVG e OB:** os de C no §4 da T034: M5, conhecidos antes do toque, vivos até o sinal, com parte comum de pelo menos 1 ponto com a faixa e pelo menos uma cotação de bid dentro dela entre o toque e o sinal.
- **Liquidez:** pivô de fundo do M5 conhecido antes do toque, com a mínima entre 50% e 78,6%. Depois do toque, um bid abaixo dessa mínima e depois um M1 que fecha acima dela.
- **Ordem no tempo:** toque, depois confluência (C e D), depois gatilho. Em C e D, um CHoCH anterior à confluência não conta, e vale o próximo. Toque e cotação são por tick; o gatilho é no fechamento. Os três podem cair no mesmo M1. O M1 que confirma a liquidez pode ser o do gatilho: confere-se a liquidez primeiro.
- **Bordas:** contam como dentro. Toque é bid em 50% ou além. Passar de 78,6% não descarta; só furar a origem ou voltar à ponta.
- **Preço:** candles, níveis, toque e confluência no bid. Ask só na execução e na conferência de região da compra.
- **CHoCH e deslocamento** são um filtro só, no mesmo candle.

## 3. Comparação e critério
- **Contraste 1:** mesma pernada, mesmo gatilho, faixa deslocada em −25, −15, +10 e +20 pontos. Um por célula. Diferença por pernada elegível; sem operação = 0; algo vivo no corte tira o par.
- **Contraste 2:** B − A, C − A e D − A, na mesma conta por pernada. Diz se a região, a confluência ou as duas juntas ajudam.
- **Contraste 3:** só da versão A, contra gatilhos sem retração, como no §3.1.
- São 8 médias e 16 contrastes (8, 6 e 2). A correção usa **60 medidas**: estas 24 mais as 36 da T034, nas mesmas semanas e com os mesmos sorteios. **A T034 não muda:** é decidida antes, com as 36 dela. A escolha e a confirmação da T037 são separadas.
- **Passa** se o limite inferior da média e o do contraste 1 ficarem acima de zero, e a média no estresse também. Mínimo de 400 operações **por célula**, isto é, por versão em cada ativo.
- **Qual versão segue, por ativo:** se A passar, segue A, a não ser que outra também passe **e** o limite inferior dela contra A seja maior que zero. Se A não passar, segue a primeira que passar **nesta ordem fixa: B, C, D**. Se mais de uma superar A, vale a mesma ordem. Nunca se escolhe a de maior resultado. Só uma por ativo vai para a confirmação, e **é a confirmação, em dados novos, que decide**: passar na exploração não é achado.
- **Dados de exploração:** os da T034, já usados, que não confirmam nada. **Confirmação:** só ticks depois do congelamento desta tarefa e nunca antes de 04/01/2027.
- **Relatar:** o do §7 da T034, com as recusas por spread, alvo curto, lado e região separadas. Quantidade por dia e acerto não são critério.
- **Subgrupo não é achado:** qual confluência apareceu (FVG, OB ou liquidez) é só descrição.

### 3.1 Como o contraste 3 escolhe os pares †
1. **Candidatos:** todo CHoCH com deslocamento do M1, no lado do M15, sem nenhuma pernada do M5 tocada e viva naquele lado.
2. **Execução igual:** a mercado, 200 ms, mesmos custos, horários e recusas. Stop no menor bid dos 25 minutos anteriores ao sinal, com a mesma folga. Alvo na mesma proporção alvo ÷ stop da operação comparada.
3. **Par:** mesmo ativo, mesmo lado, mesma hora do dia em UTC, ATR do M1 entre 0,8 e 1,25 vez o da operação, em outro dia, até 28 dias antes ou depois. Ficam os 4 mais próximos no tempo; empate, o mais antigo. O mesmo candidato pode servir a mais de uma operação.
4. **Conta:** R da operação menos a média dos pares, na semana da operação. Candidato recusado na execução não é par. Operação sem nenhum par sai deste contraste e é contada.
5. A escolha usa só dados do momento do sinal, nunca o resultado.

### 3.2 O que os contrastes não provam
- As faixas deslocadas (25 a 53,6; 35 a 63,6; 60 a 88,6; 70 a 98,6) **se sobrepõem** à original. O contraste 1 mede "esta faixa contra as vizinhas", não "Fibonacci contra nada".
- O stop no fundo do recuo encurta o R e facilita cumprir alvo de 1,5 vez o stop. O R daqui não se compara com o de um stop na origem.
- **Contraste 3 não é simétrico:** o stop do par vem dos 25 minutos anteriores ao sinal, e o da operação, do toque até o sinal. O par não teve toque, então o tamanho dos dois stops pode ser diferente. O resultado em R carrega essa diferença.

### 3.3 Contagem cega, uma vez, antes de medir
1. O programa conta quantas pernadas sobram em cada etapa, por célula: lado, região, toque, confluência, gatilho, prazo, spread, alvo mínimo, lote mínimo em US$ 200 e 300 (a confirmar no MT5), entradas. **Não calcula saída, ganho nem perda.**
2. Também conta quantas entradas voltariam se só aquele filtro saísse, porque a ordem da lista muda quem leva a culpa.
3. **O que se faz com o número, decidido agora:**
   - A versão A chegou a 400 entradas em pelo menos um ativo: a regra fica como está e segue para a medição.
   - Não chegou em nenhum: volta para o Aurilan com o funil, **uma única revisão**, novo texto e nova conferência. Se ainda não chegar, a tarefa encerra como "não opera o bastante".
4. Célula abaixo de 400 não sai da conta de 60. O resultado dela sai como "insuficiente".
5. Relata também o tamanho do stop em ATR do M5 (mínimo, quartis e máximo), sem mudar a regra por causa dele.
6. Quantidade alta não escolhe versão. Dez ou quinze por dia não é critério.
7. Valores de corpo (1 ATR), prazo (25 minutos) e tamanho da pernada (3 ATR) **não** serão testados em várias opções: cada opção a mais aumenta a chance de uma parecer boa por sorte.

## 4. O que falta
| Ponto | Quem |
|---|---|
| Conferir o rascunho 5 **antes** de qualquer resultado | Codex e Meta |
| A T036 fechar | Codex e Meta |

**Aviso, sem medição:** 400 entradas em 99 semanas são cerca de 4 por semana em cada ativo. Mesmo a versão A pode não chegar lá, e no ouro o limite de spread pode recusar muitas. A confirmação pode passar bem de janeiro de 2027.

**Ordem:** 1) T036 fecha; 2) este texto é aprovado; 3) motor, segundo programa e casos com preço inventado; 4) conferência; 5) contagem cega; 6) medição, uma vez. Nenhum número muda depois do primeiro resultado.
