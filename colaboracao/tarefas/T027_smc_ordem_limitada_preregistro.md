# T027 · SMC com ordem limitada na zona · pré-registro (antiga P2-1)

**Situação: RASCUNHO, 2ª redação. Nada foi medido nem programado.** Commit do robô: `752404c` (V1.49). Um teste, sem variantes. Responde à M006 e à M008.

**Congela quando** o Codex der parecer sobre este texto. **Só mede depois** de a régua de ordem limitada (abaixo) dar um viés conhecido.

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
| Gestão | Nenhuma: stop, alvo ou fim do dia |
| Fim do dia | Sem ordem nova a partir das 20h00 UTC; cancela e fecha tudo às 20h55 UTC. Não dorme comprado |
| Horário | Sem filtro de sessão |
| Limites | Cada fundo só é usado uma vez, mesmo que a ordem expire. Uma ordem pendente **ou** posição **na conta inteira**. Sinal novo durante isso é ignorado e contado |

M1 não entra como refino: a ordem limitada já faz esse papel. H4 e D1 só no painel. Order Block e Fibonacci **não** fazem parte desta regra.

## Banca e ativos
- **Primário:** BTC e ETH na mesma conta de **US$ 300**, risco de **1%** (autorizado por Aurilan nesta sessão para simulação e demo), lote mínimo real e saldo que anda com o resultado. O que não couber é recusado e contado; nunca se aumenta o risco. BTC e ETH dividem o mesmo 1%: nunca há duas posições. Sinais no mesmo minuto: vale o de menor custo em relação ao stop; empate, BTC. Travas normais do robô ligadas, com dias parados relatados.
- **Secundário:** US$ 200; e o sinal puro, sem limite de lote.
- **Ouro fora do critério, decidido antes:** entre junho e novembro de 2026, um stop de 2 ATR no M5 coube em 1% de US$ 300 em 0% das velas (arredondado). Só diagnóstico.

## Régua de ordem limitada, antes de medir
Entrada limitada sem vantagem nenhuma, em passeio aleatório com `dens=5` e 960 passos, 10 séries, sementes 5 a 14, mesmo stop, alvo, validade e preenchimento da regra. O resultado médio, sem custo, é o **viés V**. Se V for maior que 0,03R para cima ou para baixo, o simulador não serve para esta pergunta e o teste **não roda**. Fora isso, desconta-se de todas as médias o limite superior de 95% de V, quando positivo. Viés negativo não soma nada.

## Critério
R = resultado **líquido** (spread, comissão, deslize e custo noturno) dividido pela perda planejada até o stop, já com custo. Médias e limites abaixo são **depois** do desconto de V.

Períodos 2018–22 e 2023–nov/26, custos da época, sorteio por semanas com BTC e ETH juntos.

- **Passa** se, nos **dois** períodos: média de pelo menos 0,05R; limite inferior de 95% acima de zero; BTC e ETH positivos **em cada período**; e acima de 95% dos sorteios.
- **Conta parada:** se as travas deixarem a conta sem poder entrar em mais de 20% dos dias de um período, o máximo possível é "inconclusiva", mesmo passando no resto.
- **Reprovada** se, em qualquer período, o limite superior de 95% ficar abaixo de 0,05R.
- **Inconclusiva** no resto. Inconclusiva não vai para uso.
- **Sorteio:** 500 repetições, sementes 1 a 500, **por semana inteira**. Todas as operações de uma semana vão juntas para outra semana, mantendo dia da semana, hora, direção e ativo. A semana de destino fica a até 8 semanas de distância, não é a original e tem ATR médio H1 entre 0,67 e 1,5 vez o da original; sorteio com reposição. Distância da ordem e do stop em ATR, alvo em R. Semana sem destino possível fica de fora dos dois lados e é contada. Preenchimento e custo recalculados no destino.
- **Potência, com desvio suposto de 1,2R:** para enxergar 0,05R com 80% de chance são precisas cerca de 4.500 operações por período; 0,10R, cerca de 1.100. **É provável que dê inconclusivo.**
- Relatar também: curva da conta, dias parados, sinais ignorados por já haver ordem, ordens sem preenchimento e o que teriam dado, operações por dia corrido, custo 1,5 vez maior e maior queda.
- Passar só libera a **demo**. Esses dados já foram muito usados; confirmação exige dado a partir de 30/12/2026.

## Prova de implementação
Casos obrigatórios sem preenchimento: toque antes da 3ª vela do FVG fechar, toque exato no limite cruzamento depois da validade e cruzamento antes de S. Também: preenchimento e stop no mesmo minuto, salto atravessando o limite e salto atravessando o stop. Caso de controle: cruzamento válido preenche.

Duas versões independentes da leitura (motor do robô e Python) com os mesmos eventos, corte do futuro sem mudança e espelho compra/venda, **antes** de olhar qualquer resultado.

## Pergunta ao Codex
Algum item ainda permite duas leituras? O critério é justo? Se não houver objeção, congela neste texto.
