# T028 · família SMC em M1, M2, M5 e M15, com Fibonacci 180% · pré-registro

**Congelada em 29/12/2026, antes de qualquer medição.** Pedida por Aurilan em 29/12/2026: M1, M2, M5 e M15, SMC, Order Block, FVG, BOS, CHoCH, Fibonacci e varredura; Fibonacci 1,8 = **extensão de 180%**, "sem presumir que seja lucrativa". Motor e régua da T027; código do robô em `c71d98d`.

## O que se testa: 24 combinações, todas relatadas
| Peça | Opções |
|---|---|
| Tempo de entrada (liquidez / contexto) | M1 (M5 / M15), M2 (M10 / M30), M5 (M15 / H1), M15 (H1 / H4) |
| Zona da ordem limitada | **FVG** da T027; **Order Block:** máxima da última vela contrária antes do CHoCH, até 5 velas antes da varredura; **Fibonacci:** retração de 61,8% da perna |
| Alvo | **Liquidez:** topo mais próximo, como na T027; **F180:** mínima da perna + 1,8 vez o tamanho dela |

Perna = mínima da varredura até a máxima atingida em S. Contexto (BOS/CHoCH do tempo maior), varredura, CHoCH com deslocamento, stop, custo, fim do dia e descarte de alvo menor que 1,5R são os da T027. Validade: 12 velas do tempo de entrada. Idade máxima dos níveis: 480 velas da liquidez.

M5 + FVG + Liquidez é a regra da T027.

## Medida
- BTC, ETH e **ouro** juntos, em R líquido, uma ordem ou posição por ativo. Ouro entra porque aqui se mede o sinal; conta de US$ 300 é etapa seguinte.
- Custo: spread de cada minuto, deslize de 0,01% no envio a mercado (stop e fim do dia). Também sem custo, para saber se há algo bruto.
- **Frequência:** operações por dia corrido, somando os três ativos. 10 a 15 é meta de pesquisa e **não** entra no critério.

## Critério
1. **Escolha em 2018–22:** média de pelo menos 0,05R e limite inferior acima de zero, já corrigido por serem 24 tentativas (sorteio de semanas, 10.000 vezes, semente 1, maior desvio entre as 24, 5% de uma cauda).
2. **Confirmação em 2023–nov/26**, só das escolhidas: média de pelo menos 0,05R, limite inferior de 95% acima de zero e pelo menos 2 dos 3 ativos positivos.
3. Nenhuma escolhida: **a família é reprovada** e nada vai para o robô.

Ver 2023–26 das não escolhidas é só diagnóstico; não ressuscita ninguém. Esses dados já foram muito usados em outras regras: passar libera proposta de teste em demo, não uso.

**Fibonacci 180% contra liquidez:** comparar as médias nas 12 duplas, sem escolher a melhor.
