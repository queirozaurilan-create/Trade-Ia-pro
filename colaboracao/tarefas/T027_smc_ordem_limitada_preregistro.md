# T027 · SMC com ordem limitada na zona · pré-registro (antiga P2-1)

**Situação: CONGELADA em 29/12/2026, antes de qualquer medição.** Aurilan autorizou resolver as pendências e seguir sem nova confirmação. Este texto fecha os dois pontos altos do Codex (`T027_codex_r2.md`). O Codex revisa **depois**, com o código e os resultados na mão. Um teste, sem variantes; as variantes estão na T028.

**O que mudou para congelar**
1. **Saída no mesmo minuto:** os dados são velas de 1 minuto; dentro do minuto a ordem não se enxerga. Vale **só** a regra pessimista por minuto da tabela. Caiu a frase que falava em ordem dos ticks. O resultado é um limite conservador, não uma réplica do MT5.
2. **Controle positivo:** algoritmo e valor esperado escritos abaixo.
3. **Uma mudança de ordem:** a leitura dentro do robô só é escrita se a regra passar aqui. Escrever antes seria código para uma regra talvez reprovada. A prova de igualdade entre as duas leituras continua obrigatória antes de ir para o robô.

Motor: `SMC_SmartGrid/pesquisa/87_smc_motor.py`. Provas: `88_smc_provas.py`, 30 de 30.

## Regra (compra; venda é o espelho)
Só velas fechadas. ATR = Wilder 14 do **mesmo tempo gráfico** citado; sem citar tempo, é o do M5. Lido na vela do sinal.

**Sinal (S)** = fechamento da última vela necessária: a do CHoCH ou a 3ª do FVG, a que vier depois. Tudo na regra precisa existir até S. A ordem sai no primeiro minuto depois de S; nada preenche antes.

| Item | Definição |
|---|---|
| Topo e fundo externos | 5 velas de cada lado; existem só depois da 5ª. Empate vale à direita, não à esquerda |
| Contexto H1 | Último rompimento externo no H1, por fechamento além do nível em mais de 0,10 ATR do H1, foi de alta e aconteceu há no máximo 120 velas H1 |
| Varredura | Vela M5 com mínima abaixo de um fundo externo do M15 ainda não rompido e fechamento acima dele. Contam os 20 fundos mais recentes, de até 480 velas M15. Se varrer vários, vale o mais baixo. Distância livre: vela gigante deixa o stop longe e morre no alvo mínimo; contar quantos sinais morrem assim. Fundo rompido = fechamento M15 abaixo dele |
| CHoCH com deslocamento | Em até 12 velas M5 depois da varredura: fechamento acima do último topo **interno** do M5 (2 velas de cada lado, já confirmado **no fechamento da vela da varredura**; topo formado depois não conta), por mais de 0,10 ATR, com corpo maior que 1,2 ATR. O primeiro fechamento além do topo decide: corpo pequeno descarta. Se antes disso o preço fizer mínima abaixo da varredura, descarta; o topo precisa estar acima do fechamento da varredura |
| FVG | Três velas; a do meio está entre a varredura e o CHoCH, inclusive. Mínima da 3ª menos máxima da 1ª de pelo menos 0,20 ATR. Havendo vários, o mais recente. Sem FVG até a vela seguinte ao CHoCH: descarta. Se já houver FVG no fechamento do CHoCH, vale ele e não se espera outro |
| Entrada | Ordem limitada na borda de cima do FVG (a mais próxima do preço), enviada no minuto seguinte a S. Ask já no limite ou abaixo: descarta |
| Preenchimento | Só se o **ask** passar do limite em pelo menos 10% do spread **daquele instante**, e no mínimo 1 tick. Preenche no limite, sem melhora, mesmo em salto de preço |
| Validade | 12 velas M5. Cancela antes se o **bid** chegar ao alvo, ou se uma vela M5 fechar além do stop |
| Stop | Mínima da varredura menos 0,10 ATR. Sai pelo bid, com deslize; se o preço saltar o stop, sai no primeiro bid disponível |
| Mesmo minuto | Preencheu e tocou o stop no mesmo minuto: perda cheia. Alvo e stop no mesmo minuto: perda. Preencheu e tocou o alvo no mesmo minuto: não conta o alvo; segue aberta |
| Alvo | Topo externo do M15 mais próximo acima do limite e do preço em S, confirmado até S e sem fechamento M15 acima dele, de até 480 velas M15. Se der menos de 1,5R, **descarta**, não estica |
| Custo | Descarta se, em S, spread mais comissão mais deslize de 0,01% do preço passar de 20% do stop |
| Tempo da ordem | Ativa nos 60 minutos que começam em S. Vela de 1 minuto é a menor unidade |
| Sem tick | Minuto sem tick não cancela nem preenche. Hora de fechar sem tick: fecha no primeiro tick seguinte, com o preço dele |
| Alvo antes da entrada | Bid tocou o alvo num minuto em que a ordem não preencheu: cancelada. No mesmo minuto do preenchimento: vale como preenchida e o alvo não conta |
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
Código: `SMC_SmartGrid/pesquisa/89_smc_regua.py`. O mesmo executor da regra, **sem custo**.

- **Preço nulo:** soma de passos normais de média zero, em preço (não em log): esperança exata de zero para qualquer entrada e saída. Cada minuto tem K passos de desvio 1/√K. Unidade: desvio de 1 minuto.
- **Sinal, sorteado antes do preço:** compra ou venda com 50%; distância do limite uniforme de 1 a 8; stop uniforme de 3 a 10; alvo uniforme de 1,5R a 4R; validade 60 minutos; até 5.000 minutos, sem fim de dia.
- **40 séries** (sementes 5 a 44) de 4.000 sinais; K = 960 e K = 1.920. Unidade estatística: média da série. Intervalo de 95%: média das 40 ± 2,023 erros.
- **Controle positivo:** depois de preencher, a chance de chegar ao alvo antes do stop é 1/(1+RR). Quando o caminho vai para o stop, com probabilidade w = 0,1/RR ele é refeito, do mesmo ponto, até chegar ao alvo. A chance vira 1,1/(1+RR), e o valor esperado, **exatamente +0,10R**. Nada é somado ao resultado: o executor lê as velas sem saber.
- **Passa** se, nas duas densidades: (a) o intervalo do negativo couber entre **−0,04R e +0,02R**; (b) o intervalo da diferença positivo menos negativo contiver um valor entre 0,08R e 0,12R e tiver largura menor que 0,04R. A margem de baixo é maior porque a regra do minuto é pessimista de propósito; viés para baixo não aprova nada por engano.
- Falhou: o teste **não roda** e a régua não é ajustada.
- Passou: o limite superior do negativo, se positivo, é descontado das médias.

## Critério
R = resultado **líquido** (spread, comissão, deslize e custo noturno) dividido pela perda planejada até o stop, já com custo. Médias e limites abaixo são **depois** do desconto da régua.

Períodos 2018–22 e 2023–nov/26, custos da época, sorteio por semanas com BTC e ETH juntos.

- **Passa** se, nos **dois** períodos: média de pelo menos 0,05R; limite inferior de 95% acima de zero; BTC e ETH positivos **em cada período**; e acima de 95% dos sorteios.
- **Conta parada:** se as travas deixarem a conta sem poder entrar em mais de 20% dos dias de um período, o máximo possível é "inconclusiva", mesmo passando no resto.
- **Reprovada** se, em qualquer período, o limite superior de 95% ficar abaixo de 0,05R.
- **Inconclusiva** no resto. Inconclusiva não vai para uso.
- **Sorteio:** 500 repetições, sementes 1 a 500. Troca **todos os sinais elegíveis** da semana, inclusive os que não preencheram ou foram recusados, e não só as operações feitas. Em blocos de 8 semanas seguidas, as semanas são embaralhadas **sem repetição**: cada semana recebe exatamente uma, nunca a própria, então não há dois sinais disputando o mesmo calendário. Semanas do bloco final com menos de 8 formam bloco menor; se sobrar uma só, fica fora do original e do sorteio. Mantém dia da semana, hora, direção e ativo; distâncias em ATR **já conhecido no instante do sinal** no destino. Fila, travas, lote, preenchimento e custo são refeitos do zero.
- **Intervalo de 95%:** sorteio com reposição de semanas inteiras, 10.000 vezes, semente 1. Semana sem operação entra como unidade. A média é por operação: soma dos R dividida pelo número de operações. Sensibilidade, só relatada: blocos de 4 semanas e retorno da conta.
- O sorteio de troca de semanas só é calculado se os outros itens passarem; sem eles a regra já não passa.
- **Potência, com desvio suposto de 1,2R:** para enxergar 0,05R com 80% de chance são precisas cerca de 4.500 operações por período; 0,10R, cerca de 1.100. **É provável que dê inconclusivo.**
- **Ordem das decisões:** primeiro "reprovada"; depois "inconclusiva por conta parada"; só então "passa".
- **Dia parado** é dia com trava ativa. Dia sem sinal é contado à parte e não pesa contra.
- Relatar também: curva da conta, dias parados, sinais ignorados por já haver ordem, ordens sem preenchimento e o que teriam dado, operações por dia corrido, custo 1,5 vez maior e maior queda.
- Passar só libera a **demo**. Esses dados já foram muito usados; confirmação exige dado a partir de 30/12/2026.

## Prova de implementação
Em `88_smc_provas.py`, com venda espelhada: toque exato, cruzamento antes de S, cruzamento depois da validade, último minuto válido, entrada e stop no mesmo minuto, alvo no minuto da entrada, alvo e stop juntos, alvo antes da entrada, salto pelo limite e pelo stop, spread que abre, custo acima de 20%, 20h e 20h55. Corte do futuro não muda sinal passado e compra é igual a venda espelhada.
