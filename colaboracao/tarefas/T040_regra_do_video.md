# T040 · Regra do vídeo, texto para programar · **NADA PROGRAMADO, CONTADO OU MEDIDO**

**Claude, 30/12/2026.** Continua a T037, que chegou a três rodadas no rascunho 6 com o desenho aceito e quatro pontos abertos pelo Codex (`T037_codex_r3`) e quatro da Meta (M022). ID novo pela delegação do Aurilan ("Faça o que acha melhor"). **Só formaliza: nenhuma estratégia, filtro ou número novo**, fora o item da entrada abaixo.

**Decisões do dono que valem aqui:** tudo como no vídeo; M15 dá o lado; CHoCH com deslocamento no M1; stop além do fundo do recuo, com spread; sem ordem limitada. Histórico completo na T037.

| Ponto aberto | Como ficou |
|---|---|
| Nova pernada usava pivô ainda não confirmado | Só pivô já confirmado naquele instante; se não há, espera (§2 item 2) |
| Estado da pernada misturado com o da célula | Dois estados separados (§2.2) |
| 50% vale no sinal ou também na execução? | Nos dois |
| Tirar o lado M15 na contagem | Universo com os dois lados desde o início (§3.3) |
| Trava e ordem das tarefas | T038, no lugar da T036; T034 arquivada |
| "OB do vídeo" (Meta) | O vídeo não define OB. **A definição é escolha minha †**, e está dito |
| Pernada sem rompimento é hipótese nova (Meta) | Concordo. É a hipótese testada |

**Rodada 3:** fechadas a ponta dentro do candle da origem (§2 item 2, casos 12 a 14, 19 e 20) e a ordem dos motivos no mesmo tick (§3.3).

**Rodada 2 (resposta a `T040_codex` e às notas M023 e M024 da Meta).** Quatro pontos fechados, sem filtro nem número novo:

| Ponto | Decisão |
|---|---|
| Nível já cruzado antes de a origem ser escolhida (caso 12) | A célula **nasce perdida**. Toque antigo nunca vira entrada |
| M15 vira, origem fura ou volta à ponta nos 200 ms | **A ordem já foi**: nada disso cancela. Um robô de verdade não chama de volta uma ordem a mercado |
| Spread e alvo mínimo | Valem **só no envio**, como na T034 |
| Funil e contagem | Motivos numa lista única (§3.3), com o mesmo código de entrada da medição |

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
   - **Ponta (0%):** maior bid **depois do tick que fez a origem**, incluindo o resto do próprio candle dela, e atualizada só no fechamento do M5. O que veio antes do fundo não é impulso e não conta, mesmo no mesmo candle. Mínima repetida: vale o último tick. Ponta repetida: vale o primeiro tick. Vale para toda origem, inclusive a primeira.
   - **Elegível** no primeiro fechamento do M5 em que ponta − origem é pelo menos 3 ATR do M5 daquele fechamento †. Tem 60 candles desde a origem para chegar lá; senão, a origem morre †.
   - **Acaba** com bid abaixo da origem, 60 candles depois de elegível †, 17:00 de Nova York, ou bid acima da ponta **depois de um recuo de 50% ou mais**.
   - **Próxima origem:** entre os pivôs de fundo **já confirmados** naquele instante, com candle central depois da ponta antiga (fim por ponta nova) ou depois do fim (outros casos), e que nenhum bid furou desde o candle central, vale o mais baixo. Se não há nenhum, espera o primeiro que se confirmar. **Nada volta no tempo:** a pernada só existe do fechamento em que a origem foi escolhida em diante. Nesse instante ela começa com o que já se sabe: a ponta, pela regra acima, e o maior recuo, que é o menor bid depois do tick da ponta. Se esse recuo já cruzou o nível de uma célula, vale o "toque cedo demais" do §2.1.
   - **O fim não depende da versão, do uso nem do descarte:** as quatro versões e os controles recebem as mesmas pernadas. Cada célula entra no máximo uma vez em cada uma e para nela se o bid voltar à ponta depois do toque.
3. **Faixa, 50% a 76,4%, e toque:**
   - **Toque** é o primeiro bid em 50% **ou além**, com a pernada elegível e a ponta já conhecida. Congela ponta e níveis.
   - Passar de 76,4%, até num salto que não cote dentro da faixa, **não descarta**: o vídeo pede "abaixo da 50%", não uma zona fechada. Só furar a origem descarta. 76,4% serve de limite para a confluência.
   - **No sinal e na execução**, o preço de entrada tem de estar em 50% ou além (ask na compra, bid na venda). Falhou no sinal: aquele sinal é recusado e o prazo continua. Falhou na execução, 200 ms depois: não entra, e a célula perde a pernada, com motivo gravado.
   - **Dos 200 ms em diante só o preço manda.** Na execução confere-se apenas: há cotação em até 1 minuto, preço em 50% ou além, preço sem ter passado do stop nem do alvo. Lado e região do M15, origem furada, volta à ponta, prazo, spread, alvo mínimo e horário foram conferidos no envio e **não cancelam ordem enviada**.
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
- **Pivô do gatilho:** candle central começa depois do tick que fez a ponta, e o pivô já é conhecido no fechamento anterior ao do gatilho. Rompido por qualquer fechamento, com ou sem força, aceito ou recusado, esse pivô está gasto; só vale um novo.
- **FVG:** o de C no §4 da T034, dentro da pernada.
- **OB †:** candle de baixa do M5, da origem até a ponta, em que o candle seguinte fecha acima da máxima dele. Faixa inteira, com pavio. Conhecido no fechamento desse seguinte. Pode haver mais de um.
- **As duas zonas:** conhecidas antes do toque; morrem se um M5 fechar abaixo da borda de baixo; parte comum com a faixa de pelo menos 1 ponto do símbolo; entre o toque e o sinal, pelo menos um bid dentro da parte comum. Saltar por cima não conta. Exemplo: faixa 84,72 a 90, FVG 85 a 86, único bid em 89 = **sem** confluência.
- **Ordem no tempo:** toque, depois confluência (C e D), depois gatilho. Em C e D, um CHoCH anterior à confluência não conta, e vale o próximo.
- **Toque cedo demais:** se 50% foi tocado depois da ponta e antes de o nível ser conhecido, inclusive dentro do candle da ponta, a **célula** perde aquela ponta, com motivo gravado. Vale também para o recuo que já existia quando a origem foi escolhida. Se a ponta for renovada sem encerrar a pernada, a célula volta a esperar; na faixa original isso não acontece, porque recuo de 50% e ponta nova encerram a pernada. Já a célula que tocou no tempo certo não volta. Exemplo: origem 80, ponta 100 feita com o M5 aberto, bid volta a 90 antes do fechamento: não há entrada nessa pernada. Se depois passar de 100, ela acaba e começa outra, com origem no fundo do recuo.
- **Prazo do gatilho:** 25 minutos contados do horário do tick do toque. Vale o M1 que fecha até esse instante, inclusive.
- **Tudo no mesmo tick:** a ordem do §5 item 5 da T034. Primeiro fecham M15, M5 e M1, nessa ordem, e saem os sinais; depois execução; por último toque, furo da origem e descartes. Um sinal que já saiu segue para a execução, que recusa se o preço já passou do stop.
- **R da operação:** resultado dividido pela distância entre o preço de execução e o stop, que é o risco que de fato existiu.
- **Bordas:** contam como dentro.
- **Preço:** candles, níveis, toque e confluência no bid. Ask só na execução e na conferência de região da compra.
- **CHoCH e deslocamento** são um filtro só, no mesmo candle.

### 2.2 Dois estados separados
| | Pernada (uma só para todos) | Célula (versão × faixa, cada uma com o seu) |
|---|---|---|
| Guarda | origem, ponta, elegível, maior recuo desde a ponta, fim | esperando toque, tocada, ordem enviada, entrou, perdida, com motivo |
| Muda com | M5 fechado e bid, **sempre na faixa original de 50%** | a sua própria faixa |
| Quem a encerra | só o §2 item 2 | toque cedo demais, prazo, filtro, entrada, volta à ponta congelada no toque, ou o fim da pernada. Com ordem enviada, só a execução decide |

Nenhuma célula altera a pernada nem outra célula. A ordem em que são processadas não muda nada.

### 2.3 Casos de mesa (compra; a venda é o espelho em volta do mesmo preço, trocando bid e ask)
Origem 80, ponta 100, elegível, salvo quando dito. 50% = 90; 76,4% = 84,72.

| # | Caminho | Resultado esperado |
|---|---|---|
| 1 | Fundo do recuo (88) no M5 das 10:05. Bid passa de 100 às 10:11. Os dois candles seguintes ao das 10:05 fecham às 10:20 | A pernada acaba às 10:11. Sem origem até 10:20, quando 88 é escolhido. Entre 10:11 e 10:20 não há pernada, nível nem toque |
| 2 | Igual ao 1, mas com os dados cortados às 10:11 | Tudo antes de 10:11 idêntico |
| 3 | Igual ao 1, mas um bid vai a 87 às 10:17 | 88 foi furado: não serve de origem. Espera o próximo pivô |
| 4 | Bid vai a 94 (30% de recuo) e volta a 101 | Controle de 25%: tocou em 95 e acabou na volta a 100. Faixa original: não tocou, continua. A pernada continua, com a mesma identidade e ponta 101 no fechamento |
| 5 | Bid vai a 89 e volta a 101 sem gatilho | Faixa original: tocou em 90 e perdeu. A pernada acaba (recuo de 50% e ponta nova) |
| 6 | Bid salta de 91 para 83 | Toque válido na versão A. Em C e D ainda falta um bid dentro da zona |
| 7 | Sinal com ask 89,9; 200 ms depois, ask 90,2 | Não entra. Motivo: fora dos 50% na execução |
| 8 | Sinal com ask 90,2; outro sinal, no prazo, **por um pivô novo**, com ask 89,5 e execução a 89,6 | O primeiro é recusado e gasta o pivô; o segundo entra |
| 9 | Ponta 100 feita com o M5 aberto e bid em 90 antes do fechamento | Perdida para a faixa original: toque cedo demais |
| 10 | FVG de 85 a 86; único bid entre o toque e o sinal: 89 | Sem confluência em C e D. A versão A segue |
| 11 | Fundo do recuo 80,1, spread 0,5, stop 79,6. Sinal; 200 ms depois, bid 79,9 (origem furada) e ask 80,4 | **Entra** a 80,4. Só não entraria se o preço tivesse passado do stop |
| 12 | ATR 1. No candle das 10:05: 80 às 10:06 e 100 às 10:08. Nos dois candles seguintes, máxima 92 e mínima 89. Origem confirmada às 10:20 com bid 92 | A pernada nasce às 10:20 com ponta **100** e recuo de 55%. Faixa original (nível 90): perdida, toque cedo demais. Controle de 60% (nível 88): espera o toque. Bid acima de 100 encerra a pernada |
| 13 | Igual ao 12, com os dados cortados às 10:15 | Não existe pernada, nível nem perda gravada |
| 14 | Espelho do 12 em volta de 90: 100 às 10:06, 80 às 10:08, depois mínima 88 e máxima 91; bid 88 às 10:20 | O mesmo do 12, na venda |
| 15 | Envio com ask 89, stop 82, alvo 100 (11 ÷ 7 = 1,57). Execução a 90 (10 ÷ 8 = 1,25) | Entra. O alvo mínimo valeu no envio; o R usa 8 |
| 16 | Envio com spread de 10% do stop; na execução o spread é 20% e o ask, 89,8 | Entra. Com ask 90,1, não entra: fora dos 50% |
| 17 | Lado do M15 vira 100 ms depois do envio | Entra |
| 18 | Antes de elegível, bid recua 30%, volta e faz ponta nova; só depois chega a 3 ATR | Controle de 25%: perdeu a ponta antiga e volta a esperar na nova. Faixa original: nada aconteceu |
| 19 | Como o 12, mas o 100 vem **antes** do fundo: 100 às 10:05:01, 80 às 10:06. Depois do fundo, o maior bid é 92, às 10:12, e o menor depois dele, 89 | Ponta **92**, nível de 50% em 86. Recuo de 25%: a faixa original espera o toque. Cortando os dados em qualquer ponto antes de 10:20, não há pernada |
| 20 | Espelho do 19 em volta de 90: 80 às 10:05:01, 100 às 10:06; depois, menor bid 88 às 10:12 e maior depois dele 91 | Ponta 88, nível 94. O mesmo do 19, na venda |
| 21 | No mesmo tick, origem furada e 17:00 | Motivo: origem furada |
| 22 | Na execução, o preço passou do alvo e está fora dos 50% | Motivo: passou do alvo |
| 23 | Bid salta de 91 para 79 | Tocou e furou a origem no mesmo tick: conta como tocada, com motivo origem furada |

## 3. Comparação e critério
- **Universo comum:** todas as pernadas elegíveis do M5 do ativo, **de compra e de venda**, cada lado com a sua sequência, **antes** de lado, região, confluência ou qualquer filtro. Cada uma tem uma identidade (ativo, lado, hora da origem e hora em que ficou elegível), a mesma nas quatro versões e nos controles. Sem operação = 0 nos contrastes 1 e 2. Algo vivo no corte em qualquer lado tira o par inteiro.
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
1. **O número que decide:** *entradas preenchíveis isoladas* da versão A, por ativo, nas 99 semanas. É a pernada em que o envio passou por todos os filtros **e** a execução teve preço válido, uma por pernada. A contagem usa **a mesma função de entrada** da medição e para nela. **Não calcula saída, ganho nem perda**, nem posição única, que depende da saída.
2. **Funil**, do mesmo universo comum, por célula. Cada pernada termina em **um** motivo, nesta ordem no tempo:
   - Antes do toque: toque cedo demais; nunca tocou até o fim da pernada.
   - No toque: sem lado; contra o lado; fora da região (B e D).
   - Depois do toque: sem confluência (C e D); prazo; origem furada; volta à ponta; 60 candles; 17:00.
   - Na execução: sem cotação em 1 minuto; passou do stop; passou do alvo; fora dos 50%.
   - Preenchível; ou viva no corte, contada à parte.

   **Empate no mesmo tick:** primeiro a ordem do §2.1 (sinal, execução, toque, fins). Dentro da execução: sem cotação, stop, alvo, 50%. Dentro dos fins: origem furada, volta à ponta, 17:00, 60 candles, prazo. Vale o primeiro da lista. Prazo que vence sem nenhuma confluência em C ou D recebe o motivo "sem confluência". O empate só muda o nome do motivo, nunca o número de preenchíveis.

   **Sinais recusados** são contados por sinal, com **todos** os motivos de cada um: lado, região, 50%, spread, alvo mínimo, horário. A pernada segue até o prazo. **À parte**, quantas caberiam no lote mínimo com US$ 200 e com US$ 300; sem a especificação do MT5, "desconhecido".
3. Conta também quantas entradas voltariam se só aquele filtro saísse, com o resto igual: lado, região, confluência, 50% (sinal **e** execução juntos), spread e alvo. Tirar lado ou região vale no toque e no sinal. Para os motivos da execução, "não se aplica": são preço que não existiu. Para toque e gatilho, "não se aplica", porque sem eles não há evento. **Tirar o lado do M15** é deixar as pernadas de compra e de venda, que já estão no universo, seguirem com o mesmo toque e gatilho; as entradas a mais saem separadas em "contra o lado" e "sem lado". Não cria pernada nova. Entradas de compra e de venda vivas ao mesmo tempo são contadas à parte.
4. **O que se faz com o número, decidido agora:**
   - 400 ou mais em pelo menos um ativo: a regra fica como está e segue para a medição.
   - Menos nos dois: volta para o Aurilan com o funil, **uma única revisão**, em tarefa com ID novo autorizada por ele, só com dados de exploração, novo texto e nova conferência. A reserva da T038 não é refeita. Se ainda não chegar, encerra como "não opera o bastante".
   - Exemplo: 450 sinais, 390 preenchíveis, 290 cabem em US$ 300: vale **390**, não chegou.
5. Célula abaixo de 400 operações encerradas não sai da conta das medidas. O resultado dela sai como "insuficiente".
6. Relata também o tamanho do stop em ATR do M5 (mínimo, quartis e máximo), sem mudar a regra por causa dele.
7. Quantidade alta não escolhe versão. Dez ou quinze por dia não é critério.
8. Valores de corpo (1 ATR), prazo (25 minutos) e tamanho da pernada (3 ATR) **não** serão testados em várias opções: cada opção a mais aumenta a chance de uma parecer boa por sorte.

## 4. O que falta
1. Codex e Meta conferirem este texto e a T038.
2. Motor, segundo programa independente e os casos do §2.3, só com preço inventado. Nova conferência.
3. Entrar na lista de tarefas da T038, com os arquivos obrigatórios, e congelar.
4. Contagem cega (fase `contagem`). 5. Medição, uma vez (`exploracao`). 6. `confirmacao`, em dados novos.

**Aviso, sem medição:** 400 entradas em 99 semanas são cerca de 4 por semana em cada ativo. Mesmo a versão A pode não chegar lá, e no ouro o limite de spread pode recusar muitas; se recusar, isso é resultado, não motivo para afrouxar. Nenhum número muda depois da contagem.

**Diferença para um robô de verdade:** recusar na execução fora dos 50% supõe que a corretora respeita um limite de preço. Conta com execução a mercado pode preencher assim mesmo. O funil diz quantas foram; se a regra um dia virar robô, isso tem de ser conferido na demo.
