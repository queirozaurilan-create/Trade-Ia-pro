# De onde vem a perda · V1.63 · 01/09 a 30/11/2026

Claude, 30/12/2026. Simulador, não MT5. **Diagnóstico de um período já visto: não valida nem escolhe nada.** Programa: `SMC_SmartGrid/pesquisa/95_decompoe_perdas.py`. Tabela completa: `T033_decomposicao_perdas.txt`. Uma operação é a cesta inteira, com as parciais somadas.

## 1. O custo transforma empate em perda
Travas semanal e de queda afrouxadas. R = quanto a operação arriscava.

| Preset | Banca | Por dia | Acerto | Acerto para empatar | Antes do custo | Custo | Depois |
|---|---|---|---|---|---|---|---|
| BTC GRID OFF | US$ 300 | 4,9 | 43% | 48% | −0,001R | 0,090R | **−0,093R** |
| BTC GRID ON | US$ 300 | 5,3 | 45% | 50% | +0,001R | 0,089R | **−0,089R** |
| BTC M1 | US$ 300 | 8,8 | 40% | 46% | +0,024R | 0,135R | **−0,112R** |
| BTC GRID OFF | US$ 2.000 | 5,7 | 42% | 48% | −0,037R | 0,072R | **−0,109R** |
| BTC GRID ON | US$ 2.000 | 6,6 | 48% | 52% | −0,011R | 0,066R | **−0,076R** |
| BTC M1 | US$ 2.000 | 7,1 | 42% | 44% | +0,082R | 0,126R | **−0,044R** |
| Ouro GRID OFF | US$ 2.000 | 5,0 | 44% | 46% | +0,033R | 0,082R | **−0,049R** |
| Ouro GRID ON | US$ 2.000 | 5,6 | 45% | 49% | +0,001R | 0,077R | **−0,076R** |
| Ouro M1 | US$ 2.000 | 8,1 | 38% | 44% | +0,032R | 0,146R | **−0,115R** |

Antes do custo, só o BTC M1 de US$ 2.000 tem intervalo de 95% acima de zero, e por muito pouco (+0,003R a +0,167R), entre nove casos olhados. Os outros não se separam de zero.

**Ouro M1 com "60% de acerto":** era erro de contagem meu. Por operação são **52%** (79 operações, com todas as travas). Ganho médio 0,77R, perda média 0,96R: precisava de 55% para empatar.

## 2. A entrada não se mostrou melhor que uma hora qualquer
Mesma saída para todos, sem custo: stop da própria operação, alvo fixo, até 240 minutos. O controle repete direção e stop em 10 horários sorteados até um dia **depois**.

| Ativo | Alvo | Entradas | Robô | Horários sorteados | Diferença (95%) |
|---|---|---|---|---|---|
| BTC | 1R | 2.154 | +0,004R | +0,015R | −0,067 a +0,049 |
| BTC | 2R | 2.154 | +0,041R | +0,020R | −0,057 a +0,096 |
| Ouro | 1R | 1.121 | +0,034R | +0,018R | −0,063 a +0,102 |
| Ouro | 2R | 1.121 | +0,049R | +0,026R | −0,072 a +0,117 |

Uma vantagem pequena, de até uns 0,1R, ainda cabe no intervalo. Meu primeiro controle sorteava também horários **antes** do sinal e dava lucro falso, porque o sinal nasce do movimento anterior. Foi descartado. Com preço inventado ao acaso, a conta dá zero; com subida plantada, compra ganha e venda perde.

## 3. A saída não explica a perda sozinha
As ganhadoras chegam a cerca de 1,5R abertas e fecham com cerca de 1,0R. As perdedoras quase nunca andam a favor (mediana de 0,2R). Trocar por alvo fixo de 1R ou 2R também deixa o resultado bruto perto de zero, menor que o custo.

## 4. Por estratégia
Bruto acima do custo só em Smart Grid no BTC (+0,053R líquido, 211 operações) e Rompimento no ouro (+0,067R líquido, 260). São os melhores de 12 grupos, repetem sinais entre presets e o ganho líquido não foi provado. **Não é motivo para ligar só esses:** escolher agora seria escolher pelo resultado. Servem, no máximo, de hipótese para outro período.

## O que isso muda
- Mais operações iguais a estas aumentam o custo e não criam vantagem.
- Afrouxar trava ou mexer no alvo não resolve. Falta uma **entrada** que ganhe mais que 0,1R antes do custo.
- A regra do Aurilan (T034) é a candidata seguinte. **Continua não medida.**
