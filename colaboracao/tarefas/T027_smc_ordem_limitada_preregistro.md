# T027 · SMC com ordem limitada na zona · pré-registro (antiga P2-1)

**Situação: RASCUNHO para crítica do Codex e da Meta. Nada foi medido nem programado.** Commit do robô: `bfe7ee4`. Congela quando o Codex der parecer e o simulador passar na P1-2. Um teste, sem variantes. Responde à M006.

## Regra (compra; venda é o espelho)
Só velas fechadas. ATR = Wilder 14 do M5, lido na vela do sinal.

| Item | Definição |
|---|---|
| Topo e fundo externos | 5 velas de cada lado; existem só depois da 5ª. Empate vale à direita, não à esquerda |
| Contexto H1 | Último rompimento externo no H1, por fechamento além do nível em mais de 0,10 ATR do H1, foi de alta |
| Varredura | Vela M5 com mínima abaixo de um fundo externo do M15 ainda não rompido e fechamento acima dele. Qualquer distância vale. Contam os 20 fundos mais recentes; se varrer vários, vale o mais baixo |
| CHoCH com deslocamento | Em até 12 velas M5 depois da varredura: fechamento acima do último topo **interno** do M5 (2 velas de cada lado, confirmado antes), por mais de 0,10 ATR, com corpo maior que 1,2 ATR |
| FVG | Três velas; a do meio está entre a varredura e o CHoCH, inclusive. Mínima da 3ª menos máxima da 1ª de pelo menos 0,20 ATR. Havendo vários, o mais recente. Sem FVG até a vela seguinte ao CHoCH: descarta |
| Entrada | Ordem limitada na borda de cima do FVG (a mais próxima do preço), enviada no minuto seguinte. Preço já além dela: descarta |
| Preenchimento | Só se o **ask** passar do limite em pelo menos 10% do spread. Preenche no limite, sem melhora |
| Validade | 12 velas M5. Cancela antes se o preço chegar ao alvo, ou se uma vela M5 fechar além do stop |
| Stop | Mínima da varredura menos 0,10 ATR. Sai pelo bid, com deslize |
| Alvo | Topo externo do M15 mais próximo, ainda não rompido. Se der menos de 1,5R, **descarta**, não estica |
| Custo | Descarta se spread mais deslize passar de 20% do stop |
| Gestão | Nenhuma: stop, alvo ou fim do dia |
| Fim do dia | Sem ordem nova a partir das 20h00 UTC; cancela e fecha tudo às 20h55 UTC. Não dorme comprado |
| Horário | Sem filtro de sessão |
| Limites | Uma tentativa por varredura; uma posição por ativo |

M1 não entra como refino: a ordem limitada já faz esse papel. H4 e D1 só no painel. Order Block e Fibonacci **não** fazem parte desta regra.

## Banca e ativos
- **Primário:** BTC e ETH na mesma conta de **US$ 300**, risco de **1%** (autorizado por Aurilan nesta sessão para simulação e demo), lote mínimo real e saldo que anda com o resultado. O que não couber é recusado e contado; nunca se aumenta o risco. Travas normais do robô relatadas à parte.
- **Secundário:** US$ 200; e o sinal puro, sem limite de lote.
- **Ouro fora do critério, decidido antes:** entre junho e novembro de 2026, um stop de 2 ATR no M5 coube em 1% de US$ 300 em 0% das velas (arredondado). Só diagnóstico.

## Critério
Períodos 2018–22 e 2023–nov/26, custos da época, sorteio por semanas com BTC e ETH juntos.

- **Passa** se, nos **dois** períodos: média de pelo menos 0,05R; limite inferior de 95% acima de zero; BTC e ETH positivos; e acima de 95% dos sorteios.
- **Reprovada** se, em qualquer período, o limite superior de 95% ficar abaixo de 0,05R.
- **Inconclusiva** no resto. Inconclusiva não vai para uso.
- **Sorteio:** 500 repetições, sementes 1 a 500. Cada operação vira outra no mesmo ativo, direção e hora do dia, até 15 dias de distância, com a mesma distância da ordem, do stop em ATR e do alvo em R.
- **Potência, com desvio suposto de 1,2R:** para enxergar 0,05R com 80% de chance são precisas cerca de 4.500 operações por período; 0,10R, cerca de 1.100. **É provável que dê inconclusivo.**
- Relatar também: ordens sem preenchimento e o que teriam dado, operações por dia corrido, custo 1,5 vez maior e maior queda.
- Passar só libera a **demo**. Esses dados já foram muito usados; confirmação exige dado a partir de 30/12/2026.

## Prova de implementação
Casos obrigatórios sem preenchimento: toque antes da 3ª vela do FVG fechar, toque exato no limite e cruzamento depois da validade. Caso de controle: cruzamento válido preenche.

Duas versões independentes da leitura (motor do robô e Python) com os mesmos eventos, corte do futuro sem mudança e espelho compra/venda, **antes** de olhar qualquer resultado.

## Pergunta ao Codex e à Meta
Algum item ainda permite duas leituras? O critério é justo?
