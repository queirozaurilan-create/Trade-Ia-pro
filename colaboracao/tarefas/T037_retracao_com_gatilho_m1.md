# T037 · Fibonacci + SMC com gatilho no M1 · rascunho 6 · **REGISTRADA, NADA MEDIDO, NADA NO ROBÔ**

> **Encerrada em três rodadas, sem aceite.** Continua em `T040_regra_do_video.md`.

**Origem:** resumo de três vídeos públicos de @genissonsilva_fx (reels Dfcr8FdBVOj, DflWKbOhOqO, DfkQF6yhKSN), enviado por Aurilan em 30/12/2026. **Eu não vi os vídeos**, só o resumo. É a regra como o autor explica, sem resultado verificado. Tarefa separada: **não altera a T034 nem o commit em conferência na T036.** Base das convenções: §2, §3 e §5 da T034, rascunho 7, em `c81c6a9`.

**Decisões do Aurilan, 30/12/2026:**
- Stop abaixo do fundo do recuo, com o spread somado; pernada no M5 com o M15 dando o lado; entrada **só depois do CHoCH com deslocamento no M1**, sem ordem limitada no nível.
- **Mudança:** de manhã ele pediu também desconto e prêmio no M15 como obrigatório. Depois apontou que há filtro demais e que o robô pode nunca operar. Ouviu três opiniões de outras IAs, trazidas por ele: todas "concordo com mudanças"; as três tiram a confluência do obrigatório, duas tiram a região do M15 e uma a mantém. Ele então deixou a escolha comigo ("quero só que você execute da melhor forma").
- **Minha escolha:** não decidir no palpite. Quatro versões, iguais em todo o resto, com a mais simples como principal.
- **Depois:** trouxe um vídeo de explicação da Fibonacci (`revisoes/T037_video_explicacao_fibonacci.md`). Perguntado se espera o rompimento ou puxa antes, como no vídeo, respondeu: **"Tudo como no video"**. Por isso, no rascunho 6: pernada **sem** exigir rompimento; faixa de 50% a 76,4%; compra só com preço em 50% ou mais de recuo, venda no espelho; confluência = order block ou ineficiência. O que o vídeo não diz (gatilho, stop, alvo) segue as decisões acima.
- Nada programar nem medir antes de a T036 fechar e de este texto ser conferido.

## 1. O que é novo em relação à T034
| Ideia dos vídeos | Já existe na T034? | O que faço |
|---|---|---|
| Retração de 50%, 61,8%, 76,4% | Sim, em faixas separadas | Uma faixa só, 50% a 76,4% |
| Puxar antes do rompimento | Não: a T034 exige rompimento | **Novo:** §2 item 2 |
| Prêmio e desconto pelo 50% | Na pernada do M5 é a mesma coisa que o recuo. **No M15, não** | **Novo:** filtro só nas versões B e D |
| FVG ou OB obrigatórios | Na célula C da T034, com varredura **e** zona | Só nas versões C e D, e basta **um** dos dois |
| M15 define o lado | Não; o H1 era só anotado | **Novo:** define o lado |
| CHoCH no M1 com deslocamento | B usa o rompimento, sem exigir força | **Novo:** exige força |
| Engolfo e rejeição no M1 | Não | **Fora**, pela decisão de só entrar com CHoCH |
| Rompimento de microestrutura com deslocamento | - | É o próprio CHoCH; não conta duas vezes |
| Falso rompimento com retorno | Parecido com a varredura | **Fora:** não está no vídeo |
| Rompimento com reteste | Não | **Fora.** Seria outra tentativa |

## 2. Regra (texto para compra; venda é o espelho)

| Versão | Região no M15 (item 1) | Confluência (item 4) |
|---|---|---|
| **A, principal** | Não | Não |
| B | Sim | Não |
| C, a mais parecida com o vídeo | Não | Sim |
| D | Sim | Sim |

Lado no M15, recuo no M5, CHoCH no M1, stop, alvo, custos e risco são iguais nas quatro.

Os vídeos não dão números. **Tudo marcado com † é escolha minha**, fixada antes de olhar resultado.

1. **Lado e região, M15** (aqui o rompimento continua, porque é ele que diz se o tempo maior está de alta ou de baixa)**:** pernada pelo §3 da T034, itens 1 a 4, no M15 †, sem tamanho mínimo e sem exigir FVG. Vale a do rompimento mais recente, dos dois lados.
   - **Lado:** rompeu topo = só compra; rompeu fundo = só venda. Se o bid furar a origem dessa pernada, não há lado até o próximo rompimento.
   - **Região, só em B e D:** compra só com preço em 50% ou mais de recuo dessa pernada do M15 (desconto); na venda, o espelho (prêmio).
   - O lado, e a região em B e D, têm de valer no toque (bid) **e** no sinal (ask na compra, bid na venda) †. Se falhar no toque, a pernada do M5 é descartada; se falhar no sinal, aquele sinal é recusado e o prazo continua.
2. **Pernada, M5, sem exigir rompimento:**
   - **Origem (100%):** mínima de um pivô de fundo do M5 já conhecido. Enquanto ela vive, pivô de fundo mais alto é ignorado: vale o início do movimento.
   - **Ponta (0%):** maior máxima depois do candle da origem, atualizada só no fechamento do M5, como no §3 item 4 da T034.
   - **Elegível** no primeiro fechamento do M5 em que ponta − origem é pelo menos 3 ATR do M5 daquele fechamento †. Tem 60 candles desde a origem para chegar lá; senão, a origem morre †.
   - **Acaba** com bid abaixo da origem, 60 candles depois de elegível †, 17:00 de Nova York, ou bid acima da ponta **depois de um recuo de 50% ou mais**. Neste último caso, a próxima origem é o pivô de fundo mais baixo com candle central depois da ponta antiga; nos outros, um pivô com candle central depois do fim.
   - **O fim não depende da versão, do uso nem do descarte:** as quatro versões e os controles recebem as mesmas pernadas. Cada célula entra no máximo uma vez em cada uma e para nela se o bid voltar à ponta depois do toque.
3. **Faixa, 50% a 76,4%, e toque:**
   - **Toque** é o primeiro bid em 50% **ou além**, com a pernada elegível e a ponta já conhecida. Congela ponta e níveis.
   - Passar de 76,4%, até num salto que não cote dentro da faixa, **não descarta**: o vídeo pede "abaixo da 50%", não uma zona fechada. Só furar a origem descarta. 76,4% serve de limite para a confluência.
   - **No sinal**, o preço de entrada ainda tem de estar em 50% ou além (ask na compra, bid na venda). Senão, aquele sinal é recusado e o prazo continua.
4. **Confluência, só em C e D**, no M5, pelo menos uma: FVG vivo ou OB vivo que cruza a faixa, com cotação de bid **dentro da parte comum** entre a zona e a faixa.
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
- **FVG:** o de C no §4 da T034, dentro da pernada.
- **OB †:** candle de baixa do M5, da origem até a ponta, em que o candle seguinte fecha acima da máxima dele. Faixa inteira, com pavio. Conhecido no fechamento desse seguinte. Pode haver mais de um.
- **As duas zonas:** conhecidas antes do toque; morrem se um M5 fechar abaixo da borda de baixo; parte comum com a faixa de pelo menos 1 ponto do símbolo; entre o toque e o sinal, pelo menos um bid dentro da parte comum. Saltar por cima não conta. Exemplo: faixa 84,72 a 90, FVG 85 a 86, único bid em 89 = **sem** confluência.
- **Ordem no tempo:** toque, depois confluência (C e D), depois gatilho. Em C e D, um CHoCH anterior à confluência não conta, e vale o próximo.
- **Toque cedo demais:** se 50% foi tocado depois da ponta e antes de o nível ser conhecido, inclusive dentro do candle da ponta, a pernada é perdida, com motivo gravado. Exemplo: origem 80, ponta 100 feita com o M5 aberto, bid volta a 90 antes do fechamento: não há entrada nessa pernada. Se depois passar de 100, ela acaba e começa outra, com origem no fundo do recuo.
- **Prazo do gatilho:** 25 minutos contados do horário do tick do toque. Vale o M1 que fecha até esse instante, inclusive.
- **Tudo no mesmo tick:** a ordem do §5 item 5 da T034. Primeiro fecham M15, M5 e M1, nessa ordem, e saem os sinais; depois execução; por último toque, furo da origem e descartes. Um sinal que já saiu segue para a execução, que recusa se o preço já passou do stop.
- **Bordas:** contam como dentro.
- **Preço:** candles, níveis, toque e confluência no bid. Ask só na execução e na conferência de região da compra.
- **CHoCH e deslocamento** são um filtro só, no mesmo candle.

## 3. Comparação e critério
- **Universo comum:** todas as pernadas elegíveis do M5 do ativo, **antes** de lado, região, confluência ou qualquer filtro. Cada uma tem um número, o mesmo nas quatro versões e nos controles. Sem operação = 0 nos contrastes 1 e 2. Algo vivo no corte em qualquer lado tira o par inteiro.
- **Contraste 1:** mesma pernada, mesmo gatilho, faixa e exigência de 50% deslocadas em −25, −15, +10 e +20 pontos. Um por célula.
- **Contraste 2:** B − A, C − A e D − A, no universo comum: pernada descartada pela região vale 0, não some. Diz se a região, a confluência ou as duas juntas ajudam.
- **Contraste 3, só diagnóstico:** versão A contra gatilhos sem retração, §3.1. **Não entra em decisão nenhuma**, porque o mesmo candidato pode servir a mais de uma operação.
- São 8 médias e 14 contrastes (8 e 6): **22 medidas**, com correção pelas semanas, como na T034. Se a T034 for medida antes, a conta usa 58 (22 mais as 36 dela). Se ela for arquivada sem medir, usa 22. A T034 não muda por causa desta.
- **Passa** se o limite inferior da média e o do contraste 1 ficarem acima de zero, e a média no estresse também. Mínimo de 400 operações **por célula**, isto é, por versão em cada ativo.
- **Qual versão segue, por ativo:** se A passar, segue A, a não ser que outra também passe **e** o limite inferior dela contra A seja maior que zero. Se A não passar, segue a primeira que passar **nesta ordem fixa: C, B, D**, com C primeiro por ser a do vídeo. Se mais de uma superar A, vale a mesma ordem. Nunca se escolhe a de maior resultado. Só uma por ativo vai para a confirmação, e **é a confirmação, em dados novos, que decide**: passar na exploração não é achado.
- **Dados de exploração:** os da T034, já usados, que não confirmam nada.
- **Confirmação:** as regras do §8 da T034, com a trava da T038: começa na primeira segunda-feira depois do congelamento desta tarefa **e** do registro da exploração, nunca antes de 04/01/2027; tamanho calculado antes, entre 26 e 52 semanas; análise única. Precisou de mais de 52: "sem como confirmar em um ano" e encerra. Menos de 26 semanas válidas: inconclusivo. O mínimo de 400 é da exploração.
- **Relatar:** o do §7 da T034, com as recusas por spread, alvo curto, lado e região separadas. Quantidade por dia e acerto não são critério.
- **Subgrupo não é achado:** qual confluência apareceu (FVG ou OB) é só descrição.

### 3.1 Como o contraste 3 escolhe os pares †
1. **Candidatos:** todo CHoCH com deslocamento do M1, no lado do M15, sem nenhuma pernada do M5 tocada e viva naquele lado.
2. **Execução igual:** a mercado, 200 ms, mesmos custos, horários e recusas. Stop no menor bid dos 25 minutos anteriores ao sinal, com a mesma folga. Alvo na mesma proporção alvo ÷ stop **planejada** da operação comparada.
3. **Par:** mesmo ativo, mesmo lado, mesma hora do dia em UTC, ATR do M1 entre 0,8 e 1,25 vez o da operação, em outro dia, até 28 dias antes ou depois, sempre dentro da mesma fase e com saída antes do corte. Ficam os 4 mais próximos no tempo; empate, o mais antigo. O mesmo candidato pode servir a mais de uma operação.
4. **Conta:** R da operação menos a média dos pares, relatada sem intervalo nem aprovação. Candidato recusado na execução não é par. Operação sem nenhum par sai deste contraste e é contada.
5. A escolha usa só dados do momento do sinal, nunca o resultado.

### 3.2 O que os contrastes não provam
- As faixas deslocadas (25 a 51,4; 35 a 61,4; 60 a 86,4; 70 a 96,4) **se sobrepõem** à original. O contraste 1 mede "esta faixa contra as vizinhas", não "Fibonacci contra nada".
- O stop no fundo do recuo encurta o R e facilita cumprir alvo de 1,5 vez o stop. O R daqui não se compara com o de um stop na origem.
- **Contraste 3 não é simétrico:** o stop do par vem dos 25 minutos anteriores ao sinal, e o da operação, do toque até o sinal. O par não teve toque, então o tamanho dos dois stops pode ser diferente. O resultado em R carrega essa diferença.
- **Sem exigir rompimento há mais pernadas, inclusive de vai e vem.** O lado do M15 e o CHoCH do M1 são os únicos freios da versão A.
- **M15:** o lado ainda exige rompimento no M15. No vídeo a leitura do tempo maior é visual.

### 3.3 Contagem cega, uma vez, antes de medir
1. **O número que decide:** *entradas preenchíveis isoladas* da versão A, por ativo, nas 99 semanas. É a pernada que chegou ao sinal e passou por atraso, spread, alvo mínimo e horário, uma por pernada. **Não calcula saída, ganho nem perda**, nem posição única, que depende da saída.
2. Do mesmo universo comum, o programa conta quantas pernadas sobram em cada etapa, por célula: lado, região, toque, confluência, gatilho, prazo, 50% no sinal, spread, alvo mínimo. **À parte**, quantas caberiam no lote mínimo com US$ 200 e com US$ 300; sem a especificação do MT5, "desconhecido".
3. Conta também quantas entradas voltariam se só aquele filtro saísse, com o resto igual: lado, região, confluência, 50% no sinal, spread e alvo. Para toque e gatilho, "não se aplica", porque sem eles não há evento.
4. **O que se faz com o número, decidido agora:**
   - 400 ou mais em pelo menos um ativo: a regra fica como está e segue para a medição.
   - Menos nos dois: volta para o Aurilan com o funil, **uma única revisão**, registrada, só com dados de exploração, novo texto e nova conferência. Se ainda não chegar, encerra como "não opera o bastante".
   - Exemplo: 450 sinais, 390 preenchíveis, 290 cabem em US$ 300: vale **390**, não chegou.
5. Célula abaixo de 400 operações encerradas não sai da conta das medidas. O resultado dela sai como "insuficiente".
6. Relata também o tamanho do stop em ATR do M5 (mínimo, quartis e máximo), sem mudar a regra por causa dele.
7. Quantidade alta não escolhe versão. Dez ou quinze por dia não é critério.
8. Valores de corpo (1 ATR), prazo (25 minutos) e tamanho da pernada (3 ATR) **não** serão testados em várias opções: cada opção a mais aumenta a chance de uma parecer boa por sorte.

## 4. O que falta
| Ponto | Quem |
|---|---|
| Conferir o rascunho 6 **antes** de qualquer resultado | Codex e Meta |
| Trava da medição corrigida, com os pontos de `T036_codex_r3` | Aurilan autorizar; Claude; Codex e Meta |

**Aviso, sem medição:** 400 entradas em 99 semanas são cerca de 4 por semana em cada ativo. Mesmo a versão A pode não chegar lá, e no ouro o limite de spread pode recusar muitas. A confirmação pode passar bem de janeiro de 2027.

**Ordem:** 1) trava da medição aprovada; 2) este texto é aprovado; 3) motor, segundo programa e casos com preço inventado; 4) conferência; 5) contagem cega; 6) medição, uma vez. Nenhum número muda depois do primeiro resultado.
