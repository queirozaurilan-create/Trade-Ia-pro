# Por que o robô recusa os sinais

Simulador, robô V1.53 com as regras SMC (volta a FVG e Order Block, tendência com recuo, rompimento, varredura). BTC e ouro, 01/09 a 30/11/2026, risco de 1%, grid desligado. Travas de perda abertas, só para contar. **Não é o MT5.**

## Resposta curta
**Dá para chegar a 10–15 operações por dia. O problema não é falta de sinal: é que, nessas regras, operar mais não deu lucro.** E o ouro não cabe em US$ 300 com risco de 1%.

| Por dia | BTC M1 | BTC M5 | BTC M15 | Ouro M1 | Ouro M5 | Ouro M15 |
|---|---|---|---|---|---|---|
| Ordens, conta de US$ 300 | 7,4 | 2,8 | 0,4 | **0** | **0** | **0** |
| Ordens, conta de US$ 10.000 | 7,9 | 3,7 | 1,8 | 7,6 | 3,1 | 1,8 |
| Idem, sem filtro de horário e sem espera | 17,8* | 7,7 | 3,4 | 17,2* | 5,5 | 2,7 |

\* Até **perder 60% da conta** e travar, em 47 dias (BTC) e 56 dias (ouro).

## As quatro causas
1. **Sem oportunidade:** com tudo aberto, 73% a 81% das velas de M5 e M15 não têm desenho de entrada. Normal.
2. **Erro de programação:** nenhum achado nesta conferência. Os horários bloqueados batem com a regra (Londres e Nova York, dias úteis).
3. **Filtros:** o de **horário** é o maior: no BTC M5, barra cerca de 57% das velas do período. Sem ele e sem a espera, as ordens vão de 3,7 para 7,7 por dia. Depois vêm zona já usada e nota baixa.
4. **Dinheiro:** o lote mínimo pesa mais que tudo na conta pequena.

| Para arriscar 1% com 0,01 lote | BTC M1 | BTC M5 | BTC M15 | Ouro M1 | Ouro M5 | Ouro M15 |
|---|---|---|---|---|---|---|
| Saldo necessário, operação do meio | US$ 147 | US$ 292 | US$ 547 | US$ 425 | US$ 1.039 | US$ 1.686 |
| Cabem em US$ 300 | 91% | 53% | 11% | 17% | 0% | 0% |
| Cabem em US$ 200 | 73% | 14% | 1% | 0% | 0% | 0% |
| Custo, em parte do risco | 7,6% | 4,5% | 3,3% | 6,8% | 3,7% | 2,9% |

Alavancagem não resolve: ela reduz a margem presa, não a perda no stop.

## O que não era para olhar, mas apareceu
Esta medição era só de contagem. O rodapé do simulador mostrou também o resultado médio, e escondê-lo seria errado. Em conta de US$ 10.000: BTC M1 −0,023R, M5 −0,025R, M15 +0,069R; ouro M1 −0,052R, M5 −0,028R, M15 −0,007R. Em US$ 300: BTC M1 −0,101R, M5 −0,054R, M15 +0,008R. O BTC M15 tem só 160 e 36 operações em três meses: **não é prova de nada** e não foi escolhido.

Números completos: `colaboracao/resultados/T030_funil_recusas.txt`. Programas: `pesquisa/92` a `94`.
