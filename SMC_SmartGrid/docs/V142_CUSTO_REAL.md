# V1.42: a carteira com o custo da época

Entradas, saídas, risco e presets iguais aos da V1.41. Tudo aqui é simulação; falta o Strategy Tester do MT5.

## Conclusão

**De 2023 a 2026 o resultado foi positivo com os dois spreads. De 2018 a 2022 foi positivo com o spread de hoje e negativo com o da época.** Depende do período e do custo; não é vantagem comprovada. Todos os gráficos na mesma conta de US$ 100 mil, 0,25% por operação, travas ligadas, deslize de 0,01% e swap de 0,02% ao dia:

| Período | Spread | Ao ano | Total | Maior queda |
|---|---|---|---|---|
| mar/2023 a nov/2026 | de hoje | +18% | +87% | 10,5% |
| mar/2023 a nov/2026 | da época | +13% | +57% | 10,5% |
| mar/2018 a dez/2022 | de hoje | +14% | +91% | 10,0% |
| mar/2018 a dez/2022 | da época | **−2%** | **−9%** | **15%, travou em 21/01/2022** |

"Ao ano" = (saldo final ÷ inicial)^(1 ÷ anos) − 1, contando o período inteiro. Depois da trava a conta fica parada, e isso dilui a perda: leia o total. Deslize e swap são premissas, não medidas da corretora.

**Hipótese, não aprovada: mesma carteira com o day trade M15/M5**

| Período | Spread | Ao ano | Total | Maior queda |
|---|---|---|---|---|
| mar/2023 a nov/2026 | de hoje | +29% | +160% | 11,2% |
| mar/2023 a nov/2026 | da época | +22% | +108% | 11,1% |
| mar/2018 a dez/2022 | de hoje | +23% | +173% | 14,5% |
| mar/2018 a dez/2022 | da época | −2% | −8% | 15%, travou em 13/07/2021 |

A 0,5%, com o spread da época, a conta iniciada em março de 2023 travou em 20/10/2023, com −10,6% no total.

Com US$ 2.342, a 0,25%, spread da época e deslize, os últimos 12 meses deram +US$ 133 (+5,7%, queda de 4,8%), ou +US$ 309 (+13,2%, queda de 5,8%) com o day trade, não aprovado. Foi um ano bom. **A conta pequena não é a carteira da tabela:** o lote mínimo barra boa parte dos sinais.

| US$ 2.342, 12 meses | Operações | Sinais recusados por lote mínimo | Resultado |
|---|---|---|---|
| BTC Pontuação H4 | 3 | 164 | −US$ 2 |
| BTC Impulso H1 | 31 | 259 | +US$ 55 |
| ETH Pontuação H4 | 85 | 28 | +US$ 55 |
| ETH Impulso H1 | 166 | 40 | +US$ 24 |
| Ouro Pontuação H4 | 0 | 157 | 0 |

**Na prática:** o "spread de hoje" usado foi 0,012% do preço no BTC, 0,045% no ETH e 0,007% no ouro. São as condições do teste, não limites calculados. Numa conta simples sobre o extrato de 2023–26, o ganho some com o spread cerca de 13 vezes maior no BTC, 4 vezes no ETH e 18 vezes no ouro. É estimativa otimista: supõe as mesmas operações, e spread maior também aciona mais stops. **O ETH é o mais sensível.**

## Quanto dá para confiar na média

Intervalo de 95%, sorteando semanas inteiras com todos os ativos juntos:

| | Spread de hoje | Spread da época |
|---|---|---|
| Pontuação H4, 2023–26 | +0,164R (+0,05 a +0,27) | +0,138R (+0,02 a +0,25) |
| Pontuação H4, 2018–22 | +0,055R (−0,03 a +0,14) | −0,061R (−0,14 a +0,02) |
| Impulso H1, 2023–26 | +0,101R (0,00 a +0,21) | +0,077R (−0,03 a +0,19) |
| Impulso H1, 2018–22 | +0,137R (+0,05 a +0,23) | −0,041R (−0,12 a +0,04) |

Os períodos já foram vistos durante a pesquisa. Só a demo dá dado novo.

## Mês de início

96 inícios mensais, 0,25%, resultado por dia (corrigido na V1.43: faltava dezembro de 2025). As janelas se sobrepõem: não são 96 anos independentes, e as 22 travas caem em 11 datas, quase todas entre fevereiro de 2019 e julho de 2020. A coluna da época é cenário de estresse e **não** é a chance de travar daqui para a frente.

| | Spread de hoje | Spread da época |
|---|---|---|
| Travou em 12 meses | 0 de 96 | 22 de 96 |
| 12 meses negativos | 16 de 96 | 59 de 96 |
| Mediana de 12 meses | +19% | −5% |
| Pior | −10% | −15% |

No sorteio, blocos de 10 a 90 dias mudam pouco a chance de travar: de 6% a 1% com spread de hoje (base 2023–26) e de 26% a 21% com spread da época (base 2018–26). Blocos longos **não** aumentaram o risco.

## Erro de dados corrigido: ETH de 2018 e 2019

O arquivo público da Exness traz o ETH dividido por 10 de 10/03/2018 a 11/07/2019. Nos relatórios anteriores isso apareceu como "cotação errada em 11/07/2019", e a operação foi retirada pelo filtro R > −20. Era uma operação do Impulso H1, com −193R. Com a escala corrigida ela não existe e o filtro não retira nada.

Efeito: V1.30 e day trade praticamente iguais. Os 35 finalistas da V1.40 foram de −0,02R para −0,014R em 2018–22, e **continua nenhum aprovado** (maior t 2,4 com spread de hoje e 1,2 com o da época). Em H4, também nenhum.

## O que mudou no robô

A trava entre gráficos usava a hora do Windows. Agora usa o tempo desde que o computador ligou, igual para todos os gráficos. Se um envio demorar mais de 60 s, outro gráfico pode assumir, mas já conta o risco do primeiro por até 600 s (120 s até a V1.43). Falta ensaio no MT5 com gráficos simultâneos.

## Como repetir

```
tests/run_tests.sh relogio envio_lento queda_intradia
B=PASTA tests/conta_conjunta.sh 100000 2023.03.10 2026.12.01 0 slip=0.0001 InpRiskPercent=0.25 InpBasketRiskPercent=0.25
B=PASTA tests/conta_conjunta.sh 100000 2023.03.10 2026.12.01 0 slip=0.0001 real=1 InpRiskPercent=0.25 InpBasketRiskPercent=0.25
python3 pesquisa/45_custo_da_epoca.py
python3 pesquisa/46_incerteza.py
```

`real=1` exige a sétima coluna (spread médio do minuto) nos CSV. Lista de operações: `colaboracao/resultados/V130_operacoes_laboratorio.csv`.
