# Análise de oportunidades perdidas

**Pergunta:** quando o mercado andou de verdade, por que o robô não estava dentro?

**Como medi** (definição escrita antes, na T024): movimento relevante é uma perna de pelo menos 4 ATR de H1, encerrada por uma volta de 2 ATR. De 10/03/2023 a 30/11/2026, foram **3.286 pernas**, cerca de 17 por semana somando os três ativos. Para cada uma, comparei a decisão que o robô gravou na hora. Simulador próprio, preço e custo da Exness, cinco presets `Risco_025`. Script: `SMC_SmartGrid/pesquisa/83_t024_oportunidades.py`. Lista completa: `colaboracao/resultados/T024_oportunidades.csv`.

## Por que ficou de fora

| Motivo | US$ 2.342 | US$ 10 mil | US$ 100 mil | Tipo |
|---|---:|---:|---:|---|
| A regra não deu sinal nessa direção | 1.273 (39%) | 1.235 (38%) | 1.220 (37%) | Ausência legítima de sinal |
| Houve impulso, barrado pela média do H4 | 726 (22%) | 722 (22%) | 718 (22%) | Filtro restritivo |
| **Lote mínimo passa do risco** | **689 (21%)** | 31 (1%) | 0 | **Limitação operacional** |
| Entrou, depois da metade do movimento | 281 (9%) | 638 (19%) | 656 (20%) | Confirmação tardia |
| Entrou, antes da metade | 182 (6%) | 422 (13%) | 434 (13%) | Aproveitou |
| Já estava dentro | 82 (2%) | 191 (6%) | 211 (6%) | Aproveitou |
| Spread ou custo alto | 53 (2%) | 46 (1%) | 46 (1%) | Filtro de custo |
| Entrou em 30/11 e a simulação acabou com a posição aberta | 0 | 1 | 1 | Fim dos dados |

**Erro de programação que tenha feito perder entrada: não encontrei.** Refiz do zero, em outra linguagem, os sinais do Impulso e da Pontuação: 895 operações com US$ 2.342, só 1 não bateu (0,1%).

## Fatos provados
1. **A maior perda evitável é o saldo.** Com US$ 2.342 e risco de 0,25%, o robô recusou por lote mínimo:

| Preset | Entradas feitas | Recusas por lote mínimo | Entradas com US$ 10 mil |
|---|---:|---:|---:|
| BTC Impulso H1 | 180 | 885 | 665 |
| BTC Pontuação H4 | 68 | 466 | 343 |
| ETH Impulso H1 | 450 | 310 | 639 |
| ETH Pontuação H4 | 192 | 222 | 319 |
| Ouro Pontuação H4 | **5** | 438 | 214 |

   A mesma situação pode ser recusada em mais de um candle seguido, então recusa não é igual a operação perdida; a última coluna mostra quantas voltam. **A solução não é aumentar o risco**, é o saldo da demo.

2. **Entrar cedo ou tarde separa ganho de perda, mas só depois.** Com US$ 100 mil: antes da metade, de +1,7R a +2,1R por perna; depois da metade, de −0,43R a +0,30R. Uma perna curta vira "tardia" porque acabou cedo, e isso ninguém sabe na hora da entrada.

3. **Na hora, a perna grande não se distingue da pequena.** Depois que o preço já andou 2 ATR, quantas chegam a 4?

| | Chegam a 4 ATR | Entrar e segurar até a volta de 2 ATR |
|---|---:|---|
| BTC | 49% | −0,010R (−0,060 a +0,044) |
| ETH | 51% | +0,001R (−0,054 a +0,056) |
| Ouro | 52% | +0,048R (−0,011 a +0,110) |
| Três passeios aleatórios, sem custo | 52% a 53% | −0,035R a −0,013R |
| Série com vantagem plantada | 69% | +1,016R |

   O mercado real se comportou como o passeio aleatório. O método enxerga vantagem quando ela existe: a última linha é o teste disso.

## O filtro da média do H4 está atrapalhando?
**Não está provado.** Ele tirou 22% das pernas. Mas sem ele o robô também entra em muito impulso falso: na T020 a média por operação foi de +0,057R para +0,031R em 2023–26 e de −0,020R para +0,019R em 2018–22. Os intervalos incluem zero nos dois. Fica como está até haver dado novo.

## Exemplos
| Movimento | Tamanho | O que houve com US$ 2.342 |
|---|---:|---|
| ETH, 19/08/2026, alta | 57 ATR | Entrou em 42% do caminho, +2,4R |
| BTC, 19/08/2026, alta | 33 ATR | Entrou em 12% do caminho, +12,2R |
| BTC, 19 a 21/11/2026, queda | 19 ATR | **Recusado: lote mínimo** |
| BTC, 20 a 21/09/2026, alta | 21 ATR | **Recusado: lote mínimo** |
| Ouro, 09 a 11/06/2026, queda | 20 ATR | **Recusado: lote mínimo** |
| Ouro, 04 a 06/08/2026, alta | 17 ATR | Sem sinal: a Pontuação H4 não chegou a 12 |

## Conclusão
Da lista de movimentos perdidos, **a parte que dá para recuperar sem inventar previsão é a do lote mínimo**. O resto são movimentos que só parecem óbvios no gráfico depois de prontos.
