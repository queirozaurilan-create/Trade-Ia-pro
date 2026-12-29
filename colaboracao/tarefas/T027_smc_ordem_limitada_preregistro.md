# T027 · SMC com ordem limitada na zona · pré-registro (antiga P2-1)

**Situação: RASCUNHO, 3ª e última redação. Nada foi medido nem programado.** Commit do robô: `752404c` (V1.49; as entradas não mudam na V1.50). Um teste, sem variantes. Responde à M006, à M008 e ao parecer T027 do Codex.

**Congela quando** o Codex disser que não há objeção alta. Se ainda houver, vai para decisão de Aurilan, pelo limite de 3 rodadas. **Só mede depois** de a régua de ordem limitada passar.

## Regra (compra; venda é o espelho)
Só velas fechadas. ATR = Wilder 14 do **mesmo tempo gráfico** citado; sem citar tempo, é o do M5. Lido na vela do sinal.

**Sinal (S)** = fechamento da última vela necessária: a do CHoCH ou a 3ª do FVG, a que vier depois. Tudo na regra precisa existir até S. A ordem sai no primeiro minuto depois de S; nada preenche antes.

| Item | Definição |
|---|---|
| Topo e fundo externos | 5 velas de cada lado; existem só depois da 5ª. Empate vale à direita, não à esquerda |
| Contexto H1 | Último rompimento externo no H1, por fechamento além do nível em mais de 0,10 ATR do H1, foi de alta e aconteceu há no máximo 120 velas H1 |
| Varredura | Vela M5 com mínima abaixo de um fundo externo do M15 ainda não rompido e fechamento acima dele. Contam os 20 fundos mais recentes, de até 480 velas M15. Se varrer vários, vale o mais baixo. Distância livre: vela gigante deixa o stop longe e morre no alvo mínimo; contar quantos sinais morrem assim. Fundo rompido = fechamento M15 abaixo dele |
| CHoCH com deslocamento | Em até 12 velas M5 depois da varredura: fechamento acima do último topo **interno** do M5 (2 velas de cada lado, já confirmado **no fechamento da vela da varredura**; topo formado depois não conta), por mais de 0,10 ATR, com corpo maior que 1,2 ATR |
| FVG | Três velas; a do meio está entre a varredura e o CHoCH, inclusive. Mínima da 3ª menos máxima da 1ª de pelo menos 0,20 ATR. Havendo vários, o mais recente. Sem FVG até a vela seguinte ao CHoCH: descarta |
| Entrada | Ordem limitada na borda de cima do FVG (a mais próxima do preço), enviada no minuto seguinte a S. Ask já no limite ou abaixo: descarta |
| Preenchimento | Só se o **ask** passar do limite em pelo menos 10% do spread **daquele instante**, e no mínimo 1 tick. Preenche no limite, sem melhora, mesmo em salto de preço |
| Validade | 12 velas M5. Cancela antes se o **bid** chegar ao alvo, ou se uma vela M5 fechar além do stop |
| Stop | Mínima da varredura menos 0,10 ATR. Sai pelo bid, com deslize; se o preço saltar o stop, sai no primeiro bid disponível |
| Mesmo minuto | Preencheu e tocou o stop no mesmo minuto: perda cheia. Alvo e stop no mesmo minuto: perda. Preencheu e tocou o alvo no mesmo minuto: não conta o alvo; segue aberta |
| Alvo | Topo externo do M15 mais próximo acima do limite, confirmado até S e sem fechamento M15 acima dele, de até 480 velas M15. Se der menos de 1,5R, **descarta**, não estica |
| Custo | Descarta se, em S, spread mais comissão mais deslize de 0,01% do preço passar de 20% do stop |
| Tempo da ordem | Ativa do primeiro tick depois de S até S + 60 minutos, exclusive. Eventos seguem a ordem dos ticks. No mesmo tick: cancelamento antes de preenchimento, stop antes de alvo |
| Sem tick | Minuto sem tick não cancela nem preenche. Hora de fechar sem tick: fecha no primeiro tick seguinte, com o preço dele |
| Alvo antes da entrada | Bid tocou o alvo em tick anterior ao que preencheria, mesmo no mesmo minuto: ordem cancelada |
| Preço além do stop | Se no envio o bid já estiver no stop ou além, descarta. Se saltar limite e stop juntos: preenche no limite e sai no primeiro bid, perda cheia ou maior |
| Arredondamento | Preços ao tick do ativo, sempre contra nós: limite de compra para baixo, stop para baixo, alvo para cima. Lote para baixo. Se o risco depois de arredondar passar de 1%, recusa |
| Conta do custo | Preenche pelo ask e sai pelo bid: o spread já está no preço e **não** se soma de novo. Comissão e deslize entram à parte. O filtro de 20% usa o spread de S; se ele abrir depois, a ordem continua e o custo maior aparece no resultado |
| Gestão | Nenhuma: stop, alvo ou fim do dia |
| Fim do dia | Sem ordem nova a partir das 20h00 UTC; cancela e fecha tudo às 20h55 UTC. Não dorme comprado |
| Horário | Sem filtro de sessão |
| Limites | Um fundo vira "usado" quando a ordem é **enviada**. Sinal descartado antes do envio não gasta o fundo. Uma ordem pendente **ou** posição **na conta inteira**. Sinal novo durante isso é ignorado e contado |

M1 não entra como refino: a ordem limitada já faz esse papel. H4 e D1 só no painel. Order Block e Fibonacci **não** fazem parte desta regra.

## Banca e ativos
- **Primário:** BTC e ETH na mesma conta de **US$ 300**, risco de **1%** (autorizado por Aurilan nesta sessão para simulação e demo), lote mínimo real e saldo que anda com o resultado. O que não couber é recusado e contado; nunca se aumenta o risco. BTC e ETH dividem o mesmo 1%: nunca há duas posições. Sinais no mesmo minuto: vale o de menor custo em relação ao stop; empate, BTC. Travas normais do robô ligadas, com dias parados relatados.
- **Secundário:** US$ 200; e o sinal puro, sem limite de lote.
- **Ouro fora do critério, decidido antes:** entre junho e novembro de 2026, um stop de 2 ATR no M5 coube em 1% de US$ 300 em 0% das velas (arredondado). Só diagnóstico.

## Régua de ordem limitada, antes de medir
O mesmo motor da regra roda em preço artificial, com as mesmas distâncias, validade e saídas e **sem custo**:

- **Preço nulo:** soma de passos sorteados sem tendência; o próximo passo não depende do passado. Volatilidade por minuto igual à de BTC em 2023–26.
- **Sinais plantados** em horários sorteados antes de gerar o preço, com distância de limite, stop e alvo sorteadas entre as faixas da regra.
- **40 séries**, sementes 5 a 44, e duas densidades: `dens=5` e `dens=10`, 960 passos. A unidade estatística é a **série**, não a operação.
- **Controle negativo:** o intervalo de 95% da média das séries precisa caber **inteiro** entre −0,02R e +0,02R, nas duas densidades. Não basta conter o zero.
- **Controle positivo:** a mesma régua com vantagem de 0,10R plantada de propósito precisa achar 0,10R dentro do intervalo de 95%.
- Falhou qualquer um: o teste **não roda** e a régua não é ajustada para passar.
- Passou: o limite superior do intervalo, quando positivo, é descontado de todas as médias. Limite negativo não soma nada.

A régua antiga, de ordem a mercado, continua reprovada e não serve de apoio aqui.

## Critério
R = resultado **líquido** (spread, comissão, deslize e custo noturno) dividido pela perda planejada até o stop, já com custo. Médias e limites abaixo são **depois** do desconto da régua.

Períodos 2018–22 e 2023–nov/26, custos da época, sorteio por semanas com BTC e ETH juntos.

- **Passa** se, nos **dois** períodos: média de pelo menos 0,05R; limite inferior de 95% acima de zero; BTC e ETH positivos **em cada período**; e acima de 95% dos sorteios.
- **Conta parada:** se as travas deixarem a conta sem poder entrar em mais de 20% dos dias de um período, o máximo possível é "inconclusiva", mesmo passando no resto.
- **Reprovada** se, em qualquer período, o limite superior de 95% ficar abaixo de 0,05R.
- **Inconclusiva** no resto. Inconclusiva não vai para uso.
- **Sorteio:** 500 repetições, sementes 1 a 500. Troca **todos os sinais elegíveis** da semana, inclusive os que não preencheram ou foram recusados, e não só as operações feitas. Em blocos de 8 semanas seguidas, as semanas são embaralhadas **sem repetição**: cada semana recebe exatamente uma, nunca a própria, então não há dois sinais disputando o mesmo calendário. Bloco final com menos de 2 semanas não entra. Mantém dia da semana, hora, direção e ativo; distâncias em ATR **já conhecido no instante do sinal** no destino. Fila, travas, lote, preenchimento e custo são refeitos do zero.
- **Intervalo de 95%:** sorteio com reposição de semanas inteiras, 10.000 vezes, semente 1.
- **Potência, com desvio suposto de 1,2R:** para enxergar 0,05R com 80% de chance são precisas cerca de 4.500 operações por período; 0,10R, cerca de 1.100. **É provável que dê inconclusivo.**
- **Ordem das decisões:** primeiro "reprovada"; depois "inconclusiva por conta parada"; só então "passa".
- **Dia parado** é dia com trava ativa. Dia sem sinal é contado à parte e não pesa contra.
- Relatar também: curva da conta, dias parados, sinais ignorados por já haver ordem, ordens sem preenchimento e o que teriam dado, operações por dia corrido, custo 1,5 vez maior e maior queda.
- Passar só libera a **demo**. Esses dados já foram muito usados; confirmação exige dado a partir de 30/12/2026.

## Prova de implementação
Casos obrigatórios sem preenchimento: toque antes da 3ª vela do FVG fechar, toque exato no limite, cruzamento depois da validade e cruzamento antes de S. Também: preenchimento e stop no mesmo minuto, salto atravessando o limite, salto atravessando o stop, último tick válido, sinal simultâneo de BTC e ETH, alvo antes da entrada, spread que abre entre S e a entrada, falta de tick às 20h55 e lote arredondado perto de 1%. Caso de controle: cruzamento válido preenche.

Duas versões independentes da leitura (motor do robô e Python) com os mesmos eventos, corte do futuro sem mudança e espelho compra/venda, **antes** de olhar qualquer resultado.

## Pergunta ao Codex
Algum item ainda permite duas leituras? O critério é justo? Se não houver objeção, congela neste texto.
