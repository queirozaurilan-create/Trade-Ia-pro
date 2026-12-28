# Resultados dos testes

Engenharia e resultado financeiro são coisas separadas. A engenharia passou. **A vantagem financeira não foi comprovada.**

## 1. Engenharia: 163 de 163 verificações

O código do robô foi traduzido para C++ e executado, sem alterar a lógica, em um simulador de corretora que provoca falhas. Lista completa em [`tests/resultados.txt`](../tests/resultados.txt).

| Situação da especificação | Resultado |
|---|---|
| Queda de conexão com cesta aberta (90 min, 8 vezes) | Sem ordem duplicada, stops mantidos |
| Timeout após envio: ordem executada ou não | Localiza a ordem ou espera; nunca reenvia no escuro |
| Energia cai entre o envio e a resposta (15 vezes) | Ordem reencontrada em todas |
| Reinício com cesta aberta (120 vezes) | Estado idêntico |
| Arquivo de estado apagado ou corrompido | Posição adotada com o stop original |
| Spread 12× maior, margem insuficiente, lote mínimo incompatível | Bloqueia e explica |
| Stop global, perda diária, semanal e drawdown | Encerra, trava e mantém a trava após reinício |
| Mudança de regime e notícia com cesta aberta | Não expande; stops continuam sendo ajustados |
| BTC e ouro ao mesmo tempo | Risco somado nunca passou do limite |
| Posições manuais e de outros robôs | Intactas, inclusive com CLOSE ALL e trava |
| Corretora ignora o stop ou recusa o fechamento | Repõe o stop ou encerra; insiste até fechar |
| Conta cent, netting, sufixos, horário de verão, repintura | Corretos |

Nas cerca de 60 mil cestas simuladas com preços reais, houve **zero** violação das regras: sempre com stop, stop nunca afastado, uma direção por cesta, nenhum lote maior que o primeiro e risco aberto dentro do limite.

**O que falta:** a compilação no MetaEditor não pôde ser feita neste ambiente. A checagem foi com um compilador C++ em modo rigoroso e uma revisão das regras próprias do MQL5.

## 2. Resultado financeiro com preços reais

**Como foi feito**
- Bitcoin: velas de 1 minuto BTCUSDT da Binance, de 2021 a novembro de 2026.
- Ouro: PAXG (criptoativo lastreado em ouro), sem fins de semana. É uma aproximação do XAUUSD.
- Custos: spread fixo de US$ 18 no BTC e US$ 0,20 no ouro, mais swap. Dentro de cada minuto, o caminho do preço é aproximado.
- Saldo inicial de US$ 10.000, **sem filtro de notícias** e com a trava de drawdown rearmada a cada semana, para medir o período todo. Em uso real, o robô pararia muito antes das quedas maiores.
- Testei cerca de 20 variações usando apenas o período até junho de 2025. O período seguinte ficou guardado e foi usado uma vez, com os presets já definidos.

**Isto não substitui o Strategy Tester** com os ticks da sua corretora.

### Bitcoin

| Preset | Período | Cestas | Acerto | Profit Factor | Retorno | Drawdown | Média por cesta (95%) |
|---|---|---|---|---|---|---|---|
| Conservative | 2021–jun/2025 | 679 | 45,9% | 0,87 | -8,5% | 13,46% | -0,058R (-0,14 a 0,03) |
|  | jul/2025–nov/2026 | 259 | 45,9% | 1,01 | 0,2% | 5,59% | -0,021R (-0,16 a 0,12) |
| Moderate | 2021–jun/2025 | 1802 | 45,0% | 0,80 | -56,4% | 59,36% | -0,095R (-0,14 a -0,05) |
|  | jul/2025–nov/2026 | 644 | 45,3% | 0,94 | -9,7% | 23,02% | -0,023R (-0,11 a 0,07) |
| Aggressive | 2021–jun/2025 | 3074 | 41,4% | 0,78 | -87,7% | 87,77% | -0,096R (-0,14 a -0,06) |
|  | jul/2025–nov/2026 | 1105 | 44,7% | 0,92 | -22,1% | 35,87% | -0,030R (-0,09 a 0,03) |
| Scalping_M1 | 2021–jun/2025 | 4021 | 39,7% | 0,75 | -61,0% | 61,30% | -0,106R (-0,14 a -0,07) |
|  | jul/2025–nov/2026 | 1891 | 42,0% | 0,80 | -31,0% | 33,99% | -0,079R (-0,12 a -0,03) |
| Scalping_M5 | 2021–jun/2025 | 2961 | 41,5% | 0,75 | -78,9% | 78,91% | -0,113R (-0,15 a -0,08) |
|  | jul/2025–nov/2026 | 1379 | 43,7% | 0,84 | -39,7% | 43,73% | -0,079R (-0,13 a -0,02) |
| SmartGrid | 2021–jun/2025 | 450 | 49,6% | 0,89 | -8,9% | 14,51% | -0,041R (-0,11 a 0,03) |
|  | jul/2025–nov/2026 | 156 | 55,1% | 1,29 | 7,8% | 4,67% | 0,088R (-0,04 a 0,21) |
| TrendFollowing | 2021–jun/2025 | 573 | 36,0% | 0,77 | -26,2% | 36,13% | -0,107R (-0,23 a 0,02) |
|  | jul/2025–nov/2026 | 176 | 38,1% | 1,39 | 16,5% | 8,86% | 0,181R (-0,10 a 0,47) |

### Ouro

| Preset | Período | Cestas | Acerto | Profit Factor | Retorno | Drawdown | Média por cesta (95%) |
|---|---|---|---|---|---|---|---|
| Conservative | 2021–jun/2025 | 590 | 39,7% | 0,77 | -11,2% | 11,24% | -0,103R (-0,19 a -0,02) |
|  | jul/2025–nov/2026 | 128 | 50,8% | 1,46 | 5,2% | 2,44% | 0,196R (-0,05 a 0,44) |
| Moderate | 2021–jun/2025 | 1200 | 45,3% | 0,80 | -36,3% | 40,53% | -0,080R (-0,14 a -0,02) |
|  | jul/2025–nov/2026 | 464 | 52,4% | 1,30 | 27,9% | 8,29% | 0,123R (0,02 a 0,23) |
| Aggressive | 2021–jun/2025 | 2292 | 39,5% | 0,72 | -89,1% | 89,60% | -0,150R (-0,19 a -0,11) |
|  | jul/2025–nov/2026 | 1059 | 46,7% | 1,07 | 25,7% | 25,11% | 0,039R (-0,03 a 0,11) |
| Scalping_M1 | 2021–jun/2025 | 4895 | 31,4% | 0,54 | -86,5% | 87,36% | -0,207R (-0,24 a -0,18) |
|  | jul/2025–nov/2026 | 3325 | 42,7% | 1,00 | -1,4% | 15,42% | -0,000R (-0,04 a 0,04) |
| Scalping_M5 | 2021–jun/2025 | 2954 | 40,0% | 0,71 | -83,6% | 83,99% | -0,140R (-0,18 a -0,10) |
|  | jul/2025–nov/2026 | 1615 | 47,3% | 1,05 | 20,1% | 21,36% | 0,024R (-0,03 a 0,08) |
| SmartGrid | 2021–jun/2025 | 287 | 49,5% | 1,04 | 1,6% | 4,15% | 0,023R (-0,06 a 0,11) |
|  | jul/2025–nov/2026 | 57 | 54,4% | 1,26 | 2,1% | 1,88% | 0,110R (-0,12 a 0,34) |
| TrendFollowing | 2021–jun/2025 | 407 | 34,6% | 0,80 | -15,3% | 19,86% | -0,091R (-0,22 a 0,04) |
|  | jul/2025–nov/2026 | 123 | 43,9% | 1,54 | 14,2% | 7,30% | 0,273R (-0,04 a 0,59) |

### Custos maiores (jul/2025 a nov/2026)

| Preset | Custo 1× | Custo 1,5× | Custo 2× |
|---|---|---|---|
| BTC_Conservative | -0,021R, PF 1,01 | -0,015R, PF 1,04 | -0,009R, PF 1,05 |
| BTC_Moderate | -0,023R, PF 0,94 | -0,038R, PF 0,91 | -0,038R, PF 0,92 |
| BTC_Aggressive | -0,030R, PF 0,92 | -0,044R, PF 0,89 | -0,053R, PF 0,89 |
| BTC_Scalping_M1 | -0,079R, PF 0,80 | -0,079R, PF 0,81 | -0,073R, PF 0,77 |
| BTC_Scalping_M5 | -0,079R, PF 0,84 | -0,104R, PF 0,80 | -0,078R, PF 0,83 |
| BTC_SmartGrid | 0,088R, PF 1,29 | 0,067R, PF 1,24 | 0,074R, PF 1,25 |
| BTC_TrendFollowing | 0,181R, PF 1,39 | 0,167R, PF 1,36 | 0,149R, PF 1,32 |
| XAU_Conservative | 0,196R, PF 1,46 | 0,201R, PF 1,45 | 0,207R, PF 1,48 |
| XAU_Moderate | 0,123R, PF 1,30 | 0,120R, PF 1,30 | 0,099R, PF 1,27 |
| XAU_Aggressive | 0,039R, PF 1,07 | 0,044R, PF 1,08 | 0,031R, PF 1,06 |
| XAU_Scalping_M1 | -0,000R, PF 1,00 | -0,030R, PF 0,94 | -0,071R, PF 0,85 |
| XAU_Scalping_M5 | 0,024R, PF 1,05 | 0,000R, PF 1,01 | -0,011R, PF 0,98 |
| XAU_SmartGrid | 0,110R, PF 1,26 | 0,109R, PF 1,26 | 0,129R, PF 1,33 |
| XAU_TrendFollowing | 0,273R, PF 1,54 | 0,271R, PF 1,53 | 0,260R, PF 1,50 |

### Ouro com outra fonte de preço (contrato futuro XAUUSDT, mar a nov/2026)

| Preset | Cestas | Profit Factor | Retorno | Média por cesta (95%) |
|---|---|---|---|---|
| Conservative | 46 | 1,05 | 0,3% | 0,004R (-0,38 a 0,39) |
| Moderate | 261 | 1,11 | 5,2% | 0,049R (-0,08 a 0,18) |
| Aggressive | 524 | 1,08 | 14,0% | 0,038R (-0,06 a 0,14) |
| Scalping_M1 | 1862 | 0,76 | -38,7% | -0,117R (-0,17 a -0,07) |
| Scalping_M5 | 839 | 0,98 | -3,5% | -0,009R (-0,08 a 0,07) |
| SmartGrid | 29 | 1,28 | 1,3% | 0,086R (-0,28 a 0,45) |
| TrendFollowing | 67 | 0,74 | -3,6% | -0,083R (-0,39 a 0,23) |

Em alguns casos o custo maior não piora o número, porque o filtro de custos passa a recusar mais entradas.

## 3. O que concluir

1. **Nenhum preset está pronto para dinheiro real.** De 2021 a meados de 2025, 13 dos 14 perderam. O melhor deles, `XAU_SmartGrid`, ficou praticamente no zero.
2. **O período recente foi melhor, mas não prova nada sozinho.** Só `XAU_Moderate` teve intervalo acima de zero. Entre 14 presets, um resultado assim pode ser sorte, e ele perdeu no período anterior.
3. **Scalping não se paga.** M1 e M5 perderam no Bitcoin nos dois períodos. No ouro, ficaram perto do zero no melhor caso.
4. **Smart Grid e Trend em H1 são os candidatos** a continuar em demo. O grid teve a menor perda por cesta até meados de 2025 e ficou positivo depois, mas com poucas cestas.
5. **Sem custo nenhum, os sinais em M5 também não ganharam** (−0,056R no Bitcoin e −0,088R no ouro, por cesta). O problema não é só o spread: as regras SMC clássicas, nesses timeframes, não mostraram vantagem.

Por causa desses números, os presets saíram do M5 para timeframes maiores (exceto os dois de scalping, mantidos porque foram pedidos) e a estratégia Breakout ficou desligada, por ter sido a pior no Bitcoin.

## 4. Reproduzir
`tests/run_tests.sh` compila e roda as verificações (Linux, g++ e Python 3). `tests/converter_binance.py` prepara as velas da Binance.
