# V1.74: teste de fogo com US$ 30

Pedido do Aurilan. **Preparado para conta demo.** A conta real continua bloqueada de fábrica.
Inclui as correções da V1.73, que não chegou a ser entregue ([V173_RESULTADO.md](V173_RESULTADO.md)).

## O que é
- Dois presets novos, só BTC: `BTC_Fogo_Video_30` (gráfico M1) e `BTC_Fogo_30` (gráfico M5, todos os motores antigos).
- **10% de risco por operação.** Com 1% e US$ 30, em 3 meses de preço real o robô não abriu nenhuma: o menor lote da corretora já arrisca mais que isso.
- Não há saldo mínimo nem limite de número de operações. Grid desligado, sem martingale, sempre com stop.
- O robô para se a conta cair 50% (cerca de US$ 15). Notícias, spread e as outras proteções continuam.
- O limite do parâmetro `InpRiskPercent` subiu de 5 para 10. Os presets antigos não mudaram.

## O que esperar
`BTC_Fogo_30` em preço real da Exness, 10 períodos de 28 dias que se sobrepõem, sem filtro de notícia:

- **Perdeu em 9 de 10.** Saldo final entre US$ 16,25 e US$ 35,29. Um período bateu a trava de 50%.
- Cerca de 1 a 2 operações por dia.
- Soltar a proteção do lucro do dia para operar mais foi testado e **rejeitado**: 10 de 10 perderam metade e travaram em 3 a 13 dias.
- Em algumas entradas o risco medido passou de 10% (até 11,32%).

A regra do vídeo **nunca foi medida em preço real**.

Com os dois gráficos na mesma conta, a regra do vídeo abriu 0 operações no simulador: quando os motores antigos ganham, a proteção do lucro do dia para a conta toda. Para testar tudo de verdade, use **duas contas demo de US$ 30**, um preset em cada.

Números: `colaboracao/resultados/T045_fogo_30_dolares.txt`.

## Com grid ligado (segundo pedido)
Preset `BTC_Fogo_GRID`, gráfico M5, **banca demo de US$ 300 ou mais**. 3% de risco por cesta, filtro de entrada em 60 (antes 70), até 6 posições por cesta, sem limite de operações por dia. O lote nunca cresce.

| 28 dias a partir de | US$ 300 | US$ 1.000 |
|---|---|---|
| 01/09/2026 | 268 | 1.095 |
| 29/09/2026 | 259 | 811 |
| 27/10/2026 | 286 | 1.042 |

- Cerca de 4 a 6 ordens por dia. Queda máxima entre 17% e 32%.
- Na prática, abriu até 2 ou 3 posições juntas. O que segura é o risco da cesta, não a contagem.
- **Com US$ 30 o grid quase não abre**, e as 3 contas simuladas perderam metade.
- Continuam ligadas: a proteção do lucro do dia (sem ela o saldo final foi menor em 6 de 6), a pausa após 4 perdas seguidas, a perda diária de 15% e a parada em 50% de queda.
- O preset foi escolhido olhando estes mesmos números. Não é prova de lucro.

Números: `colaboracao/resultados/T045_fogo_grid.txt`.

## Robô pronto, sem carregar arquivo
O Aurilan não conseguiu carregar o `.set` no MT5 dele (31/12/2026; causa ainda não confirmada). `pacotes/SMC_SmartGrid_BTC_GRID_PRONTO.ex5` é o mesmo robô com o `BTC_Fogo_GRID` embutido, gerado por `tools/gerar_pronto.py`. No simulador, 430 ordens idênticas às do robô com o preset carregado. MetaEditor, código `4dac100`: 0 erros, 0 avisos.

## Verificação
- MetaEditor real, código `93fd7b9`: 0 erros, 0 avisos.
- Simulador: **578 de 578**. Presets antigos: 5.307 operações idênticas às da V1.48; 24 testes de presets iguais aos da V1.61.
- Regra do vídeo contra o segundo programa: 0 diferenças em 50 sorteios; casos de mesa, 27 de 27.
- Falta: MT5 real. Codex e Meta ainda não revisaram o preset de grid e não aprovam ligar ordens na demo.
