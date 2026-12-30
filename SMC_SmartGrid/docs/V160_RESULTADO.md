# V1.60: day trade operacional para demo

Só para demo. **Nenhum motor de day trade tem lucro comprovado.** Todas as estratégias da V1.53 continuam aqui; com os presets antigos o robô decide igual.

## O que mudou
- **Presets** em `Presets/DayTrade_Demo`: GRID OFF e GRID ON para BTC e ouro, mais um de M1. M5 decide, M15 confirma, H1 dá o contexto e M1 acerta a entrada. Sem limite de operações por dia.
- **Risco:** até 1% do patrimônio por operação. Com grid, 1% é o **total da cesta**. Lotes iguais, stop único, sem martingale.
- **Limites do dia em dinheiro:** meta, proteção de lucro e perda máxima (`InpDailyTargetMoney`, `InpDailyProtectMoney`, `InpDailyLossMoney`). Vêm desligados (0); os de porcentagem valem sempre.
- **Motor Fibonacci 61,8%**, novo e experimental.
- **Painel** novo, com PAUSAR, SOMENTE ANÁLISE e GRID ON/OFF. [Imagem](img/painel_v160.png)
- **Gráfico** em três modos: Limpo, SMC essencial (padrão) e SMC completo. O desenho lê os mesmos números que o motor usa; estrutura vencida some.
- **Diagnóstico:** cada sinal vira uma linha em `_sinais.csv`, com motor, motivo, spread, stop, lote e risco.
- **LIGAR ORDENS** vale só para a mesma versão, preset, conta e servidor. Mudou um deles, desliga sozinho.
- **Falha do Codex (T032) corrigida:** aviso gravado sem a marca comum também proíbe entrada em todos os gráficos.

## Situação de cada motor
| Motor | Situação |
|---|---|
| SMC Scalping, SMC Pullback, Rompimento, Varredura (Liquidity Reversal), Smart Grid, Fibonacci 61,8% | Experimental. Ligados nos presets de day trade |
| Day trade M15/M5, Pontuação | Experimental. Fora destes presets |
| Impulso H1/H4 | Melhor histórico, mas não é day trade. Arquivado |

OB, FVG, BOS, CHoCH e liquidez são as condições usadas pelos motores SMC, não motores separados. Rompimento não usa grid: preço voltando contra ele invalida a entrada.

## Resultado no simulador, 01/09 a 30/11/2026
Preços da Exness, spread real, custos incluídos. Período já conhecido: serve para ver o comportamento, **não prova nada sobre o futuro**.

> **Correção, 30/12/2026:** as colunas de operações por dia e acerto contavam cada parcial e cada nível do grid como uma operação. Os números certos da V1.63, que faz as mesmas operações da V1.61 e da V1.62, estão em `colaboracao/resultados/T033_decomposicao_perdas.md`. O resultado em dinheiro não muda.

| Preset | Banca | Operações por dia | Acerto | Antes dos custos | **Depois dos custos** | Maior queda |
|---|---|---|---|---|---|---|
| BTC GRID OFF | US$ 300 | 4,9 | 43% | -0,5% | **-28,2%** | 31% |
| BTC GRID ON | US$ 300 | 5,4 | 44% | +0,2% | **-28,6%** | 31% |
| BTC M1 | US$ 300 | 8,7 | 40% | +4,7% | **-50,1%** | 55% |
| Ouro, os três | US$ 300 | **0** | - | - | 0% | - |
| BTC GRID OFF | US$ 2.000 | 8,1 | 58% | -16,4% | **-40,7%** | 46% |
| BTC GRID ON | US$ 2.000 | 8,8 | 53% | -6,4% | **-35,0%** | 38% |
| Ouro GRID OFF | US$ 2.000 | 5,2 | 46% | +6,7% | **-15,5%** | 27% |
| Ouro GRID ON | US$ 2.000 | 6,0 | 45% | -2,4% | **-24,4%** | 32% |

Tabela com as travas semanal e de queda total afrouxadas, só para medir o período inteiro. As de US$ 2.000 são referência, não sugestão de banca. O preset verdadeiro para antes (abaixo).

**Leitura:** os motores não mostraram vantagem que pague os custos. Com US$ 300 o BTC empata antes deles e perde tudo em spread, deslize e taxa de virada. O grid não resolveu: melhorou o BTC de US$ 2.000 e piorou o ouro.

- Com a trava de queda de 10% **ligada, como vem no preset**, o BTC com US$ 300 parou em 9 ou 10 de setembro, com -8% a -9%. O ouro com US$ 2.000 parou em 22 ou 23 de setembro. É a trava trabalhando. Ela só sai com DESTRAVAR.
- **Ouro com US$ 300 e risco de 1%: zero operações.** O lote mínimo arrisca mais do que 1%.
- Com US$ 300 o grid quase sempre fica em 1 posição, pelo mesmo motivo.

## O que mais barra entradas (BTC, GRID ON, US$ 300)
De 21.846 sinais, 486 viraram operação. Principais motivos: contra a tendência do H1 (8.515), zona já usada (2.304), mercado parado (2.035), já havia operação aberta (1.246).

- **Limites que você pode querer mudar:** pausa de 4 h após 4 perdas seguidas (`InpMaxConsecutiveLosses`) e proteção de lucro a partir de 2%. Mantive os dois porque são proteções.
- **Condição repetida:** o spread é conferido três vezes (contra a volatilidade, contra o stop e no custo total). Mantive; barra pouco.
- **Conflito entre motores:** no mesmo candle só um entra. Os outros aparecem no diagnóstico como "Outro motor foi escolhido".

## Verificação
- Simulador: **404 de 404**. Inclui 1.575 cestas com grid: risco planejado nunca passou de 1%, pior cesta -0,99%.
- Quatro backtests de 2023 a 2026 contra a V1.48, com presets antigos: **5.307 operações idênticas**.
- Desenho comparado com os números dos motores em BTC e ouro, a cada candle: nenhuma diferença.
- MetaEditor real, execução 52651990206, código `34f2c32`: **0 erros, 0 avisos**.
- Pacote `pacotes/SMC_SmartGrid_V1.60_DEMO.zip`, EX5 SHA-256 `d9aa3214def3…`.

## Limites conhecidos
- Falta o Testador do MT5 e a conferência visual no seu computador.
- Duas diferenças de saldo aceitas em separado com DESTRAVAR e explicadas só depois podem deixar o robô bloqueado. É bloqueio a mais, não entrada indevida.
- O nome dos arquivos de estado usa só o número da conta, não o servidor. A autorização de ordens usa os dois.
- Revisão do Codex, da Meta e do Copilot desta versão: pendente. O Codex recomendou não ligar ordens até revisar.
